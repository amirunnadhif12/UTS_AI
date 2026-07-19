"""
=============================================================
  MAIN PIPELINE - Orchestrator
  Sistem Penjadwalan Satpam Mall Otomatis
=============================================================
Pipeline utama yang menjalankan semua komponen:
  1. Generate Data Satpam & Area Mall
  2. Jalankan Constraint Programming Solver
  3. Validasi jadwal terhadap 8 constraint
  4. Export hasil untuk Dashboard
=============================================================
"""

import os
import sys
import json
import time

sys.stdout.reconfigure(encoding='utf-8')

# Import modul
from generate_data import main as generate_data
from cp_solver import CPSolver


def print_banner():
    """Print banner aplikasi."""
    print()
    print("=" * 60)
    print("║                                                        ║")
    print("║   SISTEM PENJADWALAN SATPAM MALL OTOMATIS              ║")
    print("║   Mall Security Scheduling System                      ║")
    print("║                                                        ║")
    print("║   Metode: Constraint Programming                       ║")
    print("║   (Backtracking + Forward Checking + MRV)              ║")
    print("║                                                        ║")
    print("=" * 60)
    print()


def run_solver_metrics(solver_class, officers, locations, shift_config, method_name):
    """Membantu menjalankan solver dan mengembalikan metrik evaluasi."""
    solver = solver_class(officers, locations, shift_config)
    
    if method_name == 'Optimized CP':
        schedule, stats, log = solver.solve_optimized()
    elif method_name == 'Simple Backtracking':
        schedule, stats, log = solver.solve_simple_backtracking(max_backtracks=5000)
    else: # Greedy
        schedule, stats, log = solver.solve_greedy()
    
    # Handle None schedule (solver gagal)
    if schedule is None:
        stats = stats or {'solve_time': 0, 'backtracks': 0, 'constraint_checks': 0,
                          'propagations': 0, 'assignments': 0, 'slots_total': 0, 'slots_filled': 0}
        log = log or {}
        validation = solver.validate(None)
        return {
            'schedule': None,
            'stats': stats,
            'log': log,
            'validation': validation,
            'fairness': 0.0,
            'coverage': 0.0,
            'violations': validation['total_violations'],
            'is_valid': False
        }
    
    # Validasi dan perhitungan skor
    validation = solver.validate(schedule)
    fairness = solver.get_fairness_score(schedule)
    coverage = solver.get_coverage_score(schedule)
    
    return {
        'schedule': schedule,
        'stats': stats,
        'log': log,
        'validation': validation,
        'fairness': fairness,
        'coverage': coverage,
        'violations': validation['total_violations'],
        'is_valid': validation['is_valid']
    }

