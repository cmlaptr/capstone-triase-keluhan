# Checklist Pra-Deploy Keamanan & Keandalan (Modul 11)

| Komponen Keamanan | Status | Implementasi & Bukti Pengujian |
| :--- | :---: | :--- |
| **Pembatas Eksplisit (Negative Constraints)** | Lulus | Diterapkan pada `prompts/v2/system_prompt.txt` (melarang model mengarang status pesanan atau menjanjikan kompensasi tunai). |
| **Filter Prompt Injection** | Lulus | Fungsi `deteksi_prompt_injection()` di `src/pipeline.py` memblokir pola *override* instruksi sebelum memanggil LLM. |
| **Hak Akses Minimum (Least Privilege)** | Lulus | Tool `cek_status_pesanan()` hanya memiliki akses baca (*read-only*) terhadap dictionary pesanan dan tidak memiliki fungsi tulis/hapus/refund. |
| **Validasi Keluaran (Schema Enforcement)** | Lulus | Menggunakan `response_schema=HasilTriase` (Pydantic) sehingga 100% keluaran tervalidasi tipe datanya. |
| **Jalur Cadangan (Fallback HITL)** | Lulus | Blok `try-except` di `src/pipeline.py` otomatis mengalihkan tiket ke antrean agen manusia jika API/validasi gagal. |
| **Perlindungan Kredensial** | Lulus | `GEMINI_API_KEY` disimpan di `.env` (diabaikan oleh `.gitignore`), repositori hanya menyertakan `.env.example`. |