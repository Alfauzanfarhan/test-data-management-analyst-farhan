# Data Management Analyst Test — Farhan Alfauzan

Scrapes BKPM investment realization data (Q2 2026), cleans it, and aggregates by KBLI and wilayah.

## Setup
git clone <repo-url> && cd <repo>
python -m venv .venv && source .venv/bin/activate
pip install requests urllib3 pandas pyarrow

## Run
python scraper.py     # downloads ~33k rows -> data/raw/
python transform.py   # cleans -> data/clean/
python aggregate.py   # aggregations -> data/marts/
pytest                # tests (offline)

## Results
- Rows Scraped : 33,641 baris
- Total Invesment : Rp 511.8 triliun
- Top KBLI : Industri Logam Dasar, Barang Galian Bukan Logam, dll.
- Top Provinsi : Jawa Barat, DKI Jakarta, Jawa Timur, dll.

## How I found the data
1. Membuka halaman web dataset BKPM melalui browser dan memeriksa tab network pada Developer Tools.
2. Menemukan endpoint JSON dinamis di balik Pemuatan tabel menggunakan metode `GET` dengan parameter `dataset_detail_parent_id=15605157-8247-4bef-b387-0b23719fe976`.
3.Menggunakan endpoint langsung di `scraper.py` untuk mengunduh seluruh data terstruktur tanpa lakukan parsing HTML yang dapat rentan rusak.

## Decision & tradeoffs
- **Pemilihan Page size 1000:** Hal tersebut dipilih untuk dapat menyeimbangkan efisiensi jumlah*request* ke server agar tetap mematuhi etika *scraping*
- **Flag, Do not Delete:** Baris data yang anomali atau suspek (seperti contoh nilai investasi berisikan nol atau provinsi kosong) tidak saya hapus tetapi ditandai dengan kolom `is_suspect = True`

## Known Limitations
- Kestabilan sangat bergantung penuh pada struktur parameter dan ketersediaan endpoint JSON internal dari portal satu data BKPM.Jika perubahan skema API backend terjadi, penyesuaian parameter DataTables diperlukan.
-Pengerjaan hanya diselesaikan hingga Task C. Saya memutuskan untuk tidak melanjutkan Task D (SQL/Data Modeling) karena keterbatasan waktu pengerjaan serta pengetahuan saya yang masih terbatas pada SQL tingkat lanjut. Saya memilih mendokumentasikan hal ini secara terbuka daripada memberikan implementasi yang belum memenuhi kualitas yang baik.

## Time spent
Part A: 7jam · Part B: 4jam · Part C: 3jam · Part D: Tidak dapat dikerjakan
"Sebagai pemula yang baru pertama kali mencoba studi kasus end-to-end ini, saya mengalami banyak tantangan terutama pada tahap eksplorasi jaringan dan penanganan struktur endpoint di Task A (dengan menghabiskan waktu ~7 jam). Namun, dengan ketekunan menelusuri Network Tab dan membangun parser angka Indonesia serta unit testing yang teliti pada Task B (~4 jam) dan Task C (~3 jam)"
"Selama mengerjakan studi kasus ini, saya memperoleh banyak pembelajaran, terutama mengenai eksplorasi endpoint melalui Developer Tools, proses ETL menggunakan Python, penanganan format angka Indonesia, serta penyusunan unit testing. Walaupun belum menyelesaikan Task D, pengalaman ini memberikan pemahaman yang lebih baik mengenai proses data engineering secara end-to-end."

## AI usage
Memanfaatkan AI sebagai kolaborator dan asisten teknis untuk menyusun kerangka skrip ETL (Extract, Transform, Load), merancang struktur unit testing dengan `pytest`, serta menyusun dokumentasi laporan kualitas data secara terstruktur.
