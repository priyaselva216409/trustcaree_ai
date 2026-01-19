# TrustCare AI - Clinical Monitoring System
## Setup and Execution Guide

### 🏥 Project Overview
TrustCare AI is a neuro-symbolic clinical decision support system that combines:
- **Symbolic AI** (hard medical rules) for safety-critical decisions
- **Neural Networks** (DistilBERT) for flexible pattern recognition
- **Real-time Monitoring** with rPPG video analysis simulation
- **Audit Logging** for HIPAA compliance and clinical transparency

---

## 📋 Prerequisites

Ensure you have Python 3.8+ installed:
```powershell
python --version
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```powershell
cd C:\Users\Selvapriya\trustcare_ai
pip install -r requirements.txt
```

**Note:** First-time installation may take 5-10 minutes due to:
- `transformers` library (~500MB)
- `torch` library (~1GB) - only needed for DistilBERT text analysis
- `librosa` for audio processing

### 2. Run the Dashboard
```powershell
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

---

## 📁 Project Structure

```
trustcare_ai/
├── app.py                 # Main Streamlit dashboard (frontend)
├── reasoning.py           # Neuro-Symbolic reasoning engine (Trust Layer)
├── db.py                  # Clinical audit logging & database
├── ai_text.py             # DistilBERT-based symptom classification
├── ai_audio.py            # Voice analysis & vital extraction
├── ai_video.py            # rPPG simulator (video heart rate analysis)
├── requirements.txt       # Python dependencies
└── pages/
    ├── 1_Patients.py      # Patient database search
    ├── 2_Analytics.py     # Vital trends visualization
    └── 3_Logs.py          # Audit log viewer (SQLite)
```

---

## 🧠 Module Functions

### `reasoning.py` - Neuro-Symbolic Trust Layer
```python
from reasoning import get_clinical_reasoning

vitals = {
    "heart_rate": 85,
    "spo2": 93,           # ⚠️ CRITICAL: < 94%
    "respiration": 18,
    "temperature": 37.2
}

risk_level, trace = get_clinical_reasoning(vitals, ai_prediction="STABLE")
# Returns: ("CRITICAL", ReasoningTrace)
# Symbolic rule OVERRIDES AI prediction due to low SpO2
```

**Hard Medical Rules:**
- **SpO2 < 94%** → CRITICAL (Respiratory Risk)
- **Temperature > 39.5°C** → CRITICAL (Infection Risk)
- **Heart Rate > 130 or < 40** → CRITICAL (Cardiac Risk)

### `ai_text.py` - Clinical Text Analysis
```python
from ai_text import ClinicalTextAnalyzer

analyzer = ClinicalTextAnalyzer()

# Symptom classification (requires transformers)
text = "Patient reports severe chest pain and shortness of breath"
risk_score, risk_level = analyzer.calculate_symptom_risk_score(text)
# Returns: (0.850, "CRITICAL")

# Category detection
classification = analyzer.classify_symptom_category(text)
# Returns: {"primary_category": "cardiac_disease", "confidence": 0.92}
```

### `ai_audio.py` - Voice Analysis
```python
from ai_audio import ClinicalAudioAnalyzer

analyzer = ClinicalAudioAnalyzer()

# Extract vitals from voice transcription
voice = "Patient's heart rate is 92 beats per minute, SpO2 is 96 percent"
vitals = analyzer.extract_vitals_from_speech(voice)
# Returns: {"heart_rate": 92, "spo2": 96}

# Cough detection from audio signal
cough_freq = analyzer._detect_cough_frequency(audio_data, sr=16000)
```

### `ai_video.py` - rPPG Simulator
```python
from ai_video import simulate_live_heart_rate_stream

# Generate realistic heart rate stream (60-100 BPM with noise)
for sample in simulate_live_heart_rate_stream(duration_seconds=30):
    print(f"HR: {sample['heart_rate_bpm']} BPM")
    # Includes: heart_rate_bpm, spo2_percent, signal_quality
```

### `db.py` - Clinical Audit Logging
```python
from db import ClinicalAuditLog

audit_log = ClinicalAuditLog()

# Log a clinical session
audit_log.log_clinical_session(
    patient_id="PT-2026-001",
    vitals={"heart_rate": 85, "spo2": 96.5},
    ai_diagnosis="STABLE",
    reasoning_trace=["Check vital thresholds", "All normal"],
    confidence_score=0.92,
    rule_override=False
)

# Retrieve patient logs
logs = audit_log.get_patient_logs("PT-2026-001")
```

---

## 🎯 Demonstration Flow

### Scenario 1: Normal Vitals
```
Input: HR=72 bpm, SpO2=97%, Temp=37.2°C
→ Reasoning: All vital thresholds normal
→ Output: Uses AI prediction (STABLE) ✓
```

