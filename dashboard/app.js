/**
 * ═══════════════════════════════════════════════════════════
 *   DASHBOARD APP.JS
 *   Mall Security Scheduling — Constraint Programming
 *   Premium Interactive Dashboard with Animations
 * ═══════════════════════════════════════════════════════════
 */

// ─── GLOBALS ────────────────────────────────────────────
let DATA = null;
let currentShift = 'PAGI';
const charts = {};

// Tab title mapping
const TAB_TITLES = {
    'ringkasan': '📊 Ringkasan Sistem',
    'jadwal': '📅 Jadwal Mingguan',
    'satpam': '👮 Statistik Satpam',
    'constraint': '⚙️ Analisis CP',
    'perbandingan': '⚖️ Perbandingan Metode'
};

// ─── DATA LOADING ───────────────────────────────────────
async function loadData() {
    try {
        const res = await fetch('../output/dashboard_data.json');
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        DATA = await res.json();
        
        // Hide loading, show content
        document.getElementById('loadingState').style.display = 'none';
        document.getElementById('contentWrapper').style.display = 'block';
        document.getElementById('dashboardFooter').style.display = 'flex';
        
        initDashboard();
    } catch (err) {
        console.error('Error loading data:', err);
        document.getElementById('loadingState').innerHTML = `
            <div style="text-align:center;padding:4rem;color:#94a3b8;">
                <div style="font-size:3rem;margin-bottom:1rem;">⚠️</div>
                <h2 style="margin-bottom:0.75rem;font-weight:700;">Data Belum Tersedia</h2>
                <p style="margin-bottom:0.5rem;">Jalankan <code style="background:rgba(99,102,241,0.15);padding:0.2rem 0.5rem;border-radius:4px;color:#818cf8;">python main.py</code> terlebih dahulu</p>
                <p style="margin-top:1rem;font-size:0.8rem;color:#64748b;">Error: ${err.message}</p>
            </div>`;
    }
}

// ─── INIT ───────────────────────────────────────────────
function initDashboard() {
    renderKPI();
    renderProgressRings();
    renderConstraintStatus();
    renderShiftDistChart();
    renderHoursBar();
    renderScheduleTable();
    renderOfficerStats();
    renderShiftPie();
    renderHoursCompare();
    renderCPStats();
    renderConstraintChecksChart();
    renderPruningChart();
    renderConstraintTable();
    renderComparisonTab();
    setupNavigation();
    setupShiftSelector();
    setupSearch();
    renderHeaderMeta();
    renderFooter();
}

// ─── NAVIGATION ─────────────────────────────────────────
function setupNavigation() {
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => {
            document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
            item.classList.add('active');
            const tabId = `tab-${item.dataset.tab}`;
            document.getElementById(tabId).classList.add('active');
            
            // Update header title
            document.getElementById('headerTitle').textContent = TAB_TITLES[item.dataset.tab] || '';
            
            // Close mobile sidebar
            closeMobileSidebar();
        });
    });
    
    // Hamburger menu
    const hamburger = document.getElementById('hamburgerBtn');
    const overlay = document.getElementById('sidebarOverlay');
    
    hamburger.addEventListener('click', () => {
        document.getElementById('sidebar').classList.toggle('open');
        overlay.classList.toggle('active');
    });
    
    overlay.addEventListener('click', closeMobileSidebar);
}

function closeMobileSidebar() {
    document.getElementById('sidebar').classList.remove('open');
    document.getElementById('sidebarOverlay').classList.remove('active');
}

function setupShiftSelector() {
    document.querySelectorAll('.shift-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.shift-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentShift = btn.dataset.shift;
            renderScheduleTable();
        });
    });
}

