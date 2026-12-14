# Analisis Hubungan Cakupan Vaksinasi dengan Perkembangan Kasus dan Kematian COVID-19 Global serta Prediksi Kasus Menggunakan Apache Spark

Tugas Besar Mahadata (IF25-40402), Program Studi Teknik Informatika, Institut Teknologi Sumatera.

Kelompok 9 (Kelas R)  |  Dosen pengampu **Meida Cahyo Untoro, S.Kom., M.Kom.**

[Notebook utama](notebooks/EDA_Kel09_Revisi.ipynb) · [Alur proyek](docs/ALUR.md) · [Tabel evaluasi](results/revisi/metrik.csv)

## 1. Ringkasan

Tim mengukur hubungan antara cakupan vaksinasi lengkap dan kasus serta kematian per juta penduduk menurut benua dan tahun. Data mencakup 2021, 2022 dan sebagian 2023. Untuk memprediksi kasus minggu berikutnya, tim membandingkan tiga model Spark ML dengan prediksi sederhana yang memakai jumlah kasus per juta pada minggu berjalan.

## 2. Anggota dan Pembagian Tugas

| Nama | NIM | Tanggung jawab | Akun Git |
|---|---|---|---|
| Jana Rohman Wasiso | 123140046 | Menata repositori, memeriksa kualitas data dan membandingkan data OWID dengan WHO, terutama untuk wilayah berpenduduk kecil. | [10-046-JanaRohman](https://github.com/10-046-JanaRohman) |
| Exaudi Amin Hutasoit | 123140161 | Mengintegrasikan alur PySpark, mengembangkan dasbor dan grafik korelasi, serta mendokumentasikan cara menjalankan proyek. | [16-123140161-ExaudiAminHutasoit](https://github.com/16-123140161-ExaudiAminHutasoit) |
| Adelia Ramadani | 123140183 | Memeriksa pembagian data berdasarkan waktu, memvalidasi metrik dan mencocokkan hasil dengan laporan serta slide presentasi. | [07-183-AdeliaRamadani](https://github.com/07-183-AdeliaRamadani) |
| Yuni Okta Safitri | 123140213 | Melakukan analisis eksploratif, menyusun fitur mingguan dan membandingkan model prediksi dengan metode dasar. | [yunioktasafitri](https://github.com/yunioktasafitri) |

## 3. Arsitektur

![Alur pengolahan data](docs/arsitektur.png)

Spark membaca data harian OWID, memeriksa kunci wilayah dan tanggal, lalu mengelompokkan data per wilayah dan minggu. Tim menyimpan hasil mingguan dalam format Parquet. Tahap analisis menghitung korelasi Spearman. Tahap prediksi memakai data minggu berjalan dan tiga minggu sebelumnya. Spark berjalan secara lokal dengan beberapa utas pada satu mesin.

## 4. Data

OWID menjadi sumber utama. Tim menggunakan data WHO dan country_vaccinations untuk memeriksa kesesuaian antarsumber. Lihat [skema dan persiapan data](data/README.md). Sampel sintetis hanya untuk pengujian.

## 5. Lingkungan dan versi

Untuk menjalankan skrip lokal, gunakan Bash di Linux atau WSL, Python 3.12 dan Java 21. Lihat [dependensi Python](requirements.txt) dan [konfigurasi Spark](config/pipeline.json).

## 6. Cara menjalankan ulang

### Google Colab

Buka [notebook revisi](notebooks/EDA_Kel09_Revisi.ipynb) di Colab. Simpan tiga berkas sumber yang sudah diekstrak di folder `My Drive/mahadata/` pada Google Drive. Jalankan semua sel secara berurutan dan izinkan akses Drive. Bagian 3.1 menampilkan dua peta korelasi. Notebook menyimpan hasil di subfolder `hasil_revisi/`.

### Pengujian lokal dengan sampel

Buka terminal di direktori utama proyek. Jalankan perintah berikut secara berurutan.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SPARK_LOCAL_IP=127.0.0.1
python -m unittest discover -s tests -v
bash scripts/run_pipeline.sh sample
bash scripts/run_eval.sh sample
bash scripts/compare.sh sample
bash scripts/benchmark.sh sample
```

Buka `results/demo/dasbor.html` untuk melihat hasil simulasi.

### Pengolahan data asli

Siapkan tiga sumber di `data/raw/` mengikuti panduan data. Dalam lingkungan Python yang sama, jalankan perintah berikut.

```bash
bash scripts/run_pipeline.sh raw
bash scripts/run_eval.sh raw
bash scripts/compare.sh raw
python -m src.heatmap
```

Eksekusi lokal menulis ulang hasil di `results/asli/`. Tim menyimpan hasil acuan secara terpisah di `results/revisi/`.

## 7. Hasil utama

Tim membagi 28.922 observasi berdasarkan urutan minggu target. Data latih mencakup 18.665 observasi, validasi 4.436 dan uji 5.821. Random Forest memperoleh RMSE validasi terendah. Pada periode uji, prediksi sederhana menghasilkan galat terkecil.

| Model | RMSE uji | MAE uji | R² uji |
|---|---:|---:|---:|
| Kasus minggu berjalan | 1.178,07 | 162,91 | 0,551 |
| Regresi linear | 1.290,04 | 698,66 | 0,461 |
| Random Forest | 1.475,81 | 333,58 | 0,295 |
| Gradient-Boosted Trees | 1.296,31 | 285,43 | 0,456 |

RMSE dan MAE memakai satuan kasus mingguan per juta penduduk. Lihat [metrik lengkap](results/revisi/metrik.csv), [korelasi dengan kasus](results/revisi/Gambar_2_Spearman_Kasus.png) dan [korelasi dengan kematian](results/revisi/Gambar_3_Spearman_Kematian.png).

## 8. Struktur repositori

| Folder | Isi |
|---|---|
| `config/` | Parameter pemrosesan dan pemodelan |
| `data/` | Panduan sumber dan sampel sintetis |
| `src/` | Modul Python untuk pengolahan, evaluasi dan visualisasi |
| `notebooks/` | Notebook utama untuk Colab |
| `scripts/` | Skrip Bash dan pembuat sampel |
| `tests/` | Enam pengujian otomatis |
| `results/revisi/` | Tabel, grafik dan catatan eksekusi |
| `docs/` | Penjelasan alur dan diagram arsitektur |

## 9. Etika, Keamanan, dan Lisensi

Perbedaan kapasitas tes, kelengkapan pelaporan, dan perubahan definisi kasus antarwilayah dapat memengaruhi perbandingan. Hubungan pada data agregat tidak cukup untuk menyimpulkan efek kausal vaksinasi pada individu. Gunakan data agregat dan simpan kredensial di luar repositori.

Berkas [LICENSE](LICENSE) masih kosong sehingga tim perlu menetapkan lisensi kode. Tim juga perlu mengonfirmasi alat bantu AI yang digunakan dan bagian pekerjaan yang mendapat bantuan sebelum pengumpulan.

## 10. Pustaka dan Ucapan Terima Kasih

- World Health Organization. [WHO COVID-19 Dashboard dan unduhan data](https://data.who.int/dashboards/covid19/data).
- Our World in Data. [Dokumentasi dataset COVID-19](https://github.com/owid/covid-19-data/tree/master/public/data).
- Apache Software Foundation. [Dokumentasi PySpark](https://spark.apache.org/docs/latest/api/python/).

Kelompok 9 mengucapkan terima kasih kepada Meida Cahyo Untoro, S.Kom., M.Kom., atas arahan selama pengerjaan tugas besar.
