/**
 * ═══════════════════════════════════════════════════════════
 *  DASHBOARD APP - Security Scheduling System
 *  Interactive visualization & analysis
 * ═══════════════════════════════════════════════════════════
 */

// ─── GLOBALS ───────────────────────────────────────────────
let DATA = null;
let CHARTS = {};
let CURRENT_TAB = 'ringkasan';
let CURRENT_SHIFT = 'PAGI';

// Chart.js global defaults
Chart.defaults.color = '#94a3b8';
Chart.defaults.borderColor = 'rgba(255,255,255,0.06)';
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.plugins.legend.labels.usePointStyle = true;
Chart.defaults.plugins.legend.labels.pointStyleWidth = 10;
Chart.defaults.plugins.legend.labels.padding = 16;

// Color palette
const COLORS = {
    purple: '#8b5cf6',
    blue: '#3b82f6',
    cyan: '#06b6d4',
    green: '#10b981',
    yellow: '#f59e0b',
    red: '#ef4444',
    pink: '#ec4899',
    indigo: '#6366f1',
    teal: '#14b8a6',
    orange: '#f97316',
    lime: '#84cc16',
    sky: '#38bdf8',
    rose: '#f43f5e',
    amber: '#fbbf24',
    emerald: '#34d399',
};

const PALETTE = [
    COLORS.purple, COLORS.blue, COLORS.cyan, COLORS.green,
    COLORS.yellow, COLORS.pink, COLORS.indigo, COLORS.teal,
    COLORS.orange, COLORS.lime, COLORS.sky, COLORS.rose,
    COLORS.amber, COLORS.emerald, COLORS.red
];

const RISK_COLORS = {
    high: COLORS.red,
    medium: COLORS.yellow,
    low: COLORS.green
};

const SHIFT_COLORS = {
    PAGI: COLORS.sky,
    SIANG: COLORS.yellow,
    MALAM: COLORS.purple
};

// ─── INITIALIZATION ────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initMobileMenu();
    loadData();
});

function initNavigation() {
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => {
            const tab = item.dataset.tab;
            switchTab(tab);
        });
    });
}

function initMobileMenu() {
    const toggle = document.getElementById('menu-toggle');
    const sidebar = document.getElementById('sidebar');
    toggle.addEventListener('click', () => {
        sidebar.classList.toggle('open');
    });
    // Close on nav click (mobile)
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => {
            sidebar.classList.remove('open');
        });
    });
}

function switchTab(tab) {
    CURRENT_TAB = tab;
    
    // Update nav
    document.querySelectorAll('.nav-item').forEach(el => {
        el.classList.toggle('active', el.dataset.tab === tab);
    });
    
    // Update header
    const titles = {
        ringkasan: ['Ringkasan', 'Dashboard Overview'],
        jadwal: ['Jadwal Mingguan', 'Weekly Schedule'],
        petugas: ['Statistik Petugas', 'Officer Statistics'],
        kerawanan: ['Peta Kerawanan', 'Risk Heatmap'],
        genetika: ['Analisis GA', 'Genetic Algorithm Analysis'],
        ml: ['Evaluasi ML', 'Machine Learning Evaluation']
    };
    document.getElementById('page-title-text').textContent = titles[tab][0];
    document.getElementById('page-subtitle').textContent = titles[tab][1];
    
    // Show tab content
    document.querySelectorAll('.tab-content').forEach(el => {
        el.classList.toggle('active', el.id === `tab-${tab}`);
    });
    
    // Render charts for active tab (deferred)
    setTimeout(() => renderTabCharts(tab), 50);
}

// ─── DATA LOADING ──────────────────────────────────────────
async function loadData() {
    try {
        const response = await fetch('../output/dashboard_data.json');
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        DATA = await response.json();
        
        document.getElementById('sidebar-status').textContent = 'Data Loaded';
        document.getElementById('loading-state').style.display = 'none';
        
        buildAllTabs();
        switchTab('ringkasan');
        
    } catch (err) {
        console.error('Error loading data:', err);
        document.getElementById('loading-state').innerHTML = `
            <div style="text-align:center; color: var(--text-secondary);">
                <div style="font-size: 3rem; margin-bottom: 16px;">⚠️</div>
                <h3 style="margin-bottom: 8px; color: var(--text-primary);">Data Tidak Ditemukan</h3>
                <p>Pastikan Anda sudah menjalankan <code style="background:rgba(139,92,246,0.15);padding:2px 8px;border-radius:4px;color:#c4b5fd;">python main.py</code></p>
                <p style="margin-top: 8px; font-size: 0.8rem; color: var(--text-muted);">
                    File yang dibutuhkan: <code>output/dashboard_data.json</code>
                </p>
                <p style="margin-top: 4px; font-size: 0.75rem; color: var(--text-muted);">
                    Error: ${err.message}
                </p>
            </div>
        `;
    }
}

