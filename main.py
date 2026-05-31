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
    # TAHAP 2: CONSTRAINT PROGRAMMING SOLVER
    # ═══════════════════════════════════════════════════════════
    print("=" * 60)
    print("  TAHAP 2: CONSTRAINT PROGRAMMING SOLVER")
    print("=" * 60)
    
    solver = CPSolver(officers, locations, shift_config)
    
    print("\n  8 Constraint yang diterapkan:")
    print("    C1. Max Hours      - Maks 48 jam/minggu")
    print("    C2. Rest Period    - Min 8 jam antar shift")
    print("    C3. Consecutive    - Maks 5 hari berturut")
    print("    C4. Day Off        - Min 1 hari libur/minggu")
    print("    C5. Min Officers   - Setiap pos terisi minimum")
    print("    C6. Skill Match    - Keahlian sesuai pos")
    print("    C7. Availability   - Hari tersedia")
    print("    C8. No Double      - Tidak rangkap pos")
    
    schedule, solver_stats, constraint_log = solver.solve()
    
    print()
    
    # ═══════════════════════════════════════════════════════════
    # TAHAP 3: VALIDASI
    # ═══════════════════════════════════════════════════════════
    print("=" * 60)
    print("  TAHAP 3: VALIDASI JADWAL")
    print("=" * 60)
    print()
    
    validation = solver.validate(schedule)
    
    print(f"  Jadwal Valid: {'✅ YA' if validation['is_valid'] else '⚠️ TIDAK'}")
    print(f"  Total Pelanggaran: {validation['total_violations']}")
    print()
    print("  Status setiap Constraint:")
    for key, info in validation['constraints'].items():
        print(f"    {info['status']} {info['name']} ({info['violations']} pelanggaran)")
    
    # Hitung skor
    fairness = solver.get_fairness_score(schedule)
    coverage = solver.get_coverage_score(schedule)
    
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
    
    # Simpan jadwal
    schedule_path = os.path.join(output_dir, "optimal_schedule.json")
    with open(schedule_path, 'w', encoding='utf-8') as f:
        json.dump(schedule, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Jadwal disimpan: {schedule_path}")
    
    # Simpan statistik satpam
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
        'solver_stats': solver_stats,
        'constraint_log': constraint_log,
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
        }
    }
    
    dashboard_path = os.path.join(output_dir, "dashboard_data.json")
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        json.dump(dashboard_data, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Dashboard data: {dashboard_path}")
    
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
