"""
=============================================================
  GENERATE DATA - Data Generator untuk Mall
  Sistem Penjadwalan Satpam Mall Otomatis
=============================================================
Membuat data sintetis realistis untuk:
  - Data satpam mall (officers)
  - Data area/pos jaga mall (locations)
  - Konfigurasi shift
=============================================================
"""

import json
import os
import sys
import random

# Fix encoding untuk Windows console
sys.stdout.reconfigure(encoding='utf-8')

# Seed untuk reproducibility
random.seed(42)


def generate_officers(num_officers=25):
    """
    Generate data satpam mall sintetis.
    
    25 satpam dengan:
    - Nama Indonesia
    - Keahlian: patrol, surveillance, customer_service, emergency_response
    - Ketersediaan: 5-7 hari/minggu
    - Skor performa, pengalaman
    
    Feasibility: 25 × 6 shift/minggu = 150 kapasitas > 126 needed ✓
    """
    first_names = [
        "Ahmad", "Budi", "Cahyo", "Dedi", "Eko",
        "Fajar", "Gunawan", "Haris", "Irfan", "Joko",
        "Kurniawan", "Lukman", "Maulana", "Nando", "Oka",
        "Prayoga", "Rizky", "Slamet", "Taufik", "Umar",
        "Wahyu", "Yusuf", "Zaki", "Aldi", "Bagas"
    ]
    last_names = [
        "Prasetyo", "Wijaya", "Saputra", "Hidayat", "Nugroho",
        "Santoso", "Kurniawan", "Setiawan", "Purnama", "Ramadhan",
        "Surya", "Putra", "Firmansyah", "Wibowo", "Susanto",
        "Hakim", "Suryadi", "Pratama", "Permana", "Kusuma",
        "Arifin", "Budiman", "Hartono", "Cahyadi", "Darmawan"
    ]
    
    all_skills = ["patrol", "surveillance", "customer_service", "emergency_response"]
    days_of_week = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
    
    officers = []
    used_names = set()
    
    for i in range(num_officers):
        # Buat nama unik dengan fallback untuk menghindari infinite loop
        name = None
        for attempt in range(50):
            if attempt == 0:
                candidate = f"{first_names[i % len(first_names)]} {last_names[i % len(last_names)]}"
            else:
                candidate = f"{random.choice(first_names)} {random.choice(last_names)}"
            if candidate not in used_names:
                name = candidate
                used_names.add(name)
                break
        # Fallback: gunakan suffix angka jika semua kombinasi sudah terpakai
        if name is None:
            name = f"{first_names[i % len(first_names)]} {last_names[i % len(last_names)]} {i+1}"
            used_names.add(name)
        
        # Setiap satpam punya 2-4 keahlian
        num_skills = random.randint(2, 4)
        skills = random.sample(all_skills, num_skills)
        
        # Ketersediaan: 5-7 hari per minggu
        num_available_days = random.choice([5, 6, 6, 7, 7])
        availability = sorted(random.sample(days_of_week, num_available_days),
                              key=lambda d: days_of_week.index(d))
        
        officer = {
            "id": f"SEC-{i+1:03d}",
            "name": name,
            "skills": skills,
            "availability": availability,
            "performance_score": round(random.uniform(0.6, 1.0), 2),
            "max_hours_per_week": 48,
            "consecutive_days_limit": 5,
            "experience_years": random.randint(1, 12)
        }
        officers.append(officer)
    
    return officers