// ─── BUILD ALL TABS ────────────────────────────────────────
function buildAllTabs() {
    const area = document.getElementById('content-area');
    area.innerHTML = `
        <div id="tab-ringkasan" class="tab-content">${buildRingkasanTab()}</div>
        <div id="tab-jadwal" class="tab-content">${buildJadwalTab()}</div>
        <div id="tab-petugas" class="tab-content">${buildPetugasTab()}</div>
        <div id="tab-kerawanan" class="tab-content">${buildKerawananTab()}</div>
        <div id="tab-genetika" class="tab-content">${buildGenetikaTab()}</div>
        <div id="tab-ml" class="tab-content">${buildMLTab()}</div>
    `;
    
    // Bind shift buttons after DOM is built
    setTimeout(() => {
        document.querySelectorAll('.shift-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                CURRENT_SHIFT = btn.dataset.shift;
                document.querySelectorAll('.shift-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                updateScheduleTable();
            });
        });
    }, 0);
}

// ─── TAB: RINGKASAN ───────────────────────────────────────
function buildRingkasanTab() {
    const stats = DATA.officer_statistics || [];
    const fitness = DATA.fitness || {};
    const bd = fitness.breakdown || {};
    const ml = DATA.ml_evaluation || {};
    const cs = DATA.constraint_summary || {};
    
    const totalShifts = stats.reduce((s, o) => s + o.total_shifts, 0);
    const avgHours = stats.length ? (stats.reduce((s, o) => s + o.total_hours, 0) / stats.length).toFixed(0) : 0;
    
    return `
        <div class="kpi-grid">
            <div class="kpi-card animate-in">
                <span class="kpi-icon">📅</span>
                <div class="kpi-value">${totalShifts}</div>
                <div class="kpi-label">Total Shift Terjadwal</div>
            </div>
            <div class="kpi-card animate-in">
                <span class="kpi-icon">✅</span>
                <div class="kpi-value">${((bd.coverage || 0) * 100).toFixed(0)}%</div>
                <div class="kpi-label">Coverage Rate</div>
            </div>
            <div class="kpi-card animate-in">
                <span class="kpi-icon">⚖️</span>
                <div class="kpi-value">${((bd.fairness || 0) * 100).toFixed(0)}%</div>
                <div class="kpi-label">Fairness Index</div>
            </div>
            <div class="kpi-card animate-in">
                <span class="kpi-icon">🧬</span>
                <div class="kpi-value">${(fitness.best_fitness || 0).toFixed(3)}</div>
                <div class="kpi-label">Best Fitness (GA)</div>
            </div>
            <div class="kpi-card animate-in">
                <span class="kpi-icon">🤖</span>
                <div class="kpi-value">${((ml.accuracy || 0) * 100).toFixed(1)}%</div>
                <div class="kpi-label">ML Accuracy</div>
            </div>
            <div class="kpi-card animate-in">
                <span class="kpi-icon">🔒</span>
                <div class="kpi-value">${cs.total_violations || 0}</div>
                <div class="kpi-label">Constraint Violations</div>
            </div>
        </div>

        <div class="grid-2">
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">🎯 Fitness Breakdown</span>
                </div>
                <div class="fitness-bars">
                    ${buildFitnessBar('Fairness', bd.fairness, COLORS.purple)}
                    ${buildFitnessBar('Fatigue', bd.fatigue, COLORS.blue)}
                    ${buildFitnessBar('Coverage', bd.coverage, COLORS.green)}
                    ${buildFitnessBar('Risk Align', bd.risk_alignment, COLORS.cyan)}
                </div>
            </div>
            
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">🔐 Status Constraint</span>
                    <span class="card-badge ${cs.is_valid ? 'badge-success' : 'badge-danger'}">
                        ${cs.is_valid ? 'VALID' : 'VIOLATED'}
                    </span>
                </div>
                <div class="constraint-list">
                    ${buildConstraintList(cs.constraints || {})}
                </div>
            </div>
        </div>

        <div class="grid-2">
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">📊 Distribusi Shift per Petugas</span>
                </div>
                <div class="chart-container"><canvas id="chart-shift-dist"></canvas></div>
            </div>
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">⏱️ Jam Kerja per Petugas</span>
                </div>
                <div class="chart-container"><canvas id="chart-hours"></canvas></div>
            </div>
        </div>
    `;
}

function buildFitnessBar(label, value, color) {
    const v = value || 0;
    return `
        <div class="fitness-bar-item">
            <span class="fitness-bar-label">${label}</span>
            <div class="fitness-bar-track">
                <div class="fitness-bar-fill" style="width:${v*100}%;background:${color}"></div>
            </div>
            <span class="fitness-bar-value">${(v*100).toFixed(1)}%</span>
        </div>
    `;
}

