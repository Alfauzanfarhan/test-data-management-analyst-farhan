# Data Management Analyst Test — Farhan Alfauzan

Repository ini berisi kode untuk menyelesaikan **Task A (Scraping, Metadata Extraction, & Data Dictionary)** dari technical test pengunduhan data realisasi investasi BKPM (Q2 2026).

## Setup
git clone <repo-url> && cd <repo>
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

## Run
python scraper.py

## Results (Task A)
Sebagai hasil proses scraping, seluruh data berhasil diambil sesuai dengan jumlah record yang tersedia pada server sehingga lolos proses assertion untuk verifikasi jumlah baris. Data yang diperoleh kemudian disimpan dalam beberapa file, yaitu `data/raw/investasi_raw.jsonl` sebagai data mentah hasil scraping, `data/metadata.json` yang berisi metadata dataset sesuai standar Schema.org, serta `data/data_dictionary.csv` yang berisi kamus data untuk menjelaskan setiap variabel yang digunakan. Struktur penyimpanan ini bertujuan agar data lebih mudah dipahami, terdokumentasi dengan baik, dan siap digunakan pada tahap pembersihan maupun analisis selanjutnya

## How I found the data
Untuk memahami sumber data yang digunakan, saya terlebih dahulu membuka halaman dataset BKPM melalui browser, kemudian menggunakan **Developer Tools** pada tab **Network** dengan filter **Fetch/XHR** sambil memuat ulang halaman. Dari proses tersebut, saya menemukan bahwa data pada tabel tidak dimuat langsung melalui HTML, tetapi diambil secara **asinkron** dari API backend menggunakan metode **HTTP GET**. Endpoint yang digunakan adalah `https://data.bkpm.go.id/data?dataset_detail_parent_id=15605157-8247-4bef-b387-0b23719fe976`, dengan parameter utama `dataset_detail_parent_id` serta parameter pagination bawaan **DataTables**, yaitu `start`, `length`, dan `draw`. Informasi ini kemudian menjadi dasar dalam proses scraping sehingga data dapat diambil secara sistematis sesuai mekanisme yang digunakan oleh website.

## Decisions & tradeoffs
Dalam proses scraping, saya menggunakan ukuran halaman (**page size**) sebanyak **1000 baris** untuk setiap request karena dianggap cukup optimal. Dengan ukuran tersebut, jumlah request ke server menjadi lebih sedikit sehingga proses scraping lebih efisien, namun ukuran data yang diterima juga masih aman dan tidak terlalu besar sehingga dapat meminimalkan risiko timeout. Selain itu, saya menerapkan mekanisme **resumability** dengan memanfaatkan file `investasi_raw.jsonl` sebagai checkpoint. Apabila proses scraping berhenti di tengah jalan, skrip dapat dilanjutkan dari data terakhir yang berhasil disimpan tanpa perlu mengunduh ulang seluruh dataset dari awal. Untuk menjaga etika scraping, saya juga menerapkan **rate limiting** dengan memberikan jeda `time.sleep(1.0)` pada setiap request. Pendekatan ini bertujuan agar beban yang diberikan ke server tetap ringan, menghormati sumber data, serta mengurangi risiko permintaan yang terlalu cepat ke portal pemerintah.

## Known Limitations
Pengerjaan pada submission ini hanya dapat menyelesaikan **Task A (Scraping, Metadata, dan Data Dictionary)**. Tahap **data cleaning, transformation,** dan **aggregation** (Part B, C, dan D) belum sempat dikerjakan karena waktu pengerjaan yang terbatas serta adanya beberapa kesibukan lain selama periode pengerjaan. Selain itu, skrip yang dibuat masih bergantung pada struktur endpoint **DataTables** BKPM saat ini. Apabila di kemudian hari terjadi perubahan pada endpoint, parameter, atau identitas dataset yang digunakan oleh server, maka skrip perlu disesuaikan agar proses scraping tetap dapat berjalan dengan baik.

## Time Spent
Part A: 7h · Part B: N/A · Part C: N/A · Part D: N/A
Estimasi waktu pengerjaan **Part A** adalah sekitar **7 jam**. Durasi tersebut sebagian besar digunakan untuk mempelajari cara kerja proses pengambilan data pada website BKPM, termasuk mengidentifikasi endpoint API melalui **Developer Tools**, memahami parameter yang digunakan oleh DataTables, melakukan beberapa kali percobaan request, serta mengembangkan dan menguji skrip scraping hingga data berhasil diambil dengan benar. Selain itu, waktu juga digunakan untuk menyusun metadata dataset dan data dictionary sebagai bagian dari output yang diminta. Sementara itu, **Part B**, **Part C**, dan **Part D** belum dikerjakan sehingga tidak memiliki estimasi waktu pengerjaan.

## AI Usage
Saya menggunakan bantuan AI sebagai **asisten** dan teman diskusi selama proses pengerjaan untuk membantu memvalidasi alur logika, memastikan implementasi kode berjalan sesuai tujuan, serta memberikan masukan ketika menemukan kendala dalam proses pengembangan. Seluruh proses analisis, pengambilan keputusan, pengujian, dan hasil akhir tetap saya tinjau dan verifikasi secara mandiri.
