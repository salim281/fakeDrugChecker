# 🚀 Quick Command Reference

## Installation & Setup

### 1. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Verify Installation
```bash
python --version  # Should be 3.8+
pip list | grep streamlit
```

---

## Running the Project

### Step-by-Step (First Time)

**Step 1: Generate Data**
```bash
python data_generator.py
```
Output: `drug_data.csv` (38 KB, 600 records)

**Step 2: Train Model**
```bash
python train_model.py
```
Output: `fake_drug_model.pkl` & `feature_scaler.pkl`

**Step 3: Run Tests (Optional)**
```bash
python test_predictions.py
```
Output: Test results (should see "ALL TESTS PASSED! (5/5)")

**Step 4: Launch Web App**
```bash
streamlit run app.py
```
Output: Open http://localhost:8501 in your browser

---

## One-Line Commands

### Run Everything at Once
```bash
python data_generator.py && python train_model.py && python test_predictions.py && streamlit run app.py
```

### Just Run the App (if already trained)
```bash
streamlit run app.py
```

### Run Tests Only
```bash
python test_predictions.py
```

### Retrain Model
```bash
python train_model.py
```

### Regenerate Data
```bash
python data_generator.py
```

---

## File Verification

### Check if All Files Exist
```bash
ls -lh *.py *.pkl *.csv *.txt *.md
```

### Expected Files
```
app.py                    ✓ Streamlit app
data_generator.py         ✓ Data generation
train_model.py            ✓ Model training
test_predictions.py       ✓ Test suite
drug_data.csv             ✓ 38 KB, 600 records
fake_drug_model.pkl       ✓ 113 KB, trained model
feature_scaler.pkl        ✓ 987 B, scaler
requirements.txt          ✓ Dependencies
README.md                 ✓ Full documentation
QUICKSTART.md             ✓ Quick start guide
PROJECT_STATUS.md         ✓ Status report
```

---

## Troubleshooting Commands

### Test if Model Works
```bash
python test_predictions.py
# Should output: "🎉 ALL TESTS PASSED! (5/5)"
```

### Check Python Version
```bash
python --version
# Should be 3.8 or higher
```

### Check if pandas is installed
```bash
python -c "import pandas; print(pandas.__version__)"
```

### Check if scikit-learn is installed
```bash
python -c "import sklearn; print(sklearn.__version__)"
```

### Check if streamlit is installed
```bash
streamlit --version
```

### Clear Python Cache (if having issues)
```bash
find . -type d -name __pycache__ -exec rm -r {} +
find . -name "*.pyc" -delete
```

---

## Streamlit App Commands

### Run on Different Port
```bash
streamlit run app.py --server.port 8502
```

### Run in Development Mode
```bash
streamlit run app.py --logger.level=debug
```

### Run with Different Config
```bash
streamlit run app.py --theme.primaryColor "#1e5f3f"
```

### Clear Streamlit Cache
```bash
rm -rf ~/.streamlit/cache
```

---

## Data & Model Commands

### View Sample of Data
```bash
python -c "import pandas as pd; df = pd.read_csv('drug_data.csv'); print(df.head(10))"
```

### Count Records by Class
```bash
python -c "import pandas as pd; df = pd.read_csv('drug_data.csv'); print(df['label'].value_counts())"
```

### Check Model Size
```bash
ls -lh fake_drug_model.pkl
# Should be ~113 KB
```

### Load and Test Model
```bash
python -c "import pickle; m = pickle.load(open('fake_drug_model.pkl', 'rb')); print(f'Model loaded: {type(m)}')"
```

---

## Deployment Commands

### Build Docker Image
```bash
docker build -t fake-drug-checker .
docker run -p 8501:8501 fake-drug-checker
```

### Deploy to Heroku
```bash
heroku login
heroku create fake-drug-checker
git push heroku main
heroku open
```

### Deploy to Streamlit Cloud
```bash
git push github_repo
# Then visit: streamlit.io/cloud
# Connect repo and deploy
```

---

## Monitoring & Logging

### Run with Verbose Output
```bash
python -v test_predictions.py
```

### Save Logs to File
```bash
python train_model.py > training_log.txt 2>&1
```

### View Recent Logs
```bash
tail -f training_log.txt
```

---

## Development Commands

### Format Code (if you add code)
```bash
pip install black
black *.py
```

### Check Code Style
```bash
pip install flake8
flake8 *.py
```

### Generate Requirements (if you add dependencies)
```bash
pip freeze > requirements.txt
```

---

## Performance Monitoring

### Check Python Memory Usage
```bash
python -c "import sys; print(f'Python: {sys.version}')"
```

### Monitor App While Running
```bash
# In another terminal:
watch -n 1 'ps aux | grep python'
```

