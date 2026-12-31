# Storyboard video explainer

| No | Mulai | Durasi | Visual | Narasi dan subtitle | Aset |
|---|---|---|---|---|---|
| 1 | 0:00 | 7.9 dtk | judul, tahap 1 | Mobil listrik makin banyak di Indonesia. Tetapi, mudahkah mengisi dayanya di semua daerah? | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 2 | 0:07 | 9.5 dtk | hook, tahap 1 | Per April 2026, 78,44 persen SPKLU berada di Jawa dan Bali. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 3 | 0:17 | 9.0 dtk | hook, tahap 2 | SPKLU adalah stasiun pengisian kendaraan listrik umum. Pengguna di luar Jawa dan Bali paling terdampak. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 4 | 0:26 | 12.3 dtk | data, tahap 1 | Kami memakai data terbuka berisi 2.454 lokasi SPKLU di 34 provinsi, per 16 Juni 2026. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 5 | 0:38 | 8.9 dtk | data, tahap 2 | Versi lama data memuat 575 catatan ganda, sehingga angka Jakarta menggelembung 47 persen. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 6 | 0:47 | 9.9 dtk | data, tahap 3 | Setelah dibersihkan, Jakarta punya 4,71 stasiun per 100 ribu penduduk. Papua hanya 0,35. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 7 | 0:57 | 9.9 dtk | solusi, tahap 1 | Kami membangun dua model. K-Means mengelompokkan provinsi menurut cakupan SPKLU terhadap penduduk dan ekonominya. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 8 | 1:07 | 6.8 dtk | solusi, tahap 2 | DBSCAN mencari kumpulan stasiun yang berdekatan, dan menandai stasiun yang terpencil. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 9 | 1:14 | 5.6 dtk | solusi, tahap 3 | Dari hasilnya, kami menyusun skor prioritas untuk setiap provinsi. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 10 | 1:19 | 7.3 dtk | solusi, tahap 4 | Terakhir, model bahasa menulis rekomendasi, dan skrip kami memeriksa setiap angkanya. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 11 | 1:27 | 5.6 dtk | tipe, tahap 1 | Hasilnya, 34 provinsi terbagi menjadi tiga tipe. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 12 | 1:32 | 7.8 dtk | tipe, tahap 1 | Enam belas provinsi masuk tipe tiga. Jumlah stasiunnya belum sepadan dengan ukuran ekonominya. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 13 | 1:40 | 8.6 dtk | tipe, tahap 2 | Skor silhouette model ini 0,474. Pembanding sederhana hanya 0,097. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 14 | 1:49 | 6.9 dtk | prior, tahap 1 | Prioritas teratas adalah Sulawesi Tengah, Sumatera Selatan, dan Kalimantan Utara. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 15 | 1:56 | 8.8 dtk | fair, tahap 1 | Lalu kami menemukan masalah. DBSCAN dengan satu radius menghapus semua stasiun di Maluku dan Papua. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 16 | 2:04 | 6.6 dtk | fair, tahap 1 | Skor model itu paling tinggi, tetapi wilayah yang paling tertinggal justru hilang. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 17 | 2:11 | 6.4 dtk | peta, tahap 1 | Kami kembali memperbaiki model, dengan radius yang mengikuti kepadatan tiap pulau. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 18 | 2:17 | 8.7 dtk | peta, tahap 1 | Kini 47 persen stasiun Maluku dan Papua masuk klaster. Lebih baik, tetapi belum setara. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 19 | 2:26 | 7.8 dtk | demo, tahap 1 | Dalam demo, pengguna memilih provinsi dan melihat peringkat, kekurangan, serta rekomendasinya. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 20 | 2:34 | 6.6 dtk | demo, tahap 2 | Peta klaster menunjukkan stasiun mana yang saling berdekatan dan mana yang terpencil. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 21 | 2:41 | 9.3 dtk | demo, tahap 3 | Pengguna juga bisa mencoba simulasi. Dengan 25 stasiun tambahan, Papua berpindah dari tipe tiga ke tipe dua. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 22 | 2:50 | 7.3 dtk | batas, tahap 1 | Data kami hanya satu titik waktu, dan belum memuat jumlah kendaraan listrik di setiap provinsi. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 23 | 2:57 | 6.2 dtk | batas, tahap 2 | Karena itu, hasil ini adalah penapis awal, bukan penentu lokasi. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 24 | 3:03 | 6.0 dtk | tutup, tahap 1 | Pelajaran terpenting kami: skor yang tinggi tidak menjamin model yang adil. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
| 25 | 3:09 | 7.1 dtk | tutup, tahap 2 | Kode, laporan, dan poster tersedia di repositori kami. Terima kasih. | Grafik/tangkapan layar proyek; suara AI Microsoft Andika |
