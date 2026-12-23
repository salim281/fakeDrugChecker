# 3MTT AI/ML Capstone Project: Fake Drug Text/Barcode Checker
**Brief ID:** AI-06  
**Difficulty:** Beginner  
**Track:** AI / Machine Learning

---

## 1. Problem Statement

### The Nigerian Context
Counterfeit NAFDAC-numbered drugs endanger patients across Nigeria. Consumers and pharmacists struggle to distinguish genuine products from fakes. Fake drugs:
- Circulate in formal and informal pharmaceutical channels
- Often bear authentic-looking NAFDAC numbers and packaging
- Pose serious health risks if ingested
- Are difficult to detect without advanced verification

### Your Mission
Build a **simple ML classifier/lookup tool** that flags suspicious drug product entries, helping pharmacists, healthcare workers, and consumers identify potentially counterfeit drugs based on textual or barcode information.

---

## 2. MVP Scope

This is a **Minimum Viable Product**—build one working feature well, not many half-finished ones.

### Core MVP Features
✓ **Product/NAFDAC entry input** – User provides drug name, NAFDAC number, or manual details  
✓ **Genuine vs suspicious flag** – Model predicts likelihood of counterfeit  
✓ **Explanation** – Brief reason why the product was flagged  
✓ **Evaluation metrics** – Demonstrates model performance  

### What NOT to Build (Save for Later)
- Real-time barcode scanner with camera integration
- Integration with live NAFDAC API
- Complex image recognition of packaging
- Multi-language support
- Mobile app (web is fine)

---

## 3. Technical Approach

### High-Level Workflow
1. **Data Collection** → Gather/create labelled drug data
2. **Feature Engineering** → Extract meaningful features from drug info
3. **Model Training** → Train a classifier (logistic regression, random forest, etc.)
4. **Evaluation** → Test performance, report metrics
5. **Demo** → Build a simple interface to run predictions

### Suggested Tech Stack
- **Language:** Python 3.8+
- **Notebook:** Google Colab (free GPU) or Jupyter
- **Core Libraries:**
  - `pandas` – Data manipulation
  - `scikit-learn` – Model training & evaluation
  - `numpy` – Numerical operations
- **Optional (if you want a web interface):**
  - `Flask` or `Streamlit` – Simple web UI
  - `pickle` – Model serialization

---

## 4. Data Approach

### Option A: Use Synthetic Data (Acceptable for MVP)
Create realistic mock drug records with labels:
- **Genuine drugs:** Real NAFDAC numbers, common drug names, valid dates
- **Suspicious drugs:** Malformed NAFDAC numbers, typos, suspicious patterns, tampered dates

**Example dataset structure:**
```
| drug_name | nafdac_number | manufacturer | expiry_year | label |
|-----------|---------------|--------------|-------------|-------|
| Amoxicillin 500mg | 01-9234-456 | Adris Pharma | 2025 | 0 (genuine) |
| Paracetamol | 01-8765-XYZ | Unknown | 2024 | 1 (suspicious) |
| ...       | ...           | ...          | ...         | ...   |
```

### Option B: Collect Real Data (Stronger)
- Ask a local pharmacy (with permission) for anonymised drug records
- Use publicly available NAFDAC registration databases
- Build a dataset of known counterfeit seizures (from health ministry reports)

### Dataset Size
**Minimum:** 100–200 labelled examples (50–50 split)  
**Better:** 500–1000 examples  

---

## 5. Implementation Steps

### Step 1: Set Up Environment (Week 1)
```bash
# Create a Python environment
python -m venv drug_checker_env
source drug_checker_env/bin/activate  # On Windows: drug_checker_env\Scripts\activate

# Install packages
pip install pandas scikit-learn numpy jupyter matplotlib seaborn
```

### Step 2: Create or Collect Data (Week 1–2)
- Decide: synthetic or real data?
- Build a CSV with drug records (name, NAFDAC number, manufacturer, expiry, label)
- Save as `drug_data.csv`

### Step 3: Exploratory Data Analysis (Week 2)
```python
import pandas as pd

# Load data
df = pd.read_csv('drug_data.csv')

# Inspect
print(df.head())
print(df.info())
print(df['label'].value_counts())  # Check class balance
```

### Step 4: Feature Engineering (Week 2–3)
Extract features from the text fields:
```python
# Example features:
# - NAFDAC number format validity (regex check)
# - Manufacturer name length
# - Expiry year recency
# - Drug name character count
# - Known-good manufacturer flag
# - Presence of typos (edit distance)

def extract_features(row):
    features = {}
    features['nafdac_length'] = len(str(row['nafdac_number']))
    features['has_valid_format'] = validate_nafdac(row['nafdac_number'])
    features['mfr_is_known'] = row['manufacturer'] in known_manufacturers
    features['years_to_expiry'] = row['expiry_year'] - 2024
    # Add 5–10 simple, interpretable features
    return features
```

### Step 5: Train Model (Week 3)
```python
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Scale features
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# Train
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
```

### Step 6: Evaluate (Week 3)
```python
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support, roc_auc_score

# Predictions
y_pred = model.predict(X_test)
y_pred_proba = model.predict_proba(X_test)[:, 1]

# Metrics
precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='binary')
auc = roc_auc_score(y_test, y_pred_proba)

print(f"Precision: {precision:.2f}")
print(f"Recall: {recall:.2f}")
print(f"F1-Score: {f1:.2f}")
print(f"AUC: {auc:.2f}")
```

