# Daftar Referensi & Sitasi
## Sistem Penjadwalan Satpam Mall Otomatis Menggunakan Constraint Programming

---

## 📚 Daftar 15 Referensi (Format IEEE)

### [1] Ernst et al. — Staff Scheduling Review
> A. Ernst, H. Jiang, M. Krishnamoorthy, and D. Sier, "Staff scheduling and rostering: A review of applications, methods and models," *European Journal of Operational Research*, vol. 153, no. 1, pp. 3–27, 2004.

- **DOI:** [10.1016/S0377-2217(03)00095-X](https://doi.org/10.1016/S0377-2217(03)00095-X)
- **Topik:** Review komprehensif tentang metode dan model penjadwalan staf
- **Relevansi:** Dasar teori masalah penjadwalan personel; rekomendasi kapasitas slack 15-20%

---

### [2] Russell & Norvig — AI Textbook
> S. Russell and P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed. Upper Saddle River, NJ: Pearson, 2021, ch. 6.

- **Link:** [aima.cs.berkeley.edu](https://aima.cs.berkeley.edu/)
- **ISBN:** 978-0134610993
- **Topik:** Buku teks AI standar, Chapter 6: Constraint Satisfaction Problems
- **Relevansi:** Definisi formal CSP (variabel, domain, constraint); heuristic MRV

---

### [3] Rossi, van Beek, Walsh — Handbook of CP
> F. Rossi, P. van Beek, and T. Walsh, *Handbook of Constraint Programming*. Amsterdam: Elsevier, 2006.

- **Link:** [Elsevier](https://www.elsevier.com/books/handbook-of-constraint-programming/rossi/978-0-444-52726-4)
- **ISBN:** 978-0444527264
- **Topik:** Handbook referensi utama Constraint Programming
- **Relevansi:** Fondasi teori CP; backtracking search; prinsip separability constraint

---

### [4] Haralick & Elliott — Forward Checking
> R. Haralick and G. Elliott, "Increasing tree search efficiency for constraint satisfaction problems," *Artificial Intelligence*, vol. 14, no. 3, pp. 263–313, 1980.

- **DOI:** [10.1016/0004-3702(80)90051-X](https://doi.org/10.1016/0004-3702(80)90051-X)
- **Semantic Scholar:** [Link](https://www.semanticscholar.org/paper/Increasing-Tree-Search-Efficiency-for-Constraint-Haralick-Elliott/41880e6bfed4d6de8a00c2c63f6b9c4a8a0b35af)
- **Topik:** Forward Checking dan fail-first heuristic untuk CSP
- **Relevansi:** Algoritma inti FC yang diimplementasikan dalam solver; bukti empiris efisiensi FC vs backtracking standar

---

### [5] Burke et al. — Nurse Rostering State of the Art
> E. Burke, P. De Causmaecker, G. Vanden Berghe, and H. Van Landeghem, "The state of the art of nurse rostering," *Journal of Scheduling*, vol. 7, no. 6, pp. 441–499, 2004.

- **DOI:** [10.1023/B:JOSH.0000046076.75950.0b](https://doi.org/10.1023/B:JOSH.0000046076.75950.0b)
- **ResearchGate:** [Link](https://www.researchgate.net/publication/220366585_The_State_of_the_Art_of_Nurse_Rostering)
- **Topik:** State of the art penjadwalan perawat rumah sakit
- **Relevansi:** Analogi constraint penjadwalan perawat ↔ satpam; aspek keadilan distribusi shift

---

### [6] Abdullah, Burke, McCollum — University Timetabling
> S. Abdullah, E. Burke, and B. McCollum, "A hybrid evolutionary approach to the university course timetabling problem," in *Proc. IEEE Congress on Evolutionary Computation*, Singapore, 2007, pp. 1764–1771.

- **Publisher:** [IEEE](https://ieeexplore.ieee.org/)
- **Topik:** Pendekatan hybrid evolutionary untuk penjadwalan kuliah
- **Relevansi:** Contoh penerapan CSP pada domain scheduling universitas

---

### [7] Meisels & Schaerf — Employee Timetabling
> A. Meisels and A. Schaerf, "Modelling and solving employee timetabling problems," *Annals of Mathematics and Artificial Intelligence*, vol. 39, no. 1-2, pp. 41–59, 2003.

- **DOI:** [10.1023/A:1024460714760](https://doi.org/10.1023/A:1024460714760)
- **ResearchGate:** [Link](https://www.researchgate.net/publication/220585052_Modelling_and_Solving_Employee_Timetabling_Problems)
- **Topik:** Model tabular untuk penjadwalan karyawan; hard vs soft constraint
- **Relevansi:** Model ETP yang diadaptasi untuk penjadwalan satpam; rekomendasi soft constraint untuk pengembangan

---

### [8] Brucker, Qu, Burke — Personnel Scheduling Complexity
> P. Brucker, R. Qu, and E. Burke, "Personnel scheduling: Models and complexity," *European Journal of Operational Research*, vol. 210, no. 3, pp. 467–473, 2011.

- **DOI:** [10.1016/j.ejor.2010.11.017](https://doi.org/10.1016/j.ejor.2010.11.017)
- **Topik:** Analisis kompleksitas komputasi masalah penjadwalan personel (NP-hard)
- **Relevansi:** Justifikasi penggunaan metode heuristik/CP; analisis feasibility

---

### [9] Mackworth — Arc Consistency
> A. Mackworth, "Consistency in networks of relations," *Artificial Intelligence*, vol. 8, no. 1, pp. 99–118, 1977.

- **DOI:** [10.1016/0004-3702(77)90007-8](https://doi.org/10.1016/0004-3702(77)90007-8)
- **UBC:** [PDF](https://www.cs.ubc.ca/~mack/Publications/AI77.pdf)
- **Topik:** Algoritma arc consistency (AC-1, AC-2, AC-3) untuk jaringan constraint
- **Relevansi:** Konsep arc consistency yang mendasari Forward Checking; bidirectional check pada constraint rest period

---

### [10] Kumar — CSP Algorithms Survey
> V. Kumar, "Algorithms for constraint satisfaction problems: A survey," *AI Magazine*, vol. 13, no. 1, pp. 32–44, 1992.

- **AAAI:** [Link](https://ojs.aaai.org/aimagazine/index.php/aimagazine/article/view/1023)
- **Topik:** Survey teknik penyelesaian CSP: propagation, backtracking, hybrid
- **Relevansi:** Klasifikasi 3 kategori teknik CSP yang menjadi kerangka kerja solver

---

### [11] Cheang et al. — Nurse Rostering Survey
> B. Cheang, H. Li, A. Lim, and B. Rodrigues, "Nurse rostering problems — a bibliographic survey," *European Journal of Operational Research*, vol. 151, no. 3, pp. 447–460, 2003.

- **DOI:** [10.1016/S0377-2217(03)00021-3](https://doi.org/10.1016/S0377-2217(03)00021-3)
- **SMU:** [Link](https://ink.library.smu.edu.sg/sis_research/169/)
- **Topik:** Survey bibliografi masalah penjadwalan perawat
- **Relevansi:** Analogi constraint perawat ↔ satpam; constraint rest period dan consecutive days

---

### [12] Trick — Sports Timetabling
> M. Trick, "A schedule-then-break approach to sports timetabling," in *Proc. International Conference on the Practice and Theory of Automated Timetabling (PATAT)*, Pittsburgh, PA, 2000, pp. 242–253.

- **CMU:** [Link](https://www.mat.gsia.cmu.edu/)
- **PATAT:** [Link](https://patatconference.org/)
- **Topik:** Pendekatan dekomposisi schedule-then-break untuk penjadwalan olahraga
- **Relevansi:** Contoh keberhasilan CP pada domain scheduling lain (olahraga)

---

### [13] Van den Bergh et al. — Personnel Scheduling Literature Review
> J. Van den Bergh, J. Beliën, P. De Bruecker, E. Demeulemeester, and L. De Boeck, "Personnel scheduling: A literature review," *European Journal of Operational Research*, vol. 226, no. 3, pp. 367–385, 2013.

- **DOI:** [10.1016/j.ejor.2012.11.029](https://doi.org/10.1016/j.ejor.2012.11.029)
- **ResearchGate:** [Link](https://www.researchgate.net/publication/257028295_Personnel_scheduling_A_literature_review)
- **Topik:** Review komprehensif literatur penjadwalan personel modern
- **Relevansi:** Dokumentasi masalah penjadwalan di sektor jasa; pentingnya re-scheduling cepat

---

### [14] Apt — Principles of Constraint Programming
> K. Apt, *Principles of Constraint Programming*. Cambridge, UK: Cambridge University Press, 2003.

- **Cambridge:** [Link](https://www.cambridge.org/core/books/principles-of-constraint-programming/A80AE9BD0EEFF8A8A910B894BDEC44B3)
- **ISBN:** 978-0-521-82583-2
- **Topik:** Prinsip-prinsip dasar Constraint Programming
- **Relevansi:** Fondasi teori backtracking; prinsip modular constraint; dasar implementasi solver

---

### [15] Laborie et al. — IBM CP Optimizer
> P. Laborie, J. Rogerie, P. Shaw, and P. Vilím, "IBM ILOG CP Optimizer for scheduling," *Constraints*, vol. 23, no. 2, pp. 210–250, 2018.

- **DOI:** [10.1007/s10601-018-9281-x](https://doi.org/10.1007/s10601-018-9281-x)
- **ResearchGate:** [Link](https://www.researchgate.net/publication/323695031_IBM_ILOG_CP_Optimizer_for_Scheduling)
- **Topik:** Arsitektur dan kemampuan IBM CP Optimizer untuk masalah scheduling
- **Relevansi:** Standar industri solver CP; benchmark perbandingan performa

---

## 📍 Peta Sitasi per Section Paper

| Section | Referensi yang Disitasi |
|---------|------------------------|
| **I. Pendahuluan** | [1] [2] [3] [4] [5] [6] [7] [8] [10] [11] [12] [13] [14] [15] |
| **II-A. CSP** | [2] [7] [10] |
| **II-B. Backtracking** | [3] [14] |
| **II-C. Forward Checking** | [4] [9] |
| **II-D. Heuristic MRV** | [2] |
| **III-D. Analisis Feasibility** | [1] [8] |
| **III-E. Algoritma CP Solver** | [4] [14] [15] |
| **IV-C. Implementasi Constraint** | [3] [5] [9] [11] [14] |
| **V-C. Analisis Performa** | [4] [9] [13] [15] |
| **V-D. Analisis Fairness** | [1] [5] |
| **VI. Kesimpulan** | [2] [3] [4] [5] [7] [11] [13] [14] [15] |

---

## 📊 Frekuensi Sitasi per Referensi

| Ref | Frekuensi | Kategori |
|-----|-----------|----------|
| [1] | 4× | Staff scheduling review |
| [2] | 4× | AI textbook (CSP) |
| [3] | 5× | Handbook of CP |
| [4] | 6× | Forward Checking |
| [5] | 4× | Nurse rostering |
| [6] | 1× | University timetabling |
| [7] | 4× | Employee timetabling |
| [8] | 2× | Personnel scheduling complexity |
| [9] | 4× | Arc consistency |
| [10] | 3× | CSP algorithms survey |
| [11] | 4× | Nurse rostering survey |
| [12] | 1× | Sports timetabling |
| [13] | 4× | Personnel scheduling review |
| [14] | 7× | Principles of CP |
| [15] | 5× | IBM CP Optimizer |

**Total: 58 sitasi** dari **15 referensi**