function setupSearch() {
    const input = document.getElementById('officerSearch');
    if (!input) return;
    input.addEventListener('input', (e) => {
        const query = e.target.value.toLowerCase();
        const rows = document.querySelectorAll('#officerTable tbody tr');
        rows.forEach(row => {
            const name = row.cells[1]?.textContent?.toLowerCase() || '';
            const id = row.cells[0]?.textContent?.toLowerCase() || '';
            row.style.display = (name.includes(query) || id.includes(query)) ? '' : 'none';
        });
    });
}

// ─── HEADER & FOOTER ────────────────────────────────────
function renderHeaderMeta() {
    const meta = DATA.metadata || {};
    const el = document.getElementById('headerMeta');
    el.innerHTML = `🕐 ${meta.generated_at || 'N/A'} &nbsp;|&nbsp; ${meta.num_officers || 0} satpam &nbsp;|&nbsp; ${meta.num_locations || 0} area`;
}

function renderFooter() {
    const meta = DATA.metadata || {};
    document.getElementById('footerTimestamp').textContent = `Generated: ${meta.generated_at || 'N/A'}`;
}

// ─── ANIMATED COUNTER ───────────────────────────────────
function animateCounter(element, target, duration = 1200, suffix = '') {
    const isPercentage = typeof target === 'string' && target.includes('%');
    const isTime = typeof target === 'string' && target.includes('s');
    
    if (isPercentage) {
        const num = parseFloat(target);
        animateNumber(element, 0, num, duration, '%');
        return;
    }
    if (isTime) {
        const num = parseFloat(target);
        animateNumber(element, 0, num, duration, 's');
        return;
    }
    if (typeof target === 'number') {
        animateNumber(element, 0, target, duration, suffix);
        return;
    }
    element.textContent = target;
}

function animateNumber(element, start, end, duration, suffix = '') {
    const startTime = performance.now();
    const isFloat = !Number.isInteger(end);
    
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
        const current = start + (end - start) * eased;
        
        element.textContent = (isFloat ? current.toFixed(end < 1 ? 4 : 1) : Math.round(current)) + suffix;
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    requestAnimationFrame(update);
}

// ─── TAB 1: RINGKASAN ──────────────────────────────────
function renderKPI() {
    const scores = DATA.scores || {};
    const meta = DATA.metadata || {};
    const stats = DATA.solver_stats || {};
    
    const kpis = [
        { label: 'Satpam', value: meta.num_officers || 0, sub: 'Total personel aktif', icon: '👮' },
        { label: 'Area Mall', value: meta.num_locations || 0, sub: `${meta.num_shifts || 3} shift per hari`, icon: '📍' },
        { label: 'Coverage', value: `${((scores.coverage || 0) * 100).toFixed(0)}%`, sub: 'Slot jadwal terisi', icon: '📋' },
        { label: 'Fairness', value: `${((scores.fairness || 0) * 100).toFixed(0)}%`, sub: 'Keadilan distribusi', icon: '⚖️' },
        { label: 'Violations', value: scores.violations || 0, sub: scores.violations === 0 ? '✅ Semua constraint valid' : '⚠️ Ada pelanggaran', icon: '🔒' },
        { label: 'Waktu Solve', value: `${stats.solve_time || 0}s`, sub: `${(stats.constraint_checks || 0).toLocaleString()} checks`, icon: '⚡' }
    ];
    
    const grid = document.getElementById('kpiGrid');
    grid.innerHTML = kpis.map((k, i) => `
        <div class="kpi-card animate-in" style="animation-delay: ${i * 0.06}s">
            <div class="kpi-label">${k.icon} ${k.label}</div>
            <div class="kpi-value" data-target="${k.value}">${typeof k.value === 'number' ? '0' : k.value}</div>
            <div class="kpi-sub">${k.sub}</div>
        </div>
    `).join('');
    
    // Animate number counters
    setTimeout(() => {
        grid.querySelectorAll('.kpi-value').forEach(el => {
            const target = el.dataset.target;
            const num = parseFloat(target);
            if (!isNaN(num)) {
                animateCounter(el, target);
            }
        });
    }, 300);
}

