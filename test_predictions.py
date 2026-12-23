"""
Test Script for Fake Drug Checker
Verifies model predictions on sample drugs
"""

import pickle
import pandas as pd
from train_model import extract_features

# ============================================================================
# LOAD MODEL AND SCALER
# ============================================================================
print("=" * 70)
print("🧪 FAKE DRUG CHECKER - TEST PREDICTIONS")
print("=" * 70)

try:
    with open('fake_drug_model.pkl', 'rb') as f:
        model = pickle.load(f)
    print("✓ Model loaded: fake_drug_model.pkl")
except FileNotFoundError:
    print("✗ Error: fake_drug_model.pkl not found")
    print("  Run 'python train_model.py' first")
    exit(1)

try:
    with open('feature_scaler.pkl', 'rb') as f:
        scaler = pickle.load(f)
    print("✓ Scaler loaded: feature_scaler.pkl")
except FileNotFoundError:
    print("✗ Error: feature_scaler.pkl not found")
    print("  Run 'python train_model.py' first")
    exit(1)

# ============================================================================
# TEST CASES
# ============================================================================

test_drugs = [
    {
        'name': 'Genuine Drug (Amoxicillin)',
        'drug_name': 'Amoxicillin 500mg',
        'nafdac_number': '01-9234-456',
        'manufacturer': 'Adris Pharma',
        'batch_number': 'BATCH123456',
        'product_strength': '500mg',
        'expiry_year': 2026,
        'label': 0,
        'expected': 'GENUINE'
    },
    {
        'name': 'Suspicious Drug (Invalid NAFDAC)',
        'drug_name': 'Paracetamol 500mg',
        'nafdac_number': '01-9234-XYZ',  # Has letter - invalid!
        'manufacturer': 'Unknown Pharma',
        'batch_number': 'UNKNOWN',
        'product_strength': '500mg',
        'expiry_year': 2020,  # Expired!
        'label': 1,
        'expected': 'SUSPICIOUS'
    },
    {
        'name': 'Suspicious Drug (Non-standard Strength)',
        'drug_name': 'Ibuprofen 200mg',
        'nafdac_number': '03-1234-567',
        'manufacturer': 'Local Blend',
        'batch_number': 'B999',
        'product_strength': '75mg',  # Non-standard
        'expiry_year': 2025,
        'label': 1,
        'expected': 'SUSPICIOUS'
    },
    {
        'name': 'Genuine Drug (Pfizer)',
        'drug_name': 'Cetirizine 10mg',
        'nafdac_number': '05-4567-890',
        'manufacturer': 'Pfizer',
        'batch_number': 'BATCH789012',
        'product_strength': '500mg',  # Standard strength
        'expiry_year': 2027,
        'label': 0,
        'expected': 'GENUINE'
    },
    {
        'name': 'Suspicious Drug (All Red Flags)',
        'drug_name': 'Mystery Drug',
        'nafdac_number': '99-99-99',  # Wrong format
        'manufacturer': 'Unknwon Corp',  # Typo
        'batch_number': 'UNKNOWN',
        'product_strength': '333mg',  # Non-standard
        'expiry_year': 2021,  # Expired
        'label': 1,
        'expected': 'SUSPICIOUS'
    }
]

# ============================================================================
# RUN PREDICTIONS
# ============================================================================

print("\n" + "=" * 70)
print("RUNNING TEST PREDICTIONS")
print("=" * 70)

results = []
all_correct = True

for i, test_case in enumerate(test_drugs, 1):
    print(f"\n[Test {i}] {test_case['name']}")
    print("-" * 70)
    
    # Extract prediction data
    drug_data = {
        'drug_name': test_case['drug_name'],
        'nafdac_number': test_case['nafdac_number'],
        'manufacturer': test_case['manufacturer'],
        'batch_number': test_case['batch_number'],
        'product_strength': test_case['product_strength'],
        'expiry_year': test_case['expiry_year'],
        'label': test_case['label']
    }
    
    # Create features
    df = pd.DataFrame([drug_data])
    features = extract_features(df)
    features_scaled = scaler.transform(features)
    
    # Make prediction
    prediction = model.predict(features_scaled)[0]
    confidence = model.predict_proba(features_scaled)[0]
    
    # Determine result
    predicted_label = 'GENUINE' if prediction == 0 else 'SUSPICIOUS'
    genuine_prob = confidence[0]
    counterfeit_prob = confidence[1]
    
    # Display results
    print(f"Drug: {test_case['drug_name']}")
    print(f"NAFDAC: {test_case['nafdac_number']}")
    print(f"Manufacturer: {test_case['manufacturer']}")
    print(f"Batch: {test_case['batch_number']}")
    print(f"Expiry: {test_case['expiry_year']}")
    
    print(f"\n📊 Prediction: {predicted_label}")
    print(f"   Genuine: {genuine_prob:>6.1%}")
    print(f"   Counterfeit: {counterfeit_prob:>4.1%}")
    
    # Check if prediction matches expectation
    is_correct = predicted_label == test_case['expected']
    status = "✅ PASS" if is_correct else "❌ FAIL"
    print(f"\n{status} (Expected: {test_case['expected']})")
    
    if not is_correct:
        all_correct = False
    
    results.append({
        'Test': i,
        'Case': test_case['name'],
        'Predicted': predicted_label,
        'Expected': test_case['expected'],
        'Status': status,
        'Confidence': f"{max(confidence):.1%}"
    })

# ============================================================================
# SUMMARY
# ============================================================================

print("\n" + "=" * 70)
print("📋 TEST SUMMARY")
print("=" * 70)

results_df = pd.DataFrame(results)
print(results_df.to_string(index=False))

print("\n" + "=" * 70)
passed = sum(1 for r in results if '✅' in r['Status'])
total = len(results)

if all_correct:
    print(f"🎉 ALL TESTS PASSED! ({passed}/{total})")
    print("\n✓ Model is working correctly")
    print("✓ Ready for Streamlit deployment")
    print("✓ Ready for capstone submission")
else:
    print(f"⚠️  SOME TESTS FAILED: {passed}/{total} passed")
    print("\n✗ Check model training")
    print("✗ Review feature extraction")
    print("✗ Check test case expectations")

print("=" * 70)

# ============================================================================
# FEATURE IMPORTANCE
# ============================================================================

print("\n" + "=" * 70)
print("🎯 MODEL FEATURE IMPORTANCE")
print("=" * 70)

feature_names = extract_features(pd.DataFrame([test_drugs[0]])).columns.tolist()
feature_importance = model.feature_importances_

importance_df = pd.DataFrame({
    'Feature': feature_names,
    'Importance': feature_importance
}).sort_values('Importance', ascending=False)

print("\nAll Features (by importance):")
for idx, row in importance_df.iterrows():
    bar = "█" * int(row['Importance'] * 50)
    print(f"  {row['Feature']:<30} {bar} {row['Importance']:.3f}")

print("\n" + "=" * 70)
print("✓ TEST COMPLETE!")
print("=" * 70)