### Profile Model Speed
```bash
python -c "
import pickle, time
m = pickle.load(open('fake_drug_model.pkl', 'rb'))
start = time.time()
for _ in range(100):
    m.predict([[0]*11])
elapsed = (time.time() - start) / 100
print(f'Average prediction time: {elapsed*1000:.2f}ms')
"
```

---

## Backup & Version Control

### Create Backup
```bash
tar -czf fake_drug_checker_backup.tar.gz *.py *.pkl *.csv *.md *.txt
```

### List Backup
```bash
tar -tzf fake_drug_checker_backup.tar.gz
```

### Initialize Git (if using)
```bash
git init
git add -A
git commit -m "Initial commit: Fake Drug Checker MVP"
```

---

## File Size Reference

After running everything, you should have:

```
app.py                     13.9 KB
data_generator.py           4.5 KB
train_model.py              7.0 KB
test_predictions.py         7.2 KB
────────────────────────────────
Code subtotal:             32.6 KB

drug_data.csv              38.0 KB
fake_drug_model.pkl       113.0 KB
feature_scaler.pkl          0.9 KB
────────────────────────────────
Data subtotal:            151.9 KB

README.md                  11.5 KB
QUICKSTART.md              12.0 KB
PROJECT_STATUS.md           8.2 KB
COMMANDS.md                 5.0 KB
requirements.txt            0.2 KB
────────────────────────────────
Docs subtotal:             36.9 KB

════════════════════════════════
TOTAL:                    ~221 KB
```

---

## Useful One-Liners

### Show All Project Info
```bash
echo "=== Files ===" && ls -lh *.py *.pkl *.csv && echo "" && \
echo "=== Python Version ===" && python --version && echo "" && \
echo "=== Data Summary ===" && python -c "import pandas as pd; df=pd.read_csv('drug_data.csv'); print(f'Records: {len(df)}, Genuine: {(df.label==0).sum()}, Suspicious: {(df.label==1).sum()}')" && echo "" && \
echo "=== Model Check ===" && python -c "import pickle; print('✓ Model ready')" && echo "" && \
echo "=== Test Results ===" && python test_predictions.py 2>&1 | grep "PASSED"
```

### Quick Status Check
```bash
python -c "
import os, pickle, pandas as pd
print('📁 Files:')
print(f'  ✓ data_generator.py: {os.path.exists(\"data_generator.py\")}')
print(f'  ✓ train_model.py: {os.path.exists(\"train_model.py\")}')
print(f'  ✓ app.py: {os.path.exists(\"app.py\")}')
print(f'  ✓ drug_data.csv: {os.path.exists(\"drug_data.csv\")}')
print(f'  ✓ fake_drug_model.pkl: {os.path.exists(\"fake_drug_model.pkl\")}')
print(f'  ✓ feature_scaler.pkl: {os.path.exists(\"feature_scaler.pkl\")}')
df = pd.read_csv('drug_data.csv')
print(f'📊 Data: {len(df)} records ({(df.label==0).sum()} genuine, {(df.label==1).sum()} suspicious)')
with open('fake_drug_model.pkl', 'rb') as f:
    model = pickle.load(f)
print(f'🤖 Model: {type(model).__name__} with {model.n_estimators} trees')
print('✅ All systems ready for deployment!')
"
```

---

## Emergency Recovery

### Restore from Backup
```bash
tar -xzf fake_drug_checker_backup.tar.gz
```

### Regenerate Everything
```bash
rm -f drug_data.csv fake_drug_model.pkl feature_scaler.pkl && \
python data_generator.py && \
python train_model.py && \
echo "✅ Regenerated successfully"
```

### Test Everything
```bash
python data_generator.py && \
python train_model.py && \
python test_predictions.py && \
echo "✅ All systems operational"
```

---

## Quick Help

### Show This Guide
```bash
cat COMMANDS.md
```

### Show Full Documentation
```bash
cat README.md | less
```

### Show Quick Start
```bash
cat QUICKSTART.md | less
```

### Show Project Status
```bash
cat PROJECT_STATUS.md | less
```

---

## Common Issues & Fixes

### Issue: "No module named 'streamlit'"
```bash
pip install streamlit
```

### Issue: "No module named 'sklearn'"
```bash
pip install scikit-learn
```

### Issue: "Model not found"
```bash
python data_generator.py && python train_model.py
```

### Issue: "Permission denied"
```bash
chmod +x *.py
```

### Issue: Port 8501 already in use
```bash
streamlit run app.py --server.port 8502
```

---

## Success Indicators

After running all commands, you should see:

✅ `drug_data.csv` created (38 KB)
✅ `fake_drug_model.pkl` created (113 KB)
✅ `feature_scaler.pkl` created (~1 KB)
✅ Test results: "ALL TESTS PASSED! (5/5)"
✅ Streamlit app running on http://localhost:8501
✅ Web interface is responsive and interactive

---

**Ready to go!** 🚀

Start with:
```bash
python data_generator.py && python train_model.py && streamlit run app.py
```

Then open: http://localhost:8501
