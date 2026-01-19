"""
TrustCare AI - Example Usage & Integration Tests
Demonstrates how to use each module independently
"""

def test_reasoning_module():
    """Test symbolic reasoning with hard medical rules"""
    print("\n" + "="*70)
    print("TEST 1: Neuro-Symbolic Reasoning Engine")
    print("="*70)
    
    from reasoning import get_clinical_reasoning, format_reasoning_trace
    
    # Example 1: Critical SpO2 (Symbolic rule override)
    print("\nScenario: Low SpO2 (Symbolic Rule Override)")
    print("-" * 70)
    
    vitals = {
        "heart_rate": 85,
        "spo2": 92,  # CRITICAL: < 94%
        "respiration": 18,
        "temperature": 37.2
    }
    
    risk_level, trace = get_clinical_reasoning(vitals, ai_prediction="STABLE")
    print(format_reasoning_trace(trace))
    print(f"\n✓ Result: {risk_level}")
    
    # Example 2: Normal vitals (Use AI prediction)
    print("\n" + "="*70)
    print("Scenario: Normal Vitals (Using AI Prediction)")
    print("-" * 70)
    
    normal_vitals = {
        "heart_rate": 72,
        "spo2": 97,
        "respiration": 16,
        "temperature": 37.2
    }
    
    risk_level2, trace2 = get_clinical_reasoning(normal_vitals, ai_prediction="STABLE")
    print(format_reasoning_trace(trace2))
    print(f"\n✓ Result: {risk_level2}")


def test_text_analysis():
    """Test DistilBERT clinical text analysis"""
    print("\n" + "="*70)
    print("TEST 2: Clinical Text Analysis (DistilBERT)")
    print("="*70)
    
    from ai_text import ClinicalTextAnalyzer
    
    analyzer = ClinicalTextAnalyzer()
    
    # Test case 1: Critical symptoms
    print("\nTest Case 1: Critical Symptoms")
    print("-" * 70)
    
    text1 = "URGENT! Patient with severe chest pain, acute shortness of breath, and syncope"
    result1 = analyzer.analyze_symptoms(text1)
    
    print(f"Input: {text1}")
    print(f"\nRisk Score: {result1['confidence_score']:.1%}")
    print(f"Symptoms Detected:")
    for category, symptoms in result1['symptoms_detected'].items():
        print(f"  • {category}: {symptoms}")
    print(f"\nRecommendations:")
    for rec in result1['recommendations']:
        print(f"  • {rec}")
    
    # Test case 2: Calculate risk score
    print("\n" + "-"*70)
    print("Test Case 2: Risk Score Calculation")
    print("-" * 70)
    
    text2 = "Patient reports mild cough with low-grade fever"
    risk_score, risk_level = analyzer.calculate_symptom_risk_score(text2)
    
    print(f"Input: {text2}")
    print(f"Risk Score: {risk_score} (Risk Level: {risk_level})")
    
    # Test case 3: Classification
    print("\n" + "-"*70)
    print("Test Case 3: Symptom Classification")
    print("-" * 70)
    
    text3 = "Patient with persistent cough and wheezing"
    classification = analyzer.classify_symptom_category(text3)
    
    print(f"Input: {text3}")
    print(f"Primary Category: {classification['primary_category']}")
    print(f"Confidence: {classification['confidence']:.1%}")
    print(f"All Scores:")
    for category, score in classification['all_scores'].items():
        print(f"  • {category}: {score:.2%}")


def test_audio_analysis():
    """Test voice/audio analysis"""
    print("\n" + "="*70)
    print("TEST 3: Audio & Voice Analysis")
    print("="*70)
    
    from ai_audio import ClinicalAudioAnalyzer
    import numpy as np
    
    analyzer = ClinicalAudioAnalyzer()
    
    # Test case 1: Extract vitals from speech
    print("\nTest Case 1: Extract Vitals from Voice Transcription")
    print("-" * 70)
    
    audio1 = "Patient's heart rate is 85 beats per minute, SpO2 is 96 percent"
    vitals = analyzer.extract_vitals_from_speech(audio1)
    
    print(f"Input: {audio1}")
    print(f"Extracted Vitals: {vitals}")
    
    # Test case 2: Analyze voice description
    print("\n" + "-"*70)
    print("Test Case 2: Full Voice Analysis")
    print("-" * 70)
    
    audio2 = "URGENT! Patient has severe chest pain and difficulty breathing!"
    analysis = analyzer.analyze_voice_description(audio2)
    
    print(f"Input: {audio2}")
    print(f"Urgency Level: {analysis['urgency_level']}")
    print(f"Confidence: {analysis['confidence_score']:.1%}")
    print(f"Recommendations:")
    for rec in analysis['recommendations']:
        print(f"  • {rec}")
    
    # Test case 3: Speech tone analysis
    print("\n" + "-"*70)
    print("Test Case 3: Speech Tone Analysis")
    print("-" * 70)
    
    audio3 = "CRITICAL! PATIENT NEEDS HELP NOW!!!"
    tone = analyzer.detect_speech_urgency_tone(audio3)
    
    print(f"Input: {audio3}")
    print(f"Urgency Score: {tone['tone_urgency_score']}")
    print(f"Stress Level: {tone['estimated_stress_level']}")


