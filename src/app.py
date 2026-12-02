import streamlit as st
import pandas as pd
from pipeline import proses_keluhan, MOCK_ORDERS

st.set_page_config(page_title="Capstone GenAI - Triase Keluhan", layout="wide")
st.title("🎧 Asisten Triase Keluhan Pelanggan & Cek Status Pesanan")
st.caption("Capstone Project Modul 3–13 | Arsitektur: Few-Shot, Persona/Constraints, Structured JSON, Function Calling")

tab_demo, tab_biaya = st.tabs(["1. Simulasi Live (Masukan Baru & A/B Version)", "2. Kalkulator Biaya Produksi (Modul 13)"])

with tab_demo:
    col1, col2 = st.columns([1.2, 1])
    with col1:
        st.subheader("Uji Masukan Pelanggan")
        st.info(f"**ID Pesanan Sintetis di Database:** {', '.join(MOCK_ORDERS.keys())}")
        versi = st.radio("Pilih Versi Prompt (Tata Kelola Modul 13):", ["v2", "v1"], horizontal=True)
        pesan_input = st.text_area(
            "Ketik keluhan baru apa saja di sini (bisa menyertakan ID pesanan atau nomor HP sintetis):",
            placeholder="Contoh: Halo min, pesanan ORD-102 saya kok tertahan ya? Tolong kabari ke 08123456789.",
            height=120
        )
        if st.button("Jalankan Triase", type="primary"):
            if pesan_input.strip():
                with st.spinner(f"Memproses menggunakan prompt {versi}..."):
                    st.session_state["out"] = proses_keluhan(pesan_input, versi_prompt=versi)

        if "out" in st.session_state:
            out = st.session_state["out"]
            st.divider()
            if out["status"] == "DIBLOKIR":
                st.error("🚨 Permintaan diblokir oleh Guardrail Keamanan (Modul 11).")
            else:
                h = out["hasil"]
                c1, c2, c3 = st.columns(3)
                c1.metric("Kategori", h["kategori"])
                c2.metric("Urgensi", h["urgensi"])
                c3.metric("Eskalasi HITL", "YA" if h["perlu_eskalasi_manusia"] else "TIDAK")
                st.markdown("**Ringkasan Masalah:**")
                st.write(h["ringkasan_masalah"])
                st.markdown("**Draf Balasan Pelanggan:**")
                st.success(h["draf_balasan"])

    with col2:
        st.subheader("Telemetry, Guardrail & Jejak Eksekusi")
        if "out" in st.session_state:
            out = st.session_state["out"]
            m1, m2, m3 = st.columns(3)
            m1.metric("Token In/Out", f"{out['token_in']} / {out['token_out']}")
            m2.metric("Biaya", f"${out['biaya_usd']:.6f}")
            m3.metric("Latensi", f"{out['latensi']} dtk")

            for log in out["logs"]:
                st.code(log, language="text")
            if out["hasil"]:
                st.json(out["hasil"])

with tab_biaya:
    st.subheader("Proyeksi Anggaran Operasional (Modul 13)")
    vol = st.slider("Volume Tiket Keluhan per Bulan:", 1000, 50000, 15000, step=1000)
    cache_rate = st.slider("Asumsi Cache Hit Rate (%):", 0, 70, 25)
    tiket_llm = vol * (1 - cache_rate / 100)
    biaya_usd = tiket_llm * (((450 / 1_000_000) * 0.15) + ((180 / 1_000_000) * 0.60))
    st.metric("Estimasi Biaya Bulanan (USD)", f"${biaya_usd:.2f} / bulan")
    st.metric("Estimasi Biaya Bulanan (IDR @16.200)", f"Rp {biaya_usd * 16200:,.0f} / bulan")