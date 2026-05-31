/**
 * ═══════════════════════════════════════════════════════════
 *   DASHBOARD APP.JS
 *   Mall Security Scheduling — Constraint Programming
 * ═══════════════════════════════════════════════════════════
 */

// ─── GLOBALS ────────────────────────────────────────────
let DATA = null;
let currentShift = 'PAGI';
const charts = {};

// ─── DATA LOADING ───────────────────────────────────────
async function loadData() {
    try {
        const res = await fetch('../output/dashboard_data.json');
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        DATA = await res.json();
        initDashboard();
    } catch (err) {
        console.error('Error loading data:', err);
        document.getElementById('mainContent').innerHTML = `
            <div style="text-align:center;padding:4rem;color:#94a3b8;">
                <h2>⚠️ Data belum tersedia</h2>
                <p>Jalankan <code>python main.py</code> terlebih dahulu</p>
                <p style="margin-top:1rem;font-size:0.8rem;color:#64748b;">Error: ${err.message}</p>
            </div>`;
    }
}

// ─── INIT ───────────────────────────────────────────────
function initDashboard() {
    renderKPI();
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
    setupNavigation();
    setupShiftSelector();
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
        });
    });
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

// ─── TAB 1: RINGKASAN ──────────────────────────────────
function renderKPI() {
    const scores = DATA.scores || {};
    const meta = DATA.metadata || {};
    const stats = DATA.solver_stats || {};
    
    const kpis = [
        { label: 'Satpam', value: meta.num_officers || 0, sub: 'Total personel' },
        { label: 'Area Mall', value: meta.num_locations || 0, sub: '8 area dijaga' },
        { label: 'Coverage', value: `${((scores.coverage || 0) * 100).toFixed(0)}%`, sub: 'Slot terisi' },
        { label: 'Fairness', value: `${((scores.fairness || 0) * 100).toFixed(0)}%`, sub: 'Keadilan distribusi' },
        { label: 'Violations', value: scores.violations || 0, sub: scores.violations === 0 ? '✅ Semua valid' : '⚠️ Ada pelanggaran' },
        { label: 'Waktu Solve', value: `${stats.solve_time || 0}s`, sub: 'Constraint Programming' }
    ];
    
    const grid = document.getElementById('kpiGrid');
    grid.innerHTML = kpis.map(k => `
        <div class="kpi-card">
            <div class="kpi-label">${k.label}</div>
            <div class="kpi-value">${k.value}</div>
            <div class="kpi-sub">${k.sub}</div>
        </div>
    `).join('');
}

function renderConstraintStatus() {
    const validation = DATA.validation || {};
    const constraints = validation.constraints || {};
    
    const el = document.getElementById('constraintStatus');
    el.innerHTML = Object.entries(constraints).map(([key, info]) => `
        <div class="constraint-item">
            <span class="constraint-name">
                <span>${info.status}</span>
                <span>${info.name}</span>
            </span>
            <span class="constraint-status ${info.violations === 0 ? 'badge-success' : 'badge-danger'}" 
                  style="padding:0.2rem 0.5rem;border-radius:4px;background:${info.violations === 0 ? 'rgba(16,185,129,0.15)' : 'rgba(239,68,68,0.15)'};color:${info.violations === 0 ? '#10b981' : '#ef4444'}">
                ${info.violations === 0 ? 'Terpenuhi' : `${info.violations} pelanggaran`}
            </span>
        </div>
    `).join('');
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
                { label: 'Pagi', data: stats.map(s => s.shift_distribution?.PAGI || 0), backgroundColor: 'rgba(251, 191, 36, 0.7)', borderRadius: 4 },
                { label: 'Siang', data: stats.map(s => s.shift_distribution?.SIANG || 0), backgroundColor: 'rgba(99, 102, 241, 0.7)', borderRadius: 4 },
                { label: 'Malam', data: stats.map(s => s.shift_distribution?.MALAM || 0), backgroundColor: 'rgba(139, 92, 246, 0.7)', borderRadius: 4 }
            ]
        },
        options: {
            responsive: true,
            plugins: { legend: { labels: { color: '#94a3b8' } } },
            scales: {
                x: { stacked: true, ticks: { color: '#64748b', font: { size: 10 } }, grid: { color: 'rgba(99,102,241,0.05)' } },
                y: { stacked: true, ticks: { color: '#64748b' }, grid: { color: 'rgba(99,102,241,0.05)' } }
            }
        }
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
                { label: 'Jam Kerja', data: hours, backgroundColor: hours.map((h, i) => h > maxH[i] ? 'rgba(239,68,68,0.7)' : 'rgba(6,182,212,0.7)'), borderRadius: 4 },
                { label: 'Batas Max', data: maxH, type: 'line', borderColor: 'rgba(239,68,68,0.5)', borderDash: [5, 5], pointRadius: 0, fill: false }
            ]
        },
        options: {
            responsive: true,
            plugins: { legend: { labels: { color: '#94a3b8' } } },
            scales: {
                x: { ticks: { color: '#64748b', font: { size: 10 } }, grid: { color: 'rgba(99,102,241,0.05)' } },
                y: { ticks: { color: '#64748b' }, grid: { color: 'rgba(99,102,241,0.05)' }, suggestedMax: 56 }
            }
        }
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
                tbody += '<td><span style="color:#64748b;font-size:0.75rem">—</span></td>';
            } else {
                const cellColor = isFilled ? '' : 'border-left: 3px solid #ef4444;';
                tbody += `<td style="${cellColor}"><div class="officer-cell">`;
                assigned.forEach(oid => {
                    const name = officerMap[oid]?.name?.split(' ')[0] || oid;
                    tbody += `<span class="officer-tag">${name}</span>`;
                });
                if (assigned.length === 0 && minReq > 0) {
                    tbody += '<span style="color:#ef4444;font-size:0.72rem">kosong!</span>';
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
            <td>${s.name}</td>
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
                backgroundColor: ['rgba(251,191,36,0.8)', 'rgba(99,102,241,0.8)', 'rgba(139,92,246,0.8)'],
                borderWidth: 0,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: 'bottom', labels: { color: '#94a3b8', padding: 16 } }
            }
        }
    });
}

