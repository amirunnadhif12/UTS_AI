# 📋 Ringkasan Presentasi
## Sistem Penjadwalan Otomatis Petugas Keamanan Mall
### Mata Kuliah: Kecerdasan Buatan — UISI Gresik

---

## 🗂️ Slide 1 — Judul & Anggota

**Judul:** Sistem Penjadwalan Otomatis Petugas Keamanan Mall Menggunakan Constraint Programming dengan Backtracking dan Forward Checking

**Anggota Kelompok:**
| Nama | Email |
|------|-------|
| Yahya Abdul Aziz | yahya.aziz24@student.uisi.ac.id |
| Muhammad Amirun Nadhif | muhammad.nadhif23@student.uisi.ac.id |
| Muhammad Bimo A. Broto | muhammad.broto23@student.uisi.ac.id |
| Moh Farizal S. Ghonni | moh.ghonni23@student.uisi.ac.id |
| Naufal Alam Haidar | naufal.haidar23@student.uisi.ac.id |

**Universitas:** Universitas Internasional Semen Indonesia, Gresik

---

## 🗂️ Slide 2 — Latar Belakang & Masalah Utama

### Masalah Penjadwalan Manual:
- **Ketidakadilan & Overwork:** Distribusi shift tidak merata → burn-out satpam
- **Celah Keamanan:** Lokasi berisiko tinggi rawan tidak terjaga
- **Memakan Waktu:** Menyusun roster manual berjam-jam
- **Double Booking:** Tabrakan jadwal / pos kosong

### Mengapa Sulit? (NP-Hard):
- **25 satpam × 8 area × 3 shift × 7 hari = 168 slot mingguan**
- Harus memenuhi **8 batasan operasional keras** secara bersamaan
- Termasuk masalah **NP-Hard** → eksplosif secara eksponensial
- Memerlukan pendekatan **Kecerdasan Buatan (AI)**

### 💡 Rumusan Masalah:
> *"Bagaimana menghasilkan jadwal satpam mall yang memenuhi seluruh 8 batasan operasional secara **otomatis, adil, dan cepat** menggunakan metode Constraint Programming?"*

---

## 🗂️ Slide 3 — Studi Kasus & Pengguna Sistem

### Studi Kasus: Mall / Pusat Perbelanjaan
- **8 pos jaga** dengan klasifikasi risiko:
  - 🔴 **High Risk:** Lobby, Elektronik, Perhiasan, ATM
  - 🟡 **Medium Risk:** Parkir, Food Court, Loading Dock
  - 🟢 **Low Risk:** Pintu Darurat & Tangga Evakuasi
- **Operasional 24 Jam** (3 shift × 7 hari)

### Pengguna Sistem:
| Pengguna | Peran |
|----------|-------|
| **Chief Security** | Mengelola data satpam & menjalankan solver AI |
| **Manajer Mall** | Memantau skor cakupan & kualitas via Dashboard |
| **Petugas Satpam** | Menerima jadwal kerja yang transparan & adil |
| **HRD** | Mengawasi kepatuhan jam kerja & regulasi |

---

## 🗂️ Slide 4 — Related Works & Research Gap

### Rujukan Utama:
| No | Rujukan | Metode | Domain | Keterbatasan |
|----|---------|--------|--------|-------------|
| 1 | Ernst et al. (2004) | Literature Review | Staff scheduling | Hanya teori umum tanpa implementasi kode |
| 2 | Burke et al. (2004) | Heuristik / Metaheuristik | Nurse rostering | Spesifik rumah sakit, bukan mall |
| 3 | Meisels & Schaerf (2003) | CSP + Local Search | Employee timetabling | Tanpa Forward Checking |
| 4 | Laborie et al. (2018) | IBM CP Optimizer | Industrial scheduling | Engine komersial tertutup (black-box) |

### 🔍 Research Gap:
- Mayoritas studi fokus pada **Nurse Rostering** rumah sakit
- **Belum ada** penelitian CP khusus untuk satpam keamanan mall
- Solver komersial bersifat **black-box dan berbayar**
- Pemerataan beban kerja (**fairness**) jarang dioptimalkan

### ✨ Kontribusi Kami:
- Membangun CP solver **dari awal (from scratch)** secara transparan
- Formulasi spesifik **8 hard constraint** operasional mall
- Optimasi **fairness** dinamis menggunakan LCV heuristic

---

## 🗂️ Slide 5 — Dataset & Preprocessing

### Data Input Sistem:

| File | Isi |
|------|-----|
| `officers.json` (25 satpam) | ID SEC-001 s/d SEC-025, nama sintetis Indonesia, 2-4 kompetensi khusus, 5-7 hari tersedia, max 48 jam/minggu |
| `locations.json` (8 area) | ID AREA-001 s/d AREA-008, tingkat risiko (High/Med/Low), syarat minimal petugas/shift, skill wajib per pos |
| `shift_config.json` | 7 Hari (Senin-Minggu), Pagi (06-14), Siang (14-22), Malam (22-06), durasi 8 jam |

