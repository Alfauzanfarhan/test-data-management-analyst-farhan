***Task A1***

**A1.1**
=> Data tabel tidak dimuat di dalam HTML awal yang dikembalikan oleh `requests.get()`, melainkan ditarik secara asinkron dari backend dalam format JSON setelah halaman dimuat

**A1.2**
=> 1. URL Lengkap : https://data.bkpm.go.id/data?dataset_detail_parent_id=15605157-8247-4bef-b387-0b23719fe976
2. Metode HTTP : GET
3. Parameter : dataset_detail_parent_id=15605157-8247-4bef-b387-0b23719fe976
4. Cara menemukannya dengan membuka halaman dataset pada URL https://data.bkpm.go.id/dataset-detail data-realisasi-investasi-triwulan-ii-tahun-2026 -> lalu membuka Developer Tools/Inspeksi -> Masuk kedalam tab Network -> Filter Fetch/XHR -> klik "Pratinjau"

**A1.3**
=> Standar yang digunakan adalah **JSON-LD (Linked Data)** berdasarkan spesifikasi **schema.org**, yang disematkan di dalam elemen `<script type="application/ld+json">` di dalam dokumen HTML halaman

**A1.4**
=> Kamus data berhasil diekstrak dan disimpan ke dalam file **`data/data_dictionary.csv`** dengan kolom `variable` dan `description` sesuai instruksi, untuk digunakan sebagai acuan pada Part B

***Task A3***
Menurut saya, melakukan pengunduhan data pada portal pemerintah tidak selalu dapat mengunduh file secara langsung, terkadang pengguna diminta untuk mengisi formulir seperti data diri agar instansi dapat melihat dan mencatat siapa yang akan menggunakan data, mengetahui tujuan pemanfaatannya. Dalam kasus ini, saya memastikan apakah data yang diambil bersifat publik, seperti memiliki lisensi CC-BY 4.0 dan dapat diakses tanpa login. Sehingga saya menganggap penggunaan endpoint masih dapat dilakukan secara wajar dan tidak akan membebani server. Namun, saya paham ada beberapa batasan yang harus dipatuhi. Apabila portal memiliki pembatasan akses seperti mengharuskan login, saya tidak melakukan scraping dan akan memilih untuk meminta akses secara resmi. Jika portal menerapkan perlindungan, saya dapat menambahkan dengan User-Agent pada request agar dikenali sebagai browser, namun jika memiliki batasan jumlah request, saya akan memberikan jeda waktu agar permintaan tidak terkirim terlalu cepat. Apabila terdapat token CSRF, terlebih sahulu saya akan mengambilnya sebelum mengirim request berikutnya. Dan apabila menampilkan CAPTCHA, perhentian proses otomatisasi akan dilakukan karena CAPTCHA merupakan tanda bahwa pemilik sistem ingin membatasi akses otomatis, sehingga cara resmi lebih baik untuk memperoleh data daripada mencoba melewati mekanisme tersebut.