function renderProgressRings() {
    const scores = DATA.scores || {};
    const coverage = (scores.coverage || 0) * 100;
    const fairness = (scores.fairness || 0) * 100;
    
    const circumference = 2 * Math.PI * 50; // r=50
    
    const container = document.getElementById('progressRings');
    // Keep the SVG defs that are already there
    const svgDefs = container.querySelector('svg');
    
    container.innerHTML = '';
    if (svgDefs) container.appendChild(svgDefs);
    
    const rings = [
        { label: 'Coverage', value: coverage, cssClass: 'coverage' },
        { label: 'Fairness', value: fairness, cssClass: 'fairness' }
    ];
    
    rings.forEach(ring => {
        const offset = circumference - (ring.value / 100) * circumference;
        const el = document.createElement('div');
        el.className = 'progress-ring-item animate-in';
        el.innerHTML = `
            <div class="progress-ring-wrapper">
                <svg width="120" height="120" viewBox="0 0 120 120">
                    <circle class="progress-ring-bg" cx="60" cy="60" r="50" />
                    <circle class="progress-ring-fill ${ring.cssClass}" cx="60" cy="60" r="50"
                        stroke-dasharray="${circumference}"
                        stroke-dashoffset="${circumference}"
                        data-target-offset="${offset}" />
                </svg>
                <span class="progress-ring-value" data-target="${ring.value}">0%</span>
            </div>
            <span class="progress-ring-label">${ring.label}</span>
        `;
        container.appendChild(el);
    });
    
    // Animate rings after a delay
    setTimeout(() => {
        container.querySelectorAll('.progress-ring-fill').forEach(circle => {
            circle.style.strokeDashoffset = circle.dataset.targetOffset;
        });
        container.querySelectorAll('.progress-ring-value').forEach(el => {
            const target = parseFloat(el.dataset.target);
            animateNumber(el, 0, target, 1500, '%');
        });
    }, 500);
}

function renderConstraintStatus() {
    const validation = DATA.validation || {};
    const constraints = validation.constraints || {};
    
    const el = document.getElementById('constraintStatus');
    el.innerHTML = Object.entries(constraints).map(([key, info], i) => `
        <div class="constraint-item animate-in" style="animation-delay: ${i * 0.04}s">
            <span class="constraint-name">
                <span>${info.status}</span>
                <span>${info.name}</span>
            </span>
            <span class="constraint-status-badge ${info.violations === 0 ? 'valid' : 'invalid'}">
                ${info.violations === 0 ? 'Terpenuhi' : `${info.violations} pelanggaran`}
            </span>
        </div>
    `).join('');
}

// ─── CHART DEFAULTS ─────────────────────────────────────
const CHART_DEFAULTS = {
    plugins: {
        legend: {
            labels: {
                color: '#94a3b8',
                font: { family: "'Inter', sans-serif", size: 12 },
                padding: 16,
                usePointStyle: true,
                pointStyleWidth: 10
            }
        },
        tooltip: {
            backgroundColor: 'rgba(15, 23, 42, 0.95)',
            titleColor: '#f1f5f9',
            bodyColor: '#94a3b8',
            borderColor: 'rgba(99, 102, 241, 0.2)',
            borderWidth: 1,
            cornerRadius: 10,
            padding: 12,
            titleFont: { family: "'Inter', sans-serif", weight: '600' },
            bodyFont: { family: "'Inter', sans-serif" },
            displayColors: true
        }
    },
    animation: {
        duration: 1000,
        easing: 'easeOutQuart'
    },
    scales: {
        x: {
            ticks: { color: '#64748b', font: { family: "'Inter', sans-serif", size: 10 } },
            grid: { color: 'rgba(99,102,241,0.04)', drawBorder: false }
        },
        y: {
            ticks: { color: '#64748b', font: { family: "'Inter', sans-serif" } },
            grid: { color: 'rgba(99,102,241,0.04)', drawBorder: false }
        }
    }
};

