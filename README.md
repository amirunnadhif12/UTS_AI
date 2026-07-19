# 🗓️ Sistem Penjadwalan Satpam Mall Otomatis (Constraint Programming)

Sistem penjadwalan satpam otomatis untuk area mall berbasis **Constraint Programming** menggunakan kombinasi **Backtracking Search, Forward Checking, dan Heuristic MRV (Minimum Remaining Values)**. Projek ini membandingkan kinerja algoritma **Optimized CP**, **Simple Backtracking**, dan **Greedy Algorithm** dalam menyelesaikan penjadwalan kompleks berdasarkan 8 batasan (*constraints*) operasional riil.

Aplikasi ini dilengkapi dengan simulasi 3 skenario operasional dan visualisasi hasil interaktif berbasis web (**Dashboard**).

---

## 📂 Struktur Direktori Projek

Berikut adalah struktur file utama di dalam projek ini:

```text
📁 Projek akhir/
│
├── 📁 dashboard/               # Interface Dashboard Web (HTML, CSS, JS)
│   ├── index.html              # Halaman utama visualisasi dashboard
│   ├── style.css               # Desain antarmuka dashboard (dark mode, layout)
│   └── app.js                  # Logika interaktif & visualisasi grafik (Chart.js)
│
├── 📁 data/                    # Data input sistem (JSON)
│   ├── officers.json           # Data profil, ketersediaan, dan keahlian satpam
│   ├── locations.json          # Pos-pos jaga mall dan kebutuhan minimal personil
│   ├── shift_config.json       # Parameter waktu dan durasi shift
│   └── risk_predictions.json   # Prediksi tingkat risiko area mall
│
├── 📁 model/                   # Model prediktif AI
│   └── risk_model.pkl          # Model terlatih untuk prediksi tingkat risiko
│
├── 📁 output/                  # Direktori output hasil eksekusi (dibuat otomatis)
│   ├── optimal_schedule.json   # Hasil jadwal optimal dari Optimized CP
│   ├── officer_statistics.json # Statistik jam kerja & sebaran shift tiap satpam
│   └── dashboard_data.json     # Gabungan semua data metrik untuk Dashboard
│
├── 📄 cp_solver.py             # Logika utama Solver (CP, Backtracking, Greedy)
├── 📄 generate_data.py         # Skrip untuk membuat data sintetis satpam & area
├── 📄 generate_docx.py         # Skrip untuk ekspor laporan makalah format IEEE (.docx)
├── 📄 main.py                  # Skrip utama/orchestrator pipeline projek
├── 📄 referensi.md             # Daftar referensi makalah riset (IEEE)
├── 📄 requirements.txt         # Daftar dependensi library Python
└── 📄 README.md                # Panduan instalasi dan penggunaan projek (File ini)
```

---

## ⚡ Persyaratan Sistem & Instalasi

### 1. Prasyarat
Pastikan Anda sudah menginstal **Python 3.8** atau versi yang lebih baru di sistem Anda.

### 2. Instalasi Library Dependensi
Instal pustaka Python yang dibutuhkan dengan menjalankan perintah berikut di terminal/command prompt Anda:

```bash
pip install -r requirements.txt
```

*Catatan: Dependensi utama meliputi `numpy`, `pandas`, `scikit-learn`, `joblib`, dan `python-docx` (untuk ekspor dokumen).*

---

## 🚀 Panduan Menjalankan Projek

Ikuti langkah-langkah di bawah ini untuk menjalankan keseluruhan alur projek dari pemrosesan data hingga visualisasi:

### Langkah 1: Jalankan Pipeline Penjadwalan & Solver
Jalankan file `main.py` untuk menjalankan pipeline utama. Proses ini akan otomatis:
1. Menghasilkan/memperbarui data satpam dan area.
2. Menyelesaikan penjadwalan menggunakan 3 algoritma pembanding untuk 3 skenario yang berbeda (Normal, Satpam Terbatas, dan Rescheduling Darurat).
3. Melakukan evaluasi metrik (kecepatan solver, jumlah pelanggaran constraint, keadilan distribusi shift, tingkat cakupan area).
4. Menyimpan seluruh hasil kalkulasi ke dalam folder `output/`.

Perintah eksekusi:
```bash
python main.py
```

### Langkah 2: Jalankan Dashboard Interaktif Web
Karena halaman Dashboard menggunakan mekanisme `fetch` untuk memuat data hasil solver dari `output/dashboard_data.json`, membuka file HTML secara langsung di browser (`file://`) akan diblokir oleh kebijakan keamanan CORS browser.

Oleh karena itu, Anda **harus** menjalankan server lokal. Cara paling mudah adalah dengan menggunakan modul server bawaan Python:

1. Buka terminal baru di direktori root projek ini (`Projek akhir`).
2. Jalankan perintah server berikut:
   ```bash
   python -m http.server 8000
   ```
3. Buka browser Anda dan akses alamat berikut:
   ```text
   http://localhost:8000/dashboard/
   ```

Di dashboard ini, Anda dapat melihat visualisasi grafik perbandingan algoritma, status pemenuhan 8 constraint, tabel jadwal mingguan interaktif per shift, serta performa dan statistik kerja masing-masing satpam.

### Langkah 3: Ekspor Laporan Makalah IEEE (Opsional)
Jika Anda ingin menghasilkan dokumen makalah IEEE formal (`paper.docx`) yang mencakup analisis metode ini secara akademis, jalankan skrip berikut:

```bash
python generate_docx.py
```
Hasil file `paper.docx` akan tersimpan langsung di direktori utama projek.

---

## 🧠 Skenario & Constraint yang Diselesaikan

### 3 Skenario Pengujian:
1. **Skenario 1 (Kondisi Normal):** Penjadwalan dengan kapasitas penuh (25 Satpam) untuk memenuhi seluruh area pos jaga.
2. **Skenario 2 (Kondisi Terbatas):** Menguji ketahanan solver hanya dengan menggunakan 22 Satpam aktif.
3. **Skenario 3 (Emergency Rescheduling):** Simulasi darurat di mana 5 satpam mengajukan izin absen di hari Rabu dan Kamis secara bersamaan.

### 8 Constraint Utama (C1 - C8):
Sistem solver dirancang untuk mematuhi aturan berikut demi kenyamanan dan efisiensi penjadwalan:
- **C1 (Ketersediaan Hari):** Satpam hanya dijadwalkan pada hari-hari ketersediaan mereka.
- **C2 (Kesesuaian Keahlian):** Satpam harus memiliki sertifikasi/keahlian khusus yang diminta pos jaga (misal: *Surveillance* untuk area ATM).
- **C3 (Batas Minimum Petugas):** Setiap pos wajib diisi oleh jumlah personil minimum yang ditentukan.
- **C4 (Maksimum Shift Harian):** Satpam maksimal bekerja 1 shift saja per hari.
- **C5 (Batas Jam Kerja Mingguan):** Maksimal 48 jam kerja per minggu per satpam demi menghindari kelelahan.
- **C6 (Maksimum Hari Kerja Berturut-turut):** Satpam tidak boleh bekerja lebih dari 5 hari berturut-turut tanpa libur.
- **C7 (Waktu Istirahat Pasca-Shift Malam):** Satpam yang mendapat shift malam dilarang ditempatkan di shift pagi atau shift malam berikutnya pada hari berikutnya untuk memastikan waktu istirahat yang cukup.
- **C8 (Keadilan Distribusi Shift / Fairness):** Deviasi alokasi total jam kerja antar-satpam diminimalisir agar adil dan merata.
