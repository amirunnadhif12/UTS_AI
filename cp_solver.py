"""
=============================================================
  CONSTRAINT PROGRAMMING SOLVER
  Sistem Penjadwalan Satpam Mall Otomatis
=============================================================
Metode AI utama: Constraint Programming (CP)

Cara kerja:
  1. Definisikan variabel: siapa ditugaskan di mana & kapan
  2. Definisikan domain: satpam yang eligible per slot
  3. Definisikan constraint: 8 aturan keras
  4. Solver mencari solusi via backtracking + propagation

Constraint yang diterapkan:
  C1. Max Hours      - Maks 48 jam/minggu (6 shift)
  C2. Rest Period    - Min 8 jam antar shift (no MALAM→PAGI)
  C3. Consecutive    - Maks 5 hari berturut-turut
  C4. Day Off        - Min 1 hari libur/minggu
  C5. Min Officers   - Setiap pos terisi sesuai minimum
  C6. Skill Match    - Satpam punya skill yg dibutuhkan pos
  C7. Availability   - Hanya dijadwalkan di hari tersedia
  C8. No Double      - Tidak di 2 pos bersamaan
=============================================================
"""

import sys
import time
import random
import copy
import math

sys.stdout.reconfigure(encoding='utf-8')


class CPSolver:
    """
    Constraint Programming Solver untuk penjadwalan satpam mall.
    
    Menggunakan backtracking search dengan:
    - Forward checking (cek constraint sebelum assign)
    - Constraint propagation (prune domain setelah assign)
    - Heuristic ordering (MRV - Minimum Remaining Values)
    - Fairness optimization (pilih satpam dengan jam kerja paling sedikit)
    """
    
    def __init__(self, officers, locations, shift_config):
        """
        Args:
            officers: List of officer dicts
            locations: List of location dicts
            shift_config: Shift configuration dict
        """
        self.officers = officers
        self.officer_ids = [o['id'] for o in officers]
        self.officers_dict = {o['id']: o for o in officers}
        self.locations = locations
        self.location_ids = [l['id'] for l in locations]
        self.locations_dict = {l['id']: l for l in locations}
        self.shift_config = shift_config
        self.days = shift_config['days']
        self.shifts = [s['id'] for s in shift_config['shifts']]
        
        # Incremental tracking for performance optimization
        self.officer_shift_count = {o['id']: 0 for o in officers}
        
        # Statistik solver
        self.stats = {
            'backtracks': 0,
            'assignments': 0,
            'propagations': 0,
            'constraint_checks': 0,
            'solve_time': 0,
            'slots_total': 0,
            'slots_filled': 0
        }
        
        # Log proses per constraint
        self.constraint_log = {
            'max_hours': {'checks': 0, 'pruned': 0},
            'rest_period': {'checks': 0, 'pruned': 0},
            'consecutive_days': {'checks': 0, 'pruned': 0},
            'day_off': {'checks': 0, 'pruned': 0},
            'min_officers': {'checks': 0, 'pruned': 0},
            'skill_match': {'checks': 0, 'pruned': 0},
            'availability': {'checks': 0, 'pruned': 0},
            'no_double_shift': {'checks': 0, 'pruned': 0}
        }
    
    # ═══════════════════════════════════════════════════════════
    # CONSTRAINT DEFINITIONS (8 Constraints)
    # ═══════════════════════════════════════════════════════════
    
    def check_max_hours(self, officer_id, current_assignments):
        """
        C1: Max Hours Constraint
        Satpam tidak boleh melebihi 48 jam/minggu (= 6 shift × 8 jam).
        """
        self.constraint_log['max_hours']['checks'] += 1
        max_hours = self.officers_dict[officer_id].get('max_hours_per_week', 48)
        max_shifts = max_hours // 8
        
        current_shifts = sum(
            1 for day in self.days
            for shift in self.shifts
            for loc_id in current_assignments.get(day, {}).get(shift, {})
            if officer_id in current_assignments[day][shift][loc_id]
        )
        
        if current_shifts >= max_shifts:
            self.constraint_log['max_hours']['pruned'] += 1
            return False
        return True
    
    def check_rest_period(self, officer_id, day, shift, current_assignments):
        """
        C2: Rest Period Constraint
        Minimal 8 jam istirahat antar shift.
        Dalam praktik: tidak boleh MALAM hari ini lalu PAGI besok.
        """
        self.constraint_log['rest_period']['checks'] += 1
        day_idx = self.days.index(day)
        
        # Cek: jika assign PAGI hari ini, apakah kemarin MALAM?
        if shift == 'PAGI' and day_idx > 0:
            prev_day = self.days[day_idx - 1]
            for loc_id in current_assignments.get(prev_day, {}).get('MALAM', {}):
                if officer_id in current_assignments[prev_day]['MALAM'][loc_id]:
                    self.constraint_log['rest_period']['pruned'] += 1
                    return False
        
        # Cek: jika assign MALAM hari ini, apakah besok sudah ada PAGI?
        if shift == 'MALAM' and day_idx < len(self.days) - 1:
            next_day = self.days[day_idx + 1]
            for loc_id in current_assignments.get(next_day, {}).get('PAGI', {}):
                if officer_id in current_assignments[next_day]['PAGI'][loc_id]:
                    self.constraint_log['rest_period']['pruned'] += 1
                    return False
        
        return True
    
    def check_consecutive_days(self, officer_id, day, current_assignments):
        """
        C3: Consecutive Days Constraint
        Satpam tidak boleh kerja lebih dari 5 hari berturut-turut.
        """
        self.constraint_log['consecutive_days']['checks'] += 1
        limit = self.officers_dict[officer_id].get('consecutive_days_limit', 5)
        day_idx = self.days.index(day)
        
        # Hitung hari berturut-turut SEBELUM hari ini
        consecutive = 0
        for i in range(day_idx - 1, -1, -1):
            d = self.days[i]
            works = any(
                officer_id in current_assignments.get(d, {}).get(s, {}).get(l, [])
                for s in self.shifts
                for l in self.location_ids
            )
            if works:
                consecutive += 1
            else:
                break
        
        # Hitung hari berturut-turut SETELAH hari ini
        for i in range(day_idx + 1, len(self.days)):
            d = self.days[i]
            works = any(
                officer_id in current_assignments.get(d, {}).get(s, {}).get(l, [])
                for s in self.shifts
                for l in self.location_ids
            )
            if works:
                consecutive += 1
            else:
                break
        
        # +1 untuk hari ini yang sedang di-assign
        consecutive += 1
        
        if consecutive > limit:
            self.constraint_log['consecutive_days']['pruned'] += 1
            return False
        return True
    
    def check_day_off(self, officer_id, current_assignments):
        """
        C4: Day Off Constraint
        Satpam harus punya minimal 1 hari libur per minggu.
        (Cek: jika assign hari ini, apakah masih ada hari libur?)
        """
        self.constraint_log['day_off']['checks'] += 1
        
        working_days = 0
        for day in self.days:
            works = any(
                officer_id in current_assignments.get(day, {}).get(s, {}).get(l, [])
                for s in self.shifts
                for l in self.location_ids
            )
            if works:
                working_days += 1
        
        # Jika sudah kerja 6 hari, jangan assign lagi (butuh 1 hari libur)
        if working_days >= 6:
            self.constraint_log['day_off']['pruned'] += 1
            return False
        return True
    
    def check_skill_match(self, officer_id, location_id):
        """
        C6: Skill Match Constraint
        Satpam harus punya setidaknya 1 skill yang dibutuhkan pos.
        """
        self.constraint_log['skill_match']['checks'] += 1
        
        loc = self.locations_dict[location_id]
        required = set(loc.get('required_skills', []))
        ofc_skills = set(self.officers_dict[officer_id].get('skills', []))
        
        if required and not required.intersection(ofc_skills):
            self.constraint_log['skill_match']['pruned'] += 1
            return False
        return True
    
    def check_availability(self, officer_id, day):
        """
        C7: Availability Constraint
        Satpam hanya dijadwalkan di hari yang tersedia.
        """
        self.constraint_log['availability']['checks'] += 1
        
        ofc = self.officers_dict[officer_id]
        if day not in ofc.get('availability', []):
            self.constraint_log['availability']['pruned'] += 1
            return False
        return True
    
    def check_no_double_shift(self, officer_id, day, shift, current_assignments):
        """
        C8: No Double Shift Constraint
        Satpam tidak boleh ditugaskan di 2 lokasi pada shift yang sama.
        """
        self.constraint_log['no_double_shift']['checks'] += 1
        
        for loc_id in current_assignments.get(day, {}).get(shift, {}):
            if officer_id in current_assignments[day][shift][loc_id]:
                self.constraint_log['no_double_shift']['pruned'] += 1
                return False
        return True
    
    def check_one_shift_per_day(self, officer_id, day, current_assignments):
        """
        Tambahan: Satpam hanya 1 shift per hari (untuk realistis).
        """
        for s in self.shifts:
            for loc_id in current_assignments.get(day, {}).get(s, {}):
                if officer_id in current_assignments[day][s][loc_id]:
                    return False
        return True
    
    # ═══════════════════════════════════════════════════════════
    # FORWARD CHECKING (Cek semua constraint sebelum assign)
    # ═══════════════════════════════════════════════════════════
    
    def is_consistent(self, officer_id, day, shift, location_id, assignments):
        """
        Forward Checking: cek apakah assignment ini konsisten
        dengan SEMUA constraint.
        
        Returns: (bool, str) - (valid, constraint_name yang dilanggar)
        """
        self.stats['constraint_checks'] += 1
        
        # C7: Availability
        if not self.check_availability(officer_id, day):
            return False, 'availability'
        
        # C8: No Double Shift (sudah di lokasi lain shift ini?)
        if not self.check_no_double_shift(officer_id, day, shift, assignments):
            return False, 'no_double_shift'
        
        # 1 shift per day
        if not self.check_one_shift_per_day(officer_id, day, assignments):
            return False, 'one_shift_per_day'
        
        # C6: Skill Match
        if not self.check_skill_match(officer_id, location_id):
            return False, 'skill_match'
        
        # C1: Max Hours
        if not self.check_max_hours(officer_id, assignments):
            return False, 'max_hours'
        
        # C2: Rest Period
        if not self.check_rest_period(officer_id, day, shift, assignments):
            return False, 'rest_period'
        
        # C3: Consecutive Days
        if not self.check_consecutive_days(officer_id, day, assignments):
            return False, 'consecutive_days'
        
        # C4: Day Off
        if not self.check_day_off(officer_id, assignments):
            return False, 'day_off'
        
        return True, None
    
    # ═══════════════════════════════════════════════════════════
    # DOMAIN COMPUTATION
    # ═══════════════════════════════════════════════════════════
    
    def compute_domain(self, day, shift, location_id, assignments):
        """
        Hitung domain (satpam yang eligible) untuk slot tertentu.
        Constraint propagation: hanya kembalikan satpam yang lolos 
        semua constraint.
        """
        self.stats['propagations'] += 1
        domain = []
        
        for oid in self.officer_ids:
            valid, _ = self.is_consistent(oid, day, shift, location_id, assignments)
            if valid:
                domain.append(oid)
        
        return domain
    
    # ═══════════════════════════════════════════════════════════
    # SLOT ORDERING (MRV Heuristic)
    # ═══════════════════════════════════════════════════════════
    
    def get_ordered_slots(self, assignments):
        """
        Buat urutan slot yang perlu diisi.
        Menggunakan MRV (Minimum Remaining Values) heuristic:
        - Slot dengan domain terkecil diprioritaskan
        - Ini mendeteksi deadlock lebih cepat
        
        Returns: list of (day, shift, location_id, min_needed)
        """
        slots = []
        
        for day in self.days:
            for shift in self.shifts:
                for loc_id in self.location_ids:
                    loc = self.locations_dict[loc_id]
                    min_req = loc['min_officers']
                    
                    if min_req == 0:
                        continue
                    
                    current = len(assignments.get(day, {}).get(shift, {}).get(loc_id, []))
                    still_needed = min_req - current
                    
                    if still_needed > 0:
                        slots.append((day, shift, loc_id, still_needed))
        
        return slots
    
    # ═══════════════════════════════════════════════════════════
    # VALUE ORDERING (Least Constraining Value)
    # ═══════════════════════════════════════════════════════════
    
    def order_values(self, domain, assignments):
        """
        Urutkan domain berdasarkan Least Constraining Value:
        - Satpam dengan jam kerja paling sedikit dipilih duluan
        - Ini mendorong distribusi yang adil (fairness)
        - Menggunakan cached officer_shift_count untuk performa O(1) per officer
        """
        return sorted(domain, key=lambda oid: self.officer_shift_count.get(oid, 0))
    
    # ═══════════════════════════════════════════════════════════
    # SOLVERS (CP, Simple, Greedy)
    # ═══════════════════════════════════════════════════════════


    def solve_optimized(self):
        """
        True CP Solver dengan Recursive Backtracking, Forward Checking (domain filtering),
        MRV Heuristic (diimplementasikan via Static Variable Ordering berdasarkan ukuran domain awal),
        dan LCV (Least Constraining Value / Fairness) untuk value ordering.
        """
        start_time = time.time()
        self.stats = {
            'backtracks': 0,
            'assignments': 0,
            'propagations': 0,
            'constraint_checks': 0,
            'solve_time': 0,
            'slots_total': 0,
            'slots_filled': 0
        }
        
        # Reset logs and counters
        for k in self.constraint_log:
            self.constraint_log[k] = {'checks': 0, 'pruned': 0}
        self.officer_shift_count = {oid: 0 for oid in self.officer_ids}
            
        # Inisialisasi jadwal kosong
        schedule = {}
        for day in self.days:
            schedule[day] = {}
            for shift in self.shifts:
                schedule[day][shift] = {}
                for loc_id in self.location_ids:
                    schedule[day][shift][loc_id] = []
                    
        # List of variables: (day, shift, loc_id, index_in_location)
        variables = []
        for day in self.days:
            for shift in self.shifts:
                for loc_id in self.location_ids:
                    min_req = self.locations_dict[loc_id]['min_officers']
                    for idx in range(min_req):
                        variables.append((day, shift, loc_id, idx))
                        
        self.stats['slots_total'] = len(variables)
        
        # SVO: Hitung kapasitas domain awal secara statis (Availability & Skill Match)
        # untuk mengurutkan slot yang paling kritis (MRV Heuristic).
        def get_static_domain_size(var):
            d_day, d_shift, d_loc_id, d_idx = var
            count = 0
            for oid in self.officer_ids:
                # Cek availability
                if d_day not in self.officers_dict[oid].get('availability', []):
                    continue
                # Cek skill match
                loc = self.locations_dict[d_loc_id]
                required = set(loc.get('required_skills', []))
                ofc_skills = set(self.officers_dict[oid].get('skills', []))
                if required and not required.intersection(ofc_skills):
                    continue
                count += 1
            return count
            
        # Urutkan variabel: domain terkecil didahulukan (SVO-MRV)
        variables.sort(key=get_static_domain_size)
        
        self.opt_limit_reached = False
        def backtrack(var_idx):
            if self.opt_limit_reached:
                return None
            if var_idx >= len(variables):
                return schedule
                
            if self.stats['backtracks'] >= 5000:
                self.opt_limit_reached = True
                return None
                
            day, shift, loc_id, idx = variables[var_idx]
            
            # Hitung domain dinamis untuk variabel saat ini (Forward Checking)
            domain = self.compute_domain(day, shift, loc_id, schedule)
            if not domain:
                self.stats['backtracks'] += 1
                return None
                
            # LCV: Urutkan satpam berdasarkan jumlah shift kerja saat ini (Fairness)
            ordered_domain = self.order_values(domain, schedule)
            
            for officer_id in ordered_domain:
                if self.opt_limit_reached:
                    return None
                # Assign
                schedule[day][shift][loc_id].append(officer_id)
                self.officer_shift_count[officer_id] += 1
                self.stats['assignments'] += 1
                
                # Recurse
                result = backtrack(var_idx + 1)
                if result is not None:
                    return result
                    
                # Backtrack
                schedule[day][shift][loc_id].remove(officer_id)
                self.officer_shift_count[officer_id] -= 1
                
            return None
            
        print("\n  🔧 Menjalankan CP Solver (Optimized: Backtracking + FC + MRV + LCV)...")
        result_schedule = backtrack(0)
        self.stats['solve_time'] = round(time.time() - start_time, 4)
        
        if result_schedule:
            self.stats['slots_filled'] = len(variables)
            print(f"     ✓ Solver sukses dalam {self.stats['solve_time']} detik.")
            return result_schedule, self.stats, self.constraint_log
        else:
            print("     ⚠️ Solver gagal menemukan solusi valid.")
            return None, self.stats, self.constraint_log


    def solve_simple_backtracking(self, max_backtracks=5000):
        """
        Simple Backtracking Solver.
        - No MRV (chronological variable ordering)
        - No LCV/Fairness (sequential officer ordering)
        - Consistent check at assignment
        - Max backtracks limit to prevent infinite loops
        """
        start_time = time.time()
        self.stats = {
            'backtracks': 0,
            'assignments': 0,
            'propagations': 0,
            'constraint_checks': 0,
            'solve_time': 0,
            'slots_total': 0,
            'slots_filled': 0
        }
        
        # Reset logs and counters
        for k in self.constraint_log:
            self.constraint_log[k] = {'checks': 0, 'pruned': 0}
        self.officer_shift_count = {oid: 0 for oid in self.officer_ids}
            
        # Inisialisasi jadwal kosong
        schedule = {}
        for day in self.days:
            schedule[day] = {}
            for shift in self.shifts:
                schedule[day][shift] = {}
                for loc_id in self.location_ids:
                    schedule[day][shift][loc_id] = []
                    
        # List of variables: chronological order
        variables = []
        for day in self.days:
            for shift in self.shifts:
                for loc_id in self.location_ids:
                    min_req = self.locations_dict[loc_id]['min_officers']
                    for idx in range(min_req):
                        variables.append((day, shift, loc_id, idx))
                        
        self.stats['slots_total'] = len(variables)
        
        self.simple_limit_reached = False
        def backtrack(var_idx):
            if self.simple_limit_reached:
                return None
            if var_idx >= len(variables):
                return schedule
                
            if self.stats['backtracks'] >= max_backtracks:
                self.simple_limit_reached = True
                return None
                
            day, shift, loc_id, idx = variables[var_idx]
            
            # Try officers in static order (SEC-001, SEC-002, ...)
            for officer_id in self.officer_ids:
                if self.simple_limit_reached:
                    return None
                valid, _ = self.is_consistent(officer_id, day, shift, loc_id, schedule)
                if valid:
                    # Assign
                    schedule[day][shift][loc_id].append(officer_id)
                    self.officer_shift_count[officer_id] += 1
                    self.stats['assignments'] += 1
                    
                    # Recurse
                    result = backtrack(var_idx + 1)
                    if result is not None:
                        return result
                        
                    # Backtrack
                    schedule[day][shift][loc_id].remove(officer_id)
                    self.officer_shift_count[officer_id] -= 1
                    self.stats['backtracks'] += 1
                    
            return None
            
        print("\n  🔧 Menjalankan CP Solver (Baseline: Simple Backtracking)...")
        result_schedule = backtrack(0)
        self.stats['solve_time'] = round(time.time() - start_time, 4)
        
        if result_schedule:
            self.stats['slots_filled'] = len(variables)
            print(f"     ✓ Solver sukses dalam {self.stats['solve_time']} detik.")
            return result_schedule, self.stats, self.constraint_log
        else:
            print(f"     ⚠️ Solver gagal (Timeout/Limit Backtracks {self.stats['backtracks']}).")
            return None, self.stats, self.constraint_log

    def solve_greedy(self):
        """
        Greedy Constructive Solver (UTS version).
        Mengisi slot satu per satu secara sekuensial tanpa rekursi mundur.
        """
        start_time = time.time()
        self.stats = {
            'backtracks': 0,
            'assignments': 0,
            'propagations': 0,
            'constraint_checks': 0,
            'solve_time': 0,
            'slots_total': 0,
            'slots_filled': 0
        }
        
        # Reset logs and counters
        for k in self.constraint_log:
            self.constraint_log[k] = {'checks': 0, 'pruned': 0}
        self.officer_shift_count = {oid: 0 for oid in self.officer_ids}
            
        total_slots = 0
        for loc in self.locations:
            if loc['min_officers'] > 0:
                total_slots += loc['min_officers'] * len(self.shifts) * len(self.days)
        self.stats['slots_total'] = total_slots
        
        # Inisialisasi jadwal kosong
        schedule = {}
        for day in self.days:
            schedule[day] = {}
            for shift in self.shifts:
                schedule[day][shift] = {}
                for loc_id in self.location_ids:
                    schedule[day][shift][loc_id] = []
        
        print("\n  🔧 Menjalankan CP Solver (Baseline: Greedy Constructive)...")
        filled = 0
        for day in self.days:
            for shift in self.shifts:
                for loc_id in self.location_ids:
                    loc = self.locations_dict[loc_id]
                    min_req = loc['min_officers']
                    if min_req == 0:
                        continue
                    
                    while len(schedule[day][shift][loc_id]) < min_req:
                        domain = self.compute_domain(day, shift, loc_id, schedule)
                        if not domain:
                            self.stats['backtracks'] += 1
                            break
                        
                        # Value ordering: pilih satpam dengan shift paling sedikit
                        ordered_domain = self.order_values(domain, schedule)
                        
                        # Assign satpam pertama (paling sedikit shift = paling adil)
                        chosen = ordered_domain[0]
                        schedule[day][shift][loc_id].append(chosen)
                        self.officer_shift_count[chosen] += 1
                        self.stats['assignments'] += 1
                        filled += 1
            
            # Progress per hari
            print(f"     ✓ {day}: {filled}/{total_slots} slot terisi")
        
        self.stats['slots_filled'] = filled
        self.stats['solve_time'] = round(time.time() - start_time, 2)
        
        print()
        print(f"  ✅ Solver selesai!")
        print(f"     Waktu       : {self.stats['solve_time']} detik")
        print(f"     Assignments : {self.stats['assignments']}")
        print(f"     Backtracks  : {self.stats['backtracks']}")
        print(f"     Constraint  : {self.stats['constraint_checks']} checks")
        print(f"     Slot terisi : {filled}/{total_slots}")
        
        return schedule, self.stats, self.constraint_log

    def solve(self):
        """Default solver: Optimized CP."""
        return self.solve_optimized()

    
    # ═══════════════════════════════════════════════════════════
    # VALIDATION (Verifikasi Hasil)
    # ═══════════════════════════════════════════════════════════
    
    def validate(self, schedule):
        """
        Validasi jadwal hasil solver terhadap semua 8 constraint.
        
        Returns:
            dict: Hasil validasi per constraint
        """
        results = {
            'is_valid': True,
            'total_violations': 0,
            'constraints': {}
        }
        
        if not schedule:
            results = {
                'is_valid': False,
                'total_violations': self.stats.get('slots_total', 126),
                'constraints': {}
            }
            c_info = {
                'max_hours': 'Maks Jam Kerja (48 jam/minggu)',
                'rest_period': 'Periode Istirahat (8 jam)',
                'consecutive_days': 'Hari Kerja Berturut-turut (maks 5)',
                'day_off': 'Hari Libur Minimum (1 hari/minggu)',
                'min_officers': 'Satpam Minimum per Pos',
                'skill_match': 'Kesesuaian Keahlian',
                'availability': 'Ketersediaan Satpam',
                'no_double_shift': 'Tidak Double Shift'
            }
            for k, v in c_info.items():
                results['constraints'][k] = {
                    'name': v,
                    'violations': 1,
                    'status': '❌'
                }
            return results
        
        # C1: Max Hours
        c1_violations = 0
        for oid in self.officer_ids:
            total = sum(
                1 for d in self.days for s in self.shifts
                for l in schedule.get(d, {}).get(s, {})
                if oid in schedule[d][s][l]
            ) * 8
            max_h = self.officers_dict[oid].get('max_hours_per_week', 48)
            if total > max_h:
                c1_violations += 1
        results['constraints']['max_hours'] = {
            'name': 'Maks Jam Kerja (48 jam/minggu)',
            'violations': c1_violations,
            'status': '✅' if c1_violations == 0 else '❌'
        }
        
        # C2: Rest Period
        c2_violations = 0
        for oid in self.officer_ids:
            for i in range(len(self.days) - 1):
                day_curr = self.days[i]
                day_next = self.days[i + 1]
                works_malam = any(oid in schedule.get(day_curr, {}).get('MALAM', {}).get(l, []) for l in self.location_ids)
                works_pagi = any(oid in schedule.get(day_next, {}).get('PAGI', {}).get(l, []) for l in self.location_ids)
                if works_malam and works_pagi:
                    c2_violations += 1
        results['constraints']['rest_period'] = {
            'name': 'Periode Istirahat (8 jam)',
            'violations': c2_violations,
            'status': '✅' if c2_violations == 0 else '❌'
        }
        
        # C3: Consecutive Days
        c3_violations = 0
        for oid in self.officer_ids:
            consecutive = 0
            max_consecutive = 0
            for day in self.days:
                works = any(
                    oid in schedule.get(day, {}).get(s, {}).get(l, [])
                    for s in self.shifts for l in self.location_ids
                )
                if works:
                    consecutive += 1
                    max_consecutive = max(max_consecutive, consecutive)
                else:
                    consecutive = 0
            limit = self.officers_dict[oid].get('consecutive_days_limit', 5)
            if max_consecutive > limit:
                c3_violations += 1
        results['constraints']['consecutive_days'] = {
            'name': 'Hari Kerja Berturut-turut (maks 5)',
            'violations': c3_violations,
            'status': '✅' if c3_violations == 0 else '❌'
        }
        
        # C4: Day Off
        c4_violations = 0
        for oid in self.officer_ids:
            working_days = sum(
                1 for day in self.days
                if any(oid in schedule.get(day, {}).get(s, {}).get(l, [])
                       for s in self.shifts for l in self.location_ids)
            )
            if working_days >= 7:
                c4_violations += 1
        results['constraints']['day_off'] = {
            'name': 'Hari Libur Minimum (1 hari/minggu)',
            'violations': c4_violations,
            'status': '✅' if c4_violations == 0 else '❌'
        }
        
        # C5: Min Officers
        c5_violations = 0
        for day in self.days:
            for shift in self.shifts:
                for loc_id in self.location_ids:
                    loc = self.locations_dict[loc_id]
                    min_req = loc['min_officers']
                    actual = len(schedule.get(day, {}).get(shift, {}).get(loc_id, []))
                    if actual < min_req:
                        c5_violations += 1
        results['constraints']['min_officers'] = {
            'name': 'Satpam Minimum per Pos',
            'violations': c5_violations,
            'status': '✅' if c5_violations == 0 else '❌'
        }
        
        # C6: Skill Match
        c6_violations = 0
        for day in self.days:
            for shift in self.shifts:
                for loc_id in self.location_ids:
                    loc = self.locations_dict[loc_id]
                    required = set(loc.get('required_skills', []))
                    if not required:
                        continue
                    for oid in schedule.get(day, {}).get(shift, {}).get(loc_id, []):
                        ofc_skills = set(self.officers_dict[oid].get('skills', []))
                        if not required.intersection(ofc_skills):
                            c6_violations += 1
        results['constraints']['skill_match'] = {
            'name': 'Kesesuaian Keahlian',
            'violations': c6_violations,
            'status': '✅' if c6_violations == 0 else '❌'
        }
        
        # C7: Availability
        c7_violations = 0
        for day in self.days:
            for shift in self.shifts:
                for loc_id in self.location_ids:
                    for oid in schedule.get(day, {}).get(shift, {}).get(loc_id, []):
                        if day not in self.officers_dict[oid].get('availability', []):
                            c7_violations += 1
        results['constraints']['availability'] = {
            'name': 'Ketersediaan Satpam',
            'violations': c7_violations,
            'status': '✅' if c7_violations == 0 else '❌'
        }
        
        # C8: No Double Shift
        c8_violations = 0
        for day in self.days:
            for shift in self.shifts:
                seen = set()
                for loc_id in self.location_ids:
                    for oid in schedule.get(day, {}).get(shift, {}).get(loc_id, []):
                        if oid in seen:
                            c8_violations += 1
                        seen.add(oid)
        results['constraints']['no_double_shift'] = {
            'name': 'Tidak Double Shift',
            'violations': c8_violations,
            'status': '✅' if c8_violations == 0 else '❌'
        }
        
        # Total
        total_v = sum(c['violations'] for c in results['constraints'].values())
        results['total_violations'] = total_v
        results['is_valid'] = total_v == 0
        
        return results
    
    # ═══════════════════════════════════════════════════════════
    # STATISTICS
    # ═══════════════════════════════════════════════════════════
    
    def get_officer_statistics(self, schedule):
        """Hitung statistik per satpam."""
        stats = []
        if not schedule:
            for ofc in self.officers:
                stats.append({
                    'officer_id': ofc['id'],
                    'name': ofc['name'],
                    'total_shifts': 0,
                    'total_hours': 0,
                    'shift_distribution': {'PAGI': 0, 'SIANG': 0, 'MALAM': 0},
                    'location_distribution': {},
                    'working_days': 0,
                    'days_off': 7,
                    'performance_score': ofc.get('performance_score', 0),
                    'skills': ofc.get('skills', []),
                    'max_hours': ofc.get('max_hours_per_week', 48)
                })
            return stats
            
        for ofc in self.officers:
            oid = ofc['id']
            shift_counts = {'PAGI': 0, 'SIANG': 0, 'MALAM': 0}
            location_counts = {}
            working_days = set()
            
            for day in self.days:
                for shift in self.shifts:
                    for loc_id in schedule.get(day, {}).get(shift, {}):
                        if oid in schedule[day][shift][loc_id]:
                            shift_counts[shift] += 1
                            working_days.add(day)
                            loc_name = self.locations_dict[loc_id]['name']
                            location_counts[loc_name] = location_counts.get(loc_name, 0) + 1
            
            total_shifts = sum(shift_counts.values())
            stats.append({
                'officer_id': oid,
                'name': ofc['name'],
                'total_shifts': total_shifts,
                'total_hours': total_shifts * 8,
                'shift_distribution': shift_counts,
                'location_distribution': location_counts,
                'working_days': len(working_days),
                'days_off': 7 - len(working_days),
                'performance_score': ofc.get('performance_score', 0),
                'skills': ofc.get('skills', []),
                'max_hours': ofc.get('max_hours_per_week', 48)
            })
        return stats
    
    def get_fairness_score(self, schedule):
        """Hitung skor keadilan (0-1). Std rendah = skor tinggi."""
        if not schedule:
            return 0.0
        counts = []
        for oid in self.officer_ids:
            count = sum(
                1 for d in self.days for s in self.shifts
                for l in schedule.get(d, {}).get(s, {})
                if oid in schedule[d][s][l]
            )
            counts.append(count)
        
        if not counts or max(counts) == 0:
            return 0.0
        
        mean = sum(counts) / len(counts)
        if mean == 0:
            return 0.0
        variance = sum((x - mean) ** 2 for x in counts) / len(counts)
        std = math.sqrt(variance)
        score = max(0.0, 1.0 - (std / mean))
        return round(score, 4)
    
    def get_coverage_score(self, schedule):
        """Hitung persentase slot yang terpenuhi."""
        if not schedule:
            return 0.0
            
        total = 0
        fulfilled = 0
        for day in self.days:
            for shift in self.shifts:
                for loc_id in self.location_ids:
                    loc = self.locations_dict[loc_id]
                    if loc['min_officers'] == 0:
                        continue
                    total += 1
                    actual = len(schedule.get(day, {}).get(shift, {}).get(loc_id, []))
                    if actual >= loc['min_officers']:
                        fulfilled += 1
        return round(fulfilled / total, 4) if total > 0 else 1.0
