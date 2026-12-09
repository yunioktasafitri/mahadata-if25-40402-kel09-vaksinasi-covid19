# Analisis Hubungan Cakupan Vaksinasi dengan Perkembangan Kasus dan Kematian COVID-19 Global serta Prediksi Kasus Menggunakan Apache Spark

Tugas Besar Mahadata (IF25-40402), Program Studi Teknik Informatika, Institut Teknologi Sumatera.

Kelompok 9 (Kelas R)  |  Dosen pengampu **Meida Cahyo Untoro, S.Kom., M.Kom.**

## 1. Ringkasan

Proyek ini menganalisis hubungan antara cakupan vaksinasi dan perkembangan kasus serta kematian COVID-19 pada periode 2021–2023. Tim menggunakan tiga dataset agregat, yaitu data kasus dan kematian WHO, data COVID-19 dari Our World in Data (OWID), dan data vaksinasi `country_vaccinations`. PySpark membaca dan membersihkan data untuk analisis eksploratif. Notebook pemodelan mengolah data OWID menjadi data mingguan per negara atau wilayah, lalu membandingkan baseline dengan regresi linear, Random Forest, dan Gradient-Boosted Trees (GBT) untuk memprediksi kasus pada minggu berikutnya. Pada 5.624 observasi uji, baseline yang memakai angka kasus minggu berjalan menghasilkan RMSE 1.124,75, MAE 152,09, dan R² 0,469.

## 2. Anggota dan Peran

