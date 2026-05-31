"""
=============================================================
  GENERATE DATA - Synthetic Data Generator
  Sistem Penjadwalan Petugas Keamanan Otomatis
=============================================================
Membuat data sintetis realistis untuk:
  - Data petugas keamanan (officers)
  - Data lokasi/pos jaga (locations)
  - Data historis insiden keamanan (historical incidents)
  - Konfigurasi shift
=============================================================
"""

import json
import csv
import os
import sys
import random
from datetime import datetime, timedelta

# Fix encoding untuk Windows console
sys.stdout.reconfigure(encoding='utf-8')


# Seed untuk reproducibility
random.seed(42)


def generate_officers(num_officers=30):
    """
    Generate data petugas keamanan sintetis.
    
    Setiap petugas memiliki:
    - id, nama, keahlian, ketersediaan, skor performa
    - batas maksimal jam kerja dan hari berturut-turut
    """
    first_names = [
        "Ahmad", "Budi", "Cahyo", "Dedi", "Eko",
        "Fajar", "Gunawan", "Haris", "Irfan", "Joko",
        "Kurniawan", "Lukman", "Maulana", "Nando", "Oka",
        "Prayoga", "Rizky", "Slamet", "Taufik", "Umar",
        "Vino", "Wahyu", "Yusuf", "Zaki", "Aldi",
        "Bagas", "Candra", "Dimas", "Fauzi", "Gilang"
    ]
    last_names = [
        "Prasetyo", "Wijaya", "Saputra", "Hidayat", "Nugroho",
        "Santoso", "Kurniawan", "Setiawan", "Purnama", "Ramadhan",
        "Surya", "Putra", "Firmansyah", "Wibowo", "Susanto",
        "Hakim", "Suryadi", "Pratama", "Permana", "Maulana",
        "Arifin", "Budiman", "Cahyadi", "Darmawan", "Fadillah",
        "Gunardi", "Hartono", "Ibrahim", "Junaedi", "Kusuma"
    ]
    
    all_skills = ["patrol", "surveillance", "emergency_response", "crowd_control"]
    days_of_week = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
    
    officers = []
    used_names = set()
    
    for i in range(num_officers):
        # Buat nama unik
        while True:
            name = f"{random.choice(first_names)} {random.choice(last_names)}"
            if name not in used_names:
                used_names.add(name)
                break
        
        # Setiap petugas punya 2-4 keahlian
        num_skills = random.randint(2, 4)
        skills = random.sample(all_skills, num_skills)
        
        # Ketersediaan: 6-7 hari per minggu (tinggi untuk feasibility)
        num_available_days = random.choice([6, 6, 6, 7, 7])
        availability = sorted(random.sample(days_of_week, num_available_days),
                              key=lambda d: days_of_week.index(d))
        
        officer = {
            "id": f"OFC-{i+1:03d}",
            "name": name,
            "skills": skills,
            "availability": availability,
            "performance_score": round(random.uniform(0.5, 1.0), 2),
            "max_hours_per_week": random.choice([48, 48, 48, 56]),  # Sebagian besar 48, beberapa 56
            "consecutive_days_limit": 5,
            "experience_years": random.randint(1, 15)
        }
        officers.append(officer)
    
    return officers


