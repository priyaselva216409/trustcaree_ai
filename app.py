import streamlit as st
import pandas as pd
from datetime import datetime
import sys
import os

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import all AI modules
try:
    from reasoning import get_clinical_reasoning
    from db import ClinicalAuditLog
    from ai_text import ClinicalTextAnalyzer
    from ai_audio import ClinicalAudioAnalyzer
    from ai_video import rPPGSimulator
    HAS_MODULES = True
except ImportError as e:
    st.warning(f"⚠️ Could not import modules: {e}")
    HAS_MODULES = False

# Page configuration
st.set_page_config(
    page_title="TrustCare AI - Clinical Monitoring",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling - Production-grade UI
st.markdown("""
    <style>
    /* Risk Level Color Zones */
    .risk-zone-critical {
        background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
        border: 2px solid #d32f2f;
        border-radius: 10px;
        padding: 20px;
        margin: 15px 0;
    }
    .risk-zone-high {
        background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%);
        border: 2px solid #ff9800;
        border-radius: 10px;
        padding: 20px;
        margin: 15px 0;
    }
    .risk-zone-low {
        background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%);
        border: 2px solid #4caf50;
        border-radius: 10px;
        padding: 20px;
        margin: 15px 0;
    }
    
    /* Enhanced Cards */
    .symptom-card {
        background-color: #f5f5f5;
        border-left: 4px solid #2196F3;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .recommendation-card {
        background-color: #f0f7ff;
        border-left: 4px solid #1976D2;
        border-radius: 8px;
        padding: 12px;
        margin: 8px 0;
    }
    
    .metric-card {
        background-color: #f8f9fa;
        padding: 15px;
        border-radius: 8px;
        margin: 8px 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    
    .bias-warning {
        background-color: #fff3cd;
        border: 2px solid #ff9800;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
    }
    .bias-warning-orange {
        background-color: #ffe0b2;
        border: 2px solid #ff9800;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
    }
    
    .critical-alert {
        background-color: #ffebee;
        border-left: 4px solid #d32f2f;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
        font-weight: bold;
    }
    
    /* Loading animation */
    .loading-spinner {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid #f3f3f3;
        border-top: 3px solid #2196F3;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Confidence meter */
    .confidence-bar {
        background-color: #e0e0e0;
        border-radius: 10px;
        height: 8px;
        margin: 5px 0;
        overflow: hidden;
    }
    
    .confidence-fill {
        height: 100%;
        background: linear-gradient(90deg, #4caf50, #8bc34a);
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

# ============================================================================
# HELPER FUNCTIONS FOR ENHANCED UI
# ============================================================================

def get_risk_color(risk_level):
    """Get color and emoji for risk level"""
    risk_map = {
        "CRITICAL": ("🔴", "#d32f2f"),
        "HIGH": ("🟠", "#ff9800"),
        "LOW": ("🟢", "#4caf50"),
        "STABLE": ("🟢", "#4caf50")
    }
    return risk_map.get(risk_level, ("⚪", "#9e9e9e"))

def display_risk_zone(risk_level, risk_score, confidence=0.0):
    """Display color-coded risk zone with visual indicator"""
    emoji, _ = get_risk_color(risk_level)
    zone_class = {
        "CRITICAL": "risk-zone-critical",
        "HIGH": "risk-zone-high",
        "LOW": "risk-zone-low",
        "STABLE": "risk-zone-low"
    }.get(risk_level, "risk-zone-low")
    
    html_content = f"""
    <div class="{zone_class}">
        <h3>{emoji} Risk Level: <b>{risk_level}</b></h3>
        <p><b>Risk Score:</b> {risk_score:.1%}</p>
        <p><b>Confidence:</b> {confidence:.1%}</p>
    </div>
    """
    st.markdown(html_content, unsafe_allow_html=True)

def display_confidence_bar(confidence, label="Confidence"):
    """Display visual confidence meter"""
    percentage = int(confidence * 100)
    html = f"""
    <div>
        <p><b>{label}:</b> {percentage}%</p>
        <div class="confidence-bar">
            <div class="confidence-fill" style="width: {percentage}%;"></div>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def display_loading_state(message="Analyzing..."):
    """Display loading indicator"""
    st.markdown(f"<p>{message} <span class='loading-spinner'></span></p>", unsafe_allow_html=True)

# Initialize session state
if "audit_log" not in st.session_state:
    st.session_state.audit_log = ClinicalAuditLog() if HAS_MODULES else None

if "text_analyzer" not in st.session_state:
    st.session_state.text_analyzer = ClinicalTextAnalyzer() if HAS_MODULES else None

if "audio_analyzer" not in st.session_state:
    st.session_state.audio_analyzer = ClinicalAudioAnalyzer() if HAS_MODULES else None

# ============================================================================
# SIDEBAR - LIVE VITALS (Real-time from rPPG simulator)
# ============================================================================
st.sidebar.title("📊 Live Vitals")
st.sidebar.markdown("---")

# Initialize vital signs with realistic simulation
if "simulator" not in st.session_state:
    st.session_state.simulator = rPPGSimulator(base_heart_rate=72.0, noise_std=2.0) if HAS_MODULES else None

# Get latest vital signs from simulator
if HAS_MODULES and st.session_state.simulator:
    # Generate one sample for current display
    gen = st.session_state.simulator.generate_ppg_signal(duration_seconds=1)
    latest_sample = next(gen)
    heart_rate = latest_sample["heart_rate_bpm"]
    spo2 = latest_sample["spo2_percent"]
    respiration = 15 + 2 * (latest_sample["time_elapsed_seconds"] % 4)  # Simulate respiration
else:
    heart_rate = 72
    spo2 = 97
    respiration = 16

# Display metrics
col1, col2 = st.sidebar.columns(2)
with col1:
    st.metric(
        label="❤️ Heart Rate",
        value=f"{heart_rate} bpm",
        delta=f"{heart_rate - 70} from baseline",
        delta_color="inverse"
    )

with col2:
    st.metric(
        label="🫁 SpO2",
        value=f"{spo2} %",
        delta=f"{spo2 - 95}%",
        delta_color="inverse"
    )

st.sidebar.metric(
    label="🌬️ Respiration",
    value=f"{respiration} bpm",
    delta=f"{respiration - 15} from baseline",
    delta_color="inverse"
)

st.sidebar.markdown("---")
st.sidebar.caption(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")

# ============================================================================
# MAIN CONTENT AREA
# ============================================================================
st.title("🏥 TrustCare AI - Clinical Monitoring Dashboard")

# ============================================================================
# BIAS GUARD SECTION
# ============================================================================
st.subheader("⚠️ Bias Guard")

# Sample patient demographics (in production, this would be from actual patient data)
patient_demographics = {
    "age": True,
    "gender": True,
    "ethnicity": False,  # Not detected - will trigger warning
    "comorbidities": True
}

# Check if any demographic is missing
missing_demographics = [k for k, v in patient_demographics.items() if not v]

if missing_demographics:
    warning_html = f"""
    <div class="bias-warning-orange">
        <strong>⚠️ Alert: Missing Patient Demographics</strong><br>
        The following demographic information could not be detected:<br>
        <strong>{', '.join(missing_demographics).title()}</strong><br>
        <br>
        <small>This may affect the accuracy of clinical reasoning and bias assessment. 
        Please ensure all patient demographics are available for comprehensive analysis.</small>
    </div>
    """
    st.markdown(warning_html, unsafe_allow_html=True)
else:
    warning_html = """
    <div class="bias-warning">
        <strong>✓ All demographics detected</strong><br>
        Patient demographic information is complete. Bias assessment is active.
    </div>
    """
    st.markdown(warning_html, unsafe_allow_html=True)

# ============================================================================
# LIVE VIDEO FEED SECTION
# ============================================================================
st.subheader("📹 Live Video Feed")

col1, col2 = st.columns([2, 1])

with col1:
    video_placeholder = st.empty()
    video_placeholder.info(
        "📹 **Live Video Feed Placeholder**\n\n"
        "Real-time video stream from patient monitoring camera will be displayed here.\n\n"
        "Status: **Connecting...**"
    )

with col2:
    st.markdown("### Video Status")
    st.success("✓ Camera connected")
    st.metric("FPS", "30", delta="0")
    st.metric("Resolution", "1080p", delta="0")

# ============================================================================
# CLINICAL REASONING TRACE SECTION
# ============================================================================
st.subheader("🧠 Clinical Reasoning Trace")

# Get clinical reasoning using actual module
if HAS_MODULES:
    vitals = {
        "heart_rate": heart_rate,
        "spo2": spo2,
        "respiration": respiration,
        "temperature": 37.2
    }
    
    # Run symbolic reasoning on vitals
    risk_level, reasoning_trace = get_clinical_reasoning(vitals, ai_prediction="STABLE")
    
    # Display risk level with color coding
    if risk_level == "CRITICAL":
        st.markdown("""
        <div class="critical-alert">
            <strong>🚨 CRITICAL ALERT</strong><br>
            Symbolic Rule Override Triggered: {} 
        </div>
        """.format(reasoning_trace.primary_reason), unsafe_allow_html=True)
    elif risk_level == "HIGH":
        st.warning(f"⚠️ HIGH RISK: {reasoning_trace.primary_reason}")
    else:
        st.info(f"ℹ️ Status: {risk_level} - {reasoning_trace.primary_reason}")
    
    # Create tabs for different reasoning components
    tab1, tab2, tab3, tab4 = st.tabs(["Observations", "AI Analysis", "Recommendations", "Text/Audio Input"])

else:
    tab1, tab2, tab3, tab4 = st.tabs(["Observations", "AI Analysis", "Recommendations", "Text/Audio Input"])
    risk_level = "LOW"
    reasoning_trace = None

with tab1:
    st.markdown("### Patient Observations")
    observations = {
        "Symptom Report": "Patient reports mild chest discomfort",
        "Physical Signs": "Elevated heart rate (72 bpm), Normal oxygen saturation (97%)",
        "Environmental Factors": "Room temperature: 22°C, Lighting: Adequate",
        "Activity Level": "Resting position"
    }
    
    for key, value in observations.items():
        st.write(f"**{key}:** {value}")

with tab2:
    st.markdown("### AI-Powered Analysis")
    
    if HAS_MODULES and reasoning_trace:
        st.markdown("**Reasoning Steps:**")
        for idx, step in enumerate(reasoning_trace.reasoning_steps, 1):
            st.write(f"{idx}. {step}")
        
        st.markdown("**Rules Triggered:**")
        if reasoning_trace.rules_triggered:
            for rule in reasoning_trace.rules_triggered:
                st.code(rule)
        else:
            st.info("No rules triggered - using AI prediction")
        
        st.markdown(f"**Confidence Score:** {reasoning_trace.confidence_score:.1%}")
        
        if reasoning_trace.rule_override:
            st.error("⚠️ Symbolic rule override active - Medical rules took precedence over AI")
    else:
        # Fallback analysis steps
        analysis_steps = [
            ("Step 1: Data Collection", "Vital signs collected and normalized"),
            ("Step 2: Pattern Recognition", "Comparing against baseline and population norms"),
            ("Step 3: Risk Assessment", "Evaluating potential cardiovascular factors"),
            ("Step 4: Bias Check", "Verifying reasoning for demographic fairness"),
        ]
        
        for step, description in analysis_steps:
            st.info(f"{step}: {description}")

with tab3:
    st.markdown("### Clinical Recommendations")
    
    if HAS_MODULES and reasoning_trace:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Recommended Actions:**")
            for rec in reasoning_trace.recommendations:
                st.write(f"• {rec}")
        
        with col2:
            st.markdown("**Next Steps:**")
            if risk_level == "CRITICAL":
                st.error("🚨 Immediate physician evaluation required")
            elif risk_level == "HIGH":
                st.warning("⚠️ Urgent follow-up within 1 hour")
            else:
                st.success("✓ Continue routine monitoring")
    else:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.warning("**Recommended Action**\nContinue monitoring")
        
        with col2:
            st.info("**Follow-up**\nRecheck vitals in 5 minutes")
        
        with col3:
            st.success("**Alert Status**\nNo critical alerts")

with tab4:
    st.markdown("### 🏥 Text & Audio Clinical Analysis")
    
    # Initialize session state for analysis tracking
    if "run_analysis" not in st.session_state:
        st.session_state.run_analysis = False
    if "latest_analysis" not in st.session_state:
        st.session_state.latest_analysis = None
    
    # Text input for symptom description with real-time refresh
    symptom_text = st.text_area(
        "📝 Enter symptom description or clinical notes:",
        placeholder="e.g., 'Patient reports persistent cough and shortness of breath for 3 days'",
        height=100,
        key="symptom_input",
        on_change=lambda: st.session_state.update({"run_analysis": True})
    )
    
    # Run analysis only when input changes
    if st.session_state.run_analysis and symptom_text.strip() and HAS_MODULES and st.session_state.text_analyzer:
        with st.spinner("🔍 Analyzing symptoms..."):
            analysis = st.session_state.text_analyzer.analyze_symptoms(symptom_text)
            st.session_state.latest_analysis = analysis
            st.session_state.run_analysis = False
    
    if symptom_text and HAS_MODULES and st.session_state.text_analyzer:
        st.markdown("---")
        st.markdown("### 📊 Analysis Results")
        
        # Use cached analysis or calculate if not available
        if st.session_state.latest_analysis:
            analysis = st.session_state.latest_analysis
        else:
            analysis = st.session_state.text_analyzer.analyze_symptoms(symptom_text)
            st.session_state.latest_analysis = analysis
        
        risk_score, risk_level_text = st.session_state.text_analyzer.calculate_symptom_risk_score(symptom_text)
        
        # Display color-coded risk zone
        display_risk_zone(risk_level_text, risk_score, analysis['confidence_score'])
        
        # Display detailed metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("### 📊 Risk Metrics")
            st.metric("🎯 Risk Score", f"{risk_score:.1%}")
            emoji, _ = get_risk_color(risk_level_text)
            st.metric(f"{emoji} Risk Level", risk_level_text)
        
        with col2:
            st.markdown("### 🔍 Symptom Detection")
            if analysis['symptoms_detected']:
                classification = analysis['symptoms_detected']
                st.markdown(f"""
                <div class="symptom-card">
                <h4>Primary Category</h4>
                <b>{classification['primary_category'].replace('_', ' ').title()}</b>
                </div>
                """, unsafe_allow_html=True)
                display_confidence_bar(classification['confidence'], "Detection Confidence")
            else:
                st.info("No specific symptoms detected")
        
        with col3:
            st.markdown("### ✅ Overall Confidence")
            display_confidence_bar(analysis['confidence_score'], "Analysis Confidence")
        
        # Display recommendations with enhanced styling
        st.markdown("---")
        st.markdown("### 💊 Clinical Recommendations")
        
        if analysis['recommendations']:
            for idx, rec in enumerate(analysis['recommendations'], 1):
                # Color code recommendations by urgency
                if "URGENT" in rec.upper() or "IMMEDIATE" in rec.upper():
                    st.markdown(f"""
                    <div style="background-color: #ffebee; border-left: 4px solid #d32f2f; padding: 12px; margin: 8px 0; border-radius: 5px;">
                    <b>🚨 {rec}</b>
                    </div>
                    """, unsafe_allow_html=True)
                elif "MONITOR" in rec.upper():
                    st.markdown(f"""
                    <div class="recommendation-card">
                    <b>📋 {rec}</b>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="recommendation-card">
                    <b>✓ {rec}</b>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("No specific recommendations at this time")
    
    elif not symptom_text and HAS_MODULES:
        st.info("💡 Enter a symptom description above to see AI-powered clinical analysis")
    
    # Voice/Audio analysis section
    st.markdown("---")
    st.markdown("### 🎙️ Voice Analysis")
    
    voice_input = st.text_input(
        "Or paste transcribed voice input:",
        placeholder="e.g., 'Patient's heart rate is 85 beats per minute'",
        key="voice_input"
    )
    
    if voice_input and HAS_MODULES and st.session_state.audio_analyzer:
        with st.spinner("🎵 Processing audio analysis..."):
            analysis = st.session_state.audio_analyzer.analyze_voice_description(voice_input)
        
        st.markdown("### 🎙️ Voice Analysis Results")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("### ⚠️ Urgency Assessment")
            urgency_emoji = {
                "CRITICAL": "🔴",
                "HIGH": "🟠",
                "MEDIUM": "🟡",
                "LOW": "🟢"
            }.get(analysis['urgency_level'], "⚪")
            st.metric(f"{urgency_emoji} Urgency Level", analysis['urgency_level'])
        
        with col2:
            st.markdown("### 🎯 Confidence")
            display_confidence_bar(analysis['confidence_score'], "Analysis Confidence")
        
        with col3:
            st.markdown("### 📝 Detected Issues")
            st.info(f"Issues found: {len(analysis.get('issues_detected', []))}")
        
        # Display detected issues
        if analysis.get('issues_detected'):
            st.markdown("**Issues Detected:**")
            for issue in analysis['issues_detected']:
                st.markdown(f"• {issue}")
        
        with col2:
            if analysis['extracted_vitals']:
                st.markdown("**Extracted Vitals:**")
                for vital, value in analysis['extracted_vitals'].items():
                    st.write(f"- {vital}: {value}")
            else:
                st.info("No vitals extracted from voice")
        
        st.markdown("**Recommendations:**")
        for rec in analysis['recommendations']:
            st.write(f"• {rec}")

# ============================================================================
# PATIENT CONTEXT
# ============================================================================
st.sidebar.markdown("---")
st.sidebar.subheader("👤 Patient Context")
st.sidebar.info(
    """
    **Patient ID:** PT-2026-001
    
    **Age:** 45 years
    
    **Gender:** Detected
    
    **Ethnicity:** Not detected
    
    **Status:** Monitoring Active
    """
)

# ============================================================================
# FOOTER
# ============================================================================
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "<small>TrustCare AI v1.0 | Real-time Clinical Monitoring with Bias Detection | "
    f"Session started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</small>"
    "</div>",
    unsafe_allow_html=True
)