### Step 7: Build a Simple Interface (Week 4)
**Option A: Flask Web App**
```python
from flask import Flask, request, jsonify
import pickle

app = Flask(__name__)

# Load model
with open('model.pkl', 'rb') as f:
    model = pickle.load(f)

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    features = extract_features(data)
    prediction = model.predict([features])
    confidence = model.predict_proba([features])
    
    return jsonify({
        'flag': 'suspicious' if prediction[0] == 1 else 'genuine',
        'confidence': float(confidence[0][1]),
        'explanation': 'NAFDAC format invalid' if not data.get('valid_format') else 'Unknown manufacturer'
    })

if __name__ == '__main__':
    app.run(debug=True)
```

**Option B: Streamlit (Simpler)**
```python
import streamlit as st

st.title("Fake Drug Checker")

# Input fields
drug_name = st.text_input("Drug Name")
nafdac_number = st.text_input("NAFDAC Number")

if st.button("Check"):
    features = extract_features({
        'drug_name': drug_name,
        'nafdac_number': nafdac_number
    })
    prediction = model.predict([features])
    st.write(f"Result: {'SUSPICIOUS' if prediction[0] == 1 else 'GENUINE'}")
```

### Step 8: Create Demo Video (Week 4)
- Record a 2–3 minute demo showing:
  - Running the code/interface
  - Inputting a drug
  - Explaining the prediction
  - Showing evaluation metrics

---

## 6. Expected Deliverables

### Your Submission Must Include:
1. **Notebook/Repository**
   - Jupyter notebook (`.ipynb`) or Python scripts (`.py`)
   - Well-commented code
   - Clear section headers (data, features, model, evaluation)

2. **Trained Model**
   - Saved model file (`.pkl` or similar)
   - Scaler/preprocessor used during training

3. **Evaluation Results**
   - Confusion matrix
   - Precision, recall, F1-score, AUC
   - Feature importance chart
   - Sample predictions on test set

4. **README.md**
   ```markdown
   # Fake Drug Checker
   
   ## Problem
   [Brief problem statement]
   
   ## Data
   - Source: [synthetic/real]
   - Size: [number of records]
   - Classes: Genuine / Suspicious
   
   ## Model
   - Algorithm: [Random Forest / Logistic Regression / etc.]
   - Features: [list key features]
   - Performance: [precision, recall, F1]
   
   ## Usage
   ```
   python fake_drug_checker.py
   # or
   streamlit run app.py
   ```
   
   ## Files
   - `model.pkl` – Trained model
   - `data.csv` – Training data
   - `fake_drug_checker.py` – Main script
   ```

5. **2–3 Minute Demo Video**
   - Show yourself running the model
   - Input a drug example
   - Explain the output
   - Discuss one challenge and how you handled it

---

## 7. Evaluation Rubric (How You'll Be Scored)

Your submission is scored on:

| Criterion | Weight | What's Expected |
|-----------|--------|-----------------|
| **Adherence to Brief** | 20% | Builds a classifier that flags suspicious drugs |
| **Functionality** | 25% | Model runs, makes predictions, output is sensible |
| **Technical Quality** | 15% | Clean code, good ML practices, proper evaluation |
| **User Experience** | 15% | Clear input/output, easy to understand interface |
| **Innovation & Context Fit** | 10% | Thoughtful approach, relevant to Nigerian context |
| **Documentation & Demo** | 15% | Clear README, working demo video |

**Target Score:** 60–100 (Pass to Distinction)

---

## 8. Timeline

| Week | Tasks |
|------|-------|
| **Week 1** | Setup + data creation/collection |
| **Week 2** | EDA + feature engineering |
| **Week 3** | Model training + evaluation |
| **Week 4** | Interface + demo video + documentation |

---

## 9. Tips for Success

✅ **Do:**
- Start with synthetic data (faster iteration)
- Use simple, interpretable features
- Test your model on held-out data
- Document your assumptions
- Practice your demo video

❌ **Don't:**
- Overcomplicate the model (logistic regression works fine!)
- Skip evaluation metrics
- Forget the README
- Rush the demo video (it's required for authenticity)

---

## 10. Resources & References

### NAFDAC Resources
- NAFDAC Official Site: https://www.nafdac.gov.ng
- NAFDAC Number Format: 2-digit state code + 4-digit product code (e.g., 01-9234-456)

### ML Datasets
- **Kaggle:** Search "drug" or "pharmaceutical"
- **UCI ML Repository:** Pharma datasets
- **Create synthetic:** Use Python libraries like `faker` to generate realistic data

### Learning Resources
- **Scikit-learn Guide:** https://scikit-learn.org/stable/
- **Pandas Tutorial:** https://pandas.pydata.org/docs/getting_started/
- **Streamlit Docs:** https://docs.streamlit.io/

### Similar Projects
- SMS Spam Detector (brief AI-03)
- Fraud SMS Classifier (brief AI-03)
- Resume Screening (brief AI-11)

---

## 11. FAQ

**Q: Can I use deep learning (TensorFlow/Keras)?**  
A: Yes, but not required. A simple classifier (random forest, logistic regression) is fine for Beginner level.

**Q: What if I don't have real drug data?**  
A: Synthetic data is acceptable. Document how you generated it and explain why.

**Q: Should I add a barcode scanner?**  
A: Not for MVP. Focus on text/NAFDAC-number classification first. Barcode scanning is a stretch feature.

**Q: Can I deploy to the cloud?**  
A: Yes! Use Streamlit Cloud, Replit, or Heroku (free tier) for easy deployment. Include the link in your README.

**Q: What's the minimum accuracy I need?**  
A: Aim for 70–80% accuracy. The rubric values **functionality** and **craft** over raw numbers.

---

## 12. Next Steps

1. **Fork/clone this brief**
2. **Choose your data approach** (synthetic or real)
3. **Set up your environment** (Python + libraries)
4. **Start Week 1** – Load/create data, run EDA
5. **Check in** – Share progress with your mentor if available

Good luck! 🚀 You're building something that directly helps Nigerian healthcare.
