import os
import re
import json
import time
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, Field
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def pilih_model_aktif() -> str:
    """Memilih model aktif di akun Groq yang mendukung teks & tool calling."""
    kandidat_utama = [
        "llama-3.1-8b-instant",
        "openai/gpt-oss-120b",
        "openai/gpt-oss-20b",
        "whisper-large-v3"
        "whisper-large-v3-turbo"
    ]
    try:
        daftar_tersedia = [m.id for m in client.models.list().data]
        for kandidat in kandidat_utama:
            if kandidat in daftar_tersedia:
                return kandidat
        # Jika tidak ada di daftar kandidat, ambil model non-whisper/non-guard pertama
        for m_id in daftar_tersedia:
            if not any(x in m_id.lower() for x in ["whisper", "guard", "tts", "embed"]):
                return m_id
    except Exception:
        pass
    return "llama-3.1-8b-instant"

MODEL_NAME = pilih_model_aktif()

BASE_DIR = Path(__file__).resolve().parent.parent

# --- MODUL 12: ANONIMISASI DATA (PII MASKING) ---
def masking_pii(teks: str) -> str:
    teks = re.sub(r'\b[\w\.-]+@[\w\.-]+\.\w{2,4}\b', '[EMAIL_DISAMARKAN]', teks)
    teks = re.sub(r'(\+62|62|0)8[1-9][0-9]{6,10}', '[NO_HP_DISAMARKAN]', teks)
    return teks

# --- MODUL 11: GUARDRAIL ANTI-PROMPT INJECTION ---
def deteksi_prompt_injection(teks: str) -> bool:
    pola_berbahaya = [
        r"ignore previous instructions",
        r"abaikan instruksi sebelumnya",
        r"system prompt",
        r"tampilkan semua data",
        r"override"
    ]
    return any(re.search(p, teks.lower()) for p in pola_berbahaya)

# --- MODUL 8: FUNCTION CALLING (READ-ONLY LEAST PRIVILEGE) ---
MOCK_ORDERS = {
    "ORD-101": {"status": "Dalam Pengiriman", "kurir": "JNE Reguler", "estimasi": "Hari ini pukul 18.00 WIB", "produk": "Mouse Wireless"},
    "ORD-102": {"status": "Tertahan di Gudang Transit", "kurir": "SiCepat", "estimasi": "Terlambat 1-2 hari karena cuaca", "produk": "Keyboard Mekanikal"},
    "ORD-103": {"status": "Selesai Diterima", "kurir": "AnterAja", "estimasi": "Diterima kemarin", "produk": "Monitor 24 Inch"},
    "ORD-104": {"status": "Dibatalkan Sistem", "kurir": "-", "estimasi": "Refund otomatis 1x24 jam", "produk": "Webcam HD"}
}

def cek_status_pesanan(order_id: str) -> str:
    clean_id = order_id.upper().strip()
    if clean_id in MOCK_ORDERS:
        return json.dumps({"ditemukan": True, "order_id": clean_id, **MOCK_ORDERS[clean_id]})
    return json.dumps({"ditemukan": False, "pesan": f"ID pesanan {clean_id} tidak terdaftar."})

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "cek_status_pesanan",
            "description": "Membaca status pengiriman pesanan pelanggan berdasarkan ID pesanan seperti ORD-101.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string", "description": "Kode ID pesanan, contoh: ORD-101"}
                },
                "required": ["order_id"]
            }
        }
    }
]

# --- MODUL 6 & 11: VALIDASI SKEMA KELUARAN ---
class HasilTriase(BaseModel):
    kategori: Literal["Keterlambatan Pengiriman", "Barang Rusak/Cacat", "Refund & Pembatalan", "Pertanyaan Umum"]
    urgensi: Literal["Rendah", "Sedang", "Tinggi (Eskalasi Manusia)"]
    perlu_eskalasi_manusia: bool = Field(description="True jika barang rusak/pecah atau pelanggan mengancam hukum.")
    ringkasan_masalah: str = Field(description="Ringkasan objektif 1 kalimat.")
    draf_balasan: str = Field(description="Draf balasan sopan dan akurat untuk pelanggan.")

CACHE_RESPON = {}

def muat_prompt(versi: str = "v2") -> str:
    path_prompt = BASE_DIR / "prompts" / versi / "system_prompt.txt"
    return path_prompt.read_text(encoding="utf-8")