function buildConstraintList(constraints) {
    let html = '';
    for (const [key, info] of Object.entries(constraints)) {
        const ok = info.violations === 0;
        html += `
            <div class="constraint-item">
                <span class="constraint-status">${ok ? '✅' : '❌'}</span>
                <span class="constraint-name">${info.name}</span>
                <span class="constraint-count ${ok ? 'badge-success' : 'badge-danger'}" 
                      style="font-size:0.72rem;padding:2px 10px;border-radius:10px;">
                    ${info.violations}
                </span>
            </div>
        `;
    }
    return html;
}

// ─── TAB: JADWAL ──────────────────────────────────────────
function buildJadwalTab() {
    return `
        <div class="schedule-controls">
            <button class="shift-btn active" data-shift="PAGI">🌅 Shift Pagi (06-14)</button>
            <button class="shift-btn" data-shift="SIANG">☀️ Shift Siang (14-22)</button>
            <button class="shift-btn" data-shift="MALAM">🌙 Shift Malam (22-06)</button>
        </div>
        <div class="card">
            <div class="card-header">
                <span class="card-title">📅 Jadwal Mingguan</span>
                <span class="card-badge badge-info" id="shift-badge">SHIFT PAGI</span>
            </div>
            <div style="overflow-x:auto;" id="schedule-table-container">
                ${buildScheduleTableHTML()}
            </div>
        </div>
    `;
}

function buildScheduleTableHTML() {
    const schedule = DATA.schedule || {};
    const days = DATA.shift_config?.days || [];
    const locations = DATA.locations || [];
    const riskPred = DATA.risk_predictions || {};
    const officerMap = {};
    (DATA.officers || []).forEach(o => { officerMap[o.id] = o; });
    
    let html = '<table class="schedule-table"><thead><tr>';
    html += '<th>Lokasi</th>';
    days.forEach(d => { html += `<th>${d}</th>`; });
    html += '</tr></thead><tbody>';
    
    locations.forEach(loc => {
        html += `<tr data-loc="${loc.id}">`;
        html += `<td><strong>${loc.name}</strong><br><span style="color:var(--text-muted);font-size:0.7rem">${loc.type} · Min ${loc.min_officers}</span></td>`;
        
        days.forEach(day => {
            const officers = schedule[day]?.[CURRENT_SHIFT]?.[loc.id] || [];
            const risk = riskPred[day]?.[CURRENT_SHIFT]?.[loc.id]?.risk_level || 'low';
            
            html += '<td>';
            html += `<span class="risk-indicator risk-${risk}"><span class="risk-dot ${risk}"></span>${risk}</span><br>`;
            officers.forEach(oid => {
                const name = officerMap[oid]?.name || oid;
                const shortName = name.split(' ')[0];
                html += `<span class="officer-tag">${shortName}</span>`;
            });
            if (officers.length === 0) {
                html += '<span style="color:var(--text-muted);font-size:0.72rem">-</span>';
            }
            html += '</td>';
        });
        html += '</tr>';
    });
    
    html += '</tbody></table>';
    return html;
}

function updateScheduleTable() {
    const container = document.getElementById('schedule-table-container');
    if (container) {
        container.innerHTML = buildScheduleTableHTML();
    }
    const badge = document.getElementById('shift-badge');
    if (badge) {
        badge.textContent = `SHIFT ${CURRENT_SHIFT}`;
    }
}

// ─── TAB: PETUGAS ──────────────────────────────────────────
function buildPetugasTab() {
    const stats = DATA.officer_statistics || [];
    
    let rows = '';
    stats.forEach((ofc, idx) => {
        const initials = ofc.name.split(' ').map(w => w[0]).join('').substring(0, 2);
        const hoursPercent = Math.min(100, (ofc.total_hours / ofc.max_hours) * 100);
        const skills = ofc.skills.map(s => `<span class="skill-tag">${s}</span>`).join('');
        
        rows += `
            <div class="officer-row animate-in">
                <div class="officer-avatar">${initials}</div>
                <div>
                    <div class="officer-name">${ofc.name}</div>
                    <div class="officer-meta">${ofc.officer_id} · ${skills}</div>
                </div>
                <div>
                    <div>${ofc.total_shifts} shift</div>
                    <div class="officer-meta">${ofc.total_hours}/${ofc.max_hours} jam</div>
                    <div class="progress-bar"><div class="progress-fill" style="width:${hoursPercent}%"></div></div>
                </div>
                <div>
                    <div>🌅 ${ofc.shift_distribution.PAGI}</div>
                    <div>☀️ ${ofc.shift_distribution.SIANG}</div>
                    <div>🌙 ${ofc.shift_distribution.MALAM}</div>
                </div>
                <div>
                    <div>${ofc.working_days} hari kerja</div>
                    <div class="officer-meta">${ofc.days_off} hari libur</div>
                </div>
            </div>
        `;
    });
    
    return `
        <div class="grid-2">
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">📊 Distribusi Shift per Tipe</span>
                </div>
                <div class="chart-container"><canvas id="chart-shift-type"></canvas></div>
            </div>
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">🏆 Performa Petugas</span>
                </div>
                <div class="chart-container"><canvas id="chart-performance"></canvas></div>
            </div>
        </div>
        
        <div class="card animate-in">
            <div class="card-header">
                <span class="card-title">👮 Detail Petugas</span>
                <span class="card-badge badge-info">${stats.length} Petugas</span>
            </div>
            <div class="officer-list">${rows}</div>
        </div>
    `;
}

