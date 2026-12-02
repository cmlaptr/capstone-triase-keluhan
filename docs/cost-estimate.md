# Perkiraan Biaya Produksi & Rancangan Keandalan (Modul 13)

## 1. Asumsi Terbuka
- **Model:** `gemini-2.5-flash` (Tarif referensi: $0.15 / 1 juta token input, $0.60 / 1 juta token output).
- **Volume Tiket:** 15.000 keluhan pelanggan per bulan (~500 tiket/hari).
- **Rata-rata Konsumsi Token per Tiket:** 450 token input (termasuk *system prompt* + hasil *tool calling*) dan 180 token output (JSON terstruktur).
- **Asumsi Cache Hit Rate:** 25% (untuk pertanyaan umum yang berulang).

## 2. Perhitungan Biaya Bulanan
- **Tiket diproses LLM (75% dari 15.000):** 11.250 tiket/bulan.
- **Total Token Input:** $11.250 \times 450 = 5.062.500\text{ token} \rightarrow 5,0625 \times \$0,15 = \$0,76$
- **Total Token Output:** $11.250 \times 180 = 2.025.000\text{ token} \rightarrow 2,025 \times \$0,60 = \$1,22$
- **Total Estimasi Biaya Bulanan:** **~$1.98 USD / bulan** (sekitar **Rp 32.000 / bulan** dengan kurs Rp 16.200).

## 3. Mekanisme Keandalan
1. **In-Memory Caching:** Menekan biaya dan latensi hingga 0 ms untuk pertanyaan berulang yang identik.
2. **Temperature Rendah (`0.0 - 0.1`):** Mengurangi variansi antar-panggilan untuk menjaga konsistensi klasifikasi.
3. **Graceful Fallback:** Kegagalan jaringan atau batas kuota API tidak memunculkan *error* mentah ke pelanggan, melainkan langsung membuat tiket eskalasi manual.