def test_video_analysis():
    """Test rPPG heart rate simulation"""
    print("\n" + "="*70)
    print("TEST 4: rPPG Video Analysis Simulator")
    print("="*70)
    
    from ai_video import simulate_live_heart_rate_stream, rPPGSimulator
    
    # Test case 1: Generate stream
    print("\nTest Case 1: Live Heart Rate Stream")
    print("-" * 70)
    
    print("Simulating 10 seconds of heart rate data (30 samples)...")
    samples = list(simulate_live_heart_rate_stream(duration_seconds=10))
    
    print(f"\nGenerated {len(samples)} samples:")
    for sample in samples[::3]:  # Print every 3rd sample
        print(f"  Time: {sample['time_elapsed_seconds']:5.2f}s | "
              f"HR: {sample['heart_rate_bpm']:6.1f} bpm | "
              f"SpO2: {sample['spo2_percent']:5.1f}% | "
              f"Quality: {sample['signal_quality']:.2f}")
    
    # Test case 2: Statistics
    print("\n" + "-"*70)
    print("Test Case 2: Signal Statistics")
    print("-" * 70)
    
    simulator = rPPGSimulator(base_heart_rate=75, noise_std=2.5)
    samples_list = list(simulator.generate_ppg_signal(duration_seconds=60))
    stats = simulator.get_statistics()
    
    print(f"Generated {stats['total_samples']} samples over 60 seconds")
    print(f"Heart Rate Stats:")
    print(f"  Mean: {stats['heart_rate_mean']} BPM")
    print(f"  Std Dev: {stats['heart_rate_std']} BPM")
    print(f"  Range: {stats['heart_rate_min']}-{stats['heart_rate_max']} BPM")
    print(f"SpO2 Stats:")
    print(f"  Mean: {stats['spo2_mean']}%")
    print(f"  Std Dev: {stats['spo2_std']}%")


def test_database():
    """Test clinical audit logging"""
    print("\n" + "="*70)
    print("TEST 5: Clinical Audit Database")
    print("="*70)
    
    from db import ClinicalAuditLog
    
    audit_log = ClinicalAuditLog()
    
    # Test case 1: Create patient profile
    print("\nTest Case 1: Create Patient Profile")
    print("-" * 70)
    
    audit_log.create_patient_profile(
        patient_id="PT-TEST-001",
        name="Test Patient",
        age=45,
        gender="Male",
        medical_history="Hypertension",
        allergies="Penicillin"
    )
    
    print("✓ Patient profile created for PT-TEST-001")
    
    # Test case 2: Log clinical session
    print("\nTest Case 2: Log Clinical Session")
    print("-" * 70)
    
    vitals = {
        "heart_rate": 85,
        "spo2": 96.5,
        "respiration": 18,
        "temperature": 37.2
    }
    
    reasoning_trace = [
        "Check SpO2 threshold",
        "SpO2 within normal range (>94%)",
        "Check heart rate",
        "Heart rate within normal range (60-100 bpm)",
        "Using AI prediction: STABLE"
    ]
    
    audit_log.log_clinical_session(
        patient_id="PT-TEST-001",
        vitals=vitals,
        ai_diagnosis="STABLE",
        reasoning_trace=reasoning_trace,
        confidence_score=0.92,
        rule_override=False,
        doctor_feedback="Approved"
    )
    
    print("✓ Clinical session logged")
    
    # Test case 3: Retrieve logs
    print("\nTest Case 3: Retrieve Patient Logs")
    print("-" * 70)
    
    logs = audit_log.get_patient_logs("PT-TEST-001")
    print(f"Retrieved {len(logs)} log(s) for PT-TEST-001")
    
    if logs:
        log = logs[0]
        print(f"\nLatest Log:")
        print(f"  Timestamp: {log['timestamp']}")
        print(f"  Diagnosis: {log['ai_diagnosis']}")
        print(f"  Confidence: {log['confidence_score']:.1%}")
        print(f"  Doctor Feedback: {log['doctor_feedback']}")
    
    # Test case 4: Statistics
    print("\n" + "-"*70)
    print("Test Case 4: Database Statistics")
    print("-" * 70)
    
    stats = audit_log.get_statistics()
    print(f"Total Clinical Logs: {stats['total_clinical_logs']}")
    print(f"Unique Patients: {stats['total_unique_patients']}")
    print(f"Rule Overrides: {stats['symbolic_rule_overrides']}")
    print(f"Critical Cases: {stats['critical_cases_logged']}")


def main():
    """Run all tests"""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "    TrustCare AI - Module Integration Tests".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "="*68 + "╝")
    
    try:
        test_reasoning_module()
    except Exception as e:
        print(f"⚠️ Reasoning test error: {e}")
    
    try:
        test_text_analysis()
    except Exception as e:
        print(f"⚠️ Text analysis error: {e}")
    
    try:
        test_audio_analysis()
    except Exception as e:
        print(f"⚠️ Audio analysis error: {e}")
    
    try:
        test_video_analysis()
    except Exception as e:
        print(f"⚠️ Video analysis error: {e}")
    
    try:
        test_database()
    except Exception as e:
        print(f"⚠️ Database error: {e}")
    
    print("\n" + "="*70)
    print("✓ All module tests completed!")
    print("="*70)
    print("\n🚀 To launch the full dashboard, run:")
    print("   streamlit run app.py")
    print("\n")


if __name__ == "__main__":
    main()
