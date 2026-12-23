"""
Fake Drug Checker - Streamlit Application
A tool to detect counterfeit pharmaceuticals in Nigeria
"""

import streamlit as st
import pandas as pd
import pickle
import numpy as np
import re
from train_model import extract_features
import json

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title="Fake Drug Checker",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# CUSTOM STYLING
# ============================================================================
st.markdown("""
<style>
    /* Main color scheme */
    :root {
        --primary: #1e5f3f;
        --danger: #dc2626;
        --warning: #f59e0b;
        --success: #10b981;
        --info: #0891b2;
    }
    
    /* Hero section */
    .hero-container {
        background: linear-gradient(135deg, #1e5f3f 0%, #10b981 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .hero-title {
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    
    .hero-subtitle {
        font-size: 1.1rem;
        opacity: 0.95;
    }
    
    /* Result cards */
    .result-card {
        padding: 1.5rem;
        border-radius: 8px;
        border-left: 5px solid;
        margin-bottom: 1rem;
        background-color: #f8f9fa;
    }
    
    .result-genuine {
        border-left-color: #10b981;
        background-color: #ecfdf5;
    }
    
    .result-suspicious {
        border-left-color: #dc2626;
        background-color: #fef2f2;
    }
    
    .result-title {
        font-size: 1.3rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    
    .confidence-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: bold;
        margin-top: 0.5rem;
    }
    
    .confidence-high {
        background-color: #dbeafe;
        color: #0369a1;
    }
    
    .confidence-medium {
        background-color: #fef3c7;
        color: #92400e;
    }
    
    .confidence-low {
        background-color: #f3f4f6;
        color: #4b5563;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# INITIALIZE SESSION STATE
# ============================================================================
if 'model_loaded' not in st.session_state:
    st.session_state.model_loaded = False
if 'model' not in st.session_state:
    st.session_state.model = None
if 'scaler' not in st.session_state:
    st.session_state.scaler = None
if 'prediction_history' not in st.session_state:
    st.session_state.prediction_history = []

# ============================================================================
# LOAD MODEL AND SCALER
# ============================================================================
@st.cache_resource
def load_model_and_scaler():
    """Load trained model and scaler"""
    try:
        with open('fake_drug_model.pkl', 'rb') as f:
            model = pickle.load(f)
        with open('feature_scaler.pkl', 'rb') as f:
            scaler = pickle.load(f)
        return model, scaler, True
    except FileNotFoundError:
        return None, None, False

# ============================================================================
# FEATURE EXTRACTION FOR PREDICTION
# ============================================================================
def create_prediction_features(drug_data):
    """Create features from user input for prediction"""
    df = pd.DataFrame([drug_data])
    return extract_features(df)

def get_explanation(prediction, confidence, input_data):
    """Generate a human-readable explanation for the prediction"""
    explanations = []
    
    # Check NAFDAC format
    nafdac = str(input_data.get('nafdac_number', ''))
    pattern = r'^\d{2}-\d{4}-\d{3}$'
    if not re.match(pattern, nafdac):
        explanations.append("❌ NAFDAC number format is incorrect (should be XX-XXXX-XXX)")
    else:
        explanations.append("✓ NAFDAC number format is valid")
    
    # Check manufacturer
    known_manufacturers = {
        "Adris Pharma", "Cipla", "GlaxoSmithKline", "Pfizer", "Novartis",
        "Sanofi", "Emzor", "Jaydel Pharmaceuticals", "Evans Medical", "Fidson Healthcare",
        "May & Baker", "Pharmatrade", "Shelys", "Vitaforce", "Pharmaforce"
    }
    
    mfr = str(input_data.get('manufacturer', '')).strip()
    if mfr in known_manufacturers:
        explanations.append(f"✓ '{mfr}' is a known registered manufacturer")
    else:
        explanations.append(f"⚠️ '{mfr}' is not in our database of known manufacturers")
    
    # Check expiry
    expiry = input_data.get('expiry_year', 2024)
    if 2025 <= expiry <= 2029:
        years_left = expiry - 2024
        explanations.append(f"✓ Product expires in {years_left} year(s) (reasonable)")
    else:
        explanations.append(f"⚠️ Expiry year seems unusual: {expiry}")
    
    # Check batch number
    batch = str(input_data.get('batch_number', '')).upper()
    if batch != 'UNKNOWN' and (batch.startswith('BATCH') or batch.startswith('B')):
        explanations.append(f"✓ Batch number format looks valid")
    else:
        explanations.append(f"⚠️ Batch number format seems unusual: {batch}")
    
    return explanations

# ============================================================================
# MAIN APP
# ============================================================================

# Hero Section
st.markdown("""
<div class="hero-container">
    <div class="hero-title">💊 Fake Drug Checker</div>
    <div class="hero-subtitle">Identify counterfeit pharmaceuticals in Nigeria</div>
</div>
""", unsafe_allow_html=True)

# Load model
model, scaler, model_found = load_model_and_scaler()

if not model_found:
    st.error("⚠️ Model not found. Please run the training script first:")
    st.code("python data_generator.py\npython train_model.py", language="bash")
    st.stop()

# Create two columns
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("🔍 Check a Drug Product")
    
    # Input form
    form_cols = st.columns(2)
    
    with form_cols[0]:
        drug_name = st.text_input(
            "Drug Name & Strength",
            placeholder="e.g., Amoxicillin 500mg",
            help="Enter the drug name as it appears on the package"
        )
    
    with form_cols[1]:
        nafdac_number = st.text_input(
            "NAFDAC Number",
            placeholder="e.g., 01-9234-456",
            help="Format: XX-XXXX-XXX (e.g., 01-9234-456)"
        )
    
    form_cols2 = st.columns(2)
    
    with form_cols2[0]:
        manufacturer = st.text_input(
            "Manufacturer/Company",
            placeholder="e.g., Adris Pharma",
            help="Company name as shown on package"
        )
    
    with form_cols2[1]:
        batch_number = st.text_input(
            "Batch Number",
            placeholder="e.g., BATCH123456",
            help="Located on package (optional)"
        )
    
    form_cols3 = st.columns(2)
    
    with form_cols3[0]:
        product_strength = st.text_input(
            "Product Strength",
            placeholder="e.g., 500mg",
            value="500mg",
            help="Standard strengths: 50, 100, 250, 500, 1000mg"
        )
    
    with form_cols3[1]:
        expiry_year = st.number_input(
            "Expiry Year",
            min_value=2020,
            max_value=2035,
            value=2025,
            help="Year product expires"
        )
    
    # Check button
    if st.button("🔬 Analyze Drug", key="check_btn", use_container_width=True):
        
        # Validate inputs
        if not drug_name or not nafdac_number or not manufacturer:
            st.warning("⚠️ Please fill in at least Drug Name, NAFDAC Number, and Manufacturer")
        else:
            # Create features
            input_data = {
                'drug_name': drug_name,
                'nafdac_number': nafdac_number,
                'manufacturer': manufacturer,
                'batch_number': batch_number or 'UNKNOWN',
                'product_strength': product_strength,
                'expiry_year': expiry_year,
                'label': 0  # Placeholder
            }
            
            # Make prediction
            features = create_prediction_features(input_data)
            features_scaled = scaler.transform(features)
            
            prediction = model.predict(features_scaled)[0]
            confidence = model.predict_proba(features_scaled)[0]
            
            # Store in history
            result = {
                'drug_name': drug_name,
                'nafdac_number': nafdac_number,
                'prediction': 'SUSPICIOUS' if prediction == 1 else 'GENUINE',
                'confidence': float(max(confidence)),
                'timestamp': pd.Timestamp.now()
            }
            st.session_state.prediction_history.append(result)
            
            # Display result
            st.markdown("---")
            
            if prediction == 0:  # Genuine
                st.markdown("""
                <div class="result-card result-genuine">
                    <div class="result-title">✓ LIKELY GENUINE</div>
                    <p>This product appears to be authentic based on available indicators.</p>
                    <span class="confidence-badge confidence-high">
                        Confidence: {:.1f}%
                    </span>
                </div>
                """.format(confidence[0] * 100), unsafe_allow_html=True)
                
                st.success("✓ This product passed safety checks", icon="✓")
                
            else:  # Suspicious
                st.markdown("""
                <div class="result-card result-suspicious">
                    <div class="result-title">⚠️ LIKELY COUNTERFEIT</div>
                    <p>This product shows signs of being counterfeit or unauthorized.</p>
                    <span class="confidence-badge confidence-high">
                        Confidence: {:.1f}%
                    </span>
                </div>
                """.format(confidence[1] * 100), unsafe_allow_html=True)
                
                st.error("⚠️ WARNING: This product is flagged as suspicious", icon="⚠️")
            
            # Detailed Analysis
            st.subheader("📋 Detailed Analysis")
            
            explanations = get_explanation(prediction, confidence, input_data)
            for exp in explanations:
                st.write(exp)
            
            # Model confidence breakdown
            st.subheader("🎯 Confidence Breakdown")
            conf_col1, conf_col2 = st.columns(2)
            
            with conf_col1:
                st.metric("Genuine Probability", f"{confidence[0]:.1%}")
            with conf_col2:
                st.metric("Counterfeit Probability", f"{confidence[1]:.1%}")
            
            # Confidence bar
            col1_conf, col2_conf = st.columns([confidence[0], confidence[1]])
            with col1_conf:
                st.success(f"Genuine: {confidence[0]:.1%}", icon="✓")
            with col2_conf:
                st.error(f"Counterfeit: {confidence[1]:.1%}", icon="⚠️")

with col2:
    st.subheader("ℹ️ About This Tool")
    
    st.info("""
    **How it works:**
    - Analyzes drug information (name, NAFDAC, manufacturer, etc.)
    - Uses machine learning to identify counterfeits
    - Based on verified pharmaceutical data
    
    **What it checks:**
    - ✓ NAFDAC format validity
    - ✓ Manufacturer verification
    - ✓ Expiry plausibility
    - ✓ Batch number format
    - ✓ Product strength standard
    """)
    
    st.warning("""
    **Important:**
    - This is a **screening tool**, not a final authority
    - Always verify with official NAFDAC registry
    - Contact NAFDAC for suspicious products
    - Report counterfeits: nafdac.gov.ng
    """)
    
    st.subheader("📞 Need Help?")
    st.write("""
    **NAFDAC Contact:**
    - Website: nafdac.gov.ng
    - Email: info@nafdac.gov.ng
    - Hotline: +234 (0)800-899-7777
    """)

# ============================================================================
# FOOTER & HISTORY
# ============================================================================
st.markdown("---")

# Prediction history
if st.session_state.prediction_history:
    st.subheader("📜 Prediction History")
    
    history_df = pd.DataFrame(st.session_state.prediction_history)
    
    # Display as table
    st.dataframe(
        history_df[['drug_name', 'nafdac_number', 'prediction', 'confidence']].rename(columns={
            'drug_name': 'Drug',
            'nafdac_number': 'NAFDAC',
            'prediction': 'Result',
            'confidence': 'Confidence'
        }),
        use_container_width=True,
        hide_index=True
    )
    
    # Export option
    if st.button("📥 Export History as CSV"):
        csv = history_df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name="fake_drug_checks.csv",
            mime="text/csv"
        )

# Footer
st.markdown("""
---
<div style='text-align: center; color: #666; font-size: 0.9rem; padding: 1rem;'>
    <p>🇳🇬 <strong>Fake Drug Checker</strong> | AI/ML Capstone Project | 3MTT NextGen</p>
    <p>Helping protect Nigerian healthcare | Evidence-based pharmaceutical verification</p>
</div>
""", unsafe_allow_html=True)