function mergeDefaults(options) {
    return {
        responsive: true,
        ...options,
        plugins: { ...CHART_DEFAULTS.plugins, ...(options.plugins || {}) },
        animation: { ...CHART_DEFAULTS.animation, ...(options.animation || {}) },
        scales: options.scales ? Object.fromEntries(
            Object.entries(options.scales).map(([k, v]) => [
                k, { ...(CHART_DEFAULTS.scales[k] || {}), ...v }
            ])
        ) : CHART_DEFAULTS.scales
    };
}

function renderShiftDistChart() {
    const stats = DATA.officer_statistics || [];
    const labels = stats.map(s => s.name.split(' ')[0]);
    
    const ctx = document.getElementById('chartShiftDist');
    if (charts.shiftDist) charts.shiftDist.destroy();
    
    charts.shiftDist = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                { label: 'Pagi', data: stats.map(s => s.shift_distribution?.PAGI || 0), backgroundColor: 'rgba(251, 191, 36, 0.75)', borderRadius: 4, borderSkipped: false },
                { label: 'Siang', data: stats.map(s => s.shift_distribution?.SIANG || 0), backgroundColor: 'rgba(99, 102, 241, 0.75)', borderRadius: 4, borderSkipped: false },
                { label: 'Malam', data: stats.map(s => s.shift_distribution?.MALAM || 0), backgroundColor: 'rgba(139, 92, 246, 0.75)', borderRadius: 4, borderSkipped: false }
            ]
        },
        options: mergeDefaults({
            scales: {
                x: { stacked: true, ticks: { color: '#64748b', font: { size: 10 } } },
                y: { stacked: true, ticks: { color: '#64748b' } }
            }
        })
    });
}

function renderHoursBar() {
    const stats = DATA.officer_statistics || [];
    const labels = stats.map(s => s.name.split(' ')[0]);
    const hours = stats.map(s => s.total_hours || 0);
    const maxH = stats.map(s => s.max_hours || 48);
    
    const ctx = document.getElementById('chartHoursBar');
    if (charts.hoursBar) charts.hoursBar.destroy();
    
    charts.hoursBar = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                {
                    label: 'Jam Kerja',
                    data: hours,
                    backgroundColor: hours.map((h, i) => h > maxH[i] ? 'rgba(239,68,68,0.7)' : 'rgba(6,182,212,0.6)'),
                    borderRadius: 6,
                    borderSkipped: false
                },
                {
                    label: 'Batas Max (48 jam)',
                    data: maxH,
                    type: 'line',
                    borderColor: 'rgba(239,68,68,0.45)',
                    borderDash: [6, 4],
                    pointRadius: 0,
                    fill: false,
                    borderWidth: 2
                }
            ]
        },
        options: mergeDefaults({
            scales: {
                x: { ticks: { color: '#64748b', font: { size: 10 } } },
                y: { ticks: { color: '#64748b' }, suggestedMax: 56 }
            }
        })
    });
}

// ─── TAB 2: JADWAL ──────────────────────────────────────
function renderScheduleTable() {
    const schedule = DATA.schedule || {};
    const locations = DATA.locations || [];
    const days = DATA.shift_config?.days || [];
    const officers = DATA.officers || [];
    const officerMap = {};
    officers.forEach(o => officerMap[o.id] = o);
    
    const table = document.getElementById('scheduleTable');
    
    // Header
    let thead = '<tr><th>Area Mall</th>';
    days.forEach(d => thead += `<th>${d}</th>`);
    thead += '</tr>';
    table.querySelector('thead').innerHTML = thead;
    
    // Body
    let tbody = '';
    locations.forEach(loc => {
        tbody += `<tr><td><strong>${loc.name}</strong><br><small style="color:#64748b">Min: ${loc.min_officers}</small></td>`;
        days.forEach(day => {
            const assigned = schedule[day]?.[currentShift]?.[loc.id] || [];
            const minReq = loc.min_officers;
            const isFilled = assigned.length >= minReq;
            
            if (assigned.length === 0 && minReq === 0) {
                tbody += '<td><span style="color:#475569;font-size:0.75rem">—</span></td>';
            } else {
                const cellColor = isFilled ? '' : 'border-left: 3px solid #ef4444;';
                tbody += `<td style="${cellColor}"><div class="officer-cell">`;
                assigned.forEach(oid => {
                    const name = officerMap[oid]?.name?.split(' ')[0] || oid;
                    tbody += `<span class="officer-tag">${name}</span>`;
                });
                if (assigned.length === 0 && minReq > 0) {
                    tbody += '<span style="color:#ef4444;font-size:0.72rem;font-weight:600">kosong!</span>';
                }
                tbody += '</div></td>';
            }
        });
        tbody += '</tr>';
    });
    table.querySelector('tbody').innerHTML = tbody;
}