def generate_locations():
    """
    Generate data 8 area mall.
    
    Total min_officers per shift = 9
    Dengan 20 satpam × ~6 shift/minggu = ~120 kapasitas
    Kebutuhan: 9 × 3 shift × 7 hari = 189
    Dengan satpam bisa 1 shift/hari × 6 hari = 120...
    
    Adjustment: 20 satpam, masing-masing bekerja ~6 hari/minggu
    = 120 shift tersedia. 9 × 3 × 7 = 189 needed.
    Agar feasible: total min per shift harus <= 120/21 ≈ 5.7 → 5-6 per shift
    
    Revised: total min = 6 per shift
    6 × 21 = 126 ≤ 120 ... masih tight
    
    Let's go with total min = 5 per shift:
    5 × 21 = 105 ≤ 120 ✓ (15 slot slack)
    """
    locations_data = [
        {
            "name": "Pintu Masuk Utama & Lobby",
            "type": "entrance",
            "min_officers": 1,
            "required_skills": ["patrol", "customer_service"],
            "base_risk_level": "high",
            "description": "Area utama keluar-masuk pengunjung, crowd control"
        },
        {
            "name": "Area Parkir Basement",
            "type": "parking",
            "min_officers": 1,
            "required_skills": ["patrol"],
            "base_risk_level": "medium",
            "description": "Parkir kendaraan 3 lantai basement"
        },
        {
            "name": "Food Court Lt. 3",
            "type": "food_court",
            "min_officers": 1,
            "required_skills": ["patrol", "customer_service"],
            "base_risk_level": "medium",
            "description": "Area makan dengan 30+ tenant"
        },
        {
            "name": "Zona Elektronik & Gadget",
            "type": "retail_high",
            "min_officers": 1,
            "required_skills": ["surveillance"],
            "base_risk_level": "high",
            "description": "Toko elektronik bernilai tinggi"
        },
        {
            "name": "Zona Perhiasan & Luxury",
            "type": "retail_high",
            "min_officers": 1,
            "required_skills": ["surveillance"],
            "base_risk_level": "high",
            "description": "Toko perhiasan dan brand luxury"
        },
        {
            "name": "Loading Dock & Gudang",
            "type": "service",
            "min_officers": 0,
            "required_skills": ["patrol"],
            "base_risk_level": "medium",
            "description": "Area bongkar muat barang tenant"
        },
        {
            "name": "Area ATM & Money Changer",
            "type": "finance",
            "min_officers": 1,
            "required_skills": ["surveillance", "emergency_response"],
            "base_risk_level": "high",
            "description": "Deretan ATM dan penukaran uang"
        },
        {
            "name": "Pintu Darurat & Tangga",
            "type": "emergency",
            "min_officers": 0,
            "required_skills": ["patrol", "emergency_response"],
            "base_risk_level": "low",
            "description": "Akses darurat dan jalur evakuasi"
        }
    ]
    
    locations = []
    for i, loc in enumerate(locations_data):
        loc["id"] = f"AREA-{i+1:03d}"
        locations.append(loc)
    
    return locations


def generate_shift_config():
    """
    Generate konfigurasi shift mall.
    Mall buka jam 10:00-22:00, tapi satpam mulai lebih awal.
    """
    return {
        "shifts": [
            {
                "id": "PAGI",
                "name": "Shift Pagi",
                "start_time": "06:00",
                "end_time": "14:00",
                "duration_hours": 8
            },
            {
                "id": "SIANG",
                "name": "Shift Siang",
                "start_time": "14:00",
                "end_time": "22:00",
                "duration_hours": 8
            },
            {
                "id": "MALAM",
                "name": "Shift Malam",
                "start_time": "22:00",
                "end_time": "06:00",
                "duration_hours": 8
            }
        ],
        "days": ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"],
        "planning_horizon_days": 7
    }


def save_data(officers, locations, shift_config):
    """Simpan semua data ke folder data/"""
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)
    
    # Simpan officers
    with open(os.path.join(data_dir, "officers.json"), "w", encoding="utf-8") as f:
        json.dump(officers, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Data satpam disimpan: {len(officers)} satpam")
    
    # Simpan locations
    with open(os.path.join(data_dir, "locations.json"), "w", encoding="utf-8") as f:
        json.dump(locations, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Data area mall disimpan: {len(locations)} area")
    
    # Simpan shift config
    with open(os.path.join(data_dir, "shift_config.json"), "w", encoding="utf-8") as f:
        json.dump(shift_config, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Konfigurasi shift disimpan: {len(shift_config['shifts'])} shift")
    
    # Feasibility check
    total_min = sum(l['min_officers'] for l in locations)
    needed = total_min * len(shift_config['shifts']) * 7
    capacity = len(officers) * 6  # Avg 6 shifts/week
    print(f"\n  📊 Feasibility Check:")
    print(f"     Min satpam/shift : {total_min}")
    print(f"     Slot needed/week : {needed}")
    print(f"     Kapasitas satpam : ~{capacity}")
    print(f"     Status: {'✅ FEASIBLE' if capacity >= needed else '⚠️ TIGHT'}")
    
    return data_dir


def main():
    """Main function untuk generate semua data."""
    print("=" * 60)
    print("  GENERATE DATA - SATPAM MALL")
    print("  Sistem Penjadwalan Otomatis")
    print("=" * 60)
    print()
    
    print("[1/3] Generating data satpam mall...")
    officers = generate_officers(num_officers=25)
    
    print("[2/3] Generating data area mall...")
    locations = generate_locations()
    
    print("[3/3] Generating konfigurasi shift...")
    shift_config = generate_shift_config()
    
    print()
    print("Menyimpan data...")
    data_dir = save_data(officers, locations, shift_config)
    
    print()
    print(f"✅ Semua data berhasil di-generate di: {data_dir}")
    print()
    
    print("=" * 60)
    print("  RINGKASAN DATA")
    print("=" * 60)
    print(f"  Jumlah Satpam     : {len(officers)}")
    print(f"  Jumlah Area Mall  : {len(locations)}")
    print(f"  Jumlah Shift/hari : {len(shift_config['shifts'])}")
    total_slots = 7 * len(shift_config['shifts']) * len(locations)
    print(f"  Slot Jadwal/minggu: {total_slots}")
    print("=" * 60)
    
    return officers, locations, shift_config


if __name__ == "__main__":
    main()