### Scenario 2: Critical SpO2 (Symbolic Rule Override)
```
Input: HR=85 bpm, SpO2=92%, Temp=37.2°C  ⚠️
→ Reasoning: SpO2 < 94% → CRITICAL threshold
→ Output: OVERRIDES AI, returns "CRITICAL" 🚨
→ Trace: "Low SpO2 detected → Symbolic Rule Override → High Respiratory Risk"
```

### Scenario 3: Text Analysis
```
Input: "Patient reports severe chest pain and difficulty breathing"
→ AI Text Analysis: Detects cardiac + respiratory symptoms
→ Risk Score: 0.85 (HIGH/CRITICAL)
→ Recommendations: "Consider ECG", "Continuous monitoring"
```

---

## 📊 Frontend Features

### Main Dashboard (`app.py`)
- **Live Vitals Sidebar**: Real-time HR, SpO2, Respiration
- **Bias Guard**: Demographic data validation
- **Live Video Feed**: rPPG placeholder
- **Clinical Reasoning Trace**: Step-by-step decision logic
- **AI Tabs**:
  - **Observations**: Current patient status
  - **AI Analysis**: Detailed reasoning from modules
  - **Recommendations**: Clinical actions
  - **Text/Audio Input**: Interactive AI analysis

### Navigation Pages
- **1_Patients.py**: Searchable patient database
- **2_Analytics.py**: Vital trends over time (24h, 7d, 30d, etc.)
- **3_Logs.py**: SQLite audit log viewer for compliance

---

## ⚙️ Troubleshooting

### 1. "ModuleNotFoundError: No module named 'transformers'"
**Solution:**
```powershell
pip install transformers torch
```

### 2. "No module named 'librosa'"
**Solution:**
```powershell
pip install librosa soundfile
```

### 3. Slow startup on first run
**Expected:** Transformers model downloads (~500MB) on first execution
**Solution:** Wait for model cache to complete. Subsequent runs are instant.

### 4. Port 8501 already in use
**Solution:**
```powershell
streamlit run app.py --server.port=8502
```

---

## 🔐 Security & Compliance

### HIPAA Compliance
- All patient data logged to SQLite `audit.db`
- Audit trail tracks: user, timestamp, action, patient_id, IP
- Use `db.log_session_activity()` for access logging

### Privacy
- No personal data in git history (use .gitignore)
- Encrypt `audit.db` in production
- Use HTTPS for remote deployments

---

## 🧪 Testing Individual Modules

### Test Reasoning Module
```powershell
cd trustcare_ai
python reasoning.py
# Runs 3 example scenarios with detailed output
```

### Test Text Analysis
```powershell
python ai_text.py
# Tests symptom classification and ICD-10 mapping
```

### Test Audio Analysis
```powershell
python ai_audio.py
# Tests vital extraction from voice transcription
```

### Test rPPG Simulator
```powershell
python ai_video.py
# Generates 30-second heart rate stream with statistics
```

### Test Database
```powershell
python db.py
# Creates audit.db and logs sample clinical session
```

---

## 📈 Performance Notes

| Operation | Time | Notes |
|-----------|------|-------|
| App startup | ~2-3s | First launch loads transformers |
| Text analysis | ~500-800ms | DistilBERT classification |
| Audio analysis | ~100-200ms | Signal processing |
| Vital reasoning | ~10-50ms | Rule-based, very fast |
| Database query | ~20-50ms | SQLite audit logs |

---

## 🚀 Production Deployment

### Docker Deployment
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "app.py", "--server.headless=true"]
```

### Cloud Deployment (AWS, Azure, GCP)
Use Streamlit Cloud:
```bash
streamlit deploy
```

### API Endpoint Integration
```python
# In production, wrap modules in FastAPI
from fastapi import FastAPI
from reasoning import get_clinical_reasoning

app = FastAPI()

@app.post("/clinical-reasoning")
async def clinical_reasoning_api(vitals: dict):
    risk_level, trace = get_clinical_reasoning(vitals)
    return {"risk_level": risk_level, "trace": trace}
```

---

## 📚 References

- **Streamlit Docs**: https://docs.streamlit.io/
- **Transformers (HuggingFace)**: https://huggingface.co/transformers/
- **Librosa (Audio)**: https://librosa.org/
- **Clinical Guidelines**: NICE, AHA/ACC standards

---

## 📝 License & Attribution

TrustCare AI - Neuro-Symbolic Clinical Decision Support
Built with Streamlit, PyTorch, and Librosa

---

**Questions?** Check individual module docstrings or run:
```python
python -c "from reasoning import get_clinical_reasoning; help(get_clinical_reasoning)"
```