// ─── TAB 3: STATISTIK SATPAM ───────────────────────────
function renderOfficerStats() {
    const stats = DATA.officer_statistics || [];
    const tbody = document.getElementById('officerTable').querySelector('tbody');
    
    tbody.innerHTML = stats.map(s => `
        <tr>
            <td><span class="badge badge-info">${s.officer_id}</span></td>
            <td><strong>${s.name}</strong></td>
            <td>${s.total_shifts}</td>
            <td>${s.total_hours} jam</td>
            <td>${s.working_days} hari</td>
            <td>${s.days_off} hari</td>
            <td>${(s.skills || []).map(sk => `<span class="badge badge-skill">${sk}</span>`).join('')}</td>
        </tr>
    `).join('');
}

function renderShiftPie() {
    const stats = DATA.officer_statistics || [];
    let pagi = 0, siang = 0, malam = 0;
    stats.forEach(s => {
        pagi += s.shift_distribution?.PAGI || 0;
        siang += s.shift_distribution?.SIANG || 0;
        malam += s.shift_distribution?.MALAM || 0;
    });
    
    const ctx = document.getElementById('chartShiftPie');
    if (charts.shiftPie) charts.shiftPie.destroy();
    
    charts.shiftPie = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Pagi', 'Siang', 'Malam'],
            datasets: [{
                data: [pagi, siang, malam],
                backgroundColor: ['rgba(251,191,36,0.85)', 'rgba(99,102,241,0.85)', 'rgba(139,92,246,0.85)'],
                borderWidth: 0,
                hoverOffset: 12,
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            cutout: '65%',
            animation: { animateRotate: true, duration: 1200, easing: 'easeOutQuart' },
            plugins: {
                ...CHART_DEFAULTS.plugins,
                legend: {
                    position: 'bottom',
                    labels: { color: '#94a3b8', padding: 20, font: { family: "'Inter', sans-serif" }, usePointStyle: true }
                }
            }
        }
    });
}

function renderHoursCompare() {
    const stats = DATA.officer_statistics || [];
    const labels = stats.map(s => s.name.split(' ')[0]);
    const hours = stats.map(s => s.total_hours);
    const avg = hours.length > 0 ? hours.reduce((a, b) => a + b, 0) / hours.length : 0;
    
    const ctx = document.getElementById('chartHoursCompare');
    if (charts.hoursCompare) charts.hoursCompare.destroy();
    
    charts.hoursCompare = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                { label: 'Jam Kerja', data: hours, backgroundColor: 'rgba(6,182,212,0.55)', borderRadius: 6, borderSkipped: false },
                { label: `Rata-rata (${avg.toFixed(0)} jam)`, data: Array(labels.length).fill(avg), type: 'line', borderColor: '#f59e0b', borderDash: [6, 4], pointRadius: 0, fill: false, borderWidth: 2 }
            ]
        },
        options: mergeDefaults({
            scales: {
                x: { ticks: { color: '#64748b', font: { size: 10 } }, grid: { display: false } },
                y: { ticks: { color: '#64748b' } }
            }
        })
    });
}

