"""
=============================================================
  ML MODEL - Random Forest Classifier
  Sistem Penjadwalan Petugas Keamanan Otomatis
=============================================================
Memprediksi tingkat kerawanan area berdasarkan:
  - Lokasi (ID dan tipe)
  - Hari (weekday/weekend)
  - Shift (pagi/siang/malam)
  - Data historis insiden

Output: risk_predictions.json untuk setiap kombinasi
        (lokasi × hari × shift)
=============================================================
"""

import json
import os
import sys
import numpy as np
import pandas as pd

# Fix encoding untuk Windows console
sys.stdout.reconfigure(encoding='utf-8')

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score
)
from sklearn.preprocessing import LabelEncoder
import joblib


class RiskPredictor:
    """
    Model Machine Learning untuk memprediksi tingkat kerawanan area.
    Menggunakan Random Forest Classifier yang dilatih dari data historis.
    """
    
    def __init__(self):
        self.model = None
        self.label_encoders = {}
        self.feature_names = []
        self.evaluation_results = {}
    
    def load_and_prepare_data(self, incidents_csv_path, locations_json_path):
        """
        Load data insiden historis dan persiapkan untuk training.
        
        Args:
            incidents_csv_path: Path ke file CSV insiden
            locations_json_path: Path ke file JSON lokasi
            
        Returns:
            X: Feature matrix
            y: Target labels (encoded)
            feature_names: Nama-nama fitur
        """
        print("  Loading data insiden historis...")
        df = pd.read_csv(incidents_csv_path)
        
        print(f"  Total data: {len(df)} records")
        print(f"  Distribusi risk level:")
        for level, count in df['risk_level'].value_counts().items():
            print(f"    - {level}: {count} ({count/len(df)*100:.1f}%)")
        
        # Load locations untuk enrichment
        with open(locations_json_path, 'r', encoding='utf-8') as f:
            locations = json.load(f)
        
        loc_type_map = {loc['id']: loc['type'] for loc in locations}
        loc_risk_map = {loc['id']: loc['base_risk_level'] for loc in locations}
        
        # Feature Engineering
        print("\n  Feature Engineering...")
        
        # Encode categorical features
        self.label_encoders['location_id'] = LabelEncoder()
        df['location_id_encoded'] = self.label_encoders['location_id'].fit_transform(df['location_id'])
        
        self.label_encoders['shift'] = LabelEncoder()
        df['shift_encoded'] = self.label_encoders['shift'].fit_transform(df['shift'])
        
        self.label_encoders['location_type'] = LabelEncoder()
        df['location_type_encoded'] = self.label_encoders['location_type'].fit_transform(df['location_type'])
        
        # Day of week encoding
        day_map = {
            "Senin": 0, "Selasa": 1, "Rabu": 2, "Kamis": 3,
            "Jumat": 4, "Sabtu": 5, "Minggu": 6
        }
        df['day_encoded'] = df['day_of_week'].map(day_map)
        
        # Boolean features
        df['is_weekend_int'] = df['is_weekend'].astype(int)
        
        # Aggregated features: jumlah insiden historis per lokasi
        incident_counts = df.groupby('location_id').size().reset_index(name='historical_incident_count')
        df = df.merge(incident_counts, on='location_id', how='left')
        
        # Aggregated: rata-rata severity per lokasi-shift
        severity_map = {"low": 0, "medium": 1, "high": 2}
        df['severity_numeric'] = df['severity'].map(severity_map)
        avg_severity = df.groupby(['location_id', 'shift'])['severity_numeric'].mean().reset_index(
            name='avg_severity_loc_shift'
        )
        df = df.merge(avg_severity, on=['location_id', 'shift'], how='left')
        
        # Base risk level encoding
        base_risk_map = {"low": 0, "medium": 1, "high": 2}
        df['base_risk_encoded'] = df['location_id'].map(loc_risk_map).map(base_risk_map)
        
        # Pilih fitur
        self.feature_names = [
            'location_id_encoded',
            'location_type_encoded',
            'day_encoded',
            'shift_encoded',
            'is_weekend_int',
            'month',
            'historical_incident_count',
            'avg_severity_loc_shift',
            'base_risk_encoded'
        ]
        
        X = df[self.feature_names].values
        
        # Encode target
        self.label_encoders['risk_level'] = LabelEncoder()
        y = self.label_encoders['risk_level'].fit_transform(df['risk_level'])
        
        print(f"  Fitur yang digunakan: {len(self.feature_names)}")
        for fname in self.feature_names:
            print(f"    - {fname}")
        
        return X, y, df
    
    def train(self, X, y):
        """
        Train Random Forest Classifier dengan cross-validation.
        
        Args:
            X: Feature matrix
            y: Target labels
            
        Returns:
            dict: Evaluation results
        """
        print("\n  Training Random Forest Classifier...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"  Training set: {len(X_train)} samples")
        print(f"  Test set    : {len(X_test)} samples")
        
        # Train model
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluasi pada test set
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n  Accuracy: {accuracy:.4f} ({accuracy*100:.1f}%)")
        
        # Cross-validation
        cv_scores = cross_val_score(self.model, X, y, cv=5, scoring='accuracy')
        print(f"  Cross-validation (5-fold): {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
        
        # Classification report
        target_names = self.label_encoders['risk_level'].classes_
        report = classification_report(y_test, y_pred, target_names=target_names, output_dict=True)
        report_text = classification_report(y_test, y_pred, target_names=target_names)
        print(f"\n  Classification Report:")
        print("  " + report_text.replace("\n", "\n  "))
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        print(f"  Confusion Matrix:")
        print(f"  {cm}")
        
        # Feature importance
        importances = self.model.feature_importances_
        feature_importance = sorted(
            zip(self.feature_names, importances),
            key=lambda x: x[1],
            reverse=True
        )
        print(f"\n  Feature Importance:")
        for fname, imp in feature_importance:
            bar = "█" * int(imp * 40)
            print(f"    {fname:30s} {imp:.4f} {bar}")
        
        # Simpan evaluation results
        self.evaluation_results = {
            "accuracy": round(accuracy, 4),
            "cv_mean": round(cv_scores.mean(), 4),
            "cv_std": round(cv_scores.std(), 4),
            "cv_scores": [round(s, 4) for s in cv_scores.tolist()],
            "classification_report": report,
            "confusion_matrix": cm.tolist(),
            "feature_importance": [
                {"feature": fname, "importance": round(imp, 4)}
                for fname, imp in feature_importance
            ],
            "target_names": target_names.tolist(),
            "n_estimators": 100,
            "train_size": len(X_train),
            "test_size": len(X_test)
        }
        
        return self.evaluation_results
    
    def predict_risk_for_schedule(self, locations, shift_config):
        """
        Generate prediksi risiko untuk setiap kombinasi
        (lokasi × hari × shift) untuk 1 minggu.
        
        Args:
            locations: List of location dicts
            shift_config: Shift configuration dict
            
        Returns:
            dict: Risk predictions per slot
        """
        print("\n  Generating risk predictions untuk jadwal mingguan...")
        
        days = shift_config['days']
        shifts = [s['id'] for s in shift_config['shifts']]
        day_map = {
            "Senin": 0, "Selasa": 1, "Rabu": 2, "Kamis": 3,
            "Jumat": 4, "Sabtu": 5, "Minggu": 6
        }
        
        risk_map = {"low": 0, "medium": 1, "high": 2}
        predictions = {}
        
        for day in days:
            predictions[day] = {}
            for shift in shifts:
                predictions[day][shift] = {}
                for loc in locations:
                    # Buat feature vector
                    loc_id_enc = self.label_encoders['location_id'].transform([loc['id']])[0]
                    loc_type_enc = self.label_encoders['location_type'].transform([loc['type']])[0]
                    shift_enc = self.label_encoders['shift'].transform([shift])[0]
                    day_enc = day_map[day]
                    is_weekend = 1 if day in ["Sabtu", "Minggu"] else 0
                    month = 6  # Default bulan saat ini
                    
                    # Approximate historical count dan avg severity
                    hist_count = 60  # Rata-rata
                    avg_sev = 1.0    # Medium default
                    base_risk = risk_map.get(loc['base_risk_level'], 1)
                    
                    features = np.array([[
                        loc_id_enc, loc_type_enc, day_enc, shift_enc,
                        is_weekend, month, hist_count, avg_sev, base_risk
                    ]])
                    
                    # Prediksi
                    pred = self.model.predict(features)[0]
                    proba = self.model.predict_proba(features)[0]
                    
                    risk_label = self.label_encoders['risk_level'].inverse_transform([pred])[0]
                    
                    predictions[day][shift][loc['id']] = {
                        "risk_level": risk_label,
                        "risk_score": int(pred),
                        "probabilities": {
                            label: round(float(p), 4)
                            for label, p in zip(
                                self.label_encoders['risk_level'].classes_,
                                proba
                            )
                        },
                        "location_name": loc['name'],
                        "recommended_officers": loc['min_officers'] + (1 if risk_label == "high" else 0)
                    }
        
        # Hitung statistik
        risk_counts = {"low": 0, "medium": 0, "high": 0}
        total_slots = 0
        for day in predictions:
            for shift in predictions[day]:
                for loc_id in predictions[day][shift]:
                    risk_counts[predictions[day][shift][loc_id]["risk_level"]] += 1
                    total_slots += 1
        
        print(f"  Total slot jadwal: {total_slots}")
        print(f"  Distribusi prediksi risiko:")
        for level, count in risk_counts.items():
            print(f"    - {level}: {count} ({count/total_slots*100:.1f}%)")
        
        return predictions
    
    def save_model(self, model_dir):
        """Simpan trained model ke disk."""
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, "risk_model.pkl")
        joblib.dump({
            'model': self.model,
            'label_encoders': self.label_encoders,
            'feature_names': self.feature_names
        }, model_path)
        print(f"  ✓ Model disimpan: {model_path}")
        return model_path
    
    def save_predictions(self, predictions, data_dir):
        """Simpan prediksi risiko ke JSON."""
        pred_path = os.path.join(data_dir, "risk_predictions.json")
        with open(pred_path, 'w', encoding='utf-8') as f:
            json.dump(predictions, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Prediksi risiko disimpan: {pred_path}")
        return pred_path
    
    def save_evaluation(self, output_dir):
        """Simpan hasil evaluasi model ke JSON."""
        os.makedirs(output_dir, exist_ok=True)
        eval_path = os.path.join(output_dir, "ml_evaluation.json")
        with open(eval_path, 'w', encoding='utf-8') as f:
            json.dump(self.evaluation_results, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Evaluasi model disimpan: {eval_path}")
        return eval_path


def main():
    """Main function untuk training dan prediksi."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "data")
    model_dir = os.path.join(base_dir, "model")
    output_dir = os.path.join(base_dir, "output")
    
    print("=" * 60)
    print("  RANDOM FOREST CLASSIFIER - PREDIKSI KERAWANAN")
    print("  Sistem Penjadwalan Petugas Keamanan")
    print("=" * 60)
    print()
    
    # Inisialisasi predictor
    predictor = RiskPredictor()
    
    # Load dan persiapkan data
    print("[1/4] Loading dan preparing data...")
    X, y, df = predictor.load_and_prepare_data(
        os.path.join(data_dir, "historical_incidents.csv"),
        os.path.join(data_dir, "locations.json")
    )
    
    # Training
    print("\n[2/4] Training model...")
    evaluation = predictor.train(X, y)
    
    # Load lokasi dan shift config
    with open(os.path.join(data_dir, "locations.json"), 'r', encoding='utf-8') as f:
        locations = json.load(f)
    with open(os.path.join(data_dir, "shift_config.json"), 'r', encoding='utf-8') as f:
        shift_config = json.load(f)
    
    # Generate prediksi
    print("\n[3/4] Generating risk predictions...")
    predictions = predictor.predict_risk_for_schedule(locations, shift_config)
    
    # Simpan semua
    print("\n[4/4] Menyimpan hasil...")
    predictor.save_model(model_dir)
    predictor.save_predictions(predictions, data_dir)
    predictor.save_evaluation(output_dir)
    
    print()
    print("=" * 60)
    print(f"  ✅ Model ML selesai! Accuracy: {evaluation['accuracy']*100:.1f}%")
    print("=" * 60)
    
    return predictor, predictions, evaluation


if __name__ == "__main__":
    main()
