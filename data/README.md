# Data Kelompok 9

## Menyiapkan salinan tim

Jalankan dari akar proyek. Untuk mengimpor tanpa menimpa file lama, gunakan `bash scripts/get_data.sh "/lokasi/folder-tim"` dengan jalur sumber absolut. Alternatif manual berikut juga tersedia. Buat folder dengan `mkdir -p data/raw`. Salin berkas berikut dari Drive tim ke folder tersebut. Gunakan nama persis di tabel, hilangkan tambahan (1) dari nama unduhan. Jangan unggah data mentah. Untuk memeriksa berkas yang tersedia di Linux, jalankan `sha256sum --ignore-missing -c results/revisi/sumber.sha256`. Pastikan setiap berkas yang ingin diperiksa muncul dalam hasil. Perbedaan hash berarti salinan berbeda.

| Berkas | Skema minimum dan cakupan | Asal |
|---|---|---|
| owid-covid-data.csv | CSV koma, 320.272 × 68, sekitar 84 MB sampai 25 Juni 2023 terverifikasi | [OWID](https://github.com/owid/covid-19-data/tree/master/public/data) |
| WHO-COVID-19-global-data.csv.xls | CSV titik koma, 57.840 × 8, 2.749.113 bita, 5 Jan 2020 hingga 11 Agu 2024. Date_reported dd/mm/yyyy, Country_code ISO-2, Country, New_cases, New_deaths serta kolom kumulatif dan wilayah WHO | [WHO](https://data.who.int/dashboards/covid19/data) |
| country_vaccinations.csv.xls | CSV koma, 86.512 × 15, sekitar 17 MB hingga 29 Mar 2022 terverifikasi. Modul perbandingan membutuhkan iso_code ISO-3, date ISO dan people_fully_vaccinated_per_hundred | Salinan tim, skema terverifikasi, penyedia asal perlu dikonfirmasi |
| dashboard_data.csv | 29.024 × 14. Satu baris per wilayah dan Senin fitur, mencakup target, split, kasus per juta, vaksinasi, stringency, empat prediksi, lokasi, ISO dan benua | Ekspor Colab tim |
| metrik_model.csv | 4 × 7. Model dan tiga metrik latih serta uji | Ekspor Colab tim |

Tahun audit salinan tim 2026. Tanggal pengunduhan awal dan izin distribusi masing-masing sumber belum terkonfirmasi. Periksa ketentuan penyedia, termasuk untuk data pihak ketiga di OWID. Gunakan salinan versi tim agar angka historis sebanding. Unduhan terkini dapat berbeda. Dua berkas berekstensi .xls dibaca sebagai teks, bukan buku kerja biner.

## Kolom OWID

Kunci iso_code dan date (YYYY-MM-DD). location dan continent memberi nama wilayah. new_cases dan new_deaths berisi jumlah harian, population dalam jiwa. people_vaccinated_per_hundred dan people_fully_vaccinated_per_hundred menyatakan persentase. stringency_index adalah indeks kebijakan. median_age, aged_65_older, gdp_per_capita dan population_density adalah kovariat. Lihat header sampel untuk urutan contoh.

## Sampel dan praproses

Ketiga berkas di sample/ sepenuhnya sintetis. Buat ulang dengan `python scripts/sample.py`. Delapan wilayah fiktif × 26 minggu × 7 hari menghasilkan 1.456 catatan OWID rekaan. Sumber pembanding masing-masing mencakup 12 minggu per wilayah. Tidak ada identitas individu. Jangan jadikan metrik demo sebagai bukti empiris.

Spark menolak duplikat ISO-tanggal, membuang agregat OWID kecuali Kosovo, memilih 2021–2023 dan meneruskan vaksinasi serta indeks kebijakan dari riwayat negara. Persentase di atas 100 dibatasi. Minggu dimulai Senin. Kasus dan kematian per juta masing-masing membutuhkan tujuh pengamatan terisi. Gunakan kasus_pjm untuk analisis, karena kasus mentah masih dapat berupa jumlah parsial. Nilai negatif disimpan untuk audit. Telaah kemungkinan revisi sebelum mengubahnya.

Perbandingan opsional menganggap tanggal WHO sebagai Minggu penutup pekan. Pastikan definisi periode sumber sebelum menafsirkan selisih. Kode WHO yang gagal dipetakan masuk who_tanpa_iso.csv. Ambil catatan vaksinasi lengkap terakhir yang tersedia dalam pekan. Baris pembanding yang tidak cocok tetap kosong. Selisih cakupan dinyatakan dalam poin persentase. Model hanya menggunakan OWID.

Pada versi revisi, ekstrak ZIP terlebih dahulu. Ubah nama owid-covid-data (1).csv menjadi owid-covid-data.csv dan country_vaccinations.csv (1).xls menjadi country_vaccinations.csv.xls. Gunakan data/raw untuk file tersebut. Untuk Kosovo, kode WHO XK dipetakan ke OWID_KOS. Lihat results/revisi/sumber.sha256 untuk sidik jari kelima berkas yang diuji.
