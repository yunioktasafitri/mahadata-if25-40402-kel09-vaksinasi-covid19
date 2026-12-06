# Analisis Hubungan Cakupan Vaksinasi dengan Perkembangan Kasus dan Kematian COVID-19 Global serta Prediksi Kasus Menggunakan Apache Spark

Tugas Besar Mahadata (IF25-40402) - Program Studi Teknik Informatika, Institut Teknologi Sumatera.
Kelompok 9 (kelas R) - Dosen pengampu: Meida Cahyo Untoro, S.Kom., M.Kom.

## 1. Ringkasan

Proyek ini menganalisis hubungan antara cakupan vaksinasi dengan perkembangan kasus dan kematian COVID-19 di tingkat global, kemudian membangun model untuk memprediksi kasus. Data yang dipakai berasal dari tiga sumber, yaitu WHO-COVID-19-global-data, owid-covid-data, dan country_vaccinations. Pemrosesan dilakukan dengan Apache Spark. [Tambahkan: pipeline dan model yang dipakai, serta hasil utama beserta angkanya setelah tersedia.]

## 2. Anggota dan Peran

| Nama | NIM | Peran | Akun Git |
|------|-----|-------|----------|
| Jana Rohman Wasiso | 123140046 | [peran] | github.com/10-046-JanaRohman |
| Exaudi Amin Hutasoit | 123140161 | [peran] | 16-123140161-ExaudiAminHutasoit |
| Adelia Ramadani | 123140183 | [peran] | github.com/07-183-AdeliaRamadani |
| Yuni Okta Safitri | 123140213 | [peran] | yunioktasafitri |

## 3. Arsitektur Pipeline

[Sisipkan diagram arsitektur: docs/arsitektur.png, dan jelaskan tiap tahap dari ingesti hingga dasbor dalam beberapa kalimat.]

| Tahap | Teknologi | Berkas utama |
|-------|-----------|--------------|
| Ingesti | [alat] | [src/ingest/...] |
| Penyimpanan | [HDFS atau NoSQL] | [config/...] |
| Pemrosesan | Apache Spark [Spark SQL / DataFrame / RDD] | [src/processing/...] |
| Analitik dan ML | [algoritma] | [src/modeling/...] |
| Visualisasi | [alat dasbor] | [src/dashboard/...] |

## 4. Data

- Sumber: WHO-COVID-19-global-data (WHO), owid-covid-data (Our World in Data), country_vaccinations [penyedia, tahun akses, tautan masing-masing]
- Lisensi atau izin: [lisensi tiap dataset]
- Ukuran dan format: [jumlah baris, ukuran, format tiap dataset]
- Cara memperoleh data: [skrip atau langkah; data mentah berukuran besar tidak disimpan di repositori]
- Data pribadi: [ya/tidak; bila ya, jelaskan anonimisasi atau pseudonimisasi]

## 5. Lingkungan dan Versi

| Komponen | Versi |
|----------|-------|
| Sistem operasi | [versi] |
| Python | [versi] |
| Apache Spark | [versi] |
| Pustaka lain | lihat `requirements.txt` |

## 6. Cara Menjalankan Ulang

```bash
# 1. Klon repositori
git clone https://github.com/yunioktasafitri/mahadata-if25-40402-kel09-vaksinasi-covid19.git
cd mahadata-if25-40402-kel09-vaksinasi-covid19

# 2. Siapkan lingkungan
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Ambil atau siapkan data
bash scripts/get_data.sh

# 4. Jalankan pipeline
bash scripts/run_pipeline.sh

# 5. Jalankan evaluasi
bash scripts/run_eval.sh
```

[Tuliskan keluaran yang diharapkan dan perkiraan waktu eksekusi. Seed acak yang dipakai: [nilai].]

## 7. Hasil Utama

| Model atau konfigurasi | [Metrik 1] | [Metrik 2] | Waktu (detik) |
|------------------------|-----------|-----------|---------------|
| Baseline | [nilai] | [nilai] | [detik] |
| [Model utama] | [nilai] | [nilai] | [detik] |

Hasil lengkap dan pembahasan: lihat laporan akhir (`docs/laporan-akhir.pdf`).

## 8. Struktur Repositori

```text
.
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── config/            # konfigurasi (tanpa kredensial)
├── data/
│   ├── README.md      # asal dan skema data
│   └── sample/        # contoh kecil untuk uji cepat
├── src/               # kode sumber
├── notebooks/         # eksplorasi (keluaran sel sudah dibersihkan)
├── scripts/           # skrip menjalankan ulang
├── tests/             # uji sederhana
├── results/           # tabel dan gambar hasil
└── docs/              # laporan, slide, diagram
```

## 9. Etika, Keamanan, dan Lisensi

[Ringkas pertimbangan etika dan privasi, potensi bias, dan keterbatasan. Pastikan tidak ada kata sandi, kunci API, atau data pribadi di repositori. Lisensi kode: [lisensi].]

Penggunaan alat bantu kecerdasan artifisial: [nyatakan alat dan bagian kode yang dibantu, atau tulis "tidak ada"].

## 10. Pustaka dan Ucapan Terima Kasih

[Daftar pustaka atau kode pihak lain yang dipakai beserta lisensinya.]