### 🔄 Feasibility Check (Analisis Kelayakan):
- Total slot minimal wajib diisi = **126 slot/minggu**
- Kapasitas total satpam (25 × rata-rata 6 hari) = **150 slot/minggu**
- Kapasitas (150) > Kebutuhan (126) → ✅ **FEASIBLE** (Slack: 19%)

---

## 🗂️ Slide 6 — Metode AI: Formulasi CSP

### Representasi Constraint Satisfaction Problem (CSP):
- **Variabel (X):** 168 variabel penugasan (Hari × Shift × Lokasi)
- **Domain (D):** Himpunan satpam eligible (SEC-001 s.d. SEC-025) yang disaring dinamis
- **Constraints (C):** 8 Batasan keras yang harus terpenuhi 100%

### 8 Batasan Keras (Hard Constraints):
| Kode | Nama | Deskripsi |
|------|------|-----------|
| **C1** | Max Hours | Max 48 jam/minggu (6 shift) per satpam |
| **C2** | Rest Period | Min 8 jam istirahat (tidak boleh Malam → Pagi) |
| **C3** | Consecutive Days | Max 5 hari kerja berturut-turut |
| **C4** | Day Off | Min 1 hari libur wajib per minggu |
| **C5** | Min Officers | Setiap pos terisi sesuai kebutuhan minimum |
| **C6** | Skill Match | Satpam punya keahlian sesuai syarat pos |
| **C7** | Availability | Hanya dijadwalkan di hari yang tersedia |
| **C8** | No Double Shift | Tidak di 2 pos bersamaan dalam 1 shift |

---

## 🗂️ Slide 7 — Metode AI: Teknik Solver & Heuristik

### 1️⃣ Search & Propagation:
- **Recursive Backtracking:** Mengalokasikan nilai ke variabel secara rekursif. Jika buntu, otomatis mundur ke langkah sebelumnya. Menjamin penemuan solusi jika ada.
- **Forward Checking (FC):** Setiap kali satpam di-assign, domain variabel berikutnya langsung disaring. Memicu backtrack instan jika domain kosong (*early pruning*).

### 2️⃣ Heuristik Pemilihan:
- **MRV Heuristic (Variable Ordering):** Mengisi slot paling kritis terlebih dahulu — slot dengan domain satpam terkecil → deteksi kegagalan lebih awal.
- **LCV Heuristic (Value Ordering):** Memilih satpam dengan beban jam kerja paling sedikit → mendorong **pemerataan distribusi roster (Fairness Optimization)**.

---

## 🗂️ Slide 8 — Arsitektur Sistem & Flowchart

### Alur Pipeline:
```
📊 Data Input (data/*.json)
        ↓
🧠 CP Solver Engine (cp_solver.py)
        ↓
✅ Validator (8 Constraint Checks)
        ↓
📊 Output & Dashboard (dashboard_data.js)
```

### Struktur Modul:
| File | Fungsi |
|------|--------|
| `main.py` | Orkestrator pipeline (4 Tahap) |
| `generate_data.py` | Membuat data satpam & pos mall |
| `cp_solver.py` | Mesin Solver: CP, Simple Backtracking, Greedy |
| `data/` | Profil satpam, area, shift |
| `output/` | Hasil jadwal & data dashboard |
| `dashboard/` | Visualisasi web interaktif |

### Pseudocode Algoritma:
```
for each slot in 126 slot:
    domain ← filter_satpam_by_8_constraints(slot)
    if domain kosong:
        BACKTRACK()  // mundur ke slot sebelumnya
    else:
        // LCV: pilih satpam dengan jam kerja minimal
        chosen_officer ← sort_by_least_shifts(domain)[0]
        ASSIGN(slot, chosen_officer)
        update_cached_shift_count(chosen_officer)
```

---

## 🗂️ Slide 9 — Hasil Evaluasi Skenario (Optimized CP)

### 3 Skenario Pengujian:

| Metrik | S1 Normal (25 satpam) | S2 Ketat (22 satpam) | S3 Darurat (5 izin) |
|--------|----------------------|---------------------|---------------------|
| **Waktu** | 0.08 detik | 0.001 detik | 0.001 detik |
| **Backtracks** | 0 | 0 | 0 |
| **Coverage** | ✅ 100.0% | ❌ 0.0% | ❌ 0.0% |
| **Fairness** | 96.1% | — | — |
| **Status** | ✅ SUKSES (Valid) | Infeasible | Infeasible |

### 🔍 Analisis Feasibility Detection:
> Solver secara **instan (0.001 detik)** membuktikan bahwa Skenario 2 & 3 adalah **infeasible** — tidak mungkin menyusun jadwal yang mematuhi seluruh 8 hard constraint. Ini adalah **proteksi penting** untuk mencegah penempatan satpam secara berisiko.

---