// ─── TAB: KERAWANAN ────────────────────────────────────────
function buildKerawananTab() {
    const riskPred = DATA.risk_predictions || {};
    const locations = DATA.locations || [];
    const days = DATA.shift_config?.days || [];
    const shifts = ['PAGI', 'SIANG', 'MALAM'];
    
    let heatmapHTML = '';
    shifts.forEach(shift => {
        const shiftIcon = shift === 'PAGI' ? '🌅' : shift === 'SIANG' ? '☀️' : '🌙';
        heatmapHTML += `
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">${shiftIcon} Shift ${shift}</span>
                </div>
                <div style="overflow-x:auto;">
                    <table class="schedule-table">
                        <thead><tr><th>Lokasi</th>${days.map(d => `<th>${d.substring(0,3)}</th>`).join('')}</tr></thead>
                        <tbody>
        `;
        
        locations.forEach(loc => {
            heatmapHTML += `<tr><td><strong>${loc.name}</strong></td>`;
            days.forEach(day => {
                const pred = riskPred[day]?.[shift]?.[loc.id] || {};
                const risk = pred.risk_level || 'low';
                const cls = risk === 'high' ? 'risk-h' : risk === 'medium' ? 'risk-m' : 'risk-l';
                const probs = pred.probabilities || {};
                const maxProb = Math.max(...Object.values(probs).map(Number), 0);
                heatmapHTML += `<td><div class="heatmap-cell ${cls}" title="${risk}: ${(maxProb*100).toFixed(0)}%">${risk.toUpperCase()}<br><span style="font-size:0.65rem;opacity:0.7">${(maxProb*100).toFixed(0)}%</span></div></td>`;
            });
            heatmapHTML += '</tr>';
        });
        
        heatmapHTML += '</tbody></table></div></div>';
    });
    
    return `
        <div class="grid-2">
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">🗺️ Distribusi Risiko per Lokasi</span>
                </div>
                <div class="chart-container"><canvas id="chart-risk-loc"></canvas></div>
            </div>
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">⏰ Distribusi Risiko per Shift</span>
                </div>
                <div class="chart-container"><canvas id="chart-risk-shift"></canvas></div>
            </div>
        </div>
        ${heatmapHTML}
    `;
}

// ─── TAB: GENETIKA ─────────────────────────────────────────
function buildGenetikaTab() {
    const params = DATA.metadata?.ga_params || {};
    const fitness = DATA.fitness || {};
    const bd = fitness.breakdown || {};
    
    return `
        <div class="kpi-grid">
            <div class="kpi-card animate-in">
                <span class="kpi-icon">🏆</span>
                <div class="kpi-value">${(fitness.best_fitness || 0).toFixed(4)}</div>
                <div class="kpi-label">Best Fitness</div>
            </div>
            <div class="kpi-card animate-in">
                <span class="kpi-icon">🔄</span>
                <div class="kpi-value">${params.generations || 0}</div>
                <div class="kpi-label">Generasi</div>
            </div>
            <div class="kpi-card animate-in">
                <span class="kpi-icon">👥</span>
                <div class="kpi-value">${params.population_size || 0}</div>
                <div class="kpi-label">Populasi</div>
            </div>
            <div class="kpi-card animate-in">
                <span class="kpi-icon">⚠️</span>
                <div class="kpi-value">${bd.violations || 0}</div>
                <div class="kpi-label">Violations</div>
            </div>
        </div>

        <div class="grid-full">
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">📈 Convergence Chart</span>
                    <span class="card-badge badge-info">FITNESS vs GENERATION</span>
                </div>
                <div class="chart-container chart-container-lg"><canvas id="chart-convergence"></canvas></div>
            </div>
        </div>

        <div class="grid-2">
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">🎯 Fitness Breakdown</span>
                </div>
                <div class="chart-container"><canvas id="chart-fitness-radar"></canvas></div>
            </div>
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">⚙️ Parameter GA</span>
                </div>
                <div class="param-grid">
                    <div class="param-item"><span class="param-label">Population</span><span class="param-value">${params.population_size || '-'}</span></div>
                    <div class="param-item"><span class="param-label">Generations</span><span class="param-value">${params.generations || '-'}</span></div>
                    <div class="param-item"><span class="param-label">Crossover Rate</span><span class="param-value">${params.crossover_rate || '-'}</span></div>
                    <div class="param-item"><span class="param-label">Mutation Rate</span><span class="param-value">${params.mutation_rate || '-'}</span></div>
                    <div class="param-item"><span class="param-label">Tournament Size</span><span class="param-value">${params.tournament_size || '-'}</span></div>
                    <div class="param-item"><span class="param-label">Elitism Rate</span><span class="param-value">${params.elitism_rate || '-'}</span></div>
                </div>
                <div style="margin-top:16px;">
                    <div class="section-title">Fitness Weights</div>
                    <div class="param-grid">
                        ${Object.entries(params.fitness_weights || {}).map(([k,v]) => `
                            <div class="param-item"><span class="param-label">${k}</span><span class="param-value">${v}</span></div>
                        `).join('')}
                    </div>
                </div>
            </div>
        </div>
    `;
}

