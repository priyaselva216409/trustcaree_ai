"""
Trust Layer Logic - Neuro-Symbolic Reasoning Engine
This module implements the "Trust Layer" where hard medical rules override AI predictions.
Combines symbolic rule-based reasoning with AI model predictions for safe clinical decision support.
"""

from typing import Dict, Tuple, Any, List
from dataclasses import dataclass
from enum import Enum
import json


class RiskLevel(Enum):
    """Risk levels for patient conditions"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


@dataclass
class ReasoningTrace:
    """Data structure for clinical reasoning trace"""
    risk_level: RiskLevel
    primary_reason: str
    rules_triggered: List[str]
    reasoning_steps: List[str]
    recommendations: List[str]
    confidence_score: float
    ai_prediction: str = None
    rule_override: bool = False


def get_clinical_reasoning(
    vitals: Dict[str, float],
    ai_prediction: str = None,
    patient_context: Dict[str, Any] = None
) -> Tuple[str, ReasoningTrace]:
    """
    Neuro-Symbolic reasoning function combining hard medical rules with AI predictions.
    
    Hard medical rules (symbolic) take precedence over AI predictions.
    If critical vital signs are detected, they override AI predictions.
    
    Args:
        vitals: Dictionary containing vital signs
            - heart_rate: int (bpm)
            - spo2: float (%)
            - respiration: int (bpm)
            - temperature: float (°C)
        ai_prediction: str, prediction from DistilBERT model (optional)
        patient_context: Dict with patient demographics and history (optional)
    
    Returns:
        Tuple of (risk_classification, ReasoningTrace)
        - risk_classification: str ("CRITICAL", "HIGH", "MEDIUM", "LOW")
        - reasoning_trace: ReasoningTrace object with detailed explanation
    """
    
    # Initialize reasoning trace
    rules_triggered = []
    reasoning_steps = []
    recommendations = []
    rule_override = False
    
    # Extract vital signs with safe defaults
    heart_rate = vitals.get("heart_rate", 72)
    spo2 = vitals.get("spo2", 97)
    respiration = vitals.get("respiration", 16)
    temperature = vitals.get("temperature", 37.2)
    
    # ============================================================================
    # CRITICAL RULES (Hard Override)
    # ============================================================================
    
    reasoning_steps.append("Step 1: Checking critical vital sign thresholds")
    
    if spo2 < 94:
        reasoning_steps.append("Critical threshold detected: SpO2 < 94%")
        reasoning_steps.append(f"Current SpO2: {spo2}%")
        reasoning_steps.append("Applying SYMBOLIC RULE OVERRIDE: Respiratory crisis detected")
        
        rules_triggered.append("SpO2_CRITICAL_LOW")
        recommendations.append("Immediate oxygen therapy required")
        recommendations.append("Consult pulmonology/ICU")
        recommendations.append("Continuous SpO2 monitoring")
        recommendations.append("Consider intubation assessment")
        
        return (
            "CRITICAL",
            ReasoningTrace(
                risk_level=RiskLevel.CRITICAL,
                primary_reason="Low SpO2 detected -> Symbolic Rule Override -> High Respiratory Risk",
                rules_triggered=rules_triggered,
                reasoning_steps=reasoning_steps,
                recommendations=recommendations,
                confidence_score=0.99,  # High confidence for hard rule
                ai_prediction=ai_prediction,
                rule_override=True
            )
        )
    
    if temperature > 39.5:
        reasoning_steps.append(f"Critical threshold detected: Temperature > 39.5°C (Current: {temperature}°C)")
        rules_triggered.append("TEMPERATURE_CRITICAL_HIGH")
        recommendations.append("Immediate fever management")
        recommendations.append("Consider sepsis screening")
        recommendations.append("Blood cultures required")
        
        return (
            "CRITICAL",
            ReasoningTrace(
                risk_level=RiskLevel.CRITICAL,
                primary_reason=f"Severe fever detected ({temperature}°C) -> Symbolic Rule Override -> Infection Risk",
                rules_triggered=rules_triggered,
                reasoning_steps=reasoning_steps,
                recommendations=recommendations,
                confidence_score=0.98,
                ai_prediction=ai_prediction,
                rule_override=True
            )
        )
    
    if heart_rate > 130 or heart_rate < 40:
        reasoning_steps.append(f"Critical threshold detected: Heart Rate = {heart_rate} bpm (Normal: 60-100)")
        rules_triggered.append("HEART_RATE_CRITICAL")
        recommendations.append("Cardiac assessment required")
        recommendations.append("ECG monitoring")
        recommendations.append("Consider arrhythmia screening")
        
        return (
            "CRITICAL",
            ReasoningTrace(
                risk_level=RiskLevel.CRITICAL,
                primary_reason=f"Abnormal heart rate detected ({heart_rate} bpm) -> Symbolic Rule Override -> Cardiac Risk",
                rules_triggered=rules_triggered,
                reasoning_steps=reasoning_steps,
                recommendations=recommendations,
                confidence_score=0.97,
                ai_prediction=ai_prediction,
                rule_override=True
            )
        )
    
    # ============================================================================
    # HIGH RISK RULES
    # ============================================================================
    
    reasoning_steps.append("Step 2: Checking high-risk thresholds")
    high_risk_triggered = False
    
    if 94 <= spo2 < 95:
        reasoning_steps.append(f"High-risk threshold: SpO2 {spo2}% (borderline low)")
        rules_triggered.append("SpO2_WARNING")
        recommendations.append("Close SpO2 monitoring")
        recommendations.append("Consider supplemental oxygen")
        high_risk_triggered = True
    
    if 38.5 <= temperature <= 39.5:
        reasoning_steps.append(f"High-risk threshold: Temperature {temperature}°C (elevated fever)")
        rules_triggered.append("TEMPERATURE_WARNING")
        recommendations.append("Monitor temperature trend")
        recommendations.append("Fever management")
        high_risk_triggered = True
    
    if 110 <= heart_rate <= 130 or 40 <= heart_rate < 60:
        reasoning_steps.append(f"High-risk threshold: Heart Rate {heart_rate} bpm (outside normal range)")
        rules_triggered.append("HEART_RATE_WARNING")
        recommendations.append("Cardiac monitoring recommended")
        high_risk_triggered = True
    
    if high_risk_triggered:
        reasoning_steps.append("Multiple high-risk indicators detected")
        confidence_score = 0.85
        return (
            "HIGH",
            ReasoningTrace(
                risk_level=RiskLevel.HIGH,
                primary_reason="Multiple high-risk vital sign thresholds detected",
                rules_triggered=rules_triggered,
                reasoning_steps=reasoning_steps,
                recommendations=recommendations,
                confidence_score=confidence_score,
                ai_prediction=ai_prediction,
                rule_override=True
            )
        )
    
    # ============================================================================
    # MEDIUM RISK RULES
    # ============================================================================
    
    reasoning_steps.append("Step 3: Checking medium-risk indicators")
    medium_risk_triggered = False
    
    if 95 <= spo2 < 97:
        rules_triggered.append("SpO2_BELOW_OPTIMAL")
        recommendations.append("Monitor SpO2 trend")
        medium_risk_triggered = True
    
    if 37.5 <= temperature < 38.5:
        rules_triggered.append("TEMPERATURE_MILD_ELEVATION")
        recommendations.append("Monitor temperature")
        medium_risk_triggered = True
    
    if 100 <= heart_rate < 110 or 60 <= heart_rate < 65:
        rules_triggered.append("HEART_RATE_SLIGHTLY_ABNORMAL")
        recommendations.append("Continue routine monitoring")
        medium_risk_triggered = True
    
    if medium_risk_triggered:
        reasoning_steps.append("Moderate-risk indicators present")
        confidence_score = 0.75
        return (
            "MEDIUM",
            ReasoningTrace(
                risk_level=RiskLevel.MEDIUM,
                primary_reason="Moderate vital sign variations from baseline",
                rules_triggered=rules_triggered,
                reasoning_steps=reasoning_steps,
                recommendations=recommendations,
                confidence_score=confidence_score,
                ai_prediction=ai_prediction,
                rule_override=False
            )
        )
    
    # ============================================================================
    # NORMAL VITALS - USE AI PREDICTION
    # ============================================================================
    
    reasoning_steps.append("Step 4: All vital signs within normal ranges")
    reasoning_steps.append("Returning to AI prediction model for nuanced assessment")
    
    # If all vitals are normal, use AI prediction
    if ai_prediction:
        reasoning_steps.append(f"AI Model Prediction: {ai_prediction}")
        
        # Map AI predictions to risk levels
        ai_risk_mapping = {
            "STABLE": RiskLevel.LOW,
            "NORMAL": RiskLevel.LOW,
            "MILD_CONCERN": RiskLevel.MEDIUM,
            "MODERATE_CONCERN": RiskLevel.HIGH,
        }
        
        risk_level = ai_risk_mapping.get(ai_prediction.upper(), RiskLevel.LOW)
        confidence_score = 0.80  # AI confidence
        
        return (
            risk_level.value,
            ReasoningTrace(
                risk_level=risk_level,
                primary_reason=f"Vital signs normal -> Using AI prediction: {ai_prediction}",
                rules_triggered=rules_triggered,
                reasoning_steps=reasoning_steps,
                recommendations=recommendations or ["Continue routine monitoring"],
                confidence_score=confidence_score,
                ai_prediction=ai_prediction,
                rule_override=False
            )
        )
    else:
        # No AI prediction available, vitals are normal
        reasoning_steps.append("No AI prediction provided. Returning normal status.")
        recommendations.append("Continue routine monitoring")
        recommendations.append("Regular vital sign checks")
        
        return (
            "LOW",
            ReasoningTrace(
                risk_level=RiskLevel.LOW,
                primary_reason="All vital signs within normal ranges",
                rules_triggered=rules_triggered,
                reasoning_steps=reasoning_steps,
                recommendations=recommendations,
                confidence_score=0.90,
                ai_prediction=ai_prediction,
                rule_override=False
            )
        )


def format_reasoning_trace(trace: ReasoningTrace) -> str:
    """
    Format reasoning trace for display in UI.
    
    Args:
        trace: ReasoningTrace object
    
    Returns:
        Formatted string representation
    """
    output = []
    output.append("=" * 70)
    output.append("CLINICAL REASONING TRACE")
    output.append("=" * 70)
    output.append(f"\n📊 Risk Level: {trace.risk_level.value}")
    output.append(f"🎯 Primary Reason: {trace.primary_reason}")
    output.append(f"📈 Confidence Score: {trace.confidence_score:.2%}")
    
    if trace.rule_override:
        output.append("🔴 ⚠️ SYMBOLIC RULE OVERRIDE ACTIVE")
    
    if trace.rules_triggered:
        output.append("\n🔍 Rules Triggered:")
        for rule in trace.rules_triggered:
            output.append(f"   • {rule}")
    
    if trace.reasoning_steps:
        output.append("\n📋 Reasoning Steps:")
        for step in trace.reasoning_steps:
            output.append(f"   • {step}")
    
    if trace.recommendations:
        output.append("\n💊 Recommendations:")
        for rec in trace.recommendations:
            output.append(f"   • {rec}")
    
    if trace.ai_prediction:
        output.append(f"\n🤖 AI Prediction: {trace.ai_prediction}")
    
    output.append("\n" + "=" * 70)
    return "\n".join(output)


def get_reasoning_trace_json(trace: ReasoningTrace) -> str:
    """
    Export reasoning trace as JSON for APIs.
    
    Args:
        trace: ReasoningTrace object
    
    Returns:
        JSON string
    """
    return json.dumps({
        "risk_level": trace.risk_level.value,
        "primary_reason": trace.primary_reason,
        "rules_triggered": trace.rules_triggered,
        "reasoning_steps": trace.reasoning_steps,
        "recommendations": trace.recommendations,
        "confidence_score": trace.confidence_score,
        "ai_prediction": trace.ai_prediction,
        "rule_override": trace.rule_override
    }, indent=2)


if __name__ == "__main__":
    # Example usage
    print("\n" + "="*70)
    print("EXAMPLE 1: Critical SpO2 - Symbolic Rule Override")
    print("="*70)
    
    critical_vitals = {
        "heart_rate": 85,
        "spo2": 92,  # CRITICAL
        "respiration": 20,
        "temperature": 37.2
    }
    
    risk, trace = get_clinical_reasoning(critical_vitals, ai_prediction="STABLE")
    print(format_reasoning_trace(trace))
    
    print("\n" + "="*70)
    print("EXAMPLE 2: Normal Vitals - Using AI Prediction")
    print("="*70)
    
    normal_vitals = {
        "heart_rate": 72,
        "spo2": 97,
        "respiration": 16,
        "temperature": 37.2
    }
    
    risk, trace = get_clinical_reasoning(normal_vitals, ai_prediction="STABLE")
    print(format_reasoning_trace(trace))
    
    print("\n" + "="*70)
    print("EXAMPLE 3: High Risk - Multiple Indicators")
    print("="*70)
    
    high_risk_vitals = {
        "heart_rate": 115,  # High
        "spo2": 94.5,       # Borderline low
        "respiration": 22,  # Elevated
        "temperature": 38.8  # Elevated fever
    }
    
    risk, trace = get_clinical_reasoning(high_risk_vitals, ai_prediction="MILD_CONCERN")
    print(format_reasoning_trace(trace))
