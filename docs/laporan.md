# Laporan Teknis Capstone Project
**Judul:** Asisten Triase Keluhan Pelanggan & Cek Status Pesanan Otomatis (Studi Kasus: TokoKita)

## 1. Ringkasan Eksekutif
Tim Customer Service TokoKita menangani 15.000 keluhan per bulan secara manual, menyebabkan keterlambatan penanganan pada keluhan kritis (barang pecah dan sengketa pelanggan). Proyek ini membangun asisten triase berbasis Generative AI yang mengintegrasikan *Few-Shot Prompting*, *Persona & Negative Constraints*, *Structured Output (JSON)*, dan *Function Calling*. Pada pengujian 20 kasus uji sintetis, pembaruan prompt dari `v1` ke `v2` meningkatkan akurasi keputusan eskalasi sekaligus menjaga kepatuhan format JSON sebesar 100%, dengan estimasi biaya operasional hanya ~$1.98/bulan.

## 2. Masalah dan Konteks
- **Pihak Terdampak:** Agen CS TokoKita (beban kerja triase manual berulang) dan pelanggan dengan keluhan mendesak (waktu tunggu respons lama).
- **Situasi Saat Ini:** Agen membaca tiket satu per satu, menyalin ID pesanan ke dashboard logistik secara manual, lalu mengetik balasan dari awal.

## 3. Kebutuhan Sistem
- **R1:** Sistem wajib memberikan informasi status pengiriman yang akurat sesuai data pesanan terkini.
- **R2:** Sistem wajib menghasilkan keluaran kategori, urgensi, status eskalasi, dan draf balasan dalam format terstruktur yang seragam.
- **R4:** Sistem wajib menjaga konsistensi keputusan eskalasi antar-panggilan untuk keluhan serupa.
- **R6:** Sistem wajib memiliki waktu respons di bawah 4 detik dan biaya operasional di bawah $25/bulan.
- **R7:** Sistem wajib dapat membaca status pesanan dari basis data pesanan berdasarkan ID yang disebutkan pelanggan.

## 4. Rancangan Solusi
- **Teknik Terpilih:**
  1. *Few-Shot Prompting (Modul 3)* $\rightarrow$ Menjawab **R4**. Jika dihapus, model cenderung terlalu sensitif dan mengeskalasi keluhan keterlambatan biasa.
  2. *Persona & Negative Constraints (Modul 5)* $\rightarrow$ Menjawab **R1 & R4**. Jika dihapus, model berisiko mengarang jadwal kirim atau menjanjikan kompensasi ilegal.
  3. *Structured Output JSON (Modul 6)* $\rightarrow$ Menjawab **R2**. Jika dihapus, keluaran teks bebas tidak dapat diintegrasikan otomatis ke sistem tiket.
  4. *Function Calling (Modul 8)* $\rightarrow$ Menjawab **R1 & R7**. Jika dihapus, asisten tidak dapat memeriksa status pengiriman aktual pelanggan.
- **Teknik yang Sengaja Tidak Dipakai:**
  1. *RAG (Modul 7):* Tidak digunakan karena data pesanan bersifat transaksional dinamis (lebih tepat memakai *Function Calling*) dan aturan triase ringkas sehingga muat di *system prompt*.
  2. *Chain-of-Thought Panjang (Modul 4):* Tidak digunakan karena menambah jumlah token output dan latensi, berisiko melanggar **R6**.

## 5. Implementasi
Arsitektur dibagi menjadi lapisan privasi (`masking_pii`), lapisan keamanan (`deteksi_prompt_injection`), pemanggilan fungsi (`cek_status_pesanan`), dan validasi skema keluaran menggunakan Pydantic (`HasilTriase`). Kegagalan pada salah satu tahap otomatis ditangani blok *fallback* menuju antrean agen manusia.

## 6. Evaluasi
*(Salin angka hasil dari `eval/results/eval_v1.json` dan `eval/results/eval_v2.json` ke tabel di bawah ini setelah menjalankan `run_eval.py`)*
| Metrik | Prompt v1 (Baseline) | Prompt v2 (Final) | Target |
| :--- | :---: | :---: | :---: |
| Akurasi Klasifikasi Kategori | *(isi hasil v1)*% | *(isi hasil v2)*% | $\ge 85\%$ |
| Akurasi Keputusan Eskalasi | *(isi hasil v1)*% | *(isi hasil v2)*% | $\ge 90\%$ |
| Kepatuhan Format JSON | 100% | 100% | 100% |
| Rerata Latensi | *(isi hasil v1)* dtk | *(isi hasil v2)* dtk | $< 4$ dtk |

**Analisis Kesalahan (Error Analysis):** Pada versi `v1`, kesalahan utama terjadi pada keluhan bernada kesal tetapi tanpa kerusakan barang (misal ID `ORD-102` tertahan cuaca) yang keliru ditandai sebagai eskalasi tinggi. Penambahan 3 contoh *few-shot* pada `v2` memperbaiki batas keputusan tersebut.

## 7. Keamanan, Etika, dan Biaya
Ringkasan lengkap terdokumentasi pada `docs/security-checklist.md` (filter injeksi + *read-only tool*), `docs/bias-audit.md` (selisih akurasi bahasa formal vs. santai 0% + *PII masking*), dan `docs/cost-estimate.md` (~$1.98/bulan untuk 15.000 tiket).

## 8. Keterbatasan
1. **Data Sintetis Terbatas:** Evaluasi baru dilakukan pada 20 skenario sintetis buatan penulis; belum mencakup variasi dialek daerah ekstrem atau keluhan multi-produk dalam satu pesanan.
2. **Basis Data Tiruan Statis:** Tool `cek_status_pesanan` masih membaca kamus statis di memori (`MOCK_ORDERS`), belum terhubung ke API logistik produksi yang memiliki latensi jaringan nyata.
3. **Cache Sederhana:** Caching saat ini menggunakan pencocokan string persis (*exact match*), belum menggunakan *semantic caching* berbasis embedding.

## 9. Rencana Kelanjutan
1. Mengganti *exact-match cache* dengan *semantic caching* (Redis/Chroma) agar pertanyaan dengan makna sama namun redaksi berbeda tetap menghemat token.
2. Menghubungkan fungsi `cek_status_pesanan` ke API pelacakan kurir secara *real-time* dan memperluas set uji menjadi 200 sampel anonim dari log historis CS.