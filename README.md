# 🗓️ Sistem Penjadwalan Satpam Mall Otomatis

**Constraint Programming — Backtracking + Forward Checking + MRV Heuristic**

Sistem penjadwalan satpam otomatis untuk area mall berbasis **Constraint Programming** menggunakan kombinasi **Backtracking Search, Forward Checking, dan Heuristic MRV (Minimum Remaining Values)**. Projek ini membandingkan kinerja algoritma **Optimized CP**, **Simple Backtracking**, dan **Greedy Algorithm** dalam menyelesaikan penjadwalan kompleks berdasarkan 8 batasan (*constraints*) operasional riil.

Aplikasi ini dilengkapi dengan simulasi 3 skenario operasional dan visualisasi hasil interaktif berbasis web (**Dashboard**) dengan desain premium dark mode.

---

## 📂 Struktur Direktori Projek

```text
📁 Projek akhir/
│
├── 📁 dashboard/               # Interface Dashboard Web (HTML, CSS, JS)
│   ├── index.html              # Halaman utama visualisasi dashboard
│   ├── style.css               # Desain premium dark mode + glassmorphism
│   └── app.js                  # Logika interaktif, animasi, & visualisasi (Chart.js)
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
- **Python 3.8** atau lebih baru
- Koneksi internet (untuk memuat Google Fonts & Chart.js CDN di dashboard)

### 2. Instalasi Library Dependensi
```bash
pip install -r requirements.txt
```

Dependensi utama:
| Library | Kegunaan |
|---------|----------|
| `numpy` | Komputasi numerik |
| `pandas` | Manipulasi data |
| `scikit-learn` | Model machine learning prediksi risiko |
| `joblib` | Serialisasi model ML |
| `python-docx` | Ekspor dokumen Word (makalah IEEE) |
| `lxml` | Parser XML untuk pembuatan dokumen |

---

## 🚀 Panduan Menjalankan Projek

### Langkah 1: Jalankan Pipeline Utama
```bash
python main.py
```

Pipeline ini akan otomatis:
1. ✅ Menghasilkan data sintetis satpam (25 orang) dan 8 area mall
2. ✅ Menjalankan 3 algoritma solver pada 3 skenario berbeda (9 eksperimen)
3. ✅ Menampilkan ringkasan tabel perbandingan di console
4. ✅ Memvalidasi jadwal terhadap 8 constraint
5. ✅ Menyimpan hasil ke folder `output/`

### Langkah 2: Buka Dashboard Interaktif
Dashboard membutuhkan **server lokal** agar browser dapat membaca data hasil penjadwalan secara dinamis (mengatasi isu CORS). 

*Catatan: Sangat direkomendasikan menggunakan port `8001` untuk menghindari konflik dengan aplikasi lain yang sering menggunakan port `8000`.*

1. Jalankan server lokal Python di terminal:
   ```bash
   python -m http.server 8001
   ```
   *(Biarkan terminal ini tetap terbuka selama Anda membuka dashboard)*

2. Buka browser Anda dan akses alamat berikut:
   ```text
   http://localhost:8001/dashboard/
   ```

*Tip: Sistem dasbor ini sepenuhnya berjalan secara offline karena pustaka grafik `Chart.js` sudah diunduh secara lokal (`dashboard/chart.umd.min.js`), menjamin pemuatan instan.*

### Fitur Dashboard (Clean Light Mode):
| Tab | Konten |
|-----|--------|
| 📊 **Dashboard** | KPI cards, Score Summary (Coverage Rate & Fairness Score), status 8 constraint, grafik sebaran shift & jam kerja satpam. |
| 📅 **Jadwal Mingguan** | Tabel alokasi penugasan satpam lengkap dengan avatar inisial per hari & shift (Pagi/Siang/Malam). |
| 👮 **Security Officers** | Profil & beban kerja satpam, search bar interaktif, serta doughnut chart distribusi tipe shift. |
| ⚙️ **Constraint Settings** | Analisis performa CP solver (Total assignments, backtracks, checks, domain pruning, dan parameter 8 constraint). |
| ⚖️ **Perbandingan Metode** | Tabel & grafik perbandingan kinerja 3 solver × 3 skenario secara riil. |

### Langkah 3: Ekspor Makalah IEEE (Opsional)
```bash
python generate_docx.py
```
Menghasilkan file `paper.docx` dalam format IEEE.

---

## 🧠 Skenario & Constraint

### 3 Skenario Pengujian
| Skenario | Deskripsi | Satpam |
|----------|-----------|--------|
| **S1 Normal** | Kapasitas penuh, slack ~19% | 25 |
| **S2 Ketat** | Sumber daya terbatas | 22 |
| **S3 Darurat** | 5 satpam izin di Rabu & Kamis | 25 (efektif ~20) |

### 8 Constraint Utama
| Kode | Nama | Deskripsi |
|------|------|-----------|
| C1 | Max Hours | Maks 48 jam/minggu per satpam |
| C2 | Rest Period | Min 8 jam istirahat (no MALAM→PAGI) |
| C3 | Consecutive Days | Maks 5 hari kerja berturut-turut |
| C4 | Day Off | Min 1 hari libur per minggu |
| C5 | Min Officers | Setiap pos terisi sesuai kebutuhan minimum |
| C6 | Skill Match | Satpam punya keahlian yang dibutuhkan pos |
| C7 | Availability | Hanya dijadwalkan di hari tersedia |
| C8 | No Double Shift | Tidak di 2 pos bersamaan dalam 1 shift |

---

## 📊 Hasil Terakhir (Skenario 1 — Normal)

| Metrik | Nilai |
|--------|-------|
| Coverage | **100%** |
| Fairness | **96.1%** |
| Violations | **0** |
| Waktu Solve | **~0.08 detik** |
| Metode | Optimized CP (Backtracking + FC + MRV + LCV) |
