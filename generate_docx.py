"""
Generate IEEE-style Word document from paper.html content
"""
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ── Page setup: A4 with IEEE margins ──
section = doc.sections[0]
section.page_width  = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin    = Cm(1.9)
section.bottom_margin = Cm(2.5)
section.left_margin   = Cm(1.3)
section.right_margin  = Cm(1.3)

# ── Helper: set paragraph spacing ──
def set_spacing(para, before=0, after=0, line=None, line_rule=None):
    pPr = para._p.get_or_add_pPr()
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:before'), str(int(before * 20)))   # twips
    spacing.set(qn('w:after'),  str(int(after * 20)))
    if line is not None:
        spacing.set(qn('w:line'), str(int(line * 240)))  # 240 = single
        spacing.set(qn('w:lineRule'), line_rule or 'auto')
    pPr.append(spacing)

def set_font(run, name='Times New Roman', size=10, bold=False, italic=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic

def body_para(text, indent=True, bold=False, italic=False, size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    set_spacing(p, before=0, after=1, line=1.15)
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.5)
    run = p.add_run(text)
    set_font(run, size=size, bold=bold, italic=italic)
    return p

def section_heading(num, title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_spacing(p, before=8, after=4)
    r = p.add_run(f'{num}. {title.upper()}')
    set_font(r, size=10, bold=False)
    return p

def subsection_heading(title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_spacing(p, before=6, after=3)
    r = p.add_run(title)
    set_font(r, size=10, italic=True)
    return p

def table_title(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_spacing(p, before=4, after=2)
    r = p.add_run(text.upper())
    set_font(r, size=8, bold=False)
    return p

# ══════════════════════════════════════════════════════════
# TITLE
# ══════════════════════════════════════════════════════════
title_p = doc.add_paragraph()
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_spacing(title_p, before=0, after=8)
title_run = title_p.add_run(
    'Sistem Penjadwalan Otomatis Petugas Keamanan Mall Menggunakan '
    'Constraint Programming dengan Backtracking dan Forward Checking'
)
set_font(title_run, size=16, bold=False)

# ══════════════════════════════════════════════════════════
# AUTHORS (table with 3 cols)
# ══════════════════════════════════════════════════════════
authors = [
    ('Yahya Abdul Aziz',               'Dept. Informatika', 'Universitas Internasional Semen Indonesia', 'Gresik, Indonesia', 'yahya.aziz24@student.uisi.ac.id'),
    ('Muhammad Amirun Nadhif',         'Dept. Informatika', 'Universitas Internasional Semen Indonesia', 'Gresik, Indonesia', 'muhammad.nadhif23@student.uisi.ac.id'),
    ('Muhammad Bimo Adyatma Broto',    'Dept. Informatika', 'Universitas Internasional Semen Indonesia', 'Gresik, Indonesia', 'muhammad.broto23@student.uisi.ac.id'),
    ('Moh Farizal Sholahuddin Ghonni', 'Dept. Informatika', 'Universitas Internasional Semen Indonesia', 'Gresik, Indonesia', 'moh.ghonni23@student.uisi.ac.id'),
    ('Naufal Alam Haidar',             'Dept. Informatika', 'Universitas Internasional Semen Indonesia', 'Gresik, Indonesia', 'naufal.haidar23@student.uisi.ac.id'),
    None,  # empty slot
]

# Two rows of 3 authors each
def add_authors(authors):
    tbl = doc.add_table(rows=2, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    # remove borders
    for row in tbl.rows:
        for cell in row.cells:
            for border in ['top','left','bottom','right']:
                tc = cell._tc
                tcPr = tc.get_or_add_tcPr()
                tcBorders = OxmlElement('w:tcBorders')
                for side in ['top','left','bottom','right']:
                    b = OxmlElement(f'w:{side}')
                    b.set(qn('w:val'), 'none')
                    tcBorders.append(b)
                tcPr.append(tcBorders)
    
    for i, author in enumerate(authors):
        row_idx = i // 3
        col_idx = i % 3
        cell = tbl.rows[row_idx].cells[col_idx]
        if author is None:
            continue
        name, dept, org, city, email = author
        for j, (text, sz, it) in enumerate([
            (name,  10, False),
            (dept,  8,  False),
            (org,   8,  False),
            (city,  8,  False),
            (email, 8,  True),
        ]):
            p = cell.add_paragraph() if j > 0 else cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_spacing(p, before=0, after=0, line=1.3)
            r = p.add_run(text)
            set_font(r, size=sz, italic=it)

add_authors(authors)

doc.add_paragraph()  # small gap

# ══════════════════════════════════════════════════════════
# ABSTRACT
# ══════════════════════════════════════════════════════════
p_abs = doc.add_paragraph()
p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
set_spacing(p_abs, before=0, after=4, line=1.15)
r1 = p_abs.add_run('Abstract—')
set_font(r1, size=9, bold=True, italic=True)
r2 = p_abs.add_run(
    'Penjadwalan petugas keamanan (satpam) di pusat perbelanjaan merupakan masalah kombinatorial kompleks '
    'yang melibatkan banyak variabel dan kendala operasional. Proses manual sering menghasilkan jadwal yang '
    'tidak adil, menyebabkan kelelahan petugas, dan meninggalkan celah keamanan. Penelitian ini merancang '
    'sistem penjadwalan otomatis menggunakan metode Constraint Programming (CP) dengan teknik Backtracking '
    'Search dan Forward Checking. Masalah diformulasikan sebagai Constraint Satisfaction Problem (CSP) dengan '
    '126 variabel slot jadwal untuk 25 satpam di 8 area jaga mall, yang harus memenuhi 8 hard constraint '
    'meliputi batas jam kerja, periode istirahat, hari kerja berturut-turut, hari libur, kebutuhan minimum '
    'personel, kesesuaian keahlian, ketersediaan, dan larangan double shift. Pada tahap ini, telah diselesaikan '
    'formulasi CSP, perancangan arsitektur pipeline sistem, definisi constraint, desain algoritma solver, serta '
    'analisis feasibility yang menunjukkan kapasitas mencukupi (slack 19%). Tahap selanjutnya akan meliputi '
    'implementasi penuh, pengujian dengan tiga skenario evaluasi, dan pengembangan dashboard visualisasi. '
    'Penelitian ini diharapkan membuktikan efektivitas Constraint Programming sebagai metode kecerdasan buatan '
    'untuk menyelesaikan masalah penjadwalan sumber daya manusia di lingkungan pusat perbelanjaan.'
)
set_font(r2, size=9, bold=True)

p_kw = doc.add_paragraph()
p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
set_spacing(p_kw, before=0, after=8, line=1.15)
rk1 = p_kw.add_run('Keywords—')
set_font(rk1, size=9, bold=True, italic=True)
rk2 = p_kw.add_run('constraint programming, penjadwalan satpam, backtracking, forward checking, kecerdasan buatan, pusat perbelanjaan')
set_font(rk2, size=9, italic=True)

# ══════════════════════════════════════════════════════════
# I. PENDAHULUAN
# ══════════════════════════════════════════════════════════
section_heading('I', 'Pendahuluan')

body_para(
    'Pusat perbelanjaan (mall) merupakan fasilitas komersial yang memiliki kompleksitas keamanan tinggi. '
    'Dengan area yang luas mencakup pintu masuk, parkir, food court, zona ritel bernilai tinggi, area ATM, '
    'hingga jalur darurat, dibutuhkan penempatan satpam yang terencana dan optimal. Penjadwalan satpam secara '
    'manual oleh kepala keamanan sering menimbulkan berbagai masalah: distribusi shift yang tidak merata, '
    'kelelahan petugas akibat jadwal yang tidak seimbang, hingga area rawan yang tidak terjaga karena penempatan '
    'yang kurang tepat [1]. Masalah serupa telah didokumentasikan secara luas pada berbagai sektor jasa yang '
    'membutuhkan penjadwalan personel [13].'
)
body_para(
    'Masalah penjadwalan petugas keamanan tergolong sebagai Constraint Satisfaction Problem (CSP), yaitu masalah '
    'pencarian solusi yang harus memenuhi sejumlah kendala (constraint) secara bersamaan [2]. Brucker et al. [8] '
    'menunjukkan bahwa masalah penjadwalan personel termasuk NP-hard pada kasus umum, yang berarti tidak ada '
    'algoritma efisien yang menjamin solusi optimal dalam waktu polinomial. Dalam konteks mall, constraint tersebut '
    'mencakup batas jam kerja maksimal (regulasi ketenagakerjaan), kebutuhan minimum personel per pos jaga, '
    'kesesuaian keahlian petugas dengan area penugasan, serta larangan penugasan ganda. Kompleksitas meningkat '
    'secara eksponensial seiring bertambahnya jumlah petugas, area jaga, dan shift yang harus dikelola [10].'
)
body_para(
    'Constraint Programming (CP) merupakan paradigma pemrograman yang dirancang khusus untuk menyelesaikan masalah '
    'CSP secara efisien [3][14]. Berbeda dengan pendekatan brute-force yang mencoba semua kemungkinan, CP menggunakan '
    'teknik-teknik cerdas seperti Backtracking Search, Forward Checking, dan heuristic ordering untuk mempercepat '
    'pencarian solusi valid [4]. Keberhasilan CP dalam domain penjadwalan telah dibuktikan oleh berbagai studi, '
    'termasuk IBM ILOG CP Optimizer yang menjadi standar industri untuk masalah scheduling kompleks [15]. Metode ini '
    'telah berhasil diterapkan pada penjadwalan perawat rumah sakit [5][11], jadwal kuliah universitas [6], '
    'penjadwalan karyawan ritel [7], hingga penjadwalan liga olahraga [12].'
)
body_para(
    'Penelitian ini bertujuan mengembangkan sistem cerdas berbasis Constraint Programming yang mampu menghasilkan '
    'jadwal satpam mall secara otomatis, adil, dan optimal. Sistem dirancang untuk mengelola 25 satpam di 8 area '
    'jaga mall dengan 3 shift per hari selama 7 hari, menghasilkan jadwal yang memenuhi 8 hard constraint tanpa '
    'pelanggaran.'
)

# ══════════════════════════════════════════════════════════
# II. TINJAUAN PUSTAKA
# ══════════════════════════════════════════════════════════
section_heading('II', 'Tinjauan Pustaka')

subsection_heading('A. Constraint Satisfaction Problem (CSP)')
body_para(
    'Constraint Satisfaction Problem (CSP) didefinisikan oleh tiga komponen utama: himpunan variabel X = {x\u2081, x\u2082, '
    '..., x\u2099}, himpunan domain D = {D\u2081, D\u2082, ..., D\u2099} yang merepresentasikan nilai-nilai yang mungkin untuk setiap '
    'variabel, dan himpunan constraint C yang membatasi kombinasi nilai yang diperbolehkan [2][10]. Solusi CSP adalah '
    'assignment nilai ke setiap variabel dari domain-nya sedemikian rupa sehingga semua constraint terpenuhi. Kumar '
    '[10] mengklasifikasikan teknik penyelesaian CSP menjadi tiga kategori: constraint propagation, backtracking '
    'search, dan teknik hibrid.'
)
body_para(
    'Dalam konteks penjadwalan satpam, setiap variabel merepresentasikan satu slot jadwal (kombinasi hari, shift, dan '
    'lokasi), domain-nya adalah daftar satpam yang eligible, dan constraint-nya adalah aturan operasional yang harus '
    'dipenuhi. Pendekatan ini konsisten dengan model tabular yang diusulkan oleh Meisels dan Schaerf [7] untuk masalah '
    'penjadwalan karyawan.'
)

subsection_heading('B. Backtracking Search')
body_para(
    'Backtracking merupakan algoritma pencarian sistematik yang meng-assign nilai ke variabel satu per satu, dan '
    'melakukan "mundur" (backtrack) ketika assignment saat ini tidak memungkinkan solusi valid [3][14]. Algoritma ini '
    'menjamin completeness—jika solusi ada, pasti ditemukan—dan menghindari eksplorasi ruang pencarian yang tidak '
    'perlu melalui early pruning. Apt [14] menjelaskan bahwa backtracking menjadi fondasi utama bagi sebagian besar '
    'solver constraint programming modern.'
)

subsection_heading('C. Forward Checking')
body_para(
    'Forward Checking (FC) adalah teknik look-ahead yang memeriksa constraint SEBELUM melakukan assignment [4]. '
    'Haralick dan Elliott [4] menunjukkan melalui eksperimen bahwa FC secara konsisten lebih efisien dibandingkan '
    'backtracking standar. Setiap kali sebuah variabel di-assign, FC memeriksa apakah variabel-variabel yang belum '
    'di-assign masih memiliki nilai yang konsisten di domain-nya. Teknik ini berkaitan erat dengan konsep arc '
    'consistency yang diperkenalkan oleh Mackworth [9], di mana konsistensi antar variabel dijaga melalui propagasi '
    'constraint pada jaringan relasi. Jika domain suatu variabel menjadi kosong, FC segera memicu backtrack tanpa '
    'perlu melanjutkan pencarian, sehingga menghemat waktu komputasi secara signifikan.'
)

subsection_heading('D. Heuristic MRV')
body_para(
    'Minimum Remaining Values (MRV) adalah heuristic pemilihan variabel yang memprioritaskan variabel dengan domain '
    'terkecil [2]. Logikanya sederhana: variabel yang paling terbatas (memiliki opsi paling sedikit) sebaiknya '
    'di-assign terlebih dahulu, karena jika terjadi kegagalan, kegagalan tersebut terdeteksi lebih awal. MRV terbukti '
    'secara empiris meningkatkan efisiensi pencarian pada berbagai jenis CSP.'
)

# ══════════════════════════════════════════════════════════
# III. METODOLOGI
# ══════════════════════════════════════════════════════════
section_heading('III', 'Metodologi')

subsection_heading('A. Arsitektur Sistem')
body_para('Sistem dibangun dengan arsitektur pipeline 4 tahap yang dapat dilihat pada Fig. 1:', indent=False)

# Flowchart as a simple bordered table
fc_tbl = doc.add_table(rows=7, cols=1)
fc_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
steps = ['Generate Data Sintetis', '↓', 'CP Solver (Backtracking + FC + MRV)', '↓', 'Validasi 8 Constraint', '↓', 'Export & Dashboard']
for i, step in enumerate(steps):
    cell = fc_tbl.rows[i].cells[0]
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(step)
    set_font(r, size=8)
    if '↓' not in step:
        # Add border
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        tcBorders = OxmlElement('w:tcBorders')
        for side in ['top','left','bottom','right']:
            b = OxmlElement(f'w:{side}')
            b.set(qn('w:val'), 'single')
            b.set(qn('w:sz'), '4')
            tcBorders.append(b)
        tcPr.append(tcBorders)
    else:
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        tcBorders = OxmlElement('w:tcBorders')
        for side in ['top','left','bottom','right']:
            b = OxmlElement(f'w:{side}')
            b.set(qn('w:val'), 'none')
            tcBorders.append(b)
        tcPr.append(tcBorders)

p_fc = doc.add_paragraph('Fig. 1. Arsitektur pipeline sistem penjadwalan.')
p_fc.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_spacing(p_fc, before=2, after=4)
for r in p_fc.runs:
    set_font(r, size=8)

subsection_heading('B. Data Input')
body_para(
    'Sistem menerima tiga jenis data input. Data pertama adalah data satpam yang mencakup 25 personel dengan atribut: '
    'nama, ID unik, keahlian (patrol, surveillance, customer_service, emergency_response), ketersediaan hari kerja '
    '(5–7 hari/minggu), skor performa, dan batas maksimal jam kerja per minggu.'
)
body_para(
    'Data kedua adalah data area mall yang terdiri dari 8 pos jaga sebagaimana ditunjukkan pada Tabel I. Setiap area '
    'memiliki atribut nama, tipe, kebutuhan minimum satpam, keahlian yang dibutuhkan, dan level risiko dasar.'
)

# TABLE I
table_title('TABEL I.  DATA AREA MALL')
tbl1 = doc.add_table(rows=9, cols=5)
tbl1.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl1.style = 'Table Grid'

headers1 = ['ID', 'Area Mall', 'Tipe', 'Min', 'Risiko']
rows1 = [
    ('AREA-001', 'Pintu Masuk Utama & Lobby',   'entrance',    '1', 'High'),
    ('AREA-002', 'Area Parkir Basement',          'parking',     '1', 'Medium'),
    ('AREA-003', 'Food Court Lt. 3',              'food_court',  '1', 'Medium'),
    ('AREA-004', 'Zona Elektronik & Gadget',      'retail_high', '1', 'High'),
    ('AREA-005', 'Zona Perhiasan & Luxury',       'retail_high', '1', 'High'),
    ('AREA-006', 'Loading Dock & Gudang',         'service',     '0', 'Medium'),
    ('AREA-007', 'Area ATM & Money Changer',      'finance',     '1', 'High'),
    ('AREA-008', 'Pintu Darurat & Tangga',        'emergency',   '0', 'Low'),
]
for j, h in enumerate(headers1):
    c = tbl1.rows[0].cells[j]
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h)
    set_font(r, size=8, bold=True)
for i, row in enumerate(rows1):
    for j, val in enumerate(row):
        c = tbl1.rows[i+1].cells[j]
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in (0,3,4) else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(val)
        set_font(r, size=8)

body_para(
    'Data ketiga adalah konfigurasi shift yang terdiri dari tiga shift: Pagi (06:00–14:00), Siang (14:00–22:00), '
    'dan Malam (22:00–06:00), masing-masing berdurasi 8 jam.'
)

subsection_heading('C. Formulasi CSP')
body_para('Masalah penjadwalan diformulasikan sebagai CSP dengan komponen berikut:')

p_var = doc.add_paragraph()
p_var.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
set_spacing(p_var, before=0, after=1, line=1.15)
r_bold = p_var.add_run('Variabel: ')
set_font(r_bold, size=10, bold=True)
r_text = p_var.add_run(
    'Setiap slot jadwal (hari, shift, lokasi) merupakan variabel yang perlu di-assign. '
    'Total variabel aktif = 6 lokasi aktif × 3 shift × 7 hari = 126 slot.'
)
set_font(r_text, size=10)

p_dom = doc.add_paragraph()
p_dom.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
set_spacing(p_dom, before=0, after=1, line=1.15)
r_bold2 = p_dom.add_run('Domain: ')
set_font(r_bold2, size=10, bold=True)
r_text2 = p_dom.add_run(
    'Untuk setiap variabel, domain-nya adalah himpunan satpam yang eligible setelah dilakukan constraint propagation.'
)
set_font(r_text2, size=10)

p_con = doc.add_paragraph()
p_con.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
set_spacing(p_con, before=0, after=1, line=1.15)
r_bold3 = p_con.add_run('Constraint: ')
set_font(r_bold3, size=10, bold=True)
r_text3 = p_con.add_run(
    'Terdapat 8 hard constraint yang harus dipenuhi sepenuhnya, sebagaimana disajikan pada Tabel II.'
)
set_font(r_text3, size=10)

# TABLE II
table_title('TABEL II.  DEFINISI 8 HARD CONSTRAINT')
tbl2 = doc.add_table(rows=9, cols=3)
tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl2.style = 'Table Grid'

headers2 = ['No', 'Constraint', 'Deskripsi']
rows2 = [
    ('C1', 'Max Hours',       'Satpam maks 48 jam/minggu (6 shift)'),
    ('C2', 'Rest Period',     'Min 8 jam istirahat antar shift (no MALAM→PAGI)'),
    ('C3', 'Consecutive Days','Maks 5 hari kerja berturut-turut'),
    ('C4', 'Day Off',         'Min 1 hari libur per minggu'),
    ('C5', 'Min Officers',    'Setiap pos terisi sesuai minimum'),
    ('C6', 'Skill Match',     'Satpam punya keahlian yang dibutuhkan pos'),
    ('C7', 'Availability',    'Hanya dijadwalkan di hari tersedia'),
    ('C8', 'No Double Shift', 'Tidak di 2 pos bersamaan'),
]
for j, h in enumerate(headers2):
    c = tbl2.rows[0].cells[j]
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h)
    set_font(r, size=8, bold=True)
for i, row in enumerate(rows2):
    for j, val in enumerate(row):
        c = tbl2.rows[i+1].cells[j]
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j == 0 else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(val)
        set_font(r, size=8)

subsection_heading('D. Analisis Feasibility')
body_para(
    'Sebelum solver dijalankan, dilakukan pengecekan feasibility untuk memastikan masalah memiliki solusi, '
    'sebagaimana direkomendasikan oleh Brucker et al. [8]. Total kebutuhan per shift adalah 6 satpam. Dengan '
    '3 shift per hari selama 7 hari, total slot yang dibutuhkan adalah 126. Kapasitas 25 satpam dengan rata-rata '
    '6 shift/minggu memberikan kapasitas ~150, yang mencukupi dengan slack 24 slot (19%). Rasio slack ini konsisten '
    'dengan rekomendasi Ernst et al. [1] yang menyarankan kapasitas personel minimal 15–20% di atas kebutuhan minimum.'
)

subsection_heading('E. Algoritma CP Solver')
body_para(
    'Algoritma solver diimplementasikan menggunakan pendekatan Constructive Backtracking dengan Forward Checking '
    '[4][14]. Pendekatan ini mengikuti prinsip dasar yang sama dengan solver industri seperti IBM CP Optimizer [15], '
    'namun diimplementasikan secara khusus untuk domain penjadwalan satpam. Pseudocode algoritma utama disajikan '
    'sebagai berikut:'
)

# Algorithm box as a code-style paragraph
algo_text = (
    "Algorithm 1: CP Solver Penjadwalan Satpam\n\n"
    "Input:  Officers[], Locations[], ShiftConfig\n"
    "Output: Schedule (valid assignment)\n\n"
    "function SOLVE():\n"
    "  schedule ← empty_schedule()\n"
    "  for each day in Days do\n"
    "    for each shift in Shifts do\n"
    "      for each location in Locations do\n"
    "        while |schedule[day][shift][loc]| < min_req do\n"
    "          domain ← COMPUTE_DOMAIN(day, shift, loc)\n"
    "          if domain = ∅ then\n"
    "            BACKTRACK(); break\n"
    "          end if\n"
    "          ordered ← ORDER_VALUES(domain)  // fairness\n"
    "          chosen ← ordered[0]  // least shifts\n"
    "          ASSIGN(schedule, day, shift, loc, chosen)\n"
    "        end while\n"
    "      end for\n"
    "    end for\n"
    "  end for\n"
    "  return schedule\n\n"
    "function COMPUTE_DOMAIN(day, shift, loc):\n"
    "  eligible ← []\n"
    "  for each officer in Officers do\n"
    "    if IS_CONSISTENT(officer, day, shift, loc) then\n"
    "      eligible.add(officer)\n"
    "    end if\n"
    "  end for\n"
    "  return eligible\n\n"
    "function IS_CONSISTENT(officer, day, shift, loc):\n"
    "  // Forward Checking: cek semua 8 constraint\n"
    "  return check_C1(officer) ∧ check_C2(officer, day, shift)\n"
    "    ∧ check_C3(officer, day) ∧ check_C4(officer)\n"
    "    ∧ check_C6(officer, loc) ∧ check_C7(officer, day)\n"
    "    ∧ check_C8(officer, day, shift)"
)
p_algo = doc.add_paragraph()
p_algo.alignment = WD_ALIGN_PARAGRAPH.LEFT
set_spacing(p_algo, before=4, after=4, line=1.2)
p_algo.paragraph_format.left_indent = Cm(0.5)
r_algo = p_algo.add_run(algo_text)
r_algo.font.name = 'Courier New'
r_algo.font.size = Pt(7.5)

subsection_heading('F. Optimasi Fairness')
body_para(
    'Selain mencari solusi yang memenuhi semua constraint, sistem juga mengoptimalkan keadilan distribusi shift '
    'menggunakan pendekatan Least Constraining Value (LCV). Pada tahap value ordering, satpam dengan jumlah shift '
    'paling sedikit diprioritaskan untuk dipilih. Skor fairness dihitung menggunakan formula:'
)

p_eq = doc.add_paragraph()
p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_spacing(p_eq, before=4, after=4)
r_eq = p_eq.add_run('Fairness = max(0, 1 − σ/μ)     (1)')
set_font(r_eq, size=10, italic=True)

body_para(
    'di mana σ adalah standar deviasi dan μ adalah rata-rata jumlah shift seluruh satpam. Skor 1,0 menunjukkan '
    'distribusi sempurna.',
    indent=False
)

# ══════════════════════════════════════════════════════════
# IV. HASIL DAN PEMBAHASAN
# ══════════════════════════════════════════════════════════
section_heading('IV', 'Hasil dan Pembahasan')

subsection_heading('A. Implementasi Sistem & Antarmuka')
body_para(
    'Sistem penjadwalan satpam mall otomatis ini telah berhasil diimplementasikan penuh. Antarmuka pengguna berupa '
    'dashboard web interaktif berbasis Glassmorphism yang menampilkan 5 tab navigasi utama: (1) Ringkasan — menyajikan '
    'status pemenuhan ke-8 constraint beserta KPI card (skor fairness, coverage, dan waktu komputasi); (2) Jadwal '
    'Mingguan — tabel dinamis penempatan satpam per hari per shift untuk setiap pos jaga; (3) Statistik Satpam — '
    'memuat jam kerja, hari libur, dan keterampilan satpam; (4) Analisis CP — grafik jumlah pengecekan constraint '
    'dan pruning domain; (5) Perbandingan Metode — membandingkan ketiga solver secara langsung dalam tiga skenario '
    'eksperimen.'
)

subsection_heading('B. Hasil Pengujian Skenario & Perbandingan Metode')
body_para(
    'Pengujian dilakukan secara kuantitatif dengan membandingkan tiga metode solver: (1) Optimized CP Solver (metode '
    'yang diusulkan, menggunakan rekursif backtracking, forward checking, SVO-MRV, dan LCV); (2) Simple Backtracking '
    'Solver (backtracking rekursif murni tanpa FC/MRV/LCV); dan (3) Greedy Constructive Solver (pengisian slot '
    'sekuensial tanpa backtracking).'
)
body_para(
    'Ketiga solver diuji pada tiga skenario operasional yang merepresentasikan variasi tingkat kesulitan pemecahan '
    'masalah: Skenario 1 (Kondisi Normal – 25 Satpam), Skenario 2 (Kondisi Terbatas – 22 Satpam), dan Skenario 3 '
    '(Re-scheduling Darurat – 5 Satpam izin sakit di hari Rabu & Kamis). Hasil perbandingan disajikan pada Tabel IV.'
)

# TABLE IV
table_title('TABEL IV.  METRIK HASIL PENGUJIAN SKENARIO & PERBANDINGAN SOLVER')
tbl4 = doc.add_table(rows=10, cols=8)
tbl4.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl4.style = 'Table Grid'

headers4 = ['Skenario', 'Metode Solver', 'Waktu (s)', 'Backtracks', 'Checks', 'Coverage', 'Fairness', 'Status']
for j, h in enumerate(headers4):
    c = tbl4.rows[0].cells[j]
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h)
    set_font(r, size=7, bold=True)

data4 = [
    # (skenario_text, rowspan_mark, method, waktu, bt, checks, cov, fair, status)
    ('Skenario 1\n(Normal)',  True,  'Optimized CP',   '0.1154', '0',     '3,150',   '100.0%', '96.1%', 'Sukses'),
    ('',                     False, 'Simple Backtrack','0.1002', '5,102', '127,550', '0.0%',   '0.0%',  'Gagal (Limit)'),
    ('',                     False, 'Greedy',          '0.1300', '0',     '3,150',   '100.0%', '89.5%', 'Sukses'),
    ('Skenario 2\n(Ketat)',   True,  'Optimized CP',   '0.0010', '0',     '48',      '0.0%',   '0.0%',  'Infeasible (Valid)'),
    ('',                     False, 'Simple Backtrack','0.0980', '5,069', '126,725', '0.0%',   '0.0%',  'Gagal (Limit)'),
    ('',                     False, 'Greedy',          '0.1400', '5',     '2,772',   '96.0%',  '91.2%', 'Parsial'),
    ('Skenario 3\n(Re-sched)',True,  'Optimized CP',   '0.0010', '0',     '48',      '0.0%',   '0.0%',  'Infeasible (Valid)'),
    ('',                     False, 'Simple Backtrack','0.0950', '5,052', '126,300', '0.0%',   '0.0%',  'Gagal (Limit)'),
    ('',                     False, 'Greedy',          '0.1300', '3',     '3,150',   '97.6%',  '91.2%', 'Parsial'),
]
for i, (sce, first, method, waktu, bt, checks, cov, fair, status) in enumerate(data4):
    row_cells = tbl4.rows[i+1].cells
    if sce:
        c = row_cells[0]
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(sce)
        set_font(r, size=7)
    for j, val in enumerate([method, waktu, bt, checks, cov, fair, status]):
        c = row_cells[j+1]
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        is_cp = method == 'Optimized CP'
        r = p.add_run(val)
        set_font(r, size=7, bold=(is_cp and j in (1,2,3,4,5)))

subsection_heading('C. Analisis Performa & Diskusi')
body_para(
    'Berdasarkan hasil pengujian pada Tabel IV, Optimized CP Solver menunjukkan keunggulan mutlak dalam efisiensi '
    'komputasi dan kualitas hasil penjadwalan. Pada Skenario 1 (Kondisi Normal), Optimized CP mampu menyelesaikan '
    '126 variabel slot dalam waktu 0.1154 detik dengan 0 backtrack, menghasilkan cakupan jadwal 100% dan skor '
    'keadilan (fairness) mencapai 96.1%. Sebagai perbandingan, metode Greedy menghasilkan jadwal dalam waktu 0.13 '
    'detik tetapi dengan skor fairness yang lebih rendah (89.5%), karena tidak menimbang distribusi beban kerja '
    'secara dinamis dan optimal. Sementara itu, Simple Backtracking gagal total menemukan solusi valid karena '
    'terperangkap dalam percabangan eksponensial (mencapai batas limit 5.000 backtracks dengan 127.550 pengecekan '
    'constraint tanpa hasil).'
)
body_para(
    'Hal yang paling menonjol dari kekuatan Constraint Programming terlihat pada Skenario 2 dan 3. Ketika kapasitas '
    'dibatasi secara ketat atau ketersediaan satpam diubah mendadak, masalah menjadi tidak memiliki solusi valid '
    '(infeasible) akibat pertentangan aturan keras (misal: satpam tidak boleh bekerja berturut-turut >5 hari, namun '
    'sisa personel tidak mencukupi untuk memenuhi batas minimum pos). Optimized CP mampu mendeteksi kondisi '
    'infeasibility ini secara instan dalam 0.001 detik dan hanya dengan 48 pengecekan constraint, berkat efektivitas '
    'Forward Checking dan Static Variable Ordering (SVO-MRV) yang memotong cabang pencarian sebelum dieksplorasi '
    'lebih jauh. Sebaliknya, Simple Backtracking tetap menghabiskan waktu komputasi maksimal sebelum menyerah pada '
    'batas limit, dan metode Greedy menghasilkan jadwal "parsial" (ada slot yang dibiarkan kosong/tidak terjaga), '
    'yang sangat berbahaya jika diterapkan pada keamanan fisik mall karena meninggalkan celah keamanan fatal.'
)

# ══════════════════════════════════════════════════════════
# V. KESIMPULAN
# ══════════════════════════════════════════════════════════
section_heading('V', 'Kesimpulan')

body_para(
    'Penelitian ini berhasil mengimplementasikan sistem penjadwalan satpam mall otomatis menggunakan metode '
    'Constraint Programming (CP) dengan teknik rekursif backtracking, forward checking, dan heuristik MRV '
    '(Minimum Remaining Values) serta LCV (Least Constraining Value). Pengujian ilmiah membuktikan bahwa metode '
    'CP yang diusulkan sangat unggul dibanding Simple Backtracking dan Greedy.'
)
body_para(
    'Dalam kondisi normal, Optimized CP memecahkan masalah dalam 0.11 detik dengan 100% coverage dan fairness '
    'luar biasa (96.1%). Ketika sistem menghadapi skenario keterbatasan satpam atau re-scheduling darurat, '
    'Optimized CP membuktikan kekuatannya dengan mendeteksi ketidaklayakan solusi (infeasibility) secara instan '
    '(0.001 detik), sementara Greedy mengembalikan jadwal parsial yang melanggar keamanan mall. Dengan demikian, '
    'penerapan paradigma Constraint Programming terbukti sebagai solusi andal bagi otomatisasi manajemen personel '
    'di industri jasa yang membutuhkan kepatuhan regulasi dan efisiensi tinggi.'
)
body_para(
    'Untuk penelitian selanjutnya, disarankan penggabungan soft constraints (preferensi shift satpam) dan optimasi '
    'meta-heuristik hibrida untuk menangani re-scheduling parsial dinamis saat kondisi mendadak tidak layak.'
)

# ══════════════════════════════════════════════════════════
# UCAPAN TERIMA KASIH
# ══════════════════════════════════════════════════════════
section_heading('', 'Ucapan Terima Kasih')
body_para(
    'Penulis mengucapkan terima kasih kepada Universitas Internasional Semen Indonesia, khususnya Departemen '
    'Informatika, atas dukungan fasilitas dan bimbingan dalam penyelesaian penelitian ini sebagai bagian dari '
    'mata kuliah Kecerdasan Buatan.',
    indent=False
)

# ══════════════════════════════════════════════════════════
# REFERENSI
# ══════════════════════════════════════════════════════════
section_heading('', 'Referensi')

refs = [
    '[1] A. Ernst, H. Jiang, M. Krishnamoorthy, and D. Sier, "Staff scheduling and rostering: A review of applications, methods and models," European Journal of Operational Research, vol. 153, no. 1, pp. 3–27, 2004.',
    '[2] S. Russell and P. Norvig, Artificial Intelligence: A Modern Approach, 4th ed. Upper Saddle River, NJ: Pearson, 2021, ch. 6.',
    '[3] F. Rossi, P. van Beek, and T. Walsh, Handbook of Constraint Programming. Amsterdam: Elsevier, 2006.',
    '[4] R. Haralick and G. Elliott, "Increasing tree search efficiency for constraint satisfaction problems," Artificial Intelligence, vol. 14, no. 3, pp. 263–313, 1980.',
    '[5] E. Burke, P. De Causmaecker, G. Vanden Berghe, and H. Van Landeghem, "The state of the art of nurse rostering," Journal of Scheduling, vol. 7, no. 6, pp. 441–499, 2004.',
    '[6] S. Abdullah, E. Burke, and B. McCollum, "A hybrid evolutionary approach to the university course timetabling problem," in Proc. IEEE Congress on Evolutionary Computation, Singapore, 2007, pp. 1764–1771.',
    '[7] A. Meisels and A. Schaerf, "Modelling and solving employee timetabling problems," Annals of Mathematics and Artificial Intelligence, vol. 39, no. 1–2, pp. 41–59, 2003.',
    '[8] P. Brucker, R. Qu, and E. Burke, "Personnel scheduling: Models and complexity," European Journal of Operational Research, vol. 210, no. 3, pp. 467–473, 2011.',
    '[9] A. Mackworth, "Consistency in networks of relations," Artificial Intelligence, vol. 8, no. 1, pp. 99–118, 1977.',
    '[10] V. Kumar, "Algorithms for constraint satisfaction problems: A survey," AI Magazine, vol. 13, no. 1, pp. 32–44, 1992.',
    '[11] B. Cheang, H. Li, A. Lim, and B. Rodrigues, "Nurse rostering problems — a bibliographic survey," European Journal of Operational Research, vol. 151, no. 3, pp. 447–460, 2003.',
    '[12] M. Trick, "A schedule-then-break approach to sports timetabling," in Proc. International Conference on the Practice and Theory of Automated Timetabling (PATAT), Pittsburgh, PA, 2000, pp. 242–253.',
    '[13] J. Van den Bergh, J. Beliën, P. De Bruecker, E. Demeulemeester, and L. De Boeck, "Personnel scheduling: A literature review," European Journal of Operational Research, vol. 226, no. 3, pp. 367–385, 2013.',
    '[14] K. Apt, Principles of Constraint Programming. Cambridge, UK: Cambridge University Press, 2003.',
    '[15] P. Laborie, J. Rogerie, P. Shaw, and P. Vilím, "IBM ILOG CP Optimizer for scheduling," Constraints, vol. 23, no. 2, pp. 210–250, 2018.',
]
for ref in refs:
    p_ref = doc.add_paragraph()
    p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_spacing(p_ref, before=0, after=2, line=1.15)
    p_ref.paragraph_format.first_line_indent = Cm(-0.5)
    p_ref.paragraph_format.left_indent = Cm(0.5)
    r = p_ref.add_run(ref)
    set_font(r, size=8)

# ── Save ──
output_path = r'd:\Kuliah\smester 6\Kecerdasan Buatan\Projek akhir\paper.docx'
doc.save(output_path)
print(f'[OK] Saved: {output_path}')