| Nama | NIM | Peran | Akun Git |
|---|---|---|---|
| Jana Rohman Wasiso | 123140046 | Perlu konfirmasi tim | [10-046-JanaRohman](https://github.com/10-046-JanaRohman) |
| Exaudi Amin Hutasoit | 123140161 | Perlu konfirmasi tim | [16-123140161-ExaudiAminHutasoit](https://github.com/16-123140161-ExaudiAminHutasoit) |
| Adelia Ramadani | 123140183 | Perlu konfirmasi tim | [07-183-AdeliaRamadani](https://github.com/07-183-AdeliaRamadani) |
| Yuni Okta Safitri | 123140213 | Perlu konfirmasi tim | [yunioktasafitri](https://github.com/yunioktasafitri) |

## 3. Arsitektur Pipeline

```mermaid
flowchart TD
    A["WHO, OWID, dan data vaksinasi"] --> B["Berkas data di Google Drive"]
    B --> C["Pembacaan dan pembersihan dengan PySpark"]
    C --> D["EDA dan grafik eksploratif"]
    C -->|Data OWID| E["Agregasi mingguan dan pemodelan"]
    E --> F["Prediksi dan metrik evaluasi"]
    F --> G["Dasbor interaktif di Colab"]
```

EDA memeriksa skema, nilai kosong, duplikasi, dan pencilan sebelum membuat visualisasi. Pemodelan memakai data OWID untuk membentuk fitur kasus historis, cakupan vaksinasi, dan karakteristik penduduk. Evaluasi membagi data berdasarkan urutan minggu. Dasbor di notebook pemodelan menampilkan prediksi dan metrik dari hasil eksekusi notebook yang sama. Sel ekspor juga menyimpan kedua keluaran dalam format CSV di Google Drive.

| Tahap | Teknologi | Berkas atau lokasi |
|---|---|---|
| Ingesti | Pembaca CSV PySpark | [Notebook EDA](EDA_Kelompok9_Mahadata.ipynb) dan [notebook pemodelan](Pemodelan_Baseline_Kelompok9.ipynb) |
| Penyimpanan | Google Drive | `MyDrive/mahadata/` |
| Pemrosesan | Spark DataFrame dan fungsi window | Kedua notebook |
| Analitik dan ML | Spark ML, baseline, regresi linear, Random Forest, dan GBT | [Notebook pemodelan](Pemodelan_Baseline_Kelompok9.ipynb) |
| Visualisasi | Matplotlib untuk grafik EDA, serta Plotly dan ipywidgets untuk dasbor | [Notebook EDA](EDA_Kelompok9_Mahadata.ipynb) dan [notebook pemodelan](Pemodelan_Baseline_Kelompok9.ipynb) |

## 4. Data

| Dataset atau sumber | Nama berkas yang dibaca notebook | Baris × kolom | Ukuran perkiraan |
|---|---|---:|---:|
| Our World in Data | `owid-covid-data.csv` | 320.272 × 68 | 84 MB |
| Data vaksinasi `country_vaccinations` | `country_vaccinations.csv.xls` | 86.512 × 15 | 17 MB |
| WHO COVID-19 | `WHO-COVID-19-global-data.csv.xls` | 57.840 × 8 | 2,7 MB |

Angka di tabel berasal dari keluaran notebook EDA sebelum pembersihan. PySpark membaca ketiga berkas sebagai teks berformat CSV, termasuk dua nama berkas yang berakhiran `.csv.xls`. Pembaca data WHO memakai pemisah titik koma.

Simpan salinan data yang dipakai tim di `MyDrive/mahadata/`. Repositori tidak memuat data mentah. Sumber resmi WHO dan OWID tercantum di bagian pustaka. Tanggal pengambilan, versi salinan, ketentuan penggunaan tiap dataset, serta penyedia dan tautan asli `country_vaccinations` perlu konfirmasi tim.

Data analisis berisi agregat wilayah dan tanggal. Notebook tidak menggunakan pengenal individu.

## 5. Lingkungan dan Versi

| Komponen | Konfigurasi |
|---|---|
| Lingkungan | Google Colab dengan runtime Python 3 |
| Sistem operasi dan versi Python | Cek pada runtime Colab |
| Apache Spark | PySpark. Cek `spark.version` setelah membuat SparkSession |
| Pustaka | pandas dan Matplotlib untuk analisis. Dasbor memakai Plotly dan ipywidgets |

Tim belum mencatat versi paket pada [requirements.txt](requirements.txt). Jalankan sel pemeriksaan berikut setelah membuat SparkSession jika perlu mendokumentasikan lingkungan eksekusi.

```python
import platform
import sys

print(platform.platform())
print(sys.version)
print(spark.version)
```

## 6. Cara Menjalankan Ulang

1. Siapkan tiga berkas masukan di `MyDrive/mahadata/` dengan nama, pemisah, dan skema yang sesuai. Gunakan salinan data yang sama dengan eksperimen tim agar metrik dapat dibandingkan.
2. Buka [notebook pemodelan](Pemodelan_Baseline_Kelompok9.ipynb) di Google Colab. Jika PySpark belum tersedia, jalankan `%pip install pyspark` pada sel baru. Hubungkan Google Drive, lalu jalankan notebook dari atas sampai tabel hasil evaluasi muncul.
3. Buka [notebook EDA](EDA_Kelompok9_Mahadata.ipynb) di Google Colab dan siapkan koneksi Drive serta Spark sebelum menjalankan pembacaan data. Jalankan sel analisis untuk menampilkan pemeriksaan kualitas data dan grafik.
4. Untuk membuka dasbor, lanjutkan menjalankan sel di notebook pemodelan setelah tabel evaluasi muncul. Sel ekspor menyimpan `dashboard_data.csv` dan `metrik_model.csv` di `MyDrive/mahadata/`. Sel terakhir memakai prediksi dan metrik dari sesi Colab yang sama.

Hasil yang diharapkan meliputi ringkasan data, grafik EDA, dan tabel RMSE, MAE, serta R². Notebook pemodelan juga menampilkan dasbor interaktif. Random Forest dan GBT memakai seed `42`. Pembagian latih dan uji mengikuti urutan waktu. Tim belum mencatat durasi eksekusi.

## 7. Hasil Utama

Notebook pemodelan mencatat 29.024 observasi dari 234 negara atau wilayah. Data latih memuat 23.400 observasi. Data uji memuat 5.624 observasi dan mulai pada minggu 26 Desember 2022.

| Model atau konfigurasi | RMSE uji | MAE uji | R² uji | Waktu (detik) |
|---|---:|---:|---:|---|
| Baseline (kasus minggu berjalan) | 1.124,75 | 152,09 | 0,469 | Belum tercatat |
| Regresi linear | 1.183,43 | 643,88 | 0,412 | Belum tercatat |
| Random Forest | 1.885,16 | 352,30 | −0,492 | Belum tercatat |
| GBT | 2.009,76 | 277,78 | −0,696 | Belum tercatat |

RMSE dan MAE memakai satuan kasus mingguan per satu juta penduduk. Baseline memperoleh galat terendah dan R² tertinggi pada data uji. Lihat rincian evaluasi pada [notebook pemodelan](Pemodelan_Baseline_Kelompok9.ipynb).

## 8. Struktur Repositori

```text
.
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── EDA_Kelompok9_Mahadata.ipynb
├── Pemodelan_Baseline_Kelompok9.ipynb
├── config/
├── data/
│   ├── README.md
│   └── sample/
├── src/
├── notebooks/
├── scripts/
├── tests/
├── results/
└── docs/
```

Kedua notebook berada di folder utama. Direktori pendukung sudah tersedia sebagai kerangka proyek.

## 9. Etika, Keamanan, dan Lisensi

Perbedaan kapasitas tes, kelengkapan pelaporan, dan perubahan definisi kasus antarwilayah dapat memengaruhi perbandingan. Hubungan pada data agregat tidak cukup untuk menyimpulkan efek kausal vaksinasi pada individu. Gunakan data agregat dan simpan kredensial di luar repositori.

Berkas [LICENSE](LICENSE) masih kosong sehingga tim perlu menetapkan lisensi kode. Tim juga perlu mengonfirmasi alat bantu AI yang digunakan dan bagian pekerjaan yang mendapat bantuan sebelum pengumpulan.

## 10. Pustaka dan Ucapan Terima Kasih

- World Health Organization. [WHO COVID-19 Dashboard dan unduhan data](https://data.who.int/dashboards/covid19/data).
- Our World in Data. [Dokumentasi dataset COVID-19](https://github.com/owid/covid-19-data/tree/master/public/data).
- Apache Software Foundation. [Dokumentasi PySpark](https://spark.apache.org/docs/latest/api/python/).

Kelompok 9 mengucapkan terima kasih kepada Meida Cahyo Untoro, S.Kom., M.Kom., atas arahan selama pengerjaan tugas besar.