def generate_locations(num_locations=8):
    """
    Generate data lokasi/pos jaga.
    
    FEASIBILITY NOTE:
    Total min_officers per shift = 8.
    Dengan 30 petugas × ~6 shift/minggu = ~180 kapasitas.
    Kebutuhan: 8 × 3 shift × 7 hari = 168. 
    Margin: 180 - 168 = 12 slot slack. ✓
    """
    locations_data = [
        {
            "name": "Gerbang Utama",
            "type": "gate",
            "min_officers": 2,
            "required_skills": ["patrol", "crowd_control"],
            "base_risk_level": "high"
        },
        {
            "name": "Gedung A - Kantor Pusat",
            "type": "building",
            "min_officers": 1,
            "required_skills": ["surveillance"],
            "base_risk_level": "medium"
        },
        {
            "name": "Parkiran Utara",
            "type": "parking",
            "min_officers": 1,
            "required_skills": ["patrol"],
            "base_risk_level": "medium"
        },
        {
            "name": "Gudang Logistik",
            "type": "warehouse",
            "min_officers": 1,
            "required_skills": ["surveillance", "emergency_response"],
            "base_risk_level": "high"
        },
        {
            "name": "Area Perimeter Selatan",
            "type": "perimeter",
            "min_officers": 1,
            "required_skills": ["patrol"],
            "base_risk_level": "medium"
        },
        {
            "name": "Gedung B - Laboratorium",
            "type": "building",
            "min_officers": 1,
            "required_skills": ["surveillance", "emergency_response"],
            "base_risk_level": "high"
        },
        {
            "name": "Gerbang Belakang",
            "type": "gate",
            "min_officers": 1,
            "required_skills": ["patrol"],
            "base_risk_level": "low"
        },
        {
            "name": "Parkiran Selatan",
            "type": "parking",
            "min_officers": 1,
            "required_skills": ["patrol"],
            "base_risk_level": "low"
        }
    ]
    
    locations = []
    for i, loc in enumerate(locations_data[:num_locations]):
        loc["id"] = f"LOC-{i+1:03d}"
        locations.append(loc)
    
    return locations


