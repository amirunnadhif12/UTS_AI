"""
=============================================================
  GENETIC ALGORITHM - Schedule Optimizer
  Sistem Penjadwalan Petugas Keamanan Otomatis
=============================================================
Mencari jadwal optimal menggunakan Algoritma Genetika:
  - Representasi: Matriks 3D (hari × shift × lokasi → petugas)
  - Fitness: fairness + fatigue + coverage + risk alignment
  - Operators: tournament selection, uniform crossover,
               swap & insert mutation, elitism
  - Repair function: auto-fix constraint violations
=============================================================
"""

import random
import copy
import math
import json
import os
import sys
from constraints import ConstraintEngine

# Fix encoding untuk Windows console
sys.stdout.reconfigure(encoding='utf-8')


class GeneticAlgorithm:
    """
    Algoritma Genetika untuk optimasi jadwal petugas keamanan.
    Multi-objective optimization dengan constraint handling.
    """
    
    def __init__(self, officers, locations, shift_config, risk_predictions,
                 constraint_engine, params=None):
        self.officers = officers
        self.officer_ids = [o['id'] for o in officers]
        self.officers_dict = {o['id']: o for o in officers}
        self.locations = locations
        self.location_ids = [l['id'] for l in locations]
        self.locations_dict = {l['id']: l for l in locations}
        self.shift_config = shift_config
        self.days = shift_config['days']
        self.shifts = [s['id'] for s in shift_config['shifts']]
        self.risk_predictions = risk_predictions
        self.constraint_engine = constraint_engine
        
        # Hitung total minimum officers per shift
        self.min_per_shift = sum(l['min_officers'] for l in locations)
        
        # Parameter GA
        default_params = {
            'population_size': 100,
            'generations': 200,
            'crossover_rate': 0.8,
            'mutation_rate': 0.2,
            'tournament_size': 5,
            'elitism_rate': 0.05,
            'fitness_weights': {
                'fairness': 0.25,
                'fatigue': 0.25,
                'coverage': 0.25,
                'risk_alignment': 0.25
            }
        }
        self.params = {**default_params, **(params or {})}
        
        # Tracking
        self.convergence_data = []
        self.best_individual = None
        self.best_fitness = -float('inf')
    
    # ─── INITIALIZATION ────────────────────────────────────────
    
    def _create_random_individual(self):
        """
        Buat satu individu (jadwal) secara random.
        Setiap shift diproses independen — satu petugas bisa
        ditugaskan di shift berbeda pada hari yang sama, asalkan
        tidak melebihi max hours dan ada rest period cukup.
        """
        schedule = {}
        # Track total shifts per officer across the whole week
        officer_shift_count = {oid: 0 for oid in self.officer_ids}
        # Track which shift an officer worked on each day (for rest period)
        officer_day_shift = {oid: {} for oid in self.officer_ids}
        
        for day in self.days:
            schedule[day] = {}
            day_idx = self.days.index(day)
            
            for shift in self.shifts:
                schedule[day][shift] = {}
                assigned_this_slot = set()  # Officers assigned in this day+shift
                
                # Sort locations by min_officers descending (prioritize harder constraints)
                sorted_locs = sorted(self.location_ids, 
                                     key=lambda lid: self.locations_dict[lid]['min_officers'],
                                     reverse=True)
                
                for loc_id in sorted_locs:
                    loc = self.locations_dict[loc_id]
                    min_officers = loc['min_officers']
                    required_skills = set(loc.get('required_skills', []))
                    
                    eligible = []
                    for oid in self.officer_ids:
                        ofc = self.officers_dict[oid]
                        
                        # Cek availability hari ini
                        if day not in ofc.get('availability', []):
                            continue
                        
                        # Cek belum ditugaskan di shift+hari ini
                        if oid in assigned_this_slot:
                            continue
                        
                        # Cek max hours (each shift = 8 hours)
                        max_h = ofc.get('max_hours_per_week', 48)
                        if (officer_shift_count[oid] + 1) * 8 > max_h:
                            continue
                        
                        # Cek rest period: MALAM kemarin → PAGI hari ini = NO
                        if shift == 'PAGI' and day_idx > 0:
                            prev_day = self.days[day_idx - 1]
                            if officer_day_shift[oid].get(prev_day) == 'MALAM':
                                continue
                        
                        # Cek jangan double shift consecutive (PAGI lalu SIANG di hari sama OK,
                        # tapi kita batasi max 1 shift per orang per hari untuk realistis)
                        if day in officer_day_shift[oid]:
                            continue
                        
                        # Cek skill match
                        ofc_skills = set(ofc.get('skills', []))
                        if required_skills and not required_skills.intersection(ofc_skills):
                            continue
                        
                        eligible.append(oid)
                    
                    # Shuffle dan pilih
                    random.shuffle(eligible)
                    # Sort by least assigned (fairness)
                    eligible.sort(key=lambda oid: officer_shift_count[oid])
                    
                    num_to_assign = min(min_officers, len(eligible))
                    selected = eligible[:num_to_assign]
                    
                    schedule[day][shift][loc_id] = list(selected)
                    
                    for oid in selected:
                        assigned_this_slot.add(oid)
                        officer_shift_count[oid] += 1
                        officer_day_shift[oid][day] = shift
        
        return schedule
    
    def initialize_population(self):
        """Generate populasi awal."""
        print(f"  Generating populasi awal ({self.params['population_size']} individu)...")
        population = []
        for _ in range(self.params['population_size']):
            individual = self._create_random_individual()
            population.append(individual)
        return population
    
    # ─── FITNESS FUNCTION ──────────────────────────────────────
    
    def _calc_fairness_score(self, schedule):
        """
        Skor keadilan distribusi shift (0.0 - 1.0).
        std rendah = lebih adil = skor tinggi.
        """
        shift_counts = []
        for oid in self.officer_ids:
            count = 0
            for day in self.days:
                for shift in self.shifts:
                    for loc_id in schedule.get(day, {}).get(shift, {}):
                        if oid in schedule[day][shift][loc_id]:
                            count += 1
            shift_counts.append(count)
        
        if not shift_counts or max(shift_counts) == 0:
            return 0.0
        
        mean = sum(shift_counts) / len(shift_counts)
        if mean == 0:
            return 0.0
        
        variance = sum((x - mean) ** 2 for x in shift_counts) / len(shift_counts)
        std = math.sqrt(variance)
        
        # Normalize
        max_possible_std = mean
        if max_possible_std == 0:
            return 1.0
        score = max(0.0, 1.0 - (std / max_possible_std))
        return round(score, 4)
    
    def _calc_fatigue_score(self, schedule):
        """
        Skor kelelahan (0.0 - 1.0).
        Penalti untuk: MALAM→PAGI, 3+ malam berturut, banyak shift.
        """
        total_penalty = 0
        max_possible_penalty = len(self.officer_ids) * 7
        
        for oid in self.officer_ids:
            ofc_penalty = 0
            daily_shifts = {}
            
            for day_idx, day in enumerate(self.days):
                for shift in self.shifts:
                    for loc_id in schedule.get(day, {}).get(shift, {}):
                        if oid in schedule[day][shift][loc_id]:
                            daily_shifts[day_idx] = shift
            
            sorted_days = sorted(daily_shifts.keys())
            night_streak = 0
            
            for i, day_idx in enumerate(sorted_days):
                s = daily_shifts[day_idx]
                if s == 'MALAM':
                    night_streak += 1
                    if night_streak >= 3:
                        ofc_penalty += 1.5
                else:
                    night_streak = 0
                
                if i > 0:
                    prev_day = sorted_days[i - 1]
                    if (prev_day == day_idx - 1 and
                        daily_shifts[prev_day] == 'MALAM' and s == 'PAGI'):
                        ofc_penalty += 3.0
            
            total_penalty += ofc_penalty
        
        if max_possible_penalty == 0:
            return 1.0
        score = max(0.0, 1.0 - (total_penalty / max_possible_penalty))
        return round(score, 4)
    
    def _calc_coverage_score(self, schedule):
        """
        Skor cakupan: persentase slot terpenuhi (0.0 - 1.0).
        """
        total_slots = 0
        fulfilled = 0
        
        for day in self.days:
            for shift in self.shifts:
                for loc_id in self.location_ids:
                    loc = self.locations_dict[loc_id]
                    min_req = loc['min_officers']
                    actual = len(schedule.get(day, {}).get(shift, {}).get(loc_id, []))
                    total_slots += 1
                    if actual >= min_req:
                        fulfilled += 1
        
        if total_slots == 0:
            return 0.0
        return round(fulfilled / total_slots, 4)
    
    def _calc_risk_alignment_score(self, schedule):
        """
        Skor kesesuaian risiko (0.0 - 1.0).
        Area berisiko tinggi harus mendapat lebih banyak/berkualitas petugas.
        """
        if not self.risk_predictions:
            return 0.5
        
        total_score = 0
        total_slots = 0
        
        for day in self.days:
            for shift in self.shifts:
                for loc_id in self.location_ids:
                    pred = self.risk_predictions.get(day, {}).get(shift, {}).get(loc_id, {})
                    risk_level = pred.get('risk_level', 'medium')
                    recommended = pred.get('recommended_officers', 1)
                    
                    actual_officers = schedule.get(day, {}).get(shift, {}).get(loc_id, [])
                    actual_count = len(actual_officers)
                    total_slots += 1
                    
                    if actual_count >= recommended:
                        slot_score = 1.0
                    elif actual_count > 0:
                        slot_score = actual_count / recommended
                    else:
                        slot_score = 0.0
                    
                    risk_weight = {'high': 1.5, 'medium': 1.0, 'low': 0.7}.get(risk_level, 1.0)
                    total_score += slot_score * risk_weight
                    
                    if risk_level == 'high':
                        for oid in actual_officers:
                            ofc = self.officers_dict.get(oid, {})
                            if ofc.get('performance_score', 0) >= 0.8:
                                total_score += 0.1
        
        if total_slots == 0:
            return 0.5
        score = min(1.0, total_score / (total_slots * 1.2))
        return round(score, 4)
    
    def calculate_fitness(self, schedule):
        """
        Hitung fitness total.
        Penalty per violation diperkecil agar GA bisa berevolusi secara gradual.
        """
        _, violations, violation_count = self.constraint_engine.validate_schedule(schedule)
        
        fairness = self._calc_fairness_score(schedule)
        fatigue = self._calc_fatigue_score(schedule)
        coverage = self._calc_coverage_score(schedule)
        risk_align = self._calc_risk_alignment_score(schedule)
        
        weights = self.params['fitness_weights']
        raw_fitness = (
            weights['fairness'] * fairness +
            weights['fatigue'] * fatigue +
            weights['coverage'] * coverage +
            weights['risk_alignment'] * risk_align
        )
        
        # Scaled penalty: setiap violation mengurangi sedikit,
        # tapi tidak meng-zero-kan fitness
        penalty = violation_count * 0.005
        total_fitness = max(0.0, raw_fitness - penalty)
        
        breakdown = {
            'total': round(total_fitness, 4),
            'raw': round(raw_fitness, 4),
            'fairness': fairness,
            'fatigue': fatigue,
            'coverage': coverage,
            'risk_alignment': risk_align,
            'violations': violation_count,
            'penalty': round(penalty, 4)
        }
        
        return total_fitness, breakdown
    
    # ─── SELECTION ─────────────────────────────────────────────
    
    def tournament_selection(self, population, fitnesses, k=None):
        k = k or self.params['tournament_size']
        indices = random.sample(range(len(population)), min(k, len(population)))
        best_idx = max(indices, key=lambda i: fitnesses[i])
        return copy.deepcopy(population[best_idx])
    
    # ─── CROSSOVER ─────────────────────────────────────────────
    
    def crossover(self, parent1, parent2):
        """Uniform crossover per hari."""
        if random.random() > self.params['crossover_rate']:
            return copy.deepcopy(parent1), copy.deepcopy(parent2)
        
        child1, child2 = {}, {}
        for day in self.days:
            if random.random() < 0.5:
                child1[day] = copy.deepcopy(parent1.get(day, {}))
                child2[day] = copy.deepcopy(parent2.get(day, {}))
            else:
                child1[day] = copy.deepcopy(parent2.get(day, {}))
                child2[day] = copy.deepcopy(parent1.get(day, {}))
        return child1, child2
    
    # ─── MUTATION ──────────────────────────────────────────────
    
    def mutate(self, individual):
        """
        Mutation operators:
        1. Swap: tukar 2 petugas antar lokasi
        2. Insert: pindah petugas dari lokasi surplus ke lokasi kurang
        3. Reassign: ganti petugas di satu slot dengan petugas baru
        """
        if random.random() > self.params['mutation_rate']:
            return individual
        
        schedule = copy.deepcopy(individual)
        mutation_type = random.choice(['swap', 'insert', 'reassign'])
        
        day = random.choice(self.days)
        shift = random.choice(self.shifts)
        
        if day not in schedule or shift not in schedule.get(day, {}):
            return schedule
        
        locs = list(schedule[day][shift].keys())
        
        if mutation_type == 'swap' and len(locs) >= 2:
            loc1, loc2 = random.sample(locs, 2)
            o1 = schedule[day][shift][loc1]
            o2 = schedule[day][shift][loc2]
            if o1 and o2:
                i1 = random.randrange(len(o1))
                i2 = random.randrange(len(o2))
                o1[i1], o2[i2] = o2[i2], o1[i1]
        
        elif mutation_type == 'insert' and locs:
            # Find a location with surplus and one with deficit
            deficits = [l for l in self.location_ids 
                       if len(schedule[day][shift].get(l, [])) < self.locations_dict[l]['min_officers']]
            surpluses = [l for l in locs 
                        if len(schedule[day][shift].get(l, [])) > self.locations_dict[l]['min_officers']]
            
            if deficits and surpluses:
                src = random.choice(surpluses)
                dst = random.choice(deficits)
                src_list = schedule[day][shift][src]
                if src_list:
                    ofc = src_list.pop(random.randrange(len(src_list)))
                    if dst not in schedule[day][shift]:
                        schedule[day][shift][dst] = []
                    if ofc not in schedule[day][shift][dst]:
                        schedule[day][shift][dst].append(ofc)
        
        elif mutation_type == 'reassign' and locs:
            loc = random.choice(locs)
            officers_at_loc = schedule[day][shift][loc]
            if officers_at_loc:
                # All officers already assigned in this shift
                assigned = set()
                for lid in schedule[day][shift]:
                    for oid in schedule[day][shift][lid]:
                        assigned.add(oid)
                
                # Find unassigned eligible officers
                available = [
                    oid for oid in self.officer_ids
                    if oid not in assigned
                    and day in self.officers_dict[oid].get('availability', [])
                ]
                
                if available:
                    old = random.choice(officers_at_loc)
                    new = random.choice(available)
                    idx = officers_at_loc.index(old)
                    officers_at_loc[idx] = new
        
        return schedule
    
    # ─── REPAIR FUNCTION ──────────────────────────────────────
    
    def repair(self, individual):
        """
        Perbaiki pelanggaran constraint setelah crossover/mutation.
        Respects: no-double-shift, availability, max hours, rest period,
        and 1 shift per officer per day.
        """
        schedule = copy.deepcopy(individual)
        
        # Build global officer tracking
        officer_weekly_shifts = {oid: 0 for oid in self.officer_ids}
        officer_day_assignment = {oid: {} for oid in self.officer_ids}  # oid -> {day: shift}
        
        # First pass: count existing valid assignments
        for day in self.days:
            if day not in schedule:
                schedule[day] = {}
            for shift in self.shifts:
                if shift not in schedule[day]:
                    schedule[day][shift] = {}
                
                # Remove duplicates within same shift
                seen = set()
                for loc_id in list(schedule[day][shift].keys()):
                    new_list = []
                    for oid in schedule[day][shift][loc_id]:
                        if oid not in seen:
                            seen.add(oid)
                            new_list.append(oid)
                    schedule[day][shift][loc_id] = new_list
                
                # Remove unavailable officers & enforce 1 shift per day
                for loc_id in list(schedule[day][shift].keys()):
                    new_list = []
                    for oid in schedule[day][shift][loc_id]:
                        ofc = self.officers_dict.get(oid)
                        if not ofc:
                            continue
                        if day not in ofc.get('availability', []):
                            continue
                        # Check if already assigned to different shift today
                        if day in officer_day_assignment[oid] and officer_day_assignment[oid][day] != shift:
                            continue
                        new_list.append(oid)
                    schedule[day][shift][loc_id] = new_list
                
                # Register valid assignments
                for loc_id in schedule[day][shift]:
                    for oid in schedule[day][shift][loc_id]:
                        if day not in officer_day_assignment[oid]:
                            officer_day_assignment[oid][day] = shift
                            officer_weekly_shifts[oid] += 1
        
        # Second pass: fill under-staffed locations
        for day in self.days:
            day_idx = self.days.index(day)
            for shift in self.shifts:
                # Rebuild assigned set for this shift
                assigned_this_shift = set()
                for loc_id in schedule[day][shift]:
                    for oid in schedule[day][shift][loc_id]:
                        assigned_this_shift.add(oid)
                
                for loc_id in self.location_ids:
                    if loc_id not in schedule[day][shift]:
                        schedule[day][shift][loc_id] = []
                    
                    loc = self.locations_dict[loc_id]
                    min_req = loc['min_officers']
                    current = schedule[day][shift][loc_id]
                    required_skills = set(loc.get('required_skills', []))
                    
                    attempts = 0
                    while len(current) < min_req and attempts < 30:
                        attempts += 1
                        
                        eligible = []
                        for oid in self.officer_ids:
                            if oid in assigned_this_shift:
                                continue
                            ofc = self.officers_dict[oid]
                            
                            # Check availability
                            if day not in ofc.get('availability', []):
                                continue
                            
                            # Check 1 shift per day
                            if day in officer_day_assignment[oid]:
                                continue
                            
                            # Check max hours
                            max_h = ofc.get('max_hours_per_week', 48)
                            if (officer_weekly_shifts[oid] + 1) * 8 > max_h:
                                continue
                            
                            # Check rest period: no MALAM yesterday -> PAGI today
                            if shift == 'PAGI' and day_idx > 0:
                                prev_day = self.days[day_idx - 1]
                                if officer_day_assignment[oid].get(prev_day) == 'MALAM':
                                    continue
                            
                            # Check rest period: no MALAM today -> PAGI tomorrow
                            if shift == 'MALAM' and day_idx < 6:
                                next_day = self.days[day_idx + 1]
                                if officer_day_assignment[oid].get(next_day) == 'PAGI':
                                    continue
                            
                            # Check skill match (soft - try with skills first)
                            ofc_skills = set(ofc.get('skills', []))
                            if attempts <= 15:  # First 15 attempts: require skill
                                if required_skills and not required_skills.intersection(ofc_skills):
                                    continue
                            
                            eligible.append(oid)
                        
                        if not eligible:
                            break
                        
                        # Pick officer with fewest shifts (fairness)
                        chosen = min(eligible, key=lambda oid: officer_weekly_shifts[oid])
                        current.append(chosen)
                        assigned_this_shift.add(chosen)
                        officer_day_assignment[chosen][day] = shift
                        officer_weekly_shifts[chosen] += 1
        
        return schedule
    

    # ─── MAIN EVOLUTION LOOP ──────────────────────────────────
    
    def run(self):
        """Jalankan algoritma genetika."""
        pop_size = self.params['population_size']
        generations = self.params['generations']
        elitism_count = max(1, int(pop_size * self.params['elitism_rate']))
        
        print(f"\n  Parameter GA:")
        print(f"    Population   : {pop_size}")
        print(f"    Generations  : {generations}")
        print(f"    Crossover    : {self.params['crossover_rate']}")
        print(f"    Mutation     : {self.params['mutation_rate']}")
        print(f"    Tournament   : {self.params['tournament_size']}")
        print(f"    Elitism      : {elitism_count} ({self.params['elitism_rate']*100}%)")
        print(f"    Min/Shift    : {self.min_per_shift} officers needed")
        print(f"    Available    : {len(self.officer_ids)} officers")
        print()
        
        # Inisialisasi populasi
        population = self.initialize_population()
        
        # Evaluasi awal
        fitnesses = []
        breakdowns = []
        for ind in population:
            f, b = self.calculate_fitness(ind)
            fitnesses.append(f)
            breakdowns.append(b)
        
        best_idx = max(range(len(fitnesses)), key=lambda i: fitnesses[i])
        print(f"  Gen 0  : Best={fitnesses[best_idx]:.4f}, "
              f"Avg={sum(fitnesses)/len(fitnesses):.4f}, "
              f"Violations={breakdowns[best_idx]['violations']}, "
              f"Coverage={breakdowns[best_idx]['coverage']:.2f}")
        
        # Evolution loop
        for gen in range(1, generations + 1):
            # Elitism
            elite_indices = sorted(range(len(fitnesses)),
                                   key=lambda i: fitnesses[i],
                                   reverse=True)[:elitism_count]
            new_population = [copy.deepcopy(population[i]) for i in elite_indices]
            
            while len(new_population) < pop_size:
                parent1 = self.tournament_selection(population, fitnesses)
                parent2 = self.tournament_selection(population, fitnesses)
                child1, child2 = self.crossover(parent1, parent2)
                child1 = self.mutate(child1)
                child2 = self.mutate(child2)
                child1 = self.repair(child1)
                child2 = self.repair(child2)
                new_population.append(child1)
                if len(new_population) < pop_size:
                    new_population.append(child2)
            
            population = new_population[:pop_size]
            fitnesses = []
            breakdowns = []
            for ind in population:
                f, b = self.calculate_fitness(ind)
                fitnesses.append(f)
                breakdowns.append(b)
            
            best_idx = max(range(len(fitnesses)), key=lambda i: fitnesses[i])
            best_f = fitnesses[best_idx]
            avg_f = sum(fitnesses) / len(fitnesses)
            
            gen_stat = {
                'generation': gen,
                'best_fitness': round(best_f, 4),
                'avg_fitness': round(avg_f, 4),
                'worst_fitness': round(min(fitnesses), 4),
                'best_breakdown': breakdowns[best_idx]
            }
            self.convergence_data.append(gen_stat)
            
            if best_f > self.best_fitness:
                self.best_fitness = best_f
                self.best_individual = copy.deepcopy(population[best_idx])
            
            if gen % 20 == 0 or gen == 1 or gen == generations:
                v = breakdowns[best_idx]['violations']
                c = breakdowns[best_idx]['coverage']
                print(f"  Gen {gen:3d}: Best={best_f:.4f}, "
                      f"Avg={avg_f:.4f}, Violations={v}, "
                      f"Coverage={c:.2f}")
        
        print(f"\n  ✅ Evolusi selesai!")
        print(f"  Best Fitness : {self.best_fitness:.4f}")
        
        _, final_bd = self.calculate_fitness(self.best_individual)
        print(f"  - Fairness   : {final_bd['fairness']:.4f}")
        print(f"  - Fatigue    : {final_bd['fatigue']:.4f}")
        print(f"  - Coverage   : {final_bd['coverage']:.4f}")
        print(f"  - Risk Align : {final_bd['risk_alignment']:.4f}")
        print(f"  - Violations : {final_bd['violations']}")
        
        return self.best_individual, self.best_fitness, self.convergence_data
    
    def get_officer_statistics(self, schedule):
        """Hitung statistik detail per petugas."""
        stats = []
        for ofc in self.officers:
            ofc_id = ofc['id']
            shift_counts = {'PAGI': 0, 'SIANG': 0, 'MALAM': 0}
            location_counts = {}
            working_days = set()
            
            for day in self.days:
                for shift in self.shifts:
                    for loc_id in schedule.get(day, {}).get(shift, {}):
                        if ofc_id in schedule[day][shift][loc_id]:
                            shift_counts[shift] += 1
                            working_days.add(day)
                            loc_name = self.locations_dict[loc_id]['name']
                            location_counts[loc_name] = location_counts.get(loc_name, 0) + 1
            
            total_shifts = sum(shift_counts.values())
            stats.append({
                'officer_id': ofc_id,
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
    
    def save_results(self, schedule, output_dir):
        """Simpan semua hasil ke output directory."""
        os.makedirs(output_dir, exist_ok=True)
        
        schedule_path = os.path.join(output_dir, "optimal_schedule.json")
        with open(schedule_path, 'w', encoding='utf-8') as f:
            json.dump(schedule, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Jadwal optimal disimpan: {schedule_path}")
        
        conv_path = os.path.join(output_dir, "ga_convergence.json")
        with open(conv_path, 'w', encoding='utf-8') as f:
            json.dump(self.convergence_data, f, indent=2)
        print(f"  ✓ Data konvergensi disimpan: {conv_path}")
        
        stats = self.get_officer_statistics(schedule)
        stats_path = os.path.join(output_dir, "officer_statistics.json")
        with open(stats_path, 'w', encoding='utf-8') as f:
            json.dump(stats, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Statistik petugas disimpan: {stats_path}")
        
        return schedule_path, conv_path, stats_path
