/**
 * ═══════════════════════════════════════════════════════════
 *   DASHBOARD APP.JS
 *   Mall Security Scheduling — Constraint Programming
 *   Clean Light Mode Dashboard Configuration
 * ═══════════════════════════════════════════════════════════
 */

// ─── GLOBALS ────────────────────────────────────────────
let DATA = null;
let currentShift = 'PAGI';
const charts = {};

// Tab title mapping
const TAB_TITLES = {
    'ringkasan': 'Dashboard Ringkasan',
    'jadwal': 'Jadwal Mingguan',
    'satpam': 'Security Officers',
    'constraint': 'Constraint Settings & Solver Analysis',
    'perbandingan': 'Perbandingan Metode'
};

// ─── DATA LOADING ───────────────────────────────────────
async function loadData() {
    try {
        // Coba baca dari variabel global jika dimuat via script tag (file:// bypass CORS)
        if (typeof DASHBOARD_DATA !== 'undefined') {
            DATA = DASHBOARD_DATA;
            document.getElementById('loadingState').style.display = 'none';
            document.getElementById('contentWrapper').style.display = 'block';
            document.getElementById('dashboardFooter').style.display = 'flex';
            initDashboard();
            return;
        }

        // Fallback fetch jika dibuka via server HTTP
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
            <div style="text-align:center;padding:4rem;color:#4b5563;">
                <div style="font-size:3rem;margin-bottom:1rem;">⚠️</div>
                <h2 style="margin-bottom:0.75rem;font-weight:700;">Data Belum Tersedia</h2>
                <p style="margin-bottom:0.5rem;">Silakan jalankan <code style="background:#eef2ff;padding:0.25rem 0.5rem;border-radius:4px;color:#4f46e5;font-family:monospace;">python main.py</code> terlebih dahulu</p>
                <p style="margin-top:1rem;font-size:0.8rem;color:#9ca3af;">Detail Error: ${err.message}</p>
            </div>`;
    }
}

// ─── INIT ───────────────────────────────────────────────
function initDashboard() {
    renderKPI();
    renderScoreSummary();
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
    el.innerHTML = `Terakhir Generate: <strong>${meta.generated_at || 'N/A'}</strong>`;
}

function renderFooter() {
    const meta = DATA.metadata || {};
    document.getElementById('footerTimestamp').textContent = `System Version: 2.0.0 (Constraint Programming)`;
}

// ─── TAB 1: RINGKASAN ──────────────────────────────────
function renderKPI() {
    const scores = DATA.scores || {};
    const meta = DATA.metadata || {};
    const stats = DATA.solver_stats || {};
    
    const kpis = [
        { label: 'Total Officers', value: meta.num_officers || 0, sub: 'Personnel active in roster', icon: '👥' },
        { label: 'Active Areas', value: meta.num_locations || 0, sub: 'Assigned guard positions', icon: '📍' },
        { label: 'System Violations', value: scores.violations || 0, sub: scores.violations === 0 ? 'Optimal & valid' : 'Violations found', icon: '⚠️' },
        { label: 'Solve Duration', value: `${(stats.solve_time || 0).toFixed(3)}s`, sub: 'Execution duration', icon: '⏱️' }
    ];
    
    const grid = document.getElementById('kpiGrid');
    grid.innerHTML = kpis.map(k => `
        <div class="kpi-card">
            <div class="kpi-info">
                <div class="kpi-label">${k.label}</div>
                <div class="kpi-value">${k.value}</div>
                <div class="kpi-sub ${k.label === 'System Violations' && k.value === 0 ? 'positive' : ''}">${k.sub}</div>
            </div>
            <div class="kpi-icon">${k.icon}</div>
        </div>
    `).join('');
}

function renderScoreSummary() {
    const scores = DATA.scores || {};
    const coverage = ((scores.coverage || 0) * 100).toFixed(1);
    const fairness = ((scores.fairness || 0) * 100).toFixed(1);
    
    const container = document.getElementById('scoreSummary');
    container.innerHTML = `
        <div class="score-block">
            <div class="score-value accent">${coverage}%</div>
            <div class="score-label">Coverage Rate</div>
        </div>
        <div class="score-block">
            <div class="score-value success">${fairness}%</div>
            <div class="score-label">Fairness Score</div>
        </div>
    `;
}

function renderConstraintStatus() {
    const validation = DATA.validation || {};
    const constraints = validation.constraints || {};
    
    const el = document.getElementById('constraintStatus');
    el.innerHTML = Object.entries(constraints).map(([key, info]) => {
        const isValid = info.violations === 0;
        return `
            <div class="constraint-item">
                <span class="constraint-name">
                    <span>${isValid ? '✅' : '❌'}</span>
                    <span>${info.name}</span>
                </span>
                <span class="constraint-status-badge ${isValid ? 'valid' : 'invalid'}">
                    ${isValid ? 'Terpenuhi' : `${info.violations} Pelanggaran`}
                </span>
            </div>
        `;
    }).join('');
}

// ─── CHART DEFAULTS (Light Mode Theme) ──────────────────
const CHART_DEFAULTS = {
    plugins: {
        legend: {
            labels: {
                color: '#4b5563',
                font: { family: "'Inter', sans-serif", size: 11, weight: '500' },
                padding: 12,
                usePointStyle: true,
                pointStyleWidth: 8
            }
        },
        tooltip: {
            backgroundColor: '#ffffff',
            titleColor: '#1f2937',
            bodyColor: '#4b5563',
            borderColor: '#e5e7eb',
            borderWidth: 1,
            cornerRadius: 6,
            padding: 10,
            titleFont: { family: "'Inter', sans-serif", weight: '600', size: 12 },
            bodyFont: { family: "'Inter', sans-serif", size: 11 },
            displayColors: true,
            boxWidth: 8,
            boxHeight: 8,
            boxPadding: 4,
            usePointStyle: true
        }
    },
    scales: {
        x: {
            ticks: { color: '#6b7280', font: { family: "'Inter', sans-serif", size: 9 } },
            grid: { color: '#f3f4f6', drawBorder: false }
        },
        y: {
            ticks: { color: '#6b7280', font: { family: "'Inter', sans-serif", size: 9 } },
            grid: { color: '#f3f4f6', drawBorder: false }
        }
    }
};

function mergeDefaults(options) {
    return {
        responsive: true,
        maintainAspectRatio: false,
        ...options,
        plugins: { ...CHART_DEFAULTS.plugins, ...(options.plugins || {}) },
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
                { label: 'Pagi', data: stats.map(s => s.shift_distribution?.PAGI || 0), backgroundColor: '#fbbf24', borderRadius: 2 },
                { label: 'Siang', data: stats.map(s => s.shift_distribution?.SIANG || 0), backgroundColor: '#4f46e5', borderRadius: 2 },
                { label: 'Malam', data: stats.map(s => s.shift_distribution?.MALAM || 0), backgroundColor: '#8b5cf6', borderRadius: 2 }
            ]
        },
        options: mergeDefaults({
            scales: {
                x: { stacked: true },
                y: { stacked: true }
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
                    backgroundColor: hours.map((h, i) => h > maxH[i] ? '#dc2626' : '#2563eb'),
                    borderRadius: 4
                },
                {
                    label: 'Batas Max (48 jam)',
                    data: maxH,
                    type: 'line',
                    borderColor: '#ea580c',
                    borderWidth: 1.5,
                    borderDash: [5, 5],
                    pointRadius: 0,
                    fill: false
                }
            ]
        },
        options: mergeDefaults({
            scales: {
                y: { suggestedMax: 56 }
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
        tbody += `<tr><td><strong>${loc.name}</strong><br><small style="color:#6b7280">Min: ${loc.min_officers}</small></td>`;
        days.forEach(day => {
            const assigned = schedule[day]?.[currentShift]?.[loc.id] || [];
            const minReq = loc.min_officers;
            const isFilled = assigned.length >= minReq;
            
            if (assigned.length === 0 && minReq === 0) {
                tbody += '<td><span style="color:#9ca3af;font-size:0.75rem">—</span></td>';
            } else {
                const borderStyle = isFilled ? '' : 'border-left: 3px solid #dc2626;';
                tbody += `<td style="${borderStyle}"><div class="officer-cell">`;
                assigned.forEach(oid => {
                    const name = officerMap[oid]?.name?.split(' ')[0] || oid;
                    const initial = name.slice(0, 2).toUpperCase();
                    tbody += `
                        <span class="officer-tag" title="${officerMap[oid]?.name || oid}">
                            <span class="officer-avatar">${initial}</span>
                            <span>${name}</span>
                        </span>`;
                });
                if (assigned.length === 0 && minReq > 0) {
                    tbody += '<span style="color:#dc2626;font-size:0.72rem;font-weight:600">Kosong</span>';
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
            <td><span class="badge badge-neutral">${s.officer_id}</span></td>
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
                backgroundColor: ['#fbbf24', '#4f46e5', '#8b5cf6'],
                borderWidth: 2,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '70%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: '#4b5563', boxWidth: 10, usePointStyle: true }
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
                { label: 'Jam Kerja', data: hours, backgroundColor: '#3b82f6', borderRadius: 2 },
                { label: 'Rata-rata', data: Array(labels.length).fill(avg), type: 'line', borderColor: '#ea580c', borderWidth: 1.5, pointRadius: 0, fill: false }
            ]
        },
        options: mergeDefaults({
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { display: false } }
            }
        })
    });
}

// ─── TAB 4: ANALISIS CP ────────────────────────────────
function renderCPStats() {
    const stats = DATA.solver_stats || {};
    
    const items = [
        { label: 'Total Assignments', value: stats.assignments || 0, sub: 'Roster variables assigned', icon: '📌' },
        { label: 'Backtracks Counter', value: stats.backtracks || 0, sub: 'Dead-ends encountered', icon: '↩️' },
        { label: 'Constraint Checks', value: stats.constraint_checks || 0, sub: 'Rules validated', icon: '🔍' },
        { label: 'Domain Propagations', value: stats.propagations || 0, sub: 'Search space pruned', icon: '✂️' }
    ];
    
    const grid = document.getElementById('cpStatsGrid');
    grid.innerHTML = items.map(k => `
        <div class="kpi-card">
            <div class="kpi-info">
                <div class="kpi-label">${k.label}</div>
                <div class="kpi-value">${typeof k.value === 'number' ? k.value.toLocaleString() : k.value}</div>
                <div class="kpi-sub">${k.sub}</div>
            </div>
            <div class="kpi-icon">${k.icon}</div>
        </div>
    `).join('');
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
                label: 'Pengecekan',
                data: checks,
                backgroundColor: '#4f46e5',
                borderRadius: 4
            }]
        },
        options: mergeDefaults({
            indexAxis: 'y',
            plugins: { legend: { display: false } },
            scales: {
                y: { grid: { display: false } }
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
                label: 'Domain Dipangkas',
                data: pruned,
                backgroundColor: '#dc2626',
                borderRadius: 4
            }]
        },
        options: mergeDefaults({
            indexAxis: 'y',
            plugins: { legend: { display: false } },
            scales: {
                y: { grid: { display: false } }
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
                <td><span class="badge badge-neutral">C${info.num}</span></td>
                <td><strong style="text-transform: capitalize;">${key.replace(/_/g, ' ')}</strong></td>
                <td>${info.desc}</td>
                <td>${logEntry.checks.toLocaleString()}</td>
                <td>${logEntry.pruned.toLocaleString()}</td>
                <td><span class="constraint-status-badge ${isValid ? 'valid' : 'invalid'}">${isValid ? 'Valid' : 'Gagal'}</span></td>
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
            
            let statusText = 'Gagal';
            let statusClass = 'badge-danger';
            
            if (stats.is_valid && stats.coverage === 1.0) {
                statusText = 'Sukses';
                statusClass = 'badge-success';
            } else if (stats.coverage > 0) {
                statusText = 'Parsial';
                statusClass = 'badge-warning';
            }
            
            html += '<tr>';
            if (isFirst) {
                html += `<td rowspan="${methodsCount}" style="vertical-align: middle; font-weight: 700; background: #f9fafb; border-right: 1px solid var(--border);">${scenarioNames[scenKey]}</td>`;
                isFirst = false;
            }
            html += `
                <td><strong>${methodKey}</strong></td>
                <td>${timeVal}</td>
                <td>${backtracks}</td>
                <td>${checks}</td>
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
                { label: 'Optimized CP', data: [s1Times[0], s2Times[0], s3Times[0]], backgroundColor: '#06b6d4', borderRadius: 2 },
                { label: 'Simple Backtracking', data: [s1Times[1], s2Times[1], s3Times[1]], backgroundColor: '#ef4444', borderRadius: 2 },
                { label: 'Greedy', data: [s1Times[2], s2Times[2], s3Times[2]], backgroundColor: '#4f46e5', borderRadius: 2 }
            ]
        },
        options: mergeDefaults({
            scales: {
                x: { grid: { display: false } }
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
                    backgroundColor: '#06b6d4',
                    borderRadius: 2
                },
                {
                    label: 'Simple Backtracking',
                    data: [
                        (comparisons.scenario_1?.['Simple Backtracking']?.coverage || 0) * 100,
                        (comparisons.scenario_1?.['Simple Backtracking']?.fairness || 0) * 100
                    ],
                    backgroundColor: '#ef4444',
                    borderRadius: 2
                },
                {
                    label: 'Greedy',
                    data: [
                        (comparisons.scenario_1?.['Greedy']?.coverage || 0) * 100,
                        (comparisons.scenario_1?.['Greedy']?.fairness || 0) * 100
                    ],
                    backgroundColor: '#4f46e5',
                    borderRadius: 2
                }
            ]
        },
        options: mergeDefaults({
            scales: {
                x: { grid: { display: false } },
                y: { min: 0, max: 100, ticks: { callback: v => v + '%' } }
            }
        })
    });
}

// ─── START ──────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', loadData);