// ─── TAB: ML ───────────────────────────────────────────────
function buildMLTab() {
    const ml = DATA.ml_evaluation || {};
    const cm = ml.confusion_matrix || [];
    const fi = ml.feature_importance || [];
    const tn = ml.target_names || ['high', 'low', 'medium'];
    
    // Build confusion matrix table
    let cmHTML = '<table class="cm-table"><thead><tr><th></th>';
    tn.forEach(name => { cmHTML += `<th>Pred: ${name}</th>`; });
    cmHTML += '</tr></thead><tbody>';
    
    cm.forEach((row, i) => {
        cmHTML += `<tr><th>Actual: ${tn[i]}</th>`;
        const maxVal = Math.max(...row);
        row.forEach((val, j) => {
            const intensity = maxVal > 0 ? val / maxVal : 0;
            const color = i === j 
                ? `rgba(16,185,129,${0.15 + intensity * 0.45})`
                : `rgba(239,68,68,${intensity * 0.3})`;
            cmHTML += `<td style="background:${color}">${val}</td>`;
        });
        cmHTML += '</tr>';
    });
    cmHTML += '</tbody></table>';
    
    return `
        <div class="metrics-grid animate-in">
            <div class="metric-item">
                <div class="metric-value">${((ml.accuracy || 0) * 100).toFixed(1)}%</div>
                <div class="metric-label">Accuracy</div>
            </div>
            <div class="metric-item">
                <div class="metric-value">${((ml.cv_mean || 0) * 100).toFixed(1)}%</div>
                <div class="metric-label">CV Mean (5-Fold)</div>
            </div>
            <div class="metric-item">
                <div class="metric-value">±${((ml.cv_std || 0) * 100).toFixed(2)}%</div>
                <div class="metric-label">CV Std Dev</div>
            </div>
            <div class="metric-item">
                <div class="metric-value">${ml.n_estimators || 100}</div>
                <div class="metric-label">N Estimators</div>
            </div>
            <div class="metric-item">
                <div class="metric-value">${ml.train_size || '-'}</div>
                <div class="metric-label">Train Size</div>
            </div>
            <div class="metric-item">
                <div class="metric-value">${ml.test_size || '-'}</div>
                <div class="metric-label">Test Size</div>
            </div>
        </div>

        <div class="grid-2">
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">📊 Feature Importance</span>
                </div>
                <div class="chart-container chart-container-lg"><canvas id="chart-feature-imp"></canvas></div>
            </div>
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">🔢 Confusion Matrix</span>
                </div>
                ${cmHTML}
                <div style="margin-top:16px;">
                    <div class="section-title">Per-Class Metrics</div>
                    <div class="metrics-grid">
                        ${tn.map(name => {
                            const cls = ml.classification_report?.[name] || {};
                            return `
                                <div class="metric-item">
                                    <div class="metric-value" style="font-size:1.2rem;">${((cls.precision || 0) * 100).toFixed(0)}%</div>
                                    <div class="metric-label">${name}<br>Precision</div>
                                </div>
                            `;
                        }).join('')}
                    </div>
                </div>
            </div>
        </div>

        <div class="grid-full">
            <div class="card animate-in">
                <div class="card-header">
                    <span class="card-title">📈 Cross-Validation Scores</span>
                </div>
                <div class="chart-container chart-container-sm"><canvas id="chart-cv"></canvas></div>
            </div>
        </div>
    `;
}

