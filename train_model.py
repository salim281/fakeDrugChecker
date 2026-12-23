"""
Model Training Pipeline
Trains a classifier to detect fake drugs from textual features
"""

import pandas as pd
import numpy as np
import pickle
import re
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support, roc_auc_score, roc_curve
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# Known manufacturers for validation
GENUINE_MANUFACTURERS = {
    "Adris Pharma", "Cipla", "GlaxoSmithKline", "Pfizer", "Novartis",
    "Sanofi", "Emzor", "Jaydel Pharmaceuticals", "Evans Medical", "Fidson Healthcare",
    "May & Baker", "Pharmatrade", "Shelys", "Vitaforce", "Pharmaforce"
}

# Standard drug strengths (in mg)
STANDARD_STRENGTHS = {50, 100, 125, 250, 500, 1000}

def extract_features(df):
    """Extract meaningful features from drug data"""
    features = pd.DataFrame()
    
    # Feature 1: NAFDAC format validity
    def is_valid_nafdac_format(nafdac):
        pattern = r'^\d{2}-\d{4}-\d{3}$'
        return 1 if re.match(pattern, str(nafdac)) else 0
    
    features['nafdac_format_valid'] = df['nafdac_number'].apply(is_valid_nafdac_format)
    
    # Feature 2: Manufacturer is known
    features['manufacturer_known'] = df['manufacturer'].apply(
        lambda x: 1 if str(x).strip() in GENUINE_MANUFACTURERS else 0
    )
    
    # Feature 3: Manufacturer name has typos (common patterns)
    def has_typo(name):
        typo_patterns = ['unknwon', 'genric', 'pharma', 'loca', 'import', 'blend', 'xyz']
        name_lower = str(name).lower()
        return 1 if any(pattern in name_lower for pattern in typo_patterns) else 0
    
    features['manufacturer_has_typo'] = df['manufacturer'].apply(has_typo)
    
    # Feature 4: Drug name has typo
    def has_drug_typo(name):
        typo_patterns = ['amoxcillin', 'paracetmol', 'ibuprofen', 'metformin']
        name_lower = str(name).lower()
        # Check for unusual character counts or patterns
        if len(name_lower) < 4:
            return 1
        return 0
    
    features['drug_name_suspicious'] = df['drug_name'].apply(has_drug_typo)
    
    # Feature 5: Batch number validity
    def batch_is_valid(batch):
        batch_str = str(batch).upper()
        if batch_str == 'UNKNOWN':
            return 0
        if batch_str.startswith('BATCH') or batch_str.startswith('B'):
            return 1
        return 0
    
    features['batch_valid'] = df['batch_number'].apply(batch_is_valid)
    
    # Feature 6: Product strength is standard
    def strength_is_standard(strength):
        try:
            strength_val = int(re.findall(r'\d+', str(strength))[0])
            return 1 if strength_val in STANDARD_STRENGTHS else 0
        except:
            return 0
    
    features['strength_standard'] = df['product_strength'].apply(strength_is_standard)
    
    # Feature 7: Expiry year recency (how far in future)
    current_year = 2024
    features['years_to_expiry'] = df['expiry_year'] - current_year
    
    # Feature 8: Expiry year is plausible (2-5 years from now typical)
    features['expiry_plausible'] = df['expiry_year'].apply(
        lambda x: 1 if 2025 <= x <= 2029 else 0
    )
    
    # Feature 9: Manufacturer name length (suspicious if very short or very long)
    features['mfr_name_length'] = df['manufacturer'].apply(lambda x: len(str(x)))
    features['mfr_name_reasonable'] = features['mfr_name_length'].apply(
        lambda x: 1 if 5 <= x <= 30 else 0
    )
    
    # Feature 10: Drug name is reasonable length
    features['drug_name_length'] = df['drug_name'].apply(lambda x: len(str(x)))
    
    return features

def train_model(df, test_size=0.2, random_state=42):
    """Train random forest classifier"""
    
    print("=" * 60)
    print("FAKE DRUG CLASSIFIER - TRAINING PIPELINE")
    print("=" * 60)
    
    # Extract features
    print("\n[1/5] Extracting features...")
    X = extract_features(df)
    y = df['label']
    
    print(f"  ✓ {X.shape[1]} features extracted")
    print(f"  ✓ Classes: {y.value_counts().to_dict()}")
    
    # Split data
    print("\n[2/5] Splitting data (80-20 train-test)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    print(f"  ✓ Training set: {len(X_train)} samples")
    print(f"  ✓ Test set: {len(X_test)} samples")
    
    # Scale features
    print("\n[3/5] Scaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    print("  ✓ Features standardized")
    
    # Train model
    print("\n[4/5] Training Random Forest Classifier...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=random_state,
        n_jobs=-1
    )
    model.fit(X_train_scaled, y_train)
    print("  ✓ Model trained")
    
    # Evaluate
    print("\n[5/5] Evaluating model...")
    y_pred = model.predict(X_test_scaled)
    y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
    
    precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='binary')
    auc = roc_auc_score(y_test, y_pred_proba)
    tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
    specificity = tn / (tn + fp)
    sensitivity = tp / (tp + fn)
    
    print(f"  ✓ Precision: {precision:.3f}")
    print(f"  ✓ Recall: {recall:.3f}")
    print(f"  ✓ F1-Score: {f1:.3f}")
    print(f"  ✓ AUC-ROC: {auc:.3f}")
    print(f"  ✓ Sensitivity: {sensitivity:.3f}")
    print(f"  ✓ Specificity: {specificity:.3f}")
    
    print("\n" + "=" * 60)
    
    # Save model and scaler
    print("\n💾 Saving model artifacts...")
    with open('fake_drug_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    with open('feature_scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)
    
    print("  ✓ Model saved: fake_drug_model.pkl")
    print("  ✓ Scaler saved: feature_scaler.pkl")
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': X.columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\n📊 Feature Importance (Top 5):")
    for idx, row in feature_importance.head(5).iterrows():
        print(f"  {row['feature']}: {row['importance']:.3f}")
    
    return model, scaler, {
        'precision': precision,
        'recall': recall,
        'f1': f1,
        'auc': auc,
        'sensitivity': sensitivity,
        'specificity': specificity,
        'confusion_matrix': confusion_matrix(y_test, y_pred).tolist()
    }

if __name__ == "__main__":
    # Load data
    df = pd.read_csv('drug_data.csv')
    
    # Train model
    model, scaler, metrics = train_model(df)
    
    print("\n✓ Training complete! Ready for prediction.")