// ─── TAB 4: ANALISIS CP ────────────────────────────────
function renderCPStats() {
    const stats = DATA.solver_stats || {};
    
    const items = [
        { label: 'Total Assignments', value: stats.assignments || 0, sub: 'Variabel di-assign', icon: '📌' },
        { label: 'Backtracks', value: stats.backtracks || 0, sub: 'Mundur & coba lain', icon: '↩️' },
        { label: 'Constraint Checks', value: stats.constraint_checks || 0, sub: 'Forward checking', icon: '🔍' },
        { label: 'Propagations', value: stats.propagations || 0, sub: 'Domain pruning', icon: '🌐' }
    ];
    
    const grid = document.getElementById('cpStatsGrid');
    grid.innerHTML = items.map((k, i) => `
        <div class="kpi-card animate-in" style="animation-delay: ${i * 0.06}s">
            <div class="kpi-label">${k.icon} ${k.label}</div>
            <div class="kpi-value" data-target="${k.value}">0</div>
            <div class="kpi-sub">${k.sub}</div>
        </div>
    `).join('');
    
    // Animate when visible
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                grid.querySelectorAll('.kpi-value').forEach(el => {
                    const target = parseInt(el.dataset.target);
                    if (!isNaN(target)) animateNumber(el, 0, target, 1200);
                });
                observer.disconnect();
            }
        });
    });
    observer.observe(grid);
}

function renderConstraintChecksChart() {
    const log = DATA.constraint_log || {};
    const labels = Object.keys(log).map(k => k.replace(/_/g, ' '));
    const checks = Object.values(log).map(v => v.checks || 0);
    
    const ctx = document.getElementById('chartConstraintChecks');
    if (charts.constraintChecks) charts.constraintChecks.destroy();
    
    charts.constraintChecks = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Jumlah Checks',
                data: checks,
                backgroundColor: 'rgba(99,102,241,0.55)',
                borderRadius: 8,
                borderSkipped: false
            }]
        },
        options: mergeDefaults({
            indexAxis: 'y',
            plugins: { legend: { display: false } },
            scales: {
                x: { ticks: { color: '#64748b' } },
                y: { ticks: { color: '#94a3b8', font: { size: 11 } }, grid: { display: false } }
            }
        })
    });
}

function renderPruningChart() {
    const log = DATA.constraint_log || {};
    const labels = Object.keys(log).map(k => k.replace(/_/g, ' '));
    const pruned = Object.values(log).map(v => v.pruned || 0);
    
    const ctx = document.getElementById('chartPruning');
    if (charts.pruning) charts.pruning.destroy();
    
    charts.pruning = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Domain Pruned',
                data: pruned,
                backgroundColor: 'rgba(239,68,68,0.45)',
                borderRadius: 8,
                borderSkipped: false
            }]
        },
        options: mergeDefaults({
            indexAxis: 'y',
            plugins: { legend: { display: false } },
            scales: {
                x: { ticks: { color: '#64748b' } },
                y: { ticks: { color: '#94a3b8', font: { size: 11 } }, grid: { display: false } }
            }
        })
    });
}

