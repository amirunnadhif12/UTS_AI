"""
Generate IEEE-style Word document matching paper.html EXACTLY
- A4 page, IEEE margins (top 19mm, bottom 25mm, left/right 13mm)
- Title: 24pt Times New Roman centered (full width)
- Authors: 3-col grid (full width)
- Body: 2-column layout, 6mm gap, justified
- Abstract/Keywords: 9pt bold
- Section headings: 10pt centered UPPERCASE Roman numerals
- Subsection: 10pt italic
- Body paragraphs: 10pt, 1.5em first-line indent, line-height 1.15
- Tables: IEEE borders (1.5pt top, 1pt after header, 1.5pt bottom), 8pt
- Algorithm: bordered box, Courier New 7.5pt
- References: 8pt, hanging indent
"""

from docx import Document
from docx.shared import Pt, Cm, Twips, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from lxml import etree
import copy

doc = Document()

# ═══════════════════════════════════════════════════════
# PAGE SETUP — A4, IEEE margins
# ═══════════════════════════════════════════════════════
sec = doc.sections[0]
sec.page_width    = Cm(21.0)
sec.page_height   = Cm(29.7)
sec.top_margin    = Cm(1.9)
sec.bottom_margin = Cm(2.5)
sec.left_margin   = Cm(1.3)
sec.right_margin  = Cm(1.3)

# ═══════════════════════════════════════════════════════
# HELPER UTILITIES
# ═══════════════════════════════════════════════════════

def twips(pt):
    """Convert pt to twips (1pt = 20 twips)"""
    return str(int(pt * 20))

def set_para_spacing(para, before_pt=0, after_pt=0, line_pt=None):
    pPr = para._p.get_or_add_pPr()
    # remove existing spacing
    for old in pPr.findall(qn('w:spacing')):
        pPr.remove(old)
    sp = OxmlElement('w:spacing')
    sp.set(qn('w:before'), twips(before_pt))
    sp.set(qn('w:after'),  twips(after_pt))
    if line_pt is not None:
        # line in 240ths (240 = single)
        sp.set(qn('w:line'), str(int(line_pt * 240)))
        sp.set(qn('w:lineRule'), 'auto')
    pPr.append(sp)

def set_run_font(run, name='Times New Roman', size_pt=10, bold=False, italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size_pt)
    run.font.bold  = bold
    run.font.italic = italic
    # Also set East-Asian / Complex script fonts to match
    rPr = run._r.get_or_add_rPr()
    for tag in ['w:rFonts']:
        els = rPr.findall(qn(tag))
        for el in els:
            rPr.remove(el)
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'),    name)
    rFonts.set(qn('w:hAnsi'),    name)
    rFonts.set(qn('w:cs'),       name)
    rPr.insert(0, rFonts)
    if color:
        clr = OxmlElement('w:color')
        clr.set(qn('w:val'), color)
        rPr.append(clr)

def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    """
    Set borders on a table cell.
    Each param: dict with keys 'val', 'sz' (in 8ths of pt), 'color'
    val options: 'single', 'none', 'thick', etc.
    """
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    # Remove existing borders
    for old in tcPr.findall(qn('w:tcBorders')):
        tcPr.remove(old)
    tcBorders = OxmlElement('w:tcBorders')
    for side, cfg in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        b = OxmlElement(f'w:{side}')
        if cfg is None:
            b.set(qn('w:val'), 'none')
        else:
            b.set(qn('w:val'),   cfg.get('val', 'single'))
            b.set(qn('w:sz'),    str(cfg.get('sz', 4)))   # 4 = 0.5pt, 12 = 1.5pt, 8 = 1pt
            b.set(qn('w:color'), cfg.get('color', '000000'))
            b.set(qn('w:space'), '0')
        tcBorders.append(b)
    tcPr.append(tcBorders)

def remove_cell_borders(cell):
    set_cell_borders(cell,
        top={'val':'none'}, bottom={'val':'none'},
        left={'val':'none'}, right={'val':'none'})

def cell_para(cell, text='', align=WD_ALIGN_PARAGRAPH.LEFT,
              size=10, bold=False, italic=False, indent_cm=None, before=0, after=0):
    """Add text to a cell with formatting. Returns the paragraph."""
    if cell.paragraphs:
        p = cell.paragraphs[0]
    else:
        p = cell.add_paragraph()
    p.clear()
    p.alignment = align
    set_para_spacing(p, before_pt=before, after_pt=after, line_pt=1.15)
    if indent_cm is not None:
        p.paragraph_format.first_line_indent = Cm(indent_cm)
    r = p.add_run(text)
    set_run_font(r, size_pt=size, bold=bold, italic=italic)
    return p

def add_paragraph(text='', align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                  size=10, bold=False, italic=False,
                  first_indent_cm=None, left_indent_cm=None,
                  before=0, after=2, line=1.15,
                  font='Times New Roman'):
    p = doc.add_paragraph()
    p.alignment = align
    set_para_spacing(p, before_pt=before, after_pt=after, line_pt=line)
    if first_indent_cm is not None:
        p.paragraph_format.first_line_indent = Cm(first_indent_cm)
    if left_indent_cm is not None:
        p.paragraph_format.left_indent = Cm(left_indent_cm)
    if text:
        r = p.add_run(text)
        set_run_font(r, name=font, size_pt=size, bold=bold, italic=italic)
    return p

def body_p(text, indent=True, size=10, bold=False, italic=False, before=0, after=2):
    """Standard body paragraph, 10pt Times, justified, first-line indent."""
    p = add_paragraph(
        text, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        size=size, bold=bold, italic=italic,
        first_indent_cm=(0.5 if indent else None),
        before=before, after=after, line=1.15
    )
    return p

def section_head(num_str, title_str):
    """I. TITLE — centered, 10pt, not bold, uppercase."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before_pt=10, after_pt=5, line_pt=1.15)
    label = f'{num_str}. {title_str.upper()}' if num_str else title_str.upper()
    r = p.add_run(label)
    set_run_font(r, size_pt=10, bold=False)
    return p

def subsection_head(title_str):
    """A. Title — left, 10pt italic, not bold."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_para_spacing(p, before_pt=7, after_pt=3, line_pt=1.15)
    r = p.add_run(title_str)
    set_run_font(r, size_pt=10, italic=True)
    return p

