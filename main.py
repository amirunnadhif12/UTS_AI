"""
=============================================================
  MAIN PIPELINE - Orchestrator
  Sistem Penjadwalan Petugas Keamanan Otomatis
=============================================================
Pipeline utama yang menjalankan semua komponen:
  1. Generate/Load Data
  2. Train Random Forest → Risk Predictions
  3. Initialize Constraint Engine
  4. Run Genetic Algorithm → Optimal Schedule
  5. Export results untuk Dashboard
  6. Generate laporan & statistik
=============================================================
"""

import os
import sys
import json
import time

# Fix encoding untuk Windows console
sys.stdout.reconfigure(encoding='utf-8')

# Import semua modul
from generate_data import main as generate_data
from ml_model import RiskPredictor
from constraints import ConstraintEngine
from genetic_algorithm import GeneticAlgorithm


def print_banner():
    """Print banner aplikasi."""
    print()
    print("╔══════════════════════════════════════════════════════════╗")
    print("║                                                        ║")
    print("║   SISTEM PENJADWALAN PETUGAS KEAMANAN OTOMATIS         ║")
    print("║   Security Scheduling System                           ║")
    print("║                                                        ║")
    print("║   Metode: Constraint Programming + Genetic Algorithm   ║")
    print("║           + Random Forest Classifier                   ║")
    print("║                                                        ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()


def main():
    """Pipeline utama."""
    start_time = time.time()
    print_banner()
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "data")
    model_dir = os.path.join(base_dir, "model")
    output_dir = os.path.join(base_dir, "output")
    
    # ═══════════════════════════════════════════════════════════
    # TAHAP 1: GENERATE DATA
    # ═══════════════════════════════════════════════════════════
    print("=" * 60)
    print("  TAHAP 1: GENERATE DATA SINTETIS")
    print("=" * 60)
    print()
    
    officers, locations, shift_config, incidents = generate_data()
    
    print()
    
    # ═══════════════════════════════════════════════════════════
    # TAHAP 2: MACHINE LEARNING - RANDOM FOREST
    # ═══════════════════════════════════════════════════════════
    print("=" * 60)
    print("  TAHAP 2: TRAINING RANDOM FOREST CLASSIFIER")
    print("=" * 60)
    print()
    
    predictor = RiskPredictor()
    
    # Load dan prepare data
    print("[ML-1] Loading dan preparing data...")
    X, y, df = predictor.load_and_prepare_data(
        os.path.join(data_dir, "historical_incidents.csv"),
        os.path.join(data_dir, "locations.json")
    )
    
    # Training
    print("\n[ML-2] Training model...")
    evaluation = predictor.train(X, y)
    
    # Generate risk predictions
    print("\n[ML-3] Generating risk predictions...")
    risk_predictions = predictor.predict_risk_for_schedule(locations, shift_config)
    
    # Simpan
    print("\n[ML-4] Saving model dan predictions...")
    predictor.save_model(model_dir)
    predictor.save_predictions(risk_predictions, data_dir)
    predictor.save_evaluation(output_dir)
    
    print(f"\n  ✅ ML Model selesai! Accuracy: {evaluation['accuracy']*100:.1f}%")
    print()
    
    # ═══════════════════════════════════════════════════════════
    # TAHAP 3: CONSTRAINT ENGINE SETUP
    # ═══════════════════════════════════════════════════════════
    print("=" * 60)
    print("  TAHAP 3: SETUP CONSTRAINT ENGINE")
    print("=" * 60)
    print()
    
    constraint_engine = ConstraintEngine(officers, locations, shift_config)
    
    print("  8 Hard Constraints aktif:")
    print("    1. ✓ Max Hours (48 jam/minggu)")
    print("    2. ✓ Rest Period (8 jam antar shift)")
    print("    3. ✓ Consecutive Days (maks 5 hari)")
    print("    4. ✓ Day Off (min 1 hari libur)")
    print("    5. ✓ Min Officers (sesuai pos)")
    print("    6. ✓ Skill Match (keahlian sesuai)")
    print("    7. ✓ Availability (hari tersedia)")
    print("    8. ✓ No Double Shift (tidak rangkap)")
    print()
    
    # ═══════════════════════════════════════════════════════════
    # TAHAP 4: GENETIC ALGORITHM OPTIMIZATION
    # ═══════════════════════════════════════════════════════════
    print("=" * 60)
    print("  TAHAP 4: OPTIMASI DENGAN ALGORITMA GENETIKA")
    print("=" * 60)
    print()
    
    ga = GeneticAlgorithm(
        officers=officers,
        locations=locations,
        shift_config=shift_config,
        risk_predictions=risk_predictions,
        constraint_engine=constraint_engine,
        params={
            'population_size': 80,
            'generations': 150,
            'crossover_rate': 0.8,
            'mutation_rate': 0.15,
            'tournament_size': 5,
            'elitism_rate': 0.05
        }
    )
    
    best_schedule, best_fitness, convergence = ga.run()
    
    print()
    
    # ═══════════════════════════════════════════════════════════
    # TAHAP 5: VALIDASI FINAL
    # ═══════════════════════════════════════════════════════════
    print("=" * 60)
    print("  TAHAP 5: VALIDASI FINAL")
    print("=" * 60)
    print()
    
    summary = constraint_engine.get_constraint_summary(best_schedule)
    
    print(f"  Jadwal Valid: {'✅ YA' if summary['is_valid'] else '⚠️ TIDAK'}")
    print(f"  Total Pelanggaran: {summary['total_violations']}")
    print()
    print("  Status Constraint:")
    for key, info in summary['constraints'].items():
        print(f"    {info['status']} {info['name']} ({info['violations']} pelanggaran)")
    
    print()
    
    # ═══════════════════════════════════════════════════════════
    # TAHAP 6: EXPORT RESULTS
    # ═══════════════════════════════════════════════════════════
    print("=" * 60)
    print("  TAHAP 6: EXPORT RESULTS")
    print("=" * 60)
    print()
    
    ga.save_results(best_schedule, output_dir)
    
    # Simpan summary lengkap untuk dashboard
    dashboard_data = {
        'schedule': best_schedule,
        'officers': officers,
        'locations': locations,
        'shift_config': shift_config,
        'risk_predictions': risk_predictions,
        'ga_convergence': convergence,
        'officer_statistics': ga.get_officer_statistics(best_schedule),
        'ml_evaluation': evaluation,
        'constraint_summary': summary,
        'fitness': {
            'best_fitness': round(best_fitness, 4),
            'breakdown': convergence[-1]['best_breakdown'] if convergence else {}
        },
        'metadata': {
            'generated_at': time.strftime('%Y-%m-%d %H:%M:%S'),
            'ga_params': ga.params,
            'num_officers': len(officers),
            'num_locations': len(locations),
            'num_shifts': len(shift_config['shifts']),
            'planning_days': 7
        }
    }
    
    dashboard_path = os.path.join(output_dir, "dashboard_data.json")
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        json.dump(dashboard_data, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Dashboard data disimpan: {dashboard_path}")
    
    # ═══════════════════════════════════════════════════════════
    # SELESAI
    # ═══════════════════════════════════════════════════════════
    elapsed = time.time() - start_time
    
    elapsed_str = f"{elapsed:.1f} detik"
    fitness_str = f"{best_fitness:.4f}"
    accuracy_val = evaluation['accuracy'] * 100
    accuracy_str = f"{accuracy_val:.1f}%"
    violations_str = str(summary['total_violations'])
    
    print()
    print("╔══════════════════════════════════════════════════════════╗")
    print("║                   PIPELINE SELESAI!                     ║")
    print("╠══════════════════════════════════════════════════════════╣")
    print(f"║  Waktu Eksekusi : {elapsed_str:<38s}║")
    print(f"║  Fitness Terbaik: {fitness_str:<38s}║")
    print(f"║  ML Accuracy    : {accuracy_str:<38s}║")
    print(f"║  Violations     : {violations_str:<38s}║")
    print("║                                                        ║")
    print("║  📁 Output: ./output/                                  ║")
    print("║  🖥️  Dashboard: ./dashboard/index.html                  ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()
    
    return dashboard_data


if __name__ == "__main__":
    main()