## 🗂️ Slide 10 — Perbandingan Kinerja Solver (Skenario 1)

| Metrik | Greedy (Baseline) | Simple Backtracking | **Optimized CP ✅** |
|--------|-------------------|--------------------|--------------------|
| **Solve Time** | 0.08 detik | > 10 detik (Timeout) | **0.08 detik** |
| **Backtracks** | 0 | 5,000+ (Limit) | **0** |
| **Constraint Checks** | 3,150 | 127,550 | **3,150** |
| **Coverage** | 100.0% | 0.0% (Gagal) | **100.0%** |
| **Fairness** | 90.0% | 0.0% | **96.1%** |
| **Violations** | 0 | N/A (Timeout) | **0** |

### 🏆 Mengapa Optimized CP Unggul?
> Memadukan **Forward Checking** (pemangkasan domain dini) + **MRV** (pemilihan variabel terbatas) → solusi valid secara instan. **LCV** mendistribusikan jam kerja merata (fairness 96.1% vs Greedy 90.0%).

---

## 🗂️ Slide 11 — Analisis Komparatif Metode Solver

### Optimized CP Solver (Metode Kami):
- ✅ **Cakupan:** 100% valid, bebas pelanggaran
- ⚡ **Kecepatan:** 0.08 detik berkat Forward Checking
- ⚖️ **Keadilan:** 96.1% karena LCV aktif membagi shift
- 🔍 **Deteksi Dini:** Instan mendeteksi status *infeasible*

### Simple Backtracking:
- ❌ **Cakupan:** 0% — gagal mencari solusi (timeout)
- 🐌 **Masalah:** Terjebak dalam *backtracking hell* tanpa penyaringan domain
- ⚠️ **Kesimpulan:** Tidak layak untuk masalah roster riil

### Greedy Constructive:
- ⚡ **Kecepatan:** Cepat (komputasi linier)
- ❌ **Masalah:** Tidak bisa mundur → gagal di skenario ketat → pelanggaran constraint
- ⚖️ **Keadilan:** Rendah (90.0%)

---

## 🗂️ Slide 12 — Kesimpulan & Rencana Pengembangan

### ✅ Kesimpulan & Kontribusi:
1. CP Solver berhasil menyusun jadwal valid dalam **0.08 detik** dengan **100% coverage** dan **96.1% fairness**
2. Mesin solver dibangun **dari awal (from scratch)** secara transparan
3. Memetakan **8 batasan operasional keras** riil mall
4. Menyediakan visualisasi **Dashboard 5 Tab** interaktif

### 🔮 Rencana Pengembangan:
1. **Soft Constraints:** Preferensi hari libur personel & rotasi area kerja
2. **Risk-Based Scheduling:** Integrasi model prediksi risiko ML untuk optimasi penempatan
3. **Dynamic Re-scheduling:** Modul penjadwalan ulang cepat ketika satpam berhalangan

---

## 📌 Poin-Poin Kunci untuk Diingat saat Presentasi

### ⭐ Yang Harus Ditekankan:
1. Masalah penjadwalan ini adalah **NP-Hard** — tidak bisa diselesaikan dengan brute-force
2. Solver dibangun **from scratch** (bukan pakai library jadi) → transparansi penuh
3. **8 hard constraint** dirumuskan dari kebutuhan operasional riil mall
4. **3 teknik AI utama:** Backtracking + Forward Checking + MRV Heuristic
5. Hasil: **100% coverage, 96.1% fairness, 0 violation, 0.08 detik**
6. Solver mampu **mendeteksi infeasibility secara instan** (penting untuk keamanan)

---

## 💬 Tips Menjawab Pertanyaan Dosen

**"Kenapa pakai CP, bukan Genetic Algorithm?"**
> CP menjamin solusi valid (no violations), sedangkan GA hanya pendekatan aproksimasi yang tidak menjamin semua constraint terpenuhi.

**"Apa bedanya Forward Checking dengan biasa?"**
> FC menyaring domain variabel berikutnya *sebelum* assign, sehingga mendeteksi kegagalan lebih awal. Simple backtracking harus mencoba lalu mundur → 127.550 checks vs 3.150 checks.

**"Kenapa Skenario 2 & 3 gagal?"**
> Karena jumlah satpam yang tersedia < kebutuhan slot. Solver membuktikan secara matematis bahwa tidak ada solusi valid, bukan karena bug.

**"Apa itu Fairness Score 96.1%?"**
> Mengukur seberapa merata distribusi shift di antara satpam. 100% = semua satpam dapat jumlah shift identik. LCV heuristic secara aktif memilih satpam dengan beban terendah.

**"Bagaimana dengan scalability?"**
> Solver saat ini menyelesaikan 25 satpam × 8 area dalam 0.08 detik. Untuk skala lebih besar, bisa dikombinasikan dengan teknik arc consistency (AC-3) atau dekomposisi.

---

*Referensi: 15 paper IEEE — lihat file `referensi.md` untuk daftar lengkap.*