function renderHoursCompare() {
    const stats = DATA.officer_statistics || [];
    const labels = stats.map(s => s.name.split(' ')[0]);
    const hours = stats.map(s => s.total_hours);
    const avg = hours.reduce((a, b) => a + b, 0) / hours.length;
    
    const ctx = document.getElementById('chartHoursCompare');
    if (charts.hoursCompare) charts.hoursCompare.destroy();
    
    charts.hoursCompare = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                { label: 'Jam Kerja', data: hours, backgroundColor: 'rgba(6,182,212,0.6)', borderRadius: 4 },
                { label: 'Rata-rata', data: Array(labels.length).fill(avg), type: 'line', borderColor: '#f59e0b', borderDash: [5, 5], pointRadius: 0, fill: false }
            ]
        },
        options: {
            responsive: true,
            plugins: { legend: { labels: { color: '#94a3b8' } } },
            scales: {
                x: { ticks: { color: '#64748b', font: { size: 10 } }, grid: { display: false } },
                y: { ticks: { color: '#64748b' }, grid: { color: 'rgba(99,102,241,0.05)' } }
            }
        }
    });
}

// ─── TAB 4: ANALISIS CP ────────────────────────────────
function renderCPStats() {
    const stats = DATA.solver_stats || {};
    
    const items = [
        { label: 'Total Assignments', value: stats.assignments || 0, sub: 'Variabel di-assign' },
        { label: 'Backtracks', value: stats.backtracks || 0, sub: 'Mundur & coba lain' },
        { label: 'Constraint Checks', value: stats.constraint_checks || 0, sub: 'Forward checking' },
        { label: 'Propagations', value: stats.propagations || 0, sub: 'Domain pruning' }
    ];
    
    const grid = document.getElementById('cpStatsGrid');
    grid.innerHTML = items.map(k => `
        <div class="kpi-card">
            <div class="kpi-label">${k.label}</div>
            <div class="kpi-value">${typeof k.value === 'number' ? k.value.toLocaleString() : k.value}</div>
            <div class="kpi-sub">${k.sub}</div>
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
                label: 'Jumlah Checks',
                data: checks,
                backgroundColor: 'rgba(99,102,241,0.6)',
                borderRadius: 6
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                x: { ticks: { color: '#64748b' }, grid: { color: 'rgba(99,102,241,0.05)' } },
                y: { ticks: { color: '#94a3b8', font: { size: 11 } }, grid: { display: false } }
            }
        }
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
                backgroundColor: 'rgba(239,68,68,0.5)',
                borderRadius: 6
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                x: { ticks: { color: '#64748b' }, grid: { color: 'rgba(99,102,241,0.05)' } },
                y: { ticks: { color: '#94a3b8', font: { size: 11 } }, grid: { display: false } }
            }
        }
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
        return `
            <tr>
                <td>C${info.num}</td>
                <td><strong>${key.replace(/_/g, ' ')}</strong></td>
                <td>${info.desc}</td>
                <td>${logEntry.checks.toLocaleString()}</td>
                <td>${logEntry.pruned.toLocaleString()}</td>
                <td>${valEntry.status} ${valEntry.violations === 0 ? '' : `(${valEntry.violations})`}</td>
            </tr>
        `;
    }).join('');
}

// ─── START ──────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', loadData);
