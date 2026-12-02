# Changelog Prompt

## [v2.0] - Perbaikan Akurasi Eskalasi & Pencegahan Halusinasi Status
### Perubahan:
- Menambahkan 3 contoh *few-shot* untuk mempertegas batas antara keluhan keterlambatan biasa (`eskalasi=false`) dan kerusakan berat/ancaman (`eskalasi=true`).
- Menambahkan *Negative Constraints* eksplisit agar model tidak mengarang estimasi pengiriman saat nomor pesanan tidak valid.
### Alasan (Berdasarkan Hasil Eval v1):
- Pada pengujian `eval_v1.json`, model sering menandai keluhan keterlambatan biasa sebagai eskalasi tinggi (*false positive* 35%) dan sempat menebak jadwal kirim saat ID pesanan tidak ditemukan di database.