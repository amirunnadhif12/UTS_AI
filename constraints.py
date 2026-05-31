"""
=============================================================
  CONSTRAINT ENGINE - Hard Rules Validator
  Sistem Penjadwalan Petugas Keamanan Otomatis
=============================================================
Memastikan semua aturan keras terpenuhi:
  1. Max Hours       - Maks 48 jam/minggu per petugas
  2. Rest Period     - Min 8 jam istirahat antar shift
  3. Consecutive Days- Maks 5 hari kerja berturut-turut
  4. Day Off         - Min 1 hari libur per minggu
  5. Min Officers    - Setiap pos terisi >= minimum
  6. Skill Match     - Keahlian petugas sesuai pos
  7. Availability    - Petugas hanya di hari tersedia
  8. No Double Shift - Tidak di 2 pos bersamaan
=============================================================
"""


class ConstraintEngine:
    """
    Mesin validasi constraint untuk jadwal petugas keamanan.
    Memvalidasi 8 aturan keras (hard constraints).
    """
    
    def __init__(self, officers, locations, shift_config):
        """
        Args:
            officers: List of officer dicts
            locations: List of location dicts
            shift_config: Shift configuration dict
        """
        self.officers = {o['id']: o for o in officers}
        self.locations = {l['id']: l for l in locations}
        self.shift_config = shift_config
        self.days = shift_config['days']
        self.shifts = [s['id'] for s in shift_config['shifts']]
        self.shift_duration = shift_config['shifts'][0]['duration_hours']  # 8 jam
        
        # Urutan shift untuk cek rest period
        self.shift_order = {s['id']: i for i, s in enumerate(shift_config['shifts'])}
    
    def validate_schedule(self, schedule):
        """
        Validasi jadwal terhadap semua 8 constraint.
        
        Args:
            schedule: Dict format:
                schedule[day][shift][location_id] = [officer_id, ...]
        
        Returns:
            tuple: (is_valid, violations_list, violation_count)
        """
        violations = []
        
        violations.extend(self._check_max_hours(schedule))
        violations.extend(self._check_rest_period(schedule))
        violations.extend(self._check_consecutive_days(schedule))
        violations.extend(self._check_day_off(schedule))
        violations.extend(self._check_min_officers(schedule))
        violations.extend(self._check_skill_match(schedule))
        violations.extend(self._check_availability(schedule))
        violations.extend(self._check_no_double_shift(schedule))
        
        is_valid = len(violations) == 0
        return is_valid, violations, len(violations)
    
    def _get_officer_shifts(self, schedule, officer_id):
        """Dapatkan semua shift yang ditugaskan ke petugas tertentu."""
        assignments = []
        for day_idx, day in enumerate(self.days):
            if day not in schedule:
                continue
            for shift in self.shifts:
                if shift not in schedule[day]:
                    continue
                for loc_id, officer_list in schedule[day][shift].items():
                    if officer_id in officer_list:
                        assignments.append({
                            'day': day,
                            'day_idx': day_idx,
                            'shift': shift,
                            'shift_idx': self.shift_order[shift],
                            'location': loc_id
                        })
        return assignments
    
    def _check_max_hours(self, schedule):
        """
        Constraint 1: Petugas tidak boleh melebihi max_hours_per_week.
        """
        violations = []
        for ofc_id, ofc in self.officers.items():
            assignments = self._get_officer_shifts(schedule, ofc_id)
            total_hours = len(assignments) * self.shift_duration
            max_hours = ofc.get('max_hours_per_week', 48)
            
            if total_hours > max_hours:
                violations.append({
                    'constraint': 'max_hours',
                    'officer': ofc_id,
                    'detail': f"{ofc['name']} bekerja {total_hours} jam (maks {max_hours})"
                })
        return violations
    
    def _check_rest_period(self, schedule):
        """
        Constraint 2: Minimal 8 jam istirahat antar shift.
        Pelanggaran: shift MALAM dilanjutkan shift PAGI keesokan hari.
        """
        violations = []
        for ofc_id in self.officers:
            assignments = self._get_officer_shifts(schedule, ofc_id)
            
            # Sort berdasarkan hari dan shift
            assignments.sort(key=lambda a: (a['day_idx'], a['shift_idx']))
            
            for i in range(len(assignments) - 1):
                curr = assignments[i]
                next_a = assignments[i + 1]
                
                # Cek MALAM hari ini → PAGI besok
                if (curr['shift'] == 'MALAM' and 
                    next_a['shift'] == 'PAGI' and
                    next_a['day_idx'] == curr['day_idx'] + 1):
                    violations.append({
                        'constraint': 'rest_period',
                        'officer': ofc_id,
                        'detail': f"{self.officers[ofc_id]['name']}: MALAM {curr['day']} → PAGI {next_a['day']} (kurang istirahat)"
                    })
        return violations
    
    def _check_consecutive_days(self, schedule):
        """
        Constraint 3: Maks hari kerja berturut-turut sesuai limit petugas.
        """
        violations = []
        for ofc_id, ofc in self.officers.items():
            assignments = self._get_officer_shifts(schedule, ofc_id)
            working_days = set(a['day_idx'] for a in assignments)
            
            limit = ofc.get('consecutive_days_limit', 5)
            
            # Cek consecutive days
            consecutive = 0
            max_consecutive = 0
            for day_idx in range(7):
                if day_idx in working_days:
                    consecutive += 1
                    max_consecutive = max(max_consecutive, consecutive)
                else:
                    consecutive = 0
            
            if max_consecutive > limit:
                violations.append({
                    'constraint': 'consecutive_days',
                    'officer': ofc_id,
                    'detail': f"{ofc['name']}: {max_consecutive} hari berturut (maks {limit})"
                })
        return violations
    
    def _check_day_off(self, schedule):
        """
        Constraint 4: Minimal 1 hari libur per minggu.
        """
        violations = []
        for ofc_id, ofc in self.officers.items():
            assignments = self._get_officer_shifts(schedule, ofc_id)
            working_days = set(a['day_idx'] for a in assignments)
            
            if len(working_days) >= 7:
                violations.append({
                    'constraint': 'day_off',
                    'officer': ofc_id,
                    'detail': f"{ofc['name']} tidak memiliki hari libur"
                })
        return violations
    
    def _check_min_officers(self, schedule):
        """
        Constraint 5: Setiap pos terisi >= jumlah minimal petugas.
        """
        violations = []
        for day in self.days:
            if day not in schedule:
                continue
            for shift in self.shifts:
                if shift not in schedule[day]:
                    continue
                for loc_id, loc in self.locations.items():
                    officer_list = schedule[day][shift].get(loc_id, [])
                    min_required = loc['min_officers']
                    
                    if len(officer_list) < min_required:
                        violations.append({
                            'constraint': 'min_officers',
                            'location': loc_id,
                            'day': day,
                            'shift': shift,
                            'detail': f"{loc['name']} {day} {shift}: {len(officer_list)}/{min_required} petugas"
                        })
        return violations
    
    def _check_skill_match(self, schedule):
        """
        Constraint 6: Petugas harus memiliki keahlian yang dibutuhkan pos.
        Minimal satu skill yang dibutuhkan harus dimiliki.
        """
        violations = []
        for day in self.days:
            if day not in schedule:
                continue
            for shift in self.shifts:
                if shift not in schedule[day]:
                    continue
                for loc_id in schedule[day][shift]:
                    loc = self.locations.get(loc_id)
                    if not loc:
                        continue
                    required_skills = set(loc.get('required_skills', []))
                    if not required_skills:
                        continue
                    
                    for ofc_id in schedule[day][shift][loc_id]:
                        ofc = self.officers.get(ofc_id)
                        if not ofc:
                            continue
                        ofc_skills = set(ofc.get('skills', []))
                        
                        if not required_skills.intersection(ofc_skills):
                            violations.append({
                                'constraint': 'skill_match',
                                'officer': ofc_id,
                                'location': loc_id,
                                'detail': f"{ofc['name']} tidak punya skill untuk {loc['name']} (butuh: {required_skills})"
                            })
        return violations
    
    def _check_availability(self, schedule):
        """
        Constraint 7: Petugas hanya dijadwalkan di hari tersedia.
        """
        violations = []
        for ofc_id, ofc in self.officers.items():
            available_days = set(ofc.get('availability', []))
            assignments = self._get_officer_shifts(schedule, ofc_id)
            
            for a in assignments:
                if a['day'] not in available_days:
                    violations.append({
                        'constraint': 'availability',
                        'officer': ofc_id,
                        'detail': f"{ofc['name']} dijadwalkan di {a['day']} tapi tidak tersedia"
                    })
        return violations
    
    def _check_no_double_shift(self, schedule):
        """
        Constraint 8: Petugas tidak boleh di 2 pos bersamaan (hari & shift sama).
        """
        violations = []
        for day in self.days:
            if day not in schedule:
                continue
            for shift in self.shifts:
                if shift not in schedule[day]:
                    continue
                
                # Track officer assignments per shift
                officer_locations = {}
                for loc_id, officer_list in schedule[day][shift].items():
                    for ofc_id in officer_list:
                        if ofc_id in officer_locations:
                            violations.append({
                                'constraint': 'no_double_shift',
                                'officer': ofc_id,
                                'detail': f"{self.officers[ofc_id]['name']} di 2 pos ({officer_locations[ofc_id]} & {loc_id}) {day} {shift}"
                            })
                        else:
                            officer_locations[ofc_id] = loc_id
        return violations
    
    def count_violations_by_type(self, violations):
        """Hitung jumlah pelanggaran per tipe constraint."""
        counts = {}
        for v in violations:
            c = v['constraint']
            counts[c] = counts.get(c, 0) + 1
        return counts
    
    def get_constraint_summary(self, schedule):
        """
        Dapatkan ringkasan status semua constraint.
        
        Returns:
            dict: Summary per constraint
        """
        is_valid, violations, total = self.validate_schedule(schedule)
        counts = self.count_violations_by_type(violations)
        
        constraint_names = {
            'max_hours': 'Maks Jam Kerja (48 jam/minggu)',
            'rest_period': 'Periode Istirahat (8 jam)',
            'consecutive_days': 'Hari Kerja Berturut-turut',
            'day_off': 'Hari Libur Minimum',
            'min_officers': 'Petugas Minimum per Pos',
            'skill_match': 'Kesesuaian Keahlian',
            'availability': 'Ketersediaan Petugas',
            'no_double_shift': 'Tidak Double Shift'
        }
        
        summary = {}
        for key, name in constraint_names.items():
            summary[key] = {
                'name': name,
                'violations': counts.get(key, 0),
                'status': '✅ Terpenuhi' if counts.get(key, 0) == 0 else '❌ Dilanggar'
            }
        
        return {
            'is_valid': is_valid,
            'total_violations': total,
            'constraints': summary
        }