// ─── CHART RENDERING ───────────────────────────────────────
function renderTabCharts(tab) {
    // Destroy existing charts
    Object.values(CHARTS).forEach(c => { if (c) c.destroy(); });
    CHARTS = {};
    
    switch (tab) {
        case 'ringkasan': renderRingkasanCharts(); break;
        case 'petugas': renderPetugasCharts(); break;
        case 'kerawanan': renderKerawananCharts(); break;
        case 'genetika': renderGenetikaCharts(); break;
        case 'ml': renderMLCharts(); break;
    }
}

function renderRingkasanCharts() {
    const stats = DATA.officer_statistics || [];
    
    // Shift distribution per officer
    const ctx1 = document.getElementById('chart-shift-dist');
    if (ctx1) {
        CHARTS.shiftDist = new Chart(ctx1, {
            type: 'bar',
            data: {
                labels: stats.map(o => o.name.split(' ')[0]),
                datasets: [
                    {
                        label: 'Pagi',
                        data: stats.map(o => o.shift_distribution.PAGI),
                        backgroundColor: SHIFT_COLORS.PAGI + '99',
                        borderColor: SHIFT_COLORS.PAGI,
                        borderWidth: 1,
                        borderRadius: 4,
                    },
                    {
                        label: 'Siang',
                        data: stats.map(o => o.shift_distribution.SIANG),
                        backgroundColor: SHIFT_COLORS.SIANG + '99',
                        borderColor: SHIFT_COLORS.SIANG,
                        borderWidth: 1,
                        borderRadius: 4,
                    },
                    {
                        label: 'Malam',
                        data: stats.map(o => o.shift_distribution.MALAM),
                        backgroundColor: SHIFT_COLORS.MALAM + '99',
                        borderColor: SHIFT_COLORS.MALAM,
                        borderWidth: 1,
                        borderRadius: 4,
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: { stacked: true },
                    y: { stacked: true, beginAtZero: true, title: { display: true, text: 'Jumlah Shift' } }
                },
                plugins: {
                    legend: { position: 'top' }
                }
            }
        });
    }
    
    // Hours per officer
    const ctx2 = document.getElementById('chart-hours');
    if (ctx2) {
        CHARTS.hours = new Chart(ctx2, {
            type: 'bar',
            data: {
                labels: stats.map(o => o.name.split(' ')[0]),
                datasets: [{
                    label: 'Jam Kerja',
                    data: stats.map(o => o.total_hours),
                    backgroundColor: stats.map((o, i) => {
                        const ratio = o.total_hours / o.max_hours;
                        if (ratio > 0.9) return COLORS.red + '99';
                        if (ratio > 0.7) return COLORS.yellow + '99';
                        return COLORS.green + '99';
                    }),
                    borderColor: stats.map((o) => {
                        const ratio = o.total_hours / o.max_hours;
                        if (ratio > 0.9) return COLORS.red;
                        if (ratio > 0.7) return COLORS.yellow;
                        return COLORS.green;
                    }),
                    borderWidth: 1,
                    borderRadius: 4,
                }, {
                    label: 'Maks Jam',
                    data: stats.map(o => o.max_hours),
                    type: 'line',
                    borderColor: COLORS.red,
                    borderDash: [5, 5],
                    pointRadius: 3,
                    pointBackgroundColor: COLORS.red,
                    fill: false,
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { beginAtZero: true, title: { display: true, text: 'Jam' } }
                }
            }
        });
    }
}

function renderPetugasCharts() {
    const stats = DATA.officer_statistics || [];
    
    // Shift type distribution (doughnut)
    const totalPagi = stats.reduce((s, o) => s + o.shift_distribution.PAGI, 0);
    const totalSiang = stats.reduce((s, o) => s + o.shift_distribution.SIANG, 0);
    const totalMalam = stats.reduce((s, o) => s + o.shift_distribution.MALAM, 0);
    
    const ctx1 = document.getElementById('chart-shift-type');
    if (ctx1) {
        CHARTS.shiftType = new Chart(ctx1, {
            type: 'doughnut',
            data: {
                labels: ['Pagi', 'Siang', 'Malam'],
                datasets: [{
                    data: [totalPagi, totalSiang, totalMalam],
                    backgroundColor: [SHIFT_COLORS.PAGI + 'cc', SHIFT_COLORS.SIANG + 'cc', SHIFT_COLORS.MALAM + 'cc'],
                    borderColor: [SHIFT_COLORS.PAGI, SHIFT_COLORS.SIANG, SHIFT_COLORS.MALAM],
                    borderWidth: 2,
                    hoverOffset: 8,
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '65%',
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
    }
    
    // Performance radar
    const ctx2 = document.getElementById('chart-performance');
    if (ctx2) {
        const topOfficers = [...stats].sort((a, b) => b.performance_score - a.performance_score).slice(0, 8);
        CHARTS.performance = new Chart(ctx2, {
            type: 'radar',
            data: {
                labels: ['Performa', 'Total Shift', 'Fairness', 'Hari Kerja', 'Skills'],
                datasets: topOfficers.slice(0, 4).map((ofc, i) => ({
                    label: ofc.name.split(' ')[0],
                    data: [
                        ofc.performance_score * 10,
                        ofc.total_shifts,
                        (ofc.total_hours / ofc.max_hours) * 10,
                        ofc.working_days,
                        ofc.skills.length * 2.5,
                    ],
                    borderColor: PALETTE[i],
                    backgroundColor: PALETTE[i] + '20',
                    borderWidth: 2,
                    pointRadius: 3,
                    pointBackgroundColor: PALETTE[i],
                }))
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    r: {
                        beginAtZero: true,
                        grid: { color: 'rgba(255,255,255,0.06)' },
                        angleLines: { color: 'rgba(255,255,255,0.06)' },
                    }
                },
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
    }
}

function renderKerawananCharts() {
    const riskPred = DATA.risk_predictions || {};
    const locations = DATA.locations || [];
    const days = DATA.shift_config?.days || [];
    const shifts = ['PAGI', 'SIANG', 'MALAM'];
    
    // Risk distribution per location
    const locRiskData = {};
    locations.forEach(loc => {
        locRiskData[loc.name] = { high: 0, medium: 0, low: 0 };
    });
    
    const shiftRiskData = { PAGI: { high: 0, medium: 0, low: 0 }, SIANG: { high: 0, medium: 0, low: 0 }, MALAM: { high: 0, medium: 0, low: 0 } };
    
    days.forEach(day => {
        shifts.forEach(shift => {
            locations.forEach(loc => {
                const risk = riskPred[day]?.[shift]?.[loc.id]?.risk_level || 'low';
                locRiskData[loc.name][risk]++;
                shiftRiskData[shift][risk]++;
            });
        });
    });
    
    const ctx1 = document.getElementById('chart-risk-loc');
    if (ctx1) {
        CHARTS.riskLoc = new Chart(ctx1, {
            type: 'bar',
            data: {
                labels: Object.keys(locRiskData).map(n => n.length > 15 ? n.substring(0, 15) + '...' : n),
                datasets: [
                    { label: 'High', data: Object.values(locRiskData).map(v => v.high), backgroundColor: COLORS.red + '99', borderColor: COLORS.red, borderWidth: 1, borderRadius: 4 },
                    { label: 'Medium', data: Object.values(locRiskData).map(v => v.medium), backgroundColor: COLORS.yellow + '99', borderColor: COLORS.yellow, borderWidth: 1, borderRadius: 4 },
                    { label: 'Low', data: Object.values(locRiskData).map(v => v.low), backgroundColor: COLORS.green + '99', borderColor: COLORS.green, borderWidth: 1, borderRadius: 4 },
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                scales: { x: { stacked: true }, y: { stacked: true } },
                plugins: { legend: { position: 'top' } }
            }
        });
    }
    
    const ctx2 = document.getElementById('chart-risk-shift');
    if (ctx2) {
        CHARTS.riskShift = new Chart(ctx2, {
            type: 'polarArea',
            data: {
                labels: ['Pagi-High', 'Pagi-Med', 'Pagi-Low', 'Siang-High', 'Siang-Med', 'Siang-Low', 'Malam-High', 'Malam-Med', 'Malam-Low'],
                datasets: [{
                    data: [
                        shiftRiskData.PAGI.high, shiftRiskData.PAGI.medium, shiftRiskData.PAGI.low,
                        shiftRiskData.SIANG.high, shiftRiskData.SIANG.medium, shiftRiskData.SIANG.low,
                        shiftRiskData.MALAM.high, shiftRiskData.MALAM.medium, shiftRiskData.MALAM.low,
                    ],
                    backgroundColor: [
                        COLORS.red + '80', COLORS.yellow + '80', COLORS.green + '80',
                        COLORS.rose + '80', COLORS.amber + '80', COLORS.emerald + '80',
                        COLORS.pink + '80', COLORS.orange + '80', COLORS.teal + '80',
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { position: 'right', labels: { font: { size: 10 } } } }
            }
        });
    }
}

function renderGenetikaCharts() {
    const conv = DATA.ga_convergence || [];
    const fitness = DATA.fitness || {};
    const bd = fitness.breakdown || {};
    
    // Convergence chart
    const ctx1 = document.getElementById('chart-convergence');
    if (ctx1 && conv.length > 0) {
        CHARTS.convergence = new Chart(ctx1, {
            type: 'line',
            data: {
                labels: conv.map(c => c.generation),
                datasets: [
                    {
                        label: 'Best Fitness',
                        data: conv.map(c => c.best_fitness),
                        borderColor: COLORS.green,
                        backgroundColor: COLORS.green + '15',
                        borderWidth: 2,
                        fill: true,
                        tension: 0.3,
                        pointRadius: 0,
                        pointHitRadius: 8,
                    },
                    {
                        label: 'Average Fitness',
                        data: conv.map(c => c.avg_fitness),
                        borderColor: COLORS.blue,
                        backgroundColor: COLORS.blue + '10',
                        borderWidth: 2,
                        fill: true,
                        tension: 0.3,
                        pointRadius: 0,
                        pointHitRadius: 8,
                    },
                    {
                        label: 'Worst Fitness',
                        data: conv.map(c => c.worst_fitness),
                        borderColor: COLORS.red + '80',
                        borderWidth: 1,
                        borderDash: [4, 4],
                        fill: false,
                        tension: 0.3,
                        pointRadius: 0,
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: { mode: 'index', intersect: false },
                scales: {
                    x: { title: { display: true, text: 'Generasi' } },
                    y: { title: { display: true, text: 'Fitness' }, beginAtZero: true }
                },
                plugins: {
                    legend: { position: 'top' },
                    tooltip: { mode: 'index', intersect: false }
                }
            }
        });
    }
    
    // Fitness radar
    const ctx2 = document.getElementById('chart-fitness-radar');
    if (ctx2) {
        CHARTS.fitnessRadar = new Chart(ctx2, {
            type: 'radar',
            data: {
                labels: ['Fairness', 'Fatigue', 'Coverage', 'Risk Alignment'],
                datasets: [{
                    label: 'Score',
                    data: [bd.fairness || 0, bd.fatigue || 0, bd.coverage || 0, bd.risk_alignment || 0],
                    borderColor: COLORS.purple,
                    backgroundColor: COLORS.purple + '30',
                    borderWidth: 2,
                    pointRadius: 5,
                    pointBackgroundColor: COLORS.purple,
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    r: {
                        beginAtZero: true,
                        max: 1,
                        ticks: { stepSize: 0.2 },
                        grid: { color: 'rgba(255,255,255,0.06)' },
                        angleLines: { color: 'rgba(255,255,255,0.06)' },
                    }
                },
                plugins: { legend: { display: false } }
            }
        });
    }
}

function renderMLCharts() {
    const ml = DATA.ml_evaluation || {};
    const fi = ml.feature_importance || [];
    
    // Feature importance
    const ctx1 = document.getElementById('chart-feature-imp');
    if (ctx1 && fi.length > 0) {
        CHARTS.featureImp = new Chart(ctx1, {
            type: 'bar',
            data: {
                labels: fi.map(f => f.feature.replace(/_/g, ' ')),
                datasets: [{
                    label: 'Importance',
                    data: fi.map(f => f.importance),
                    backgroundColor: fi.map((_, i) => PALETTE[i % PALETTE.length] + '99'),
                    borderColor: fi.map((_, i) => PALETTE[i % PALETTE.length]),
                    borderWidth: 1,
                    borderRadius: 4,
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                scales: {
                    x: { beginAtZero: true, title: { display: true, text: 'Importance' } }
                },
                plugins: { legend: { display: false } }
            }
        });
    }
    
    // CV Scores
    const ctx2 = document.getElementById('chart-cv');
    if (ctx2 && ml.cv_scores) {
        CHARTS.cv = new Chart(ctx2, {
            type: 'bar',
            data: {
                labels: ml.cv_scores.map((_, i) => `Fold ${i + 1}`),
                datasets: [{
                    label: 'Accuracy',
                    data: ml.cv_scores,
                    backgroundColor: ml.cv_scores.map(s => s >= ml.cv_mean ? COLORS.green + '99' : COLORS.yellow + '99'),
                    borderColor: ml.cv_scores.map(s => s >= ml.cv_mean ? COLORS.green : COLORS.yellow),
                    borderWidth: 1,
                    borderRadius: 6,
                }, {
                    label: 'Mean',
                    data: ml.cv_scores.map(() => ml.cv_mean),
                    type: 'line',
                    borderColor: COLORS.purple,
                    borderDash: [5, 5],
                    pointRadius: 0,
                    borderWidth: 2,
                    fill: false,
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { min: Math.min(...ml.cv_scores) - 0.05, max: 1, title: { display: true, text: 'Accuracy' } }
                },
                plugins: { legend: { position: 'top' } }
            }
        });
    }
}