function renderConstraintTable() {
    const log = DATA.constraint_log || {};
    const validation = DATA.validation?.constraints || {};
    
    const constraintInfo = {
        'max_hours': { num: 1, desc: 'Satpam tidak boleh melebihi 48 jam/minggu (6 shift)' },
        'rest_period': { num: 2, desc: 'Minimal 8 jam istirahat antar shift (no MALAM→PAGI)' },
        'consecutive_days': { num: 3, desc: 'Maks 5 hari kerja berturut-turut' },
        'day_off': { num: 4, desc: 'Min 1 hari libur per minggu' },
        'min_officers': { num: 5, desc: 'Setiap pos terisi minimal sesuai kebutuhan' },
        'skill_match': { num: 6, desc: 'Satpam punya keahlian yang dibutuhkan pos' },
        'availability': { num: 7, desc: 'Hanya dijadwalkan di hari tersedia' },
        'no_double_shift': { num: 8, desc: 'Tidak di 2 pos bersamaan' }
    };
    
    const tbody = document.getElementById('constraintTable').querySelector('tbody');
    tbody.innerHTML = Object.entries(constraintInfo).map(([key, info]) => {
        const logEntry = log[key] || { checks: 0, pruned: 0 };
        const valEntry = validation[key] || { violations: 0, status: '✅' };
        const isValid = valEntry.violations === 0;
        return `
            <tr>
                <td><span class="badge badge-info">C${info.num}</span></td>
                <td><strong style="text-transform: capitalize;">${key.replace(/_/g, ' ')}</strong></td>
                <td style="color: var(--text-secondary)">${info.desc}</td>
                <td>${logEntry.checks.toLocaleString()}</td>
                <td>${logEntry.pruned.toLocaleString()}</td>
                <td><span class="constraint-status-badge ${isValid ? 'valid' : 'invalid'}">${valEntry.status} ${isValid ? 'Valid' : `${valEntry.violations} violasi`}</span></td>
            </tr>
        `;
    }).join('');
}

