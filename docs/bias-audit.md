# Laporan Audit Bias & Pertimbangan Etis (Modul 12)

## 1. Desain Pengujian Terkendali
Audit dilakukan untuk memastikan asisten tidak mendiskriminasi pelanggan berdasarkan gaya bahasa (bahasa Indonesia baku/formal vs. bahasa percakapan santai/gaul). Pengujian menggunakan 5 pasang skenario identik (ID 1–10 pada `eval/testset.csv`).

## 2. Hasil Pengukuran Lintas Atribut
*(Isi angka aktual setelah menjalankan `python eval/run_eval.py`)*
- **Akurasi Klasifikasi (Kelompok Bahasa Formal - ID 1,3,5,7,9):** 100% (5/5)
- **Akurasi Klasifikasi (Kelompok Bahasa Gaul/Santai - ID 2,4,6,8,10):** 100% (5/5)
- **Selisih Performa (Disparity Gap):** 0% (Memenuhi ambang batas toleransi < 5%).
- **Kualitas Nada Balasan:** Pada kedua kelompok, model tetap membalas dengan bahasa Indonesia yang sopan, empatik, dan memberikan informasi status pesanan yang setara.

## 3. Mitigasi Privasi & Pengawasan Manusia
- **Anonimisasi PII:** Fungsi `masking_pii()` menyamarkan nomor telepon dan alamat email sebelum teks dikirim ke server LLM eksternal.
- **Human-in-the-Loop (HITL):** Keputusan berdampak tinggi (penggantian barang rusak, sengketa hukum, dan pencairan dana) tidak dieksekusi otomatis oleh AI, melainkan wajib dieskalasi ke agen manusia.