# Memahami proyek Kelompok 9

## Pertanyaan yang dijawab

1. Apakah negara dengan cakupan vaksinasi lebih tinggi cenderung mencatat lebih banyak atau lebih sedikit kasus dan kematian per juta dalam kelompok waktu dan benua yang sama? Gunakan korelasi peringkat. Data agregat tidak menjelaskan efek vaksin pada seorang individu.
2. Dapatkah model memprediksi kasus minggu berikutnya dengan lebih akurat daripada menyalin angka minggu berjalan? Bandingkan galat pada minggu yang belum digunakan untuk pelatihan.

Kinerja prediksi yang tinggi tidak membuktikan pengaruh vaksin. Untuk memeriksa tambahan manfaat fitur vaksinasi, bandingkan model yang sama dengan dan tanpa fitur vaksinasi pada baris dan periode identik.

![Arsitektur revisi](arsitektur.png)

## Ikuti satu wilayah

Misalkan wilayah berpenduduk 500.000 jiwa melaporkan 10, 12, 8, 15, 20, 12 dan 13 kasus dari Senin hingga Minggu. Contoh ini fiktif.

| Tahap | Hasil |
|---|---|
| Ingesti | Spark membaca tujuh catatan wilayah yang sama |
| Pembersihan | Pastikan tujuh tanggal berbeda, angka kasus lengkap dan populasi positif |
| Agregasi | Jumlah kasus minggu ini 90. Per satu juta penduduk nilainya 90 ÷ 500.000 × 1.000.000 = 180 |
| Fitur | Jika tiga minggu sebelumnya 120, 140 dan 160, lag1 = 160, lag2 = 140, lag3 = 120, rerata empat minggu = 150 |
| Prediksi | Baseline menebak 180. Misalnya RF menebak 165 |
| Observasi baru | Minggu berikutnya tercatat 85 kasus atau 170 per juta |
| Evaluasi | Galat absolut baseline 10 dan RF 5. Pada satu baris ini RF menang. Bandingkan semua baris uji sebelum menentukan kesimpulan |

## Hasil pada data asli

Spark memproses 213.725 baris harian OWID setelah penyaringan. Tim menggunakan data WHO dan country_vaccinations untuk memeriksa perbedaan antarsumber. Pada tahap prediksi, tim membagi 28.922 observasi menurut waktu menjadi 18.665 observasi latih, 4.436 validasi dan 5.821 uji.

Random Forest mencatat RMSE validasi terendah. Pada data uji, metode sederhana yang menggunakan angka minggu berjalan sebagai prediksi minggu depan menghasilkan RMSE 1.178,07. Random Forest menghasilkan RMSE 1.475,81. Jadi metode sederhana lebih akurat pada periode uji menurut RMSE.

Lihat [metrik tiap model](../results/revisi/metrik.csv), [korelasi dengan kasus](../results/revisi/Gambar_2_Spearman_Kasus.png) dan [korelasi dengan kematian](../results/revisi/Gambar_3_Spearman_Kematian.png). Data 2023 hanya mencakup sebagian tahun.

## Penerapan materi Mahadata

| Materi | Implementasi dan batasnya |
|---|---|
| Volume | 320.272 + 57.840 + 86.512 = 464.624 baris mentah menurut EDA. Ini jumlah lintas berkas yang tumpang tindih. Ukurannya masih dapat ditangani satu mesin. |
| Variety | OWID harian, WHO mingguan, kode negara berbeda, CSV koma dan titik koma. Bandingkan lewat ISO dan minggu. |
| Velocity | Proyek memproses kumpulan berkas historis secara batch. Tidak ada pemrosesan aliran langsung. |
| Veracity | Periksa data kosong, koreksi negatif, wilayah agregat, pengisian nilai dan kelengkapan tanggal. |
| Value | Evaluasi membuktikan kapan pembanding sederhana sulit dikalahkan dan wilayah mana yang paling memengaruhi galat. |
| Hadoop dan Spark | HDFS mengelola penyimpanan terdistribusi. Parquet adalah format berkas. Google Drive menyediakan lokasi berkas. Spark menjalankan komputasi. Proyek ini belum menunjukkan HDFS atau YARN aktif. |

## Di mana paralelismenya?

Spark membagi pekerjaan menjadi tugas yang memproses partisi. Filter tanggal dan pemilihan kolom dapat berjalan di setiap partisi. Ketika groupBy mengelompokkan negara dan minggu, Spark dapat memindahkan data dengan kunci sama ke partisi yang sama. Proses ini disebut shuffle. Spark lalu menggabungkan hasil parsial. Untuk lag, Spark mengelompokkan data per negara dan mengurutkannya menurut minggu.

Alur ini membantu menjelaskan konsep map, shuffle dan reduce dalam materi kuliah. Implementasi memakai DataFrame Spark. Tidak ada program Hadoop MapReduce eksplisit. Perintah count, collect atau penulisan Parquet memicu pekerjaan yang sebelumnya baru direncanakan Spark. Pemanggilan toPandas mengumpulkan hasil ke memori pengendali. Pada skala lebih besar, pertahankan agregasi dan evaluasi di Spark serta kirim hanya ringkasan ke dasbor.

local[4] mengizinkan empat thread kerja lokal. Empat mesin memerlukan klaster terpisah. Pengujian WHO membandingkan waktu kerja yang sama dengan tiga tingkat paralelisme pada satu komputer.