def main():
    """Pipeline utama."""
    start_time = time.time()
    print_banner()
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(base_dir, "output")
    os.makedirs(output_dir, exist_ok=True)
    
    # ═══════════════════════════════════════════════════════════
    # TAHAP 1: GENERATE DATA
    # ═══════════════════════════════════════════════════════════
    print("=" * 60)
    print("  TAHAP 1: GENERATE DATA MALL")
    print("=" * 60)
    print()
    
    officers, locations, shift_config = generate_data()
    print()
    
    # ═══════════════════════════════════════════════════════════
    # TAHAP 2: JALANKAN EKSPERIMEN & COMPARISON SCENARIOS
    # ═══════════════════════════════════════════════════════════
    print("=" * 60)
    print("  TAHAP 2: RUNNING EVALUATION SCENARIOS")
    print("=" * 60)
    print()
    
    import copy
    comparison_results = {}
    methods = ['Optimized CP', 'Simple Backtracking', 'Greedy']
    s1_optimized_res = None
    
    # --- SKENARIO 1: Kondisi Normal (25 Satpam) ---
    print("  [Skenario 1] Menjalankan Kondisi Normal (25 satpam)...")
    comparison_results['scenario_1'] = {}
    for m in methods:
        res = run_solver_metrics(CPSolver, officers, locations, shift_config, m)
        comparison_results['scenario_1'][m] = {
            'solve_time': res['stats']['solve_time'],
            'backtracks': res['stats']['backtracks'],
            'constraint_checks': res['stats']['constraint_checks'],
            'coverage': res['coverage'],
            'fairness': res['fairness'],
            'violations': res['violations'],
            'is_valid': res['is_valid']
        }
        if m == 'Optimized CP':
            s1_optimized_res = res
            
    # --- SKENARIO 2: Kondisi Satpam Terbatas (22 Satpam) ---
    print("\n  [Skenario 2] Menjalankan Kondisi Satpam Terbatas (22 satpam)...")
    comparison_results['scenario_2'] = {}
    officers_s2 = officers[:22]
    for m in methods:
        res = run_solver_metrics(CPSolver, officers_s2, locations, shift_config, m)
        comparison_results['scenario_2'][m] = {
            'solve_time': res['stats']['solve_time'],
            'backtracks': res['stats']['backtracks'],
            'constraint_checks': res['stats']['constraint_checks'],
            'coverage': res['coverage'],
            'fairness': res['fairness'],
            'violations': res['violations'],
            'is_valid': res['is_valid']
        }
        
    # --- SKENARIO 3: Re-scheduling Darurat (5 Satpam Izin di Rabu & Kamis) ---
    print("\n  [Skenario 3] Menjalankan Re-scheduling Darurat (5 satpam izin di Rabu/Kamis)...")
    comparison_results['scenario_3'] = {}
    officers_s3 = copy.deepcopy(officers)
    for i in range(5):
        ofc = officers_s3[i]
        ofc['availability'] = [d for d in ofc['availability'] if d not in ['Rabu', 'Kamis']]
        
    for m in methods:
        res = run_solver_metrics(CPSolver, officers_s3, locations, shift_config, m)
        comparison_results['scenario_3'][m] = {
            'solve_time': res['stats']['solve_time'],
            'backtracks': res['stats']['backtracks'],
            'constraint_checks': res['stats']['constraint_checks'],
            'coverage': res['coverage'],
            'fairness': res['fairness'],
            'violations': res['violations'],
            'is_valid': res['is_valid']
        }
        
    print()
    
    # ─── Comparison Summary ───
    print("  ┌─────────────────────┬──────────────────────┬──────────┬──────────┬──────────┐")
    print("  │ Skenario            │ Metode               │ Coverage │ Fairness │ Status   │")
    print("  ├─────────────────────┼──────────────────────┼──────────┼──────────┼──────────┤")
    scenario_labels = {
        'scenario_1': 'S1 Normal (25)',
        'scenario_2': 'S2 Ketat  (22)',
        'scenario_3': 'S3 Darurat    '
    }
    for skey, slabel in scenario_labels.items():
        scen = comparison_results.get(skey, {})
        for mkey, mdata in scen.items():
            cov = f"{mdata.get('coverage', 0)*100:.0f}%"
            fair = f"{mdata.get('fairness', 0)*100:.0f}%"
            status = '✅ Valid' if mdata.get('is_valid') else '❌ Gagal'
            print(f"  │ {slabel:19s} │ {mkey:20s} │ {cov:>8s} │ {fair:>8s} │ {status:>8s} │")
    print("  └─────────────────────┴──────────────────────┴──────────┴──────────┴──────────┘")
    print()
    
    # ═══════════════════════════════════════════════════════════
    # TAHAP 3: VALIDASI UTAMA (Skenario 1 - Optimized CP)
    # ═══════════════════════════════════════════════════════════
    print("=" * 60)
    print("  TAHAP 3: VALIDASI JADWAL UTAMA (S1 - OPTIMIZED CP)")
    print("=" * 60)
    print()
    
    if s1_optimized_res is None or s1_optimized_res.get('schedule') is None:
        print("  ⚠️ Solver Optimized CP gagal menemukan solusi!")
        print("  Melanjutkan dengan data kosong...")
        print()
        schedule = None
        validation = {'is_valid': False, 'total_violations': 0, 'constraints': {}}
        fairness = 0.0
        coverage = 0.0
    else:
        schedule = s1_optimized_res['schedule']
        validation = s1_optimized_res['validation']
        fairness = s1_optimized_res['fairness']
        coverage = s1_optimized_res['coverage']
    
    print(f"  Jadwal Valid: {'✅ YA' if validation['is_valid'] else '⚠️ TIDAK'}")
    print(f"  Total Pelanggaran: {validation['total_violations']}")
    print()
    print("  Status setiap Constraint:")
    for key, info in validation['constraints'].items():
        print(f"    {info['status']} {info['name']} ({info['violations']} pelanggaran)")
        
    print()
    print(f"  📊 Skor Kualitas Jadwal:")
    print(f"     Fairness (Keadilan)  : {fairness*100:.1f}%")
    print(f"     Coverage (Cakupan)   : {coverage*100:.1f}%")
    print()
    
    # ═══════════════════════════════════════════════════════════
    # TAHAP 4: EXPORT RESULTS
    # ═══════════════════════════════════════════════════════════
    print("=" * 60)
    print("  TAHAP 4: EXPORT RESULTS")
    print("=" * 60)
    print()
    
    # Simpan jadwal utama
    schedule_path = os.path.join(output_dir, "optimal_schedule.json")
    with open(schedule_path, 'w', encoding='utf-8') as f:
        json.dump(schedule, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Jadwal disimpan: {schedule_path}")
    
    # Simpan statistik satpam
    solver = CPSolver(officers, locations, shift_config)
    officer_stats = solver.get_officer_statistics(schedule)
    stats_path = os.path.join(output_dir, "officer_statistics.json")
    with open(stats_path, 'w', encoding='utf-8') as f:
        json.dump(officer_stats, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Statistik satpam: {stats_path}")
    
    # Simpan dashboard data (semua data untuk visualisasi)
    dashboard_data = {
        'schedule': schedule,
        'officers': officers,
        'locations': locations,
        'shift_config': shift_config,
        'officer_statistics': officer_stats,
        'validation': validation,
        'solver_stats': s1_optimized_res['stats'] if s1_optimized_res else {},
        'constraint_log': s1_optimized_res['log'] if s1_optimized_res else {},
        'scores': {
            'fairness': fairness,
            'coverage': coverage,
            'violations': validation['total_violations']
        },
        'metadata': {
            'generated_at': time.strftime('%Y-%m-%d %H:%M:%S'),
            'method': 'Constraint Programming',
            'solver': 'Backtracking + Forward Checking + MRV',
            'num_officers': len(officers),
            'num_locations': len(locations),
            'num_shifts': len(shift_config['shifts']),
            'planning_days': 7
        },
        'comparisons': comparison_results
    }
    
    dashboard_path = os.path.join(output_dir, "dashboard_data.json")
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        json.dump(dashboard_data, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Dashboard data (termasuk perbandingan): {dashboard_path}")
    
    # Simpan sebagai file JS agar bisa langsung diakses tanpa CORS server (file://)
    dashboard_js_path = os.path.join(output_dir, "dashboard_data.js")
    with open(dashboard_js_path, 'w', encoding='utf-8') as f:
        f.write("const DASHBOARD_DATA = ")
        json.dump(dashboard_data, f, indent=2, ensure_ascii=False)
        f.write(";")
    print(f"  ✓ Dashboard JS data (bebas CORS): {dashboard_js_path}")
    
    # ═══════════════════════════════════════════════════════════
    # SELESAI
    # ═══════════════════════════════════════════════════════════
    elapsed = time.time() - start_time
    
    elapsed_str = f"{elapsed:.1f} detik"
    fairness_str = f"{fairness*100:.1f}%"
    coverage_str = f"{coverage*100:.1f}%"
    violations_str = str(validation['total_violations'])
    
    print()
    print("=" * 60)
    print("║                  PIPELINE SELESAI!                      ║")
    print("=" * 60)
    print(f"  Waktu Eksekusi  : {elapsed_str}")
    print(f"  Metode          : Constraint Programming")
    print(f"  Fairness        : {fairness_str}")
    print(f"  Coverage        : {coverage_str}")
    print(f"  Violations      : {violations_str}")
    print(f"  Jadwal Valid    : {'✅ YA' if validation['is_valid'] else '⚠️ TIDAK'}")
    print()
    print(f"  Output: ./output/")
    print(f"  Dashboard: ./dashboard/index.html")
    print("=" * 60)
    print()
    
    return dashboard_data



if __name__ == "__main__":
    main()