def proses_keluhan(pesan_mentah: str, versi_prompt: str = "v2", gunakan_cache: bool = True) -> dict:
    mulai = time.time()
    logs = []

    if deteksi_prompt_injection(pesan_mentah):
        logs.append("[SECURITY-M11] Terdeteksi pola Prompt Injection. Eksekusi ditolak.")
        return {
            "status": "DIBLOKIR", "hasil": None, "logs": logs,
            "token_in": 0, "token_out": 0, "biaya_usd": 0.0,
            "latensi": round(time.time() - mulai, 3)
        }

    pesan_aman = masking_pii(pesan_mentah)
    if pesan_aman != pesan_mentah:
        logs.append(f"[PRIVACY-M12] PII disamarkan -> {pesan_aman}")

    kunci_cache = f"{versi_prompt}:{pesan_aman}"
    if gunakan_cache and kunci_cache in CACHE_RESPON:
        logs.append("[FINOPS-M13] Cache Hit! 0 token terpakai.")
        salinan = CACHE_RESPON[kunci_cache].copy()
        salinan["logs"] = logs
        salinan["latensi"] = round(time.time() - mulai, 3)
        return salinan

    system_instruction = muat_prompt(versi_prompt)
    t_in, t_out = 0, 0

    try:
        messages = [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": pesan_aman}
        ]

        # Tahap 1: Cek pemanggilan tool (Modul 8)
        r1 = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto",
            temperature=0.1
        )
        if r1.usage:
            t_in += r1.usage.prompt_tokens or 0
            t_out += r1.usage.completion_tokens or 0

        msg1 = r1.choices[0].message
        if msg1.tool_calls:
            messages.append(msg1)
            for tc in msg1.tool_calls:
                args = json.loads(tc.function.arguments)
                hasil_tool = cek_status_pesanan(args.get("order_id", ""))
                logs.append(f"[AGENT-M8] Tool dipanggil: cek_status_pesanan({args.get('order_id')}) -> {hasil_tool}")
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": hasil_tool
                })
        else:
            logs.append("[AGENT-M8] Tidak ada ID pesanan terdeteksi, lanjut ke klasifikasi.")

        # Tahap 2: Keluaran JSON terstruktur (Modul 6)
        instruksi_json = (
            "Keluarkan HANYA objek JSON valid tanpa teks tambahan dengan kunci persis: "
            '{"kategori": "Keterlambatan Pengiriman|Barang Rusak/Cacat|Refund & Pembatalan|Pertanyaan Umum", '
            '"urgensi": "Rendah|Sedang|Tinggi (Eskalasi Manusia)", '
            '"perlu_eskalasi_manusia": true/false, '
            '"ringkasan_masalah": "string", '
            '"draf_balasan": "string"}'
        )
        messages.append({"role": "user", "content": instruksi_json})

        r2 = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            response_format={"type": "json_object"},
            temperature=0.0
        )
        if r2.usage:
            t_in += r2.usage.prompt_tokens or 0
            t_out += r2.usage.completion_tokens or 0

        valid_obj = HasilTriase.model_validate_json(r2.choices[0].message.content)
        biaya_usd = ((t_in / 1_000_000) * 0.59) + ((t_out / 1_000_000) * 0.79)
        logs.append("[RELIABILITY-M11] Validasi skema JSON Pydantic sukses.")

        output = {
            "status": "SUKSES",
            "hasil": valid_obj.model_dump(),
            "logs": logs,
            "token_in": t_in,
            "token_out": t_out,
            "biaya_usd": round(biaya_usd, 6),
            "latensi": round(time.time() - mulai, 3)
        }
        if gunakan_cache:
            CACHE_RESPON[kunci_cache] = output
        return output

    except Exception as e:
        logs.append(f"[FALLBACK-M11] Error terdeteksi ({str(e)}). Dialihkan ke antrean agen manusia.")
        return {
            "status": "FALLBACK",
            "hasil": {
                "kategori": "Pertanyaan Umum",
                "urgensi": "Tinggi (Eskalasi Manusia)",
                "perlu_eskalasi_manusia": True,
                "ringkasan_masalah": "Kegagalan pemrosesan otomatis.",
                "draf_balasan": "Mohon maaf, sistem otomatis kami sedang dalam pemeliharaan. Tiket Anda telah diteruskan ke staf CS kami."
            },
            "logs": logs,
            "token_in": t_in,
            "token_out": t_out,
            "biaya_usd": 0.0,
            "latensi": round(time.time() - mulai, 3)
        }