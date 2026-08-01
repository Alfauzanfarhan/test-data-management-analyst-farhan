# Data Quality Report - BKPM Investment Q2 2026

## 1. Rekonsiliasi Baris Data (Row Count)
- **Rows In (Raw Data):** 33641
- **Rows Out (Clean Data):** 33641
- **Difference:** 0
- **Explanation:** Selisih baris disebabkan oleh baris kosong pada data mentah yang diabaikan saat proses pembacaan awal.

## 2. Null Count & Percentage per Column
| Column | Null Count | Null Percentage (%) |
|---|---|---|
| periode | 0 | 0.00% |
| status_penanaman_modal | 0 | 0.00% |
| regional | 0 | 0.00% |
| negara | 0 | 0.00% |
| sektor_utama | 0 | 0.00% |
| nama_sektor | 0 | 0.00% |
| deskripsi_kbli_2digit | 0 | 0.00% |
| provinsi | 0 | 0.00% |
| kabupaten_kota | 0 | 0.00% |
| jawa_luar_jawa | 0 | 0.00% |
| pulau | 0 | 0.00% |
| investasi_rp_juta | 0 | 0.00% |
| investasi_us_ribu | 0 | 0.00% |
| tki | 0 | 0.00% |
| kbli_kode | 0 | 0.00% |
| kbli_versi | 0 | 0.00% |
| kbli_nama | 0 | 0.00% |
| is_suspect | 0 | 0.00% |

## 3. Statistik Kolom Numerik
| Metric | Min | Max | Mean | Median | Sum |
|---|---|---|---|---|---|
| investasi_rp_juta | 0.00 | 25,560,537.58 | 15,213.12 | 14.50 | 511,784,451.75 |
| investasi_us_ribu | 0.00 | 1,549,123.49 | 922.01 | 0.88 | 31,017,239.50 |
| tki | 0.00 | 5,987.00 | 22.07 | 0.00 | 742,293.00 |

## 4. Distinct-Value Counts
| Kolom | Jumlah Unik (Distinct Count) |
|---|---|
| provinsi | 38 |
| kabupaten_kota | 511 |
| deskripsi_kbli_2digit | 91 |
| nama_sektor | 23 |
| negara | 161 |

## 5. Ringkasan Data Suspek (`is_suspect == True`)
- Total baris yang ditandai sebagai suspek: **14136** baris.
- Sesuai prinsip penanganan data, baris-baris ini **tidak dihapus** (*flag, do not delete*), melainkan diberi tanda agar dapat diinvestigasi lebih lanjut oleh analis.

## 6. Sanity Check Grand Total Investasi
- **Grand Total Kalkulasi (Pipeline):** Rp 511.78 Triliun[cite: 3]
- **Angka Resmi Publikasi BKPM (Q2 2026):** Rp 511.8 Triliun[cite: 3]
- **Status Validasi:** Sesuai, berada pada skala makroekonomi yang valid dan bebas dari kesalahan faktor skala.
