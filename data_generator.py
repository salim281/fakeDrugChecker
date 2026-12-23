"""
Synthetic Drug Data Generator
Creates realistic fake and genuine drug records for model training
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Known Nigerian pharmaceutical manufacturers
GENUINE_MANUFACTURERS = [
    "Adris Pharma",
    "Cipla",
    "GlaxoSmithKline",
    "Pfizer",
    "Novartis",
    "Sanofi",
    "Emzor",
    "Jaydel Pharmaceuticals",
    "Evans Medical",
    "Fidson Healthcare",
    "May & Baker",
    "Pharmatrade",
    "Shelys",
    "Vitaforce",
    "Pharmaforce"
]

GENUINE_DRUGS = [
    "Amoxicillin 500mg",
    "Paracetamol 500mg",
    "Ibuprofen 200mg",
    "Metformin 500mg",
    "Lisinopril 10mg",
    "Atorvastatin 20mg",
    "Omeprazole 20mg",
    "Amitriptyline 25mg",
    "Azithromycin 250mg",
    "Cetirizine 10mg",
    "Artemether-Lumefantrine",
    "Quinine Sulphate",
    "Antacid",
    "Multivitamin",
    "Vitamin C 1000mg"
]

def generate_valid_nafdac(state_code=None):
    """Generate a valid NAFDAC format number"""
    if state_code is None:
        state_code = str(random.randint(1, 36)).zfill(2)
    product_code = str(random.randint(1000, 9999))
    sequence = str(random.randint(1, 999)).zfill(3)
    return f"{state_code}-{product_code}-{sequence}"

def generate_invalid_nafdac():
    """Generate an invalid/suspicious NAFDAC format"""
    patterns = [
        lambda: f"{random.randint(1, 99)}-{random.randint(100, 9999)}-{random.choice('XYZ')}",  # Letter in sequence
        lambda: f"{random.randint(1, 99)}-{random.randint(100, 999)}-{random.randint(1, 999)}",  # Wrong format
        lambda: f"XX-{random.randint(1000, 9999)}-{random.randint(1, 999)}",  # Invalid state
        lambda: f"{random.randint(1, 99)}{random.randint(1000, 9999)}{random.randint(1, 999)}",  # No dashes
    ]
    return random.choice(patterns)()

def generate_dataset(n_genuine=300, n_suspicious=300):
    """Generate synthetic drug dataset"""
    
    records = []
    
    # Generate GENUINE records
    for _ in range(n_genuine):
        record = {
            'drug_name': random.choice(GENUINE_DRUGS),
            'nafdac_number': generate_valid_nafdac(),
            'manufacturer': random.choice(GENUINE_MANUFACTURERS),
            'batch_number': f"BATCH{random.randint(100000, 999999)}",
            'expiry_year': random.randint(2025, 2028),
            'product_strength': f"{random.choice([50, 100, 250, 500, 1000])}mg",
            'label': 0  # 0 = genuine
        }
        records.append(record)
    
    # Generate SUSPICIOUS records
    for _ in range(n_suspicious):
        drug_name = random.choice(GENUINE_DRUGS)
        
        # Add typos or misspellings (red flag)
        if random.random() > 0.5:
            name_list = list(drug_name)
            if len(name_list) > 2:
                idx = random.randint(0, len(name_list) - 1)
                name_list[idx] = chr(ord(name_list[idx]) + random.randint(-3, 3))
                drug_name = ''.join(name_list)
        
        # Suspicious manufacturer
        suspicious_mfr = random.choice([
            "Unknwon Pharma",  # Typo
            "Generic Labs XYZ",
            "Import Only",
            "Local Blend",
            random.choice(GENUINE_MANUFACTURERS) if random.random() > 0.6 else "Fake Corp"
        ])
        
        record = {
            'drug_name': drug_name,
            'nafdac_number': generate_invalid_nafdac() if random.random() > 0.3 else generate_valid_nafdac(),
            'manufacturer': suspicious_mfr,
            'batch_number': f"B{random.randint(10000, 99999)}" if random.random() > 0.4 else "UNKNOWN",
            'expiry_year': random.choice([2020, 2021, 2022]) if random.random() > 0.5 else random.randint(2025, 2026),
            'product_strength': f"{random.choice([25, 75, 150, 333, 750])}mg",  # Non-standard
            'label': 1  # 1 = suspicious/counterfeit
        }
        records.append(record)
    
    df = pd.DataFrame(records)
    return df.sample(frac=1, random_state=42).reset_index(drop=True)

def save_dataset(df, filepath='drug_data.csv'):
    """Save dataset to CSV"""
    df.to_csv(filepath, index=False)
    print(f"✓ Dataset saved: {filepath}")
    print(f"  - Genuine drugs: {(df['label']==0).sum()}")
    print(f"  - Suspicious drugs: {(df['label']==1).sum()}")
    print(f"  - Total records: {len(df)}")

if __name__ == "__main__":
    # Generate and save dataset
    df = generate_dataset(n_genuine=300, n_suspicious=300)
    save_dataset(df)
    
    print("\nDataset Preview:")
    print(df.head(10))