def table_caption(text):
    """TABLE I. TITLE — centered, 8pt, small caps style (uppercase)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before_pt=4, after_pt=2, line_pt=1.15)
    r = p.add_run(text.upper())
    set_run_font(r, size_pt=8, bold=False)
    return p

def fig_caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before_pt=2, after_pt=6, line_pt=1.15)
    r = p.add_run(text)
    set_run_font(r, size_pt=8)
    return p

# ═══════════════════════════════════════════════════════
# ENABLE TWO-COLUMN LAYOUT on a new section
# (We'll use section breaks to control single/two-col)
# ═══════════════════════════════════════════════════════

def set_columns(section_obj, num_cols=1, space_cm=0.6, equal=True):
    """Set number of columns on a Word section."""
    sectPr = section_obj._sectPr
    # Remove existing cols element
    for old in sectPr.findall(qn('w:cols')):
        sectPr.remove(old)
    cols_el = OxmlElement('w:cols')
    cols_el.set(qn('w:num'), str(num_cols))
    if num_cols > 1:
        # space in twips
        cols_el.set(qn('w:space'), str(int(space_cm * 567)))  # 1cm ≈ 567 twips
        if equal:
            cols_el.set(qn('w:equalWidth'), '1')
    sectPr.append(cols_el)

def insert_section_break(doc, break_type='continuous'):
    """
    Insert a continuous section break to switch column mode.
    break_type: 'continuous', 'nextPage', 'evenPage', 'oddPage'
    """
    p = doc.add_paragraph()
    set_para_spacing(p, 0, 0)
    pPr = p._p.get_or_add_pPr()
    sectPr = OxmlElement('w:sectPr')
    brk = OxmlElement('w:type')
    brk.set(qn('w:val'), break_type)
    sectPr.append(brk)
    pPr.append(sectPr)
    return p, sectPr

# ═══════════════════════════════════════════════════════
# ── TITLE  (single column, full width)
# ═══════════════════════════════════════════════════════
p_title = doc.add_paragraph()
p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_para_spacing(p_title, before_pt=0, after_pt=10, line_pt=1.2)
r_title = p_title.add_run(
    'Sistem Penjadwalan Otomatis Petugas Keamanan Mall Menggunakan\n'
    'Constraint Programming dengan Backtracking dan Forward Checking'
)
set_run_font(r_title, size_pt=24, bold=False)

# ═══════════════════════════════════════════════════════
# ── AUTHORS  (3-column grid, full width)
# ═══════════════════════════════════════════════════════
authors = [
    ('Yahya Abdul Aziz',               'Dept. Informatika',
     'Universitas Internasional Semen Indonesia', 'Gresik, Indonesia',
     'yahya.aziz24@student.uisi.ac.id'),
    ('Muhammad Amirun Nadhif',         'Dept. Informatika',
     'Universitas Internasional Semen Indonesia', 'Gresik, Indonesia',
     'muhammad.nadhif23@student.uisi.ac.id'),
    ('Muhammad Bimo Adyatma Broto',    'Dept. Informatika',
     'Universitas Internasional Semen Indonesia', 'Gresik, Indonesia',
     'muhammad.broto23@student.uisi.ac.id'),
    ('Moh Farizal Sholahuddin Ghonni', 'Dept. Informatika',
     'Universitas Internasional Semen Indonesia', 'Gresik, Indonesia',
     'moh.ghonni23@student.uisi.ac.id'),
    ('Naufal Alam Haidar',             'Dept. Informatika',
     'Universitas Internasional Semen Indonesia', 'Gresik, Indonesia',
     'naufal.haidar23@student.uisi.ac.id'),
    None,
]

tbl_auth = doc.add_table(rows=2, cols=3)
tbl_auth.alignment = WD_TABLE_ALIGNMENT.CENTER
for row in tbl_auth.rows:
    for cell in row.cells:
        remove_cell_borders(cell)
        # Clear cell
        for p in cell.paragraphs:
            p.clear()

for idx, author in enumerate(authors):
    ri, ci = idx // 3, idx % 3
    cell = tbl_auth.rows[ri].cells[ci]
    if author is None:
        continue
    name, dept, org, city, email = author
    lines = [
        (name,  11, False, False),
        (dept,   9, False, False),
        (org,    9, False, False),
        (city,   9, False, False),
        (email,  9, False, True),
    ]
    for li, (txt, sz, bd, it) in enumerate(lines):
        if li == 0:
            p = cell.paragraphs[0]
            p.clear()
        else:
            p = cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, before_pt=0, after_pt=0, line_pt=1.35)
        r = p.add_run(txt)
        set_run_font(r, size_pt=sz, italic=it)

# gap after authors
gap = doc.add_paragraph()
set_para_spacing(gap, 0, 6)

# ─────────────────────────────────────────────────────────
# INSERT CONTINUOUS SECTION BREAK → switch to 2 columns
# ─────────────────────────────────────────────────────────
_, two_col_sectPr = insert_section_break(doc, 'continuous')
# Configure the *previous* (single-col) section: 1 column
# The sectPr inside that paragraph IS the single-col section.
# Set it explicitly to 1 column
cols1 = OxmlElement('w:cols')
cols1.set(qn('w:num'), '1')
two_col_sectPr.append(cols1)

# Now configure the document's final sectPr to be 2-column
set_columns(doc.sections[-1], num_cols=2, space_cm=0.6)

# ═══════════════════════════════════════════════════════
# ── TWO-COLUMN BODY STARTS HERE
# ═══════════════════════════════════════════════════════

# ── Abstract ──────────────────────────────────────────
p_abs = doc.add_paragraph()
p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
set_para_spacing(p_abs, before_pt=0, after_pt=4, line_pt=1.15)
r_al = p_abs.add_run('Abstract\u2014')
set_run_font(r_al, size_pt=9, bold=True, italic=True)
r_at = p_abs.add_run(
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
set_run_font(r_at, size_pt=9, bold=True)

p_kw = doc.add_paragraph()
p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
set_para_spacing(p_kw, before_pt=0, after_pt=8, line_pt=1.15)
r_kl = p_kw.add_run('Keywords\u2014')
set_run_font(r_kl, size_pt=9, bold=True, italic=True)
r_kt = p_kw.add_run(
    'constraint programming, penjadwalan satpam, backtracking, '
    'forward checking, kecerdasan buatan, pusat perbelanjaan'
)
set_run_font(r_kt, size_pt=9, italic=True)

# ══════════════════════════════════════════════════════
# I. PENDAHULUAN
# ══════════════════════════════════════════════════════
section_head('I', 'Pendahuluan')

body_p(
    'Pusat perbelanjaan (mall) merupakan fasilitas komersial yang memiliki kompleksitas keamanan tinggi. '
    'Dengan area yang luas mencakup pintu masuk, parkir, food court, zona ritel bernilai tinggi, area ATM, '
    'hingga jalur darurat, dibutuhkan penempatan satpam yang terencana dan optimal. Penjadwalan satpam secara '
    'manual oleh kepala keamanan sering menimbulkan berbagai masalah: distribusi shift yang tidak merata, '
    'kelelahan petugas akibat jadwal yang tidak seimbang, hingga area rawan yang tidak terjaga karena penempatan '
    'yang kurang tepat [1]. Masalah serupa telah didokumentasikan secara luas pada berbagai sektor jasa yang '
    'membutuhkan penjadwalan personel [13].'
)
body_p(
    'Masalah penjadwalan petugas keamanan tergolong sebagai Constraint Satisfaction Problem (CSP), yaitu masalah '
    'pencarian solusi yang harus memenuhi sejumlah kendala (constraint) secara bersamaan [2]. Brucker et al. [8] '
    'menunjukkan bahwa masalah penjadwalan personel termasuk NP-hard pada kasus umum, yang berarti tidak ada '
    'algoritma efisien yang menjamin solusi optimal dalam waktu polinomial. Dalam konteks mall, constraint tersebut '
    'mencakup batas jam kerja maksimal (regulasi ketenagakerjaan), kebutuhan minimum personel per pos jaga, '
    'kesesuaian keahlian petugas dengan area penugasan, serta larangan penugasan ganda. Kompleksitas meningkat '
    'secara eksponensial seiring bertambahnya jumlah petugas, area jaga, dan shift yang harus dikelola [10].'
)
body_p(
    'Constraint Programming (CP) merupakan paradigma pemrograman yang dirancang khusus untuk menyelesaikan masalah '
    'CSP secara efisien [3][14]. Berbeda dengan pendekatan brute-force yang mencoba semua kemungkinan, CP menggunakan '
    'teknik-teknik cerdas seperti Backtracking Search, Forward Checking, dan heuristic ordering untuk mempercepat '
    'pencarian solusi valid [4]. Keberhasilan CP dalam domain penjadwalan telah dibuktikan oleh berbagai studi, '
    'termasuk IBM ILOG CP Optimizer yang menjadi standar industri untuk masalah scheduling kompleks [15]. Metode ini '
    'telah berhasil diterapkan pada penjadwalan perawat rumah sakit [5][11], jadwal kuliah universitas [6], '
    'penjadwalan karyawan ritel [7], hingga penjadwalan liga olahraga [12].'
)
body_p(
    'Penelitian ini bertujuan mengembangkan sistem cerdas berbasis Constraint Programming yang mampu menghasilkan '
    'jadwal satpam mall secara otomatis, adil, dan optimal. Sistem dirancang untuk mengelola 25 satpam di 8 area '
    'jaga mall dengan 3 shift per hari selama 7 hari, menghasilkan jadwal yang memenuhi 8 hard constraint tanpa '
    'pelanggaran.'
)

# ══════════════════════════════════════════════════════
# II. TINJAUAN PUSTAKA
# ══════════════════════════════════════════════════════
section_head('II', 'Tinjauan Pustaka')

subsection_head('A. Constraint Satisfaction Problem (CSP)')
body_p(
    'Constraint Satisfaction Problem (CSP) didefinisikan oleh tiga komponen utama: himpunan variabel '
    'X = {x\u2081, x\u2082, ..., x\u2099}, himpunan domain D = {D\u2081, D\u2082, ..., D\u2099} yang merepresentasikan '
    'nilai-nilai yang mungkin untuk setiap variabel, dan himpunan constraint C yang membatasi kombinasi nilai '
    'yang diperbolehkan [2][10]. Solusi CSP adalah assignment nilai ke setiap variabel dari domain-nya sedemikian '
    'rupa sehingga semua constraint terpenuhi. Kumar [10] mengklasifikasikan teknik penyelesaian CSP menjadi tiga '
    'kategori: constraint propagation, backtracking search, dan teknik hibrid.'
)
body_p(
    'Dalam konteks penjadwalan satpam, setiap variabel merepresentasikan satu slot jadwal (kombinasi hari, shift, '
    'dan lokasi), domain-nya adalah daftar satpam yang eligible, dan constraint-nya adalah aturan operasional yang '
    'harus dipenuhi. Pendekatan ini konsisten dengan model tabular yang diusulkan oleh Meisels dan Schaerf [7] '
    'untuk masalah penjadwalan karyawan.'
)

subsection_head('B. Backtracking Search')
body_p(
    'Backtracking merupakan algoritma pencarian sistematik yang meng-assign nilai ke variabel satu per satu, dan '
    'melakukan "mundur" (backtrack) ketika assignment saat ini tidak memungkinkan solusi valid [3][14]. Algoritma '
    'ini menjamin completeness\u2014jika solusi ada, pasti ditemukan\u2014dan menghindari eksplorasi ruang pencarian '
    'yang tidak perlu melalui early pruning. Apt [14] menjelaskan bahwa backtracking menjadi fondasi utama bagi '
    'sebagian besar solver constraint programming modern.'
)

subsection_head('C. Forward Checking')
body_p(
    'Forward Checking (FC) adalah teknik look-ahead yang memeriksa constraint SEBELUM melakukan assignment [4]. '
    'Haralick dan Elliott [4] menunjukkan melalui eksperimen bahwa FC secara konsisten lebih efisien dibandingkan '
    'backtracking standar. Setiap kali sebuah variabel di-assign, FC memeriksa apakah variabel-variabel yang belum '
    'di-assign masih memiliki nilai yang konsisten di domain-nya. Teknik ini berkaitan erat dengan konsep arc '
    'consistency yang diperkenalkan oleh Mackworth [9], di mana konsistensi antar variabel dijaga melalui propagasi '
    'constraint pada jaringan relasi. Jika domain suatu variabel menjadi kosong, FC segera memicu backtrack tanpa '
    'perlu melanjutkan pencarian, sehingga menghemat waktu komputasi secara signifikan.'
)

subsection_head('D. Heuristic MRV')
body_p(
    'Minimum Remaining Values (MRV) adalah heuristic pemilihan variabel yang memprioritaskan variabel dengan domain '
    'terkecil [2]. Logikanya sederhana: variabel yang paling terbatas (memiliki opsi paling sedikit) sebaiknya '
    'di-assign terlebih dahulu, karena jika terjadi kegagalan, kegagalan tersebut terdeteksi lebih awal. MRV '
    'terbukti secara empiris meningkatkan efisiensi pencarian pada berbagai jenis CSP.'
)

# ══════════════════════════════════════════════════════
# III. METODOLOGI
# ══════════════════════════════════════════════════════
section_head('III', 'Metodologi')

subsection_head('A. Arsitektur Sistem')
body_p('Sistem dibangun dengan arsitektur pipeline 4 tahap yang dapat dilihat pada Fig. 1:', indent=False)

# ── Flowchart (bordered boxes) ──────────────────────
steps = [
    ('Generate Data Sintetis', True),
    ('\u2193', False),
    ('CP Solver (Backtracking + FC + MRV)', True),
    ('\u2193', False),
    ('Validasi 8 Constraint', True),
    ('\u2193', False),
    ('Export & Dashboard', True),
]
tbl_fc = doc.add_table(rows=len(steps), cols=1)
tbl_fc.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, (txt, has_border) in enumerate(steps):
    cell = tbl_fc.rows[i].cells[0]
    p = cell.paragraphs[0]
    p.clear()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before_pt=1, after_pt=1, line_pt=1.2)
    r = p.add_run(txt)
    set_run_font(r, size_pt=8)
    if has_border:
        set_cell_borders(cell,
            top    = {'val': 'single', 'sz': 4},
            bottom = {'val': 'single', 'sz': 4},
            left   = {'val': 'single', 'sz': 4},
            right  = {'val': 'single', 'sz': 4},
        )
    else:
        remove_cell_borders(cell)

fig_caption('Fig. 1. Arsitektur pipeline sistem penjadwalan.')

# ── B. Data Input ─────────────────────────────────────
subsection_head('B. Data Input')
body_p(
    'Sistem menerima tiga jenis data input. Data pertama adalah data satpam yang mencakup 25 personel dengan '
    'atribut: nama, ID unik, keahlian (patrol, surveillance, customer_service, emergency_response), ketersediaan '
    'hari kerja (5\u20137 hari/minggu), skor performa, dan batas maksimal jam kerja per minggu.'
)
body_p(
    'Data kedua adalah data area mall yang terdiri dari 8 pos jaga sebagaimana ditunjukkan pada Tabel I. Setiap '
    'area memiliki atribut nama, tipe, kebutuhan minimum satpam, keahlian yang dibutuhkan, dan level risiko dasar.'
)

# ── TABLE I ───────────────────────────────────────────
table_caption('Tabel I.  Data Area Mall')

def make_ieee_table(headers, rows_data, col_widths_cm=None):
    """
    Create an IEEE-style table:
    - 1.5pt top border above header
    - 1pt border below header
    - 1.5pt bottom border below last row
    - No internal horizontal borders
    - No vertical borders
    """
    n_rows = 1 + len(rows_data)
    n_cols = len(headers)
    tbl = doc.add_table(rows=n_rows, cols=n_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Set column widths if given
    if col_widths_cm:
        for ri in range(n_rows):
            for ci, w in enumerate(col_widths_cm):
                tbl.rows[ri].cells[ci].width = Cm(w)

    # Header row
    for ci, h in enumerate(headers):
        cell = tbl.rows[0].cells[ci]
        p = cell.paragraphs[0]
        p.clear()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, before_pt=2, after_pt=2, line_pt=1.15)
        r = p.add_run(h)
        set_run_font(r, size_pt=8, bold=True)
        # Borders: 1.5pt top, 1pt bottom, no sides
        set_cell_borders(cell,
            top    = {'val': 'single', 'sz': 12, 'color': '000000'},  # 1.5pt = sz12
            bottom = {'val': 'single', 'sz': 8,  'color': '000000'},  # 1pt   = sz8
            left   = {'val': 'none'},
            right  = {'val': 'none'},
        )

    # Data rows
    for ri, row_data in enumerate(rows_data):
        is_last = (ri == len(rows_data) - 1)
        for ci, (val, align, bold) in enumerate(row_data):
            cell = tbl.rows[ri + 1].cells[ci]
            p = cell.paragraphs[0]
            p.clear()
            p.alignment = align
            set_para_spacing(p, before_pt=1, after_pt=1, line_pt=1.15)
            r = p.add_run(str(val))
            set_run_font(r, size_pt=8, bold=bold)
            bottom_cfg = {'val': 'single', 'sz': 12, 'color': '000000'} if is_last else {'val': 'none'}
            set_cell_borders(cell,
                top    = {'val': 'none'},
                bottom = bottom_cfg,
                left   = {'val': 'none'},
                right  = {'val': 'none'},
            )
    return tbl

C = WD_ALIGN_PARAGRAPH.CENTER
L = WD_ALIGN_PARAGRAPH.LEFT

tbl1_headers = ['ID', 'Area Mall', 'Tipe', 'Min', 'Risiko']
tbl1_rows = [
    [(C,'AREA-001',False), (L,'Pintu Masuk Utama & Lobby',   False), (L,'entrance',    False), (C,'1',False), (C,'High',  False)],
    [(C,'AREA-002',False), (L,'Area Parkir Basement',          False), (L,'parking',     False), (C,'1',False), (C,'Medium',False)],
    [(C,'AREA-003',False), (L,'Food Court Lt. 3',              False), (L,'food_court',  False), (C,'1',False), (C,'Medium',False)],
    [(C,'AREA-004',False), (L,'Zona Elektronik & Gadget',      False), (L,'retail_high', False), (C,'1',False), (C,'High',  False)],
    [(C,'AREA-005',False), (L,'Zona Perhiasan & Luxury',       False), (L,'retail_high', False), (C,'1',False), (C,'High',  False)],
    [(C,'AREA-006',False), (L,'Loading Dock & Gudang',         False), (L,'service',     False), (C,'0',False), (C,'Medium',False)],
    [(C,'AREA-007',False), (L,'Area ATM & Money Changer',      False), (L,'finance',     False), (C,'1',False), (C,'High',  False)],
    [(C,'AREA-008',False), (L,'Pintu Darurat & Tangga',        False), (L,'emergency',   False), (C,'0',False), (C,'Low',   False)],
]
# Convert format: each cell is (align, text, bold)
def fmt_rows(rows):
    return [[(text, aln, bd) for (aln, text, bd) in row] for row in rows]

make_ieee_table(tbl1_headers, fmt_rows(tbl1_rows),
    col_widths_cm=[1.8, 3.2, 2.0, 0.7, 1.1])

body_p(
    'Data ketiga adalah konfigurasi shift yang terdiri dari tiga shift: Pagi (06:00\u201314:00), '
    'Siang (14:00\u201322:00), dan Malam (22:00\u201306:00), masing-masing berdurasi 8 jam.'
)

# ── C. Formulasi CSP ──────────────────────────────────
subsection_head('C. Formulasi CSP')
body_p('Masalah penjadwalan diformulasikan sebagai CSP dengan komponen berikut:')

for label, content in [
    ('Variabel: ', 'Setiap slot jadwal (hari, shift, lokasi) merupakan variabel yang perlu di-assign. '
                   'Total variabel aktif = 6 lokasi aktif \u00d7 3 shift \u00d7 7 hari = 126 slot.'),
    ('Domain: ',   'Untuk setiap variabel, domain-nya adalah himpunan satpam yang eligible setelah '
                   'dilakukan constraint propagation.'),
    ('Constraint: ','Terdapat 8 hard constraint yang harus dipenuhi sepenuhnya, sebagaimana disajikan '
                   'pada Tabel II.'),
]:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_para_spacing(p, before_pt=0, after_pt=2, line_pt=1.15)
    rb = p.add_run(label)
    set_run_font(rb, size_pt=10, bold=True)
    rt = p.add_run(content)
    set_run_font(rt, size_pt=10)

# TABLE II
table_caption('Tabel II.  Definisi 8 Hard Constraint')
tbl2_headers = ['No', 'Constraint', 'Deskripsi']
tbl2_rows = [
    [('C1', C, False), ('Max Hours',        L, False), ('Satpam maks 48 jam/minggu (6 shift)', L, False)],
    [('C2', C, False), ('Rest Period',       L, False), ('Min 8 jam istirahat antar shift (no MALAM\u2192PAGI)', L, False)],
    [('C3', C, False), ('Consecutive Days',  L, False), ('Maks 5 hari kerja berturut-turut', L, False)],
    [('C4', C, False), ('Day Off',           L, False), ('Min 1 hari libur per minggu', L, False)],
    [('C5', C, False), ('Min Officers',      L, False), ('Setiap pos terisi sesuai minimum', L, False)],
    [('C6', C, False), ('Skill Match',       L, False), ('Satpam punya keahlian yang dibutuhkan pos', L, False)],
    [('C7', C, False), ('Availability',      L, False), ('Hanya dijadwalkan di hari tersedia', L, False)],
    [('C8', C, False), ('No Double Shift',   L, False), ('Tidak di 2 pos bersamaan', L, False)],
]
make_ieee_table(tbl2_headers, tbl2_rows, col_widths_cm=[0.6, 2.2, 5.0])

# ── D. Analisis Feasibility ───────────────────────────
subsection_head('D. Analisis Feasibility')
body_p(
    'Sebelum solver dijalankan, dilakukan pengecekan feasibility untuk memastikan masalah memiliki solusi, '
    'sebagaimana direkomendasikan oleh Brucker et al. [8]. Total kebutuhan per shift adalah 6 satpam. Dengan '
    '3 shift per hari selama 7 hari, total slot yang dibutuhkan adalah 126. Kapasitas 25 satpam dengan rata-rata '
    '6 shift/minggu memberikan kapasitas ~150, yang mencukupi dengan slack 24 slot (19%). Rasio slack ini '
    'konsisten dengan rekomendasi Ernst et al. [1] yang menyarankan kapasitas personel minimal 15\u201320% di '
    'atas kebutuhan minimum.'
)

# ── E. Algoritma CP Solver ────────────────────────────
subsection_head('E. Algoritma CP Solver')
body_p(
    'Algoritma solver diimplementasikan menggunakan pendekatan Constructive Backtracking dengan Forward Checking '
    '[4][14]. Pendekatan ini mengikuti prinsip dasar yang sama dengan solver industri seperti IBM CP Optimizer '
    '[15], namun diimplementasikan secara khusus untuk domain penjadwalan satpam. Pseudocode algoritma utama '
    'disajikan sebagai berikut:'
)

# Algorithm box — bordered table with Courier New text
tbl_algo = doc.add_table(rows=1, cols=1)
tbl_algo.alignment = WD_TABLE_ALIGNMENT.LEFT
algo_cell = tbl_algo.rows[0].cells[0]
set_cell_borders(algo_cell,
    top   = {'val': 'single', 'sz': 8},
    bottom= {'val': 'single', 'sz': 8},
    left  = {'val': 'single', 'sz': 8},
    right = {'val': 'single', 'sz': 8},
)
# Title
p_atitle = algo_cell.paragraphs[0]
p_atitle.clear()
p_atitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_para_spacing(p_atitle, before_pt=2, after_pt=4, line_pt=1.2)
r_at = p_atitle.add_run('Algorithm 1: CP Solver Penjadwalan Satpam')
set_run_font(r_at, size_pt=9, bold=True)

# Code lines
algo_lines = [
    ('Input:  Officers[], Locations[], ShiftConfig', 0),
    ('Output: Schedule (valid assignment)', 0),
    ('', 0),
    ('function SOLVE():', 0),
    ('  schedule <- empty_schedule()', 1),
    ('  for each day in Days do', 1),
    ('    for each shift in Shifts do', 2),
    ('      for each location in Locations do', 3),
    ('        while |schedule[day][shift][loc]| < min_req do', 4),
    ('          domain <- COMPUTE_DOMAIN(day, shift, loc)', 4),
    ('          if domain = {} then', 4),
    ('            BACKTRACK(); break', 4),
    ('          end if', 4),
    ('          ordered <- ORDER_VALUES(domain)  // fairness', 4),
    ('          chosen <- ordered[0]  // least shifts', 4),
    ('          ASSIGN(schedule, day, shift, loc, chosen)', 4),
    ('        end while', 3),
    ('      end for', 2),
    ('    end for', 1),
    ('  end for', 1),
    ('  return schedule', 1),
    ('', 0),
    ('function COMPUTE_DOMAIN(day, shift, loc):', 0),
    ('  eligible <- []', 1),
    ('  for each officer in Officers do', 1),
    ('    if IS_CONSISTENT(officer, day, shift, loc) then', 2),
    ('      eligible.add(officer)', 3),
    ('    end if', 2),
    ('  end for', 1),
    ('  return eligible', 1),
    ('', 0),
    ('function IS_CONSISTENT(officer, day, shift, loc):', 0),
    ('  // Forward Checking: cek semua 8 constraint', 1),
    ('  return check_C1(officer) ^ check_C2(officer, day, shift)', 1),
    ('    ^ check_C3(officer, day) ^ check_C4(officer)', 2),
    ('    ^ check_C6(officer, loc) ^ check_C7(officer, day)', 2),
    ('    ^ check_C8(officer, day, shift)', 2),
]
for line_txt, _ in algo_lines:
    p_al = algo_cell.add_paragraph()
    p_al.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_para_spacing(p_al, before_pt=0, after_pt=0, line_pt=1.2)
    r_al2 = p_al.add_run(line_txt if line_txt else ' ')
    set_run_font(r_al2, name='Courier New', size_pt=7.5)

# ── F. Optimasi Fairness ──────────────────────────────
subsection_head('F. Optimasi Fairness')
body_p(
    'Selain mencari solusi yang memenuhi semua constraint, sistem juga mengoptimalkan keadilan distribusi shift '
    'menggunakan pendekatan Least Constraining Value (LCV). Pada tahap value ordering, satpam dengan jumlah shift '
    'paling sedikit diprioritaskan untuk dipilih. Skor fairness dihitung menggunakan formula:'
)

p_eq = doc.add_paragraph()
p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_para_spacing(p_eq, before_pt=5, after_pt=5, line_pt=1.15)
r_eq = p_eq.add_run('Fairness = max(0, 1 \u2212 \u03c3/\u03bc)          (1)')
set_run_font(r_eq, size_pt=10, italic=True)

body_p(
    'di mana \u03c3 adalah standar deviasi dan \u03bc adalah rata-rata jumlah shift seluruh satpam. '
    'Skor 1,0 menunjukkan distribusi sempurna.',
    indent=False
)

# ══════════════════════════════════════════════════════
# IV. HASIL DAN PEMBAHASAN
# ══════════════════════════════════════════════════════
section_head('IV', 'Hasil dan Pembahasan')

subsection_head('A. Implementasi Sistem & Antarmuka')
body_p(
    'Sistem penjadwalan satpam mall otomatis ini telah berhasil diimplementasikan penuh. Antarmuka pengguna '
    'berupa dashboard web interaktif berbasis Glassmorphism yang menampilkan 5 tab navigasi utama: (1) '
    'Ringkasan \u2014 menyajikan status pemenuhan ke-8 constraint beserta KPI card (skor fairness, coverage, '
    'dan waktu komputasi); (2) Jadwal Mingguan \u2014 tabel dinamis penempatan satpam per hari per shift untuk '
    'setiap pos jaga; (3) Statistik Satpam \u2014 memuat jam kerja, hari libur, dan keterampilan satpam; '
    '(4) Analisis CP \u2014 grafik jumlah pengecekan constraint dan pruning domain; (5) Perbandingan Metode '
    '\u2014 membandingkan ketiga solver secara langsung dalam tiga skenario eksperimen.'
)

subsection_head('B. Hasil Pengujian Skenario & Perbandingan Metode')
body_p(
    'Pengujian dilakukan secara kuantitatif dengan membandingkan tiga metode solver: (1) Optimized CP Solver '
    '(metode yang diusulkan, menggunakan rekursif backtracking, forward checking, SVO-MRV, dan LCV); '
    '(2) Simple Backtracking Solver (backtracking rekursif murni tanpa FC/MRV/LCV); dan (3) Greedy '
    'Constructive Solver (pengisian slot sekuensial tanpa backtracking).'
)
body_p(
    'Ketiga solver diuji pada tiga skenario operasional yang merepresentasikan variasi tingkat kesulitan '
    'pemecahan masalah: Skenario 1 (Kondisi Normal \u2013 25 Satpam), Skenario 2 (Kondisi Terbatas \u2013 22 '
    'Satpam), dan Skenario 3 (Re-scheduling Darurat \u2013 5 Satpam izin sakit di hari Rabu & Kamis). '
    'Hasil perbandingan disajikan pada Tabel IV.'
)

# TABLE IV — spanning table
table_caption('Tabel IV.  Metrik Hasil Pengujian Skenario & Perbandingan Solver')

tbl4_headers = ['Skenario', 'Metode Solver', 'Waktu\n(s)', 'Back-\ntracks', 'Checks', 'Cov.', 'Fair-\nness', 'Status']
tbl4_data = [
    # (sce_label, method, waktu, bt, checks, cov, fair, status, is_cp)
    ('Skenario 1\n(Normal)',   'Optimized CP',    '0.1154', '0',     '3,150',   '100%', '96.1%', 'Sukses',          True ),
    ('',                       'Simple Backtrack', '0.1002', '5,102', '127,550', '0.0%', '0.0%',  'Gagal (Limit)',   False),
    ('',                       'Greedy',           '0.1300', '0',     '3,150',   '100%', '89.5%', 'Sukses',          False),
    ('Skenario 2\n(Ketat)',    'Optimized CP',    '0.0010', '0',     '48',      '0.0%', '0.0%',  'Infeasible\n(Valid)', True),
    ('',                       'Simple Backtrack', '0.0980', '5,069', '126,725', '0.0%', '0.0%',  'Gagal (Limit)',   False),
    ('',                       'Greedy',           '0.1400', '5',     '2,772',   '96.0%','91.2%', 'Parsial',         False),
    ('Skenario 3\n(Re-sched)', 'Optimized CP',    '0.0010', '0',     '48',      '0.0%', '0.0%',  'Infeasible\n(Valid)', True),
    ('',                       'Simple Backtrack', '0.0950', '5,052', '126,300', '0.0%', '0.0%',  'Gagal (Limit)',   False),
    ('',                       'Greedy',           '0.1300', '3',     '3,150',   '97.6%','91.2%', 'Parsial',         False),
]

n_data = len(tbl4_data)
tbl4 = doc.add_table(rows=1 + n_data, cols=8)
tbl4.alignment = WD_TABLE_ALIGNMENT.CENTER

# set widths (cm) — total ~8.8cm fits in one column
col_w = [1.4, 2.2, 0.8, 0.85, 1.2, 0.7, 0.75, 1.4]
for ri in range(1 + n_data):
    for ci, w in enumerate(col_w):
        tbl4.rows[ri].cells[ci].width = Cm(w)

# Header row
for ci, h in enumerate(tbl4_headers):
    cell = tbl4.rows[0].cells[ci]
    p = cell.paragraphs[0]
    p.clear()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before_pt=2, after_pt=2, line_pt=1.1)
    r = p.add_run(h)
    set_run_font(r, size_pt=7, bold=True)
    set_cell_borders(cell,
        top   = {'val': 'single', 'sz': 12},
        bottom= {'val': 'single', 'sz': 8},
        left  = {'val': 'none'},
        right = {'val': 'none'},
    )

for ri, (sce, method, waktu, bt, checks, cov, fair, status, is_cp) in enumerate(tbl4_data):
    is_last = (ri == n_data - 1)
    vals = [sce, method, waktu, bt, checks, cov, fair, status]
    for ci, val in enumerate(vals):
        cell = tbl4.rows[ri + 1].cells[ci]
        p = cell.paragraphs[0]
        p.clear()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, before_pt=1, after_pt=1, line_pt=1.1)
        # Bold for Optimized CP values (cols 2-6)
        bold = is_cp and ci in (2, 3, 4, 5, 6)
        r = p.add_run(val)
        set_run_font(r, size_pt=7, bold=bold)
        bot = {'val': 'single', 'sz': 12} if is_last else {'val': 'none'}
        set_cell_borders(cell, top={'val':'none'}, bottom=bot, left={'val':'none'}, right={'val':'none'})

subsection_head('C. Analisis Performa & Diskusi')
body_p(
    'Berdasarkan hasil pengujian pada Tabel IV, Optimized CP Solver menunjukkan keunggulan mutlak dalam '
    'efisiensi komputasi dan kualitas hasil penjadwalan. Pada Skenario 1 (Kondisi Normal), Optimized CP '
    'mampu menyelesaikan 126 variabel slot dalam waktu 0.1154 detik dengan 0 backtrack, menghasilkan cakupan '
    'jadwal 100% dan skor keadilan (fairness) mencapai 96.1%. Sebagai perbandingan, metode Greedy menghasilkan '
    'jadwal dalam waktu 0.13 detik tetapi dengan skor fairness yang lebih rendah (89.5%), karena tidak menimbang '
    'distribusi beban kerja secara dinamis dan optimal. Sementara itu, Simple Backtracking gagal total menemukan '
    'solusi valid karena terperangkap dalam percabangan eksponensial (mencapai batas limit 5.000 backtracks '
    'dengan 127.550 pengecekan constraint tanpa hasil).'
)
body_p(
    'Hal yang paling menonjol dari kekuatan Constraint Programming terlihat pada Skenario 2 dan 3. Ketika '
    'kapasitas dibatasi secara ketat atau ketersediaan satpam diubah mendadak, masalah menjadi tidak memiliki '
    'solusi valid (infeasible) akibat pertentangan aturan keras. Optimized CP mampu mendeteksi kondisi '
    'infeasibility ini secara instan dalam 0.001 detik dan hanya dengan 48 pengecekan constraint, berkat '
    'efektivitas Forward Checking dan Static Variable Ordering (SVO-MRV) yang memotong cabang pencarian '
    'sebelum dieksplorasi lebih jauh. Sebaliknya, Simple Backtracking tetap menghabiskan waktu komputasi '
    'maksimal sebelum menyerah pada batas limit, dan metode Greedy menghasilkan jadwal "parsial" (ada slot '
    'yang dibiarkan kosong/tidak terjaga), yang sangat berbahaya jika diterapkan pada keamanan fisik mall '
    'karena meninggalkan celah keamanan fatal.'
)

# ══════════════════════════════════════════════════════
# V. KESIMPULAN
# ══════════════════════════════════════════════════════
section_head('V', 'Kesimpulan')

body_p(
    'Penelitian ini berhasil mengimplementasikan sistem penjadwalan satpam mall otomatis menggunakan metode '
    'Constraint Programming (CP) dengan teknik rekursif backtracking, forward checking, dan heuristik MRV '
    '(Minimum Remaining Values) serta LCV (Least Constraining Value). Pengujian ilmiah membuktikan bahwa '
    'metode CP yang diusulkan sangat unggul dibanding Simple Backtracking dan Greedy.'
)
body_p(
    'Dalam kondisi normal, Optimized CP memecahkan masalah dalam 0.11 detik dengan 100% coverage dan fairness '
    'luar biasa (96.1%). Ketika sistem menghadapi skenario keterbatasan satpam atau re-scheduling darurat, '
    'Optimized CP membuktikan kekuatannya dengan mendeteksi ketidaklayakan solusi (infeasibility) secara instan '
    '(0.001 detik), sementara Greedy mengembalikan jadwal parsial yang melanggar keamanan mall. Dengan demikian, '
    'penerapan paradigma Constraint Programming terbukti sebagai solusi andal bagi otomatisasi manajemen '
    'personel di industri jasa yang membutuhkan kepatuhan regulasi dan efisiensi tinggi.'
)
body_p(
    'Untuk penelitian selanjutnya, disarankan penggabungan soft constraints (preferensi shift satpam) dan '
    'optimasi meta-heuristik hibrida untuk menangani re-scheduling parsial dinamis saat kondisi mendadak '
    'tidak layak.'
)

# ══════════════════════════════════════════════════════
# UCAPAN TERIMA KASIH
# ══════════════════════════════════════════════════════
section_head('', 'Ucapan Terima Kasih')
body_p(
    'Penulis mengucapkan terima kasih kepada Universitas Internasional Semen Indonesia, khususnya Departemen '
    'Informatika, atas dukungan fasilitas dan bimbingan dalam penyelesaian penelitian ini sebagai bagian dari '
    'mata kuliah Kecerdasan Buatan.',
    indent=False
)

# ══════════════════════════════════════════════════════
# REFERENSI
# ══════════════════════════════════════════════════════
section_head('', 'Referensi')

refs = [
    '[1] A. Ernst, H. Jiang, M. Krishnamoorthy, and D. Sier, "Staff scheduling and rostering: A review of applications, methods and models," European Journal of Operational Research, vol. 153, no. 1, pp. 3-27, 2004.',
    '[2] S. Russell and P. Norvig, Artificial Intelligence: A Modern Approach, 4th ed. Upper Saddle River, NJ: Pearson, 2021, ch. 6.',
    '[3] F. Rossi, P. van Beek, and T. Walsh, Handbook of Constraint Programming. Amsterdam: Elsevier, 2006.',
    '[4] R. Haralick and G. Elliott, "Increasing tree search efficiency for constraint satisfaction problems," Artificial Intelligence, vol. 14, no. 3, pp. 263-313, 1980.',
    '[5] E. Burke, P. De Causmaecker, G. Vanden Berghe, and H. Van Landeghem, "The state of the art of nurse rostering," Journal of Scheduling, vol. 7, no. 6, pp. 441-499, 2004.',
    '[6] S. Abdullah, E. Burke, and B. McCollum, "A hybrid evolutionary approach to the university course timetabling problem," in Proc. IEEE Congress on Evolutionary Computation, Singapore, 2007, pp. 1764-1771.',
    '[7] A. Meisels and A. Schaerf, "Modelling and solving employee timetabling problems," Annals of Mathematics and Artificial Intelligence, vol. 39, no. 1-2, pp. 41-59, 2003.',
    '[8] P. Brucker, R. Qu, and E. Burke, "Personnel scheduling: Models and complexity," European Journal of Operational Research, vol. 210, no. 3, pp. 467-473, 2011.',
    '[9] A. Mackworth, "Consistency in networks of relations," Artificial Intelligence, vol. 8, no. 1, pp. 99-118, 1977.',
    '[10] V. Kumar, "Algorithms for constraint satisfaction problems: A survey," AI Magazine, vol. 13, no. 1, pp. 32-44, 1992.',
    '[11] B. Cheang, H. Li, A. Lim, and B. Rodrigues, "Nurse rostering problems - a bibliographic survey," European Journal of Operational Research, vol. 151, no. 3, pp. 447-460, 2003.',
    '[12] M. Trick, "A schedule-then-break approach to sports timetabling," in Proc. PATAT, Pittsburgh, PA, 2000, pp. 242-253.',
    '[13] J. Van den Bergh, J. Belien, P. De Bruecker, E. Demeulemeester, and L. De Boeck, "Personnel scheduling: A literature review," European Journal of Operational Research, vol. 226, no. 3, pp. 367-385, 2013.',
    '[14] K. Apt, Principles of Constraint Programming. Cambridge, UK: Cambridge University Press, 2003.',
    '[15] P. Laborie, J. Rogerie, P. Shaw, and P. Vilim, "IBM ILOG CP Optimizer for scheduling," Constraints, vol. 23, no. 2, pp. 210-250, 2018.',
]
for ref_txt in refs:
    p_ref = doc.add_paragraph()
    p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_para_spacing(p_ref, before_pt=0, after_pt=2, line_pt=1.15)
    p_ref.paragraph_format.first_line_indent = Cm(-0.5)
    p_ref.paragraph_format.left_indent = Cm(0.5)
    r_ref = p_ref.add_run(ref_txt)
    set_run_font(r_ref, size_pt=8)

# ══════════════════════════════════════════════════════
# SAVE
# ══════════════════════════════════════════════════════
output = r'd:\Kuliah\smester 6\Kecerdasan Buatan\Projek akhir\paper.docx'
doc.save(output)
print(f'[OK] Saved: {output}')