def generate_shift_config():
    """
    Generate konfigurasi shift.
    3 shift per hari: Pagi, Siang, Malam.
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


def generate_historical_incidents(locations, num_incidents=500):
    """
    Generate data insiden historis untuk training model ML.
    
    Data dibuat dengan pola realistis:
    - Area high-risk punya lebih banyak insiden
    - Malam hari lebih rawan
    - Weekend cenderung lebih rawan di area tertentu
    """
    incident_types = [
        "pencurian", "vandalisme", "akses_tidak_sah",
        "kerusakan_fasilitas", "perkelahian", "kehilangan_barang",
        "parkir_ilegal", "gangguan_ketertiban", "kebakaran_kecil",
        "percobaan_masuk"
    ]
    
    severity_levels = ["low", "medium", "high"]
    shifts = ["PAGI", "SIANG", "MALAM"]
    days = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
    
    # Bobot insiden berdasarkan risk level lokasi
    risk_weights = {"high": 0.45, "medium": 0.35, "low": 0.20}
    
    # Bobot berdasarkan shift (malam lebih rawan)
    shift_weights = {"PAGI": 0.2, "SIANG": 0.3, "MALAM": 0.5}
    
    incidents = []
    start_date = datetime(2025, 1, 1)
    
    for _ in range(num_incidents):
        # Pilih lokasi berdasarkan risk weight
        loc_weights = [risk_weights[loc["base_risk_level"]] for loc in locations]
        total_w = sum(loc_weights)
        loc_weights = [w / total_w for w in loc_weights]
        location = random.choices(locations, weights=loc_weights, k=1)[0]
        
        # Pilih shift berdasarkan weight
        shift = random.choices(shifts, weights=[shift_weights[s] for s in shifts], k=1)[0]
        
        # Random tanggal dalam 12 bulan
        random_days_offset = random.randint(0, 364)
        incident_date = start_date + timedelta(days=random_days_offset)
        day_of_week = days[incident_date.weekday()]
        
        # Weekend modifier untuk severity
        is_weekend = day_of_week in ["Sabtu", "Minggu"]
        
        # Tentukan severity berdasarkan kombinasi faktor
        if location["base_risk_level"] == "high" and shift == "MALAM":
            severity_weights = [0.15, 0.35, 0.50]
        elif location["base_risk_level"] == "high" or shift == "MALAM":
            severity_weights = [0.25, 0.45, 0.30]
        elif is_weekend:
            severity_weights = [0.30, 0.45, 0.25]
        else:
            severity_weights = [0.50, 0.35, 0.15]
        
        severity = random.choices(severity_levels, weights=severity_weights, k=1)[0]
        
        # Tentukan risk_level outcome (target untuk ML)
        risk_score = 0
        if location["base_risk_level"] == "high":
            risk_score += 2
        elif location["base_risk_level"] == "medium":
            risk_score += 1
        
        if shift == "MALAM":
            risk_score += 2
        elif shift == "SIANG":
            risk_score += 1
        
        if is_weekend:
            risk_score += 1
        
        if severity == "high":
            risk_score += 2
        elif severity == "medium":
            risk_score += 1
        
        # Map score ke risk level
        if risk_score >= 5:
            risk_level = "high"
        elif risk_score >= 3:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        incident = {
            "incident_id": f"INC-{len(incidents)+1:04d}",
            "date": incident_date.strftime("%Y-%m-%d"),
            "day_of_week": day_of_week,
            "shift": shift,
            "location_id": location["id"],
            "location_name": location["name"],
            "location_type": location["type"],
            "incident_type": random.choice(incident_types),
            "severity": severity,
            "risk_level": risk_level,
            "is_weekend": is_weekend,
            "month": incident_date.month,
            "officers_on_duty": random.randint(1, 3),
            "response_time_minutes": round(random.uniform(1.0, 15.0), 1)
        }
        incidents.append(incident)
    
    return incidents


def save_data(officers, locations, shift_config, incidents):
    """Simpan semua data ke folder data/"""
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)
    
    # Simpan officers
    with open(os.path.join(data_dir, "officers.json"), "w", encoding="utf-8") as f:
        json.dump(officers, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Data petugas disimpan: {len(officers)} petugas")
    
    # Simpan locations
    with open(os.path.join(data_dir, "locations.json"), "w", encoding="utf-8") as f:
        json.dump(locations, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Data lokasi disimpan: {len(locations)} lokasi")
    
    # Simpan shift config
    with open(os.path.join(data_dir, "shift_config.json"), "w", encoding="utf-8") as f:
        json.dump(shift_config, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Konfigurasi shift disimpan: {len(shift_config['shifts'])} shift")
    
    # Simpan incidents sebagai CSV
    csv_path = os.path.join(data_dir, "historical_incidents.csv")
    if incidents:
        fieldnames = list(incidents[0].keys())
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(incidents)
    print(f"  ✓ Data insiden historis disimpan: {len(incidents)} insiden")
    
    # Print feasibility check
    total_min = sum(l['min_officers'] for l in locations)
    shifts_count = len(shift_config['shifts'])
    needed = total_min * shifts_count * 7
    capacity = len(officers) * 6  # Assume avg 6 shifts/week
    print(f"\n  📊 Feasibility Check:")
    print(f"     Min petugas/shift: {total_min}")
    print(f"     Slot dibutuhkan/minggu: {needed}")
    print(f"     Kapasitas petugas: ~{capacity}")
    print(f"     Status: {'✅ FEASIBLE' if capacity >= needed else '⚠️ TIGHT'}")
    
    return data_dir


def main():
    """Main function untuk generate semua data sintetis."""
    print("=" * 60)
    print("  GENERATE DATA SINTETIS")
    print("  Sistem Penjadwalan Petugas Keamanan")
    print("=" * 60)
    print()
    
    print("[1/4] Generating data petugas keamanan...")
    officers = generate_officers(num_officers=30)
    
    print("[2/4] Generating data lokasi/pos jaga...")
    locations = generate_locations(num_locations=8)
    
    print("[3/4] Generating konfigurasi shift...")
    shift_config = generate_shift_config()
    
    print("[4/4] Generating data insiden historis...")
    incidents = generate_historical_incidents(locations, num_incidents=500)
    
    print()
    print("Menyimpan data...")
    data_dir = save_data(officers, locations, shift_config, incidents)
    
    print()
    print(f"✅ Semua data berhasil di-generate di: {data_dir}")
    print()
    
    # Tampilkan ringkasan
    print("=" * 60)
    print("  RINGKASAN DATA")
    print("=" * 60)
    print(f"  Jumlah Petugas    : {len(officers)}")
    print(f"  Jumlah Lokasi     : {len(locations)}")
    print(f"  Jumlah Shift/hari : {len(shift_config['shifts'])}")
    print(f"  Jumlah Insiden    : {len(incidents)}")
    print(f"  Slot Jadwal/minggu: {7 * len(shift_config['shifts']) * len(locations)}")
    print("=" * 60)
    
    return officers, locations, shift_config, incidents


if __name__ == "__main__":
    main()
