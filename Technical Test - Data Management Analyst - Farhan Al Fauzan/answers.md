Task A1

A1.1 : How is the data table actually loaded? Is it present in the HTML that 
requests.get() returns, or does it arrive some other way? Show the evidence you used to decide
=> Data tabel tidak dimuat di dalam HTML awal yang dikembalikan oleh fungsi request.get(). Tangkapan layar berikut ![alt text](image.png)menunjukkan adanya request tersendiri ke endpoint data seperti (jquery.min.js:2) atau (request.js)

A1.2 : There is a way to get this data that does not involve parsing a single HTML table row. Find it,and describe it: the exact URL, the HTTP method, the parameters, and how you discovered it
=> URL Lengkap : https://data.bkpm.go.id/data dataset_detail_parent_id=15605157-8247-4bef-b387-0b23719fe976
Metode HTTP: GET
Parameter : dataset_detail_parent_id=15605157-8247-4bef-b387-0b23719fe976
Cara menemukannya dengan membuka halaman dataset pada URL https://data.bkpm.go.id/dataset-detail data-realisasi-investasi-triwulan-ii-tahun-2026 -> lalu membuka Developer Tools/Inspeksi -> Masuk kedalam tab Network -> Filter Fetch/XHR -> klik "Pratinjau"

A1.3 : The dataset page also embeds machine-readable metadata describing the dataset (publisher,license, variables, distribution). Find it, extract it, and save it as data/metadata.json . What standard is it using?
=>Standar yang digunakan adalah schema.org

A1.4 : The page publishes a data dictionary explaining every variable. Extract it into data/data_dictionary.csv with columns variable , description . You will need it for Part B — do not skip it.
=>Kamus data tersebut menjelaskan arti dari setiap kolom atau variabel pada dataset yang telah disimpan dan diekstrak dalam file dengan path data\dictionary.csv

Task A3
Menurut saya, melakukan pengunduhan data pada portal pemerintah tidak selalu dapat mengunduh file secara langsung, terkadang pengguna diminta untuk mengisi formulir seperti data diri agar instansi dapat melihat dan mencatat siapa yang akan menggunakan data, mengetahui tujuan pemanfaatannya. Dalam kasus ini, saya memastikan apakah data yang diambil bersifat publik, seperti memiliki lisensi CC-BY 4.0 dan dapat diakses tanpa login. Sehingga saya menganggap penggunaan endpoint masih dapat dilakukan secara wajar dan tidak akan membebani server. Namun, saya paham ada beberapa batasan yang harus dipatuhi. Apabila portal memiliki pembatasan akses seperti mengharuskan login, saya tidak melakukan scraping dan akan memilih untuk meminta akses secara resmi. Jika portal menerapkan perlindungan, saya dapat menambahkan dengan User-Agent pada request agar dikenali sebagai browser, namun jika memiliki batasan jumlah request, saya akan memberikan jeda waktu agar permintaan tidak terkirim terlalu cepat. Apabila terdapat token CSRF, terlebih sahulu saya akan mengambilnya sebelum mengirim request berikutnya. Dan apabila menampilkan CAPTCHA, perhentian proses otomatisasi akan dilakukan karena CAPTCHA merupakan tanda bahwa pemilik sistem ingin membatasi akses otomatis, sehingga cara resmi lebih baik untuk memperoleh data daripada mencoba melewati mekanisme tersebut.