// ─── TAB 5: PERBANDINGAN ────────────────────────────────
function renderComparisonTab() {
    const comparisons = DATA.comparisons || {};
    const tbody = document.getElementById('comparisonTable').querySelector('tbody');
    
    const scenarioNames = {
        'scenario_1': 'Skenario 1 — Normal (25)',
        'scenario_2': 'Skenario 2 — Ketat (22)',
        'scenario_3': 'Skenario 3 — Darurat'
    };
    
    let html = '';
    Object.entries(comparisons).forEach(([scenKey, methods]) => {
        let isFirst = true;
        const methodsCount = Object.keys(methods).length;
        Object.entries(methods).forEach(([methodKey, stats]) => {
            const timeVal = stats.solve_time !== null && stats.solve_time !== undefined ? `${stats.solve_time.toFixed(4)}s` : 'N/A';
            const backtracks = stats.backtracks !== null && stats.backtracks !== undefined ? stats.backtracks.toLocaleString() : 'N/A';
            const checks = stats.constraint_checks !== null && stats.constraint_checks !== undefined ? stats.constraint_checks.toLocaleString() : 'N/A';
            const coverage = `${((stats.coverage || 0) * 100).toFixed(0)}%`;
            const fairness = `${((stats.fairness || 0) * 100).toFixed(0)}%`;
            
            let statusText = '❌ Gagal';
            let statusClass = 'badge-danger';
            
            if (stats.is_valid && stats.coverage === 1.0) {
                statusText = '✅ Sukses';
                statusClass = 'badge-success';
            } else if (stats.coverage > 0) {
                statusText = '⚠️ Parsial';
                statusClass = 'badge-warning';
            }
            
            html += '<tr>';
            if (isFirst) {
                html += `<td rowspan="${methodsCount}" style="vertical-align: middle; font-weight: 700; background: rgba(99,102,241,0.03); border-right: 1px solid var(--border);">${scenarioNames[scenKey]}</td>`;
                isFirst = false;
            }
            html += `
                <td><strong>${methodKey}</strong></td>
                <td style="font-family: monospace;">${timeVal}</td>
                <td style="font-family: monospace;">${backtracks}</td>
                <td style="font-family: monospace;">${checks}</td>
                <td><span class="badge ${stats.coverage === 1.0 ? 'badge-success' : 'badge-danger'}">${coverage}</span></td>
                <td>${fairness}</td>
                <td><span class="badge ${statusClass}">${statusText}</span></td>
            </tr>`;
        });
    });
    tbody.innerHTML = html;
    
    // --- Chart 1: execution times ---
    const s1Times = [
        comparisons.scenario_1?.['Optimized CP']?.solve_time || 0,
        comparisons.scenario_1?.['Simple Backtracking']?.solve_time || 0,
        comparisons.scenario_1?.['Greedy']?.solve_time || 0
    ];
    const s2Times = [
        comparisons.scenario_2?.['Optimized CP']?.solve_time || 0,
        comparisons.scenario_2?.['Simple Backtracking']?.solve_time || 0,
        comparisons.scenario_2?.['Greedy']?.solve_time || 0
    ];
    const s3Times = [
        comparisons.scenario_3?.['Optimized CP']?.solve_time || 0,
        comparisons.scenario_3?.['Simple Backtracking']?.solve_time || 0,
        comparisons.scenario_3?.['Greedy']?.solve_time || 0
    ];
    
    const ctxTime = document.getElementById('chartCompareTime');
    if (charts.compareTime) charts.compareTime.destroy();
    
    charts.compareTime = new Chart(ctxTime, {
        type: 'bar',
        data: {
            labels: ['S1 (25 Satpam)', 'S2 (22 Satpam)', 'S3 (Re-sched)'],
            datasets: [
                { label: 'Optimized CP', data: [s1Times[0], s2Times[0], s3Times[0]], backgroundColor: 'rgba(6, 182, 212, 0.7)', borderRadius: 6, borderSkipped: false },
                { label: 'Simple Backtracking', data: [s1Times[1], s2Times[1], s3Times[1]], backgroundColor: 'rgba(239, 68, 68, 0.55)', borderRadius: 6, borderSkipped: false },
                { label: 'Greedy', data: [s1Times[2], s2Times[2], s3Times[2]], backgroundColor: 'rgba(99, 102, 241, 0.7)', borderRadius: 6, borderSkipped: false }
            ]
        },
        options: mergeDefaults({
            maintainAspectRatio: false,
            scales: {
                x: { ticks: { color: '#64748b' }, grid: { display: false } },
                y: { ticks: { color: '#64748b' } }
            }
        })
    });
    
    // --- Chart 2: metrics scores for Scenario 1 ---
    const ctxScores = document.getElementById('chartCompareScores');
    if (charts.compareScores) charts.compareScores.destroy();
    
    charts.compareScores = new Chart(ctxScores, {
        type: 'bar',
        data: {
            labels: ['Coverage Rate', 'Fairness Score'],
            datasets: [
                {
                    label: 'Optimized CP',
                    data: [
                        (comparisons.scenario_1?.['Optimized CP']?.coverage || 0) * 100,
                        (comparisons.scenario_1?.['Optimized CP']?.fairness || 0) * 100
                    ],
                    backgroundColor: 'rgba(6, 182, 212, 0.7)',
                    borderRadius: 6,
                    borderSkipped: false
                },
                {
                    label: 'Simple Backtracking',
                    data: [
                        (comparisons.scenario_1?.['Simple Backtracking']?.coverage || 0) * 100,
                        (comparisons.scenario_1?.['Simple Backtracking']?.fairness || 0) * 100
                    ],
                    backgroundColor: 'rgba(239, 68, 68, 0.55)',
                    borderRadius: 6,
                    borderSkipped: false
                },
                {
                    label: 'Greedy',
                    data: [
                        (comparisons.scenario_1?.['Greedy']?.coverage || 0) * 100,
                        (comparisons.scenario_1?.['Greedy']?.fairness || 0) * 100
                    ],
                    backgroundColor: 'rgba(99, 102, 241, 0.7)',
                    borderRadius: 6,
                    borderSkipped: false
                }
            ]
        },
        options: mergeDefaults({
            maintainAspectRatio: false,
            scales: {
                x: { ticks: { color: '#64748b' }, grid: { display: false } },
                y: { min: 0, max: 100, ticks: { color: '#64748b', callback: v => v + '%' } }
            }
        })
    });
}

// ─── START ──────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', loadData);
