"""
AI Text Module - DistilBERT-based Clinical Text Analysis
Analyzes patient symptom descriptions and clinical notes using transformer models.
Provides quick clinical assessment from unstructured text input.
"""

from typing import Dict, List, Tuple
import json
import warnings

# Suppress transformer warnings
warnings.filterwarnings("ignore")

try:
    from transformers import pipeline
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False


class ClinicalTextAnalyzer:
    """
    Clinical text analyzer using DistilBERT for symptom classification.
    
    Uses HuggingFace transformers for:
    - Zero-shot classification of symptoms
    - Free-text clinical description processing
    - Symptom extraction and entity recognition
    - Risk scoring based on clinical keywords and model predictions
    """
    
    def __init__(self, model_name: str = "distilbert-base-uncased"):
        """
        Initialize the text analyzer with DistilBERT.
        
        Args:
            model_name: HuggingFace model name for transformer
        """
        self.model_name = model_name
        self.has_transformers = HAS_TRANSFORMERS
        
        # Initialize zero-shot classifier if transformers available
        if self.has_transformers:
            try:
                self.classifier = pipeline(
                    "zero-shot-classification",
                    model="facebook/bart-large-mnli",
                    device=-1  # Use CPU by default
                )
            except Exception as e:
                print(f"⚠️ Warning: Could not load transformer model: {e}")
                self.classifier = None
        else:
            self.classifier = None
        self.symptom_keywords = {
            "respiratory": ["cough", "shortness of breath", "wheezing", "dyspnea", "sputum"],
            "cardiac": ["chest pain", "palpitations", "arrhythmia", "tachycardia", "syncope"],
            "fever": ["fever", "temperature", "chills", "elevated temp", "pyrexia"],
            "gastrointestinal": ["nausea", "vomiting", "diarrhea", "abdominal pain", "dyspepsia"],
            "neurological": ["headache", "dizziness", "confusion", "tremor", "seizure"]
        }
        self.risk_terms = {
            "critical": ["severe", "critical", "emergency", "acute", "hemorrhage"],
            "high": ["moderate", "concerning", "abnormal", "elevated", "decreased"],
            "medium": ["mild", "slight", "minimal", "normal variant"],
            "low": ["no", "none", "normal", "stable", "resolved"]
        }
    
    def classify_symptom_category(self, text: str) -> Dict:
        """
        Use zero-shot classification to categorize symptoms.
        
        Args:
            text: Patient symptom description
        
        Returns:
            Dictionary with classification results and confidence scores
        """
        if not self.classifier:
            return self._classify_symptoms_heuristic(text)
        
        candidate_labels = ["respiratory_disease", "cardiac_disease", "infection", "neurological", "other"]
        
        try:
            result = self.classifier(text, candidate_labels, multi_class=False)
            return {
                "primary_category": result["labels"][0] if result["labels"] else "other",
                "confidence": float(result["scores"][0]) if result["scores"] else 0.0,
                "all_scores": {label: float(score) for label, score in zip(result["labels"], result["scores"])}
            }
        except Exception as e:
            print(f"⚠️ Classification error: {e}. Using heuristic fallback.")
            return self._classify_symptoms_heuristic(text)
    
    def _classify_symptoms_heuristic(self, text: str) -> Dict:
        """
        Heuristic-based symptom classification (fallback when transformers unavailable).
        
        Args:
            text: Clinical text
        
        Returns:
            Classification results
        """
        text_lower = text.lower()
        
        classifications = {
            "respiratory_disease": ["cough", "shortness of breath", "wheezing", "dyspnea", "sputum", "pneumonia"],
            "cardiac_disease": ["chest pain", "palpitations", "arrhythmia", "tachycardia", "syncope"],
            "infection": ["fever", "temperature", "chills", "infectious"],
            "neurological": ["headache", "dizziness", "confusion", "tremor", "seizure"]
        }
        
        scores = {}
        for category, keywords in classifications.items():
            match_count = sum(1 for kw in keywords if kw in text_lower)
            scores[category] = min(match_count * 0.25, 1.0)
        
        primary = max(scores, key=scores.get) if scores else "other"
        
        return {
            "primary_category": primary,
            "confidence": scores.get(primary, 0.0),
            "all_scores": scores
        }
    
    def calculate_symptom_risk_score(self, text: str) -> Tuple[float, str]:
        """
        Calculate a comprehensive risk score (0.0-1.0) from symptom text.
        Uses keyword weighting and transformer classification.
        
        Args:
            text: Patient symptom description
        
        Returns:
            Tuple of (risk_score, risk_level)
        """
        text_lower = text.lower()
        risk_score = 0.0
        
        # Critical symptoms (weight: 0.4)
        critical_keywords = ["severe", "critical", "emergency", "acute", "hemorrhage", "unconscious", "unable to breathe"]
        critical_matches = sum(1 for kw in critical_keywords if kw in text_lower)
        risk_score += min(critical_matches * 0.4, 0.4)
        
        # High-risk symptoms (weight: 0.3)
        high_risk = ["chest pain", "difficulty breathing", "syncope", "severe headache", "acute onset"]
        high_matches = sum(1 for kw in high_risk if kw in text_lower)
        risk_score += min(high_matches * 0.15, 0.3)
        
        # Moderate symptoms (weight: 0.2)
        moderate = ["persistent cough", "fever", "dizziness", "nausea", "palpitations"]
        moderate_matches = sum(1 for kw in moderate if kw in text_lower)
        risk_score += min(moderate_matches * 0.1, 0.2)
        
        # Mild symptoms (weight: 0.1)
        mild = ["slight", "mild", "minimal", "light", "occasional"]
        mild_matches = sum(1 for kw in mild if kw in text_lower)
        risk_score += min(mild_matches * 0.05, 0.1)
        
        # Use classifier results for additional scoring
        classification = self.classify_symptom_category(text)
        if classification["primary_category"] in ["cardiac_disease", "respiratory_disease"]:
            risk_score += classification["confidence"] * 0.2
        
        # Cap risk score at 1.0
        risk_score = min(risk_score, 1.0)
        
        # Determine risk level
        if risk_score >= 0.8:
            risk_level = "CRITICAL"
        elif risk_score >= 0.6:
            risk_level = "HIGH"
        elif risk_score >= 0.4:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        return round(risk_score, 3), risk_level
        """
        Extract symptom categories from clinical text.
        
        Args:
            clinical_text: Free-text clinical description
        
        Returns:
            Dictionary mapping symptom categories to detected symptoms
        """
        text_lower = clinical_text.lower()
        detected_symptoms = {}
        
        for category, keywords in self.symptom_keywords.items():
            found = [kw for kw in keywords if kw in text_lower]
            if found:
                detected_symptoms[category] = found
        
        return detected_symptoms
    
    def assess_risk_level(self, clinical_text: str) -> Tuple[str, float]:
        """
        Assess risk level from clinical text.
        
        Args:
            clinical_text: Free-text clinical description
        
        Returns:
            Tuple of (risk_level, confidence_score)
        """
        text_lower = clinical_text.lower()
        
        for risk_level in ["critical", "high", "medium", "low"]:
            for term in self.risk_terms[risk_level]:
                if term in text_lower:
                    confidence = 0.7 + (len(text_lower.split()) / 100.0)  # Adjust with text length
                    confidence = min(confidence, 0.95)
                    return risk_level.upper(), confidence
        
        return "LOW", 0.5
    
    def analyze_symptoms(self, symptom_description: str) -> Dict:
        """
        Analyze patient symptom description and return diagnosis insights.
        
        Args:
            symptom_description: Patient's description of symptoms
        
        Returns:
            Dictionary with analysis results including risk assessment
        
        Example:
            >>> result = analyzer.analyze_symptoms("Patient reports chest pain and shortness of breath")
            >>> print(result['risk_level'], result['confidence'])
        """
        classification = self.classify_symptom_category(symptom_description)
        risk_level, confidence = self.assess_risk_level(symptom_description)
        
        # Format symptoms as a dictionary for recommendations
        symptoms_dict = {
            classification['primary_category']: [classification['primary_category']]
        }
        
        # Generate recommendations based on symptoms
        recommendations = self._generate_recommendations(symptoms_dict, risk_level)
        
        return {
            "symptoms_detected": classification,
            "risk_level": risk_level,
            "confidence_score": round(confidence, 3),
            "recommendations": recommendations,
            "full_text": symptom_description
        }
    
    def _generate_recommendations(self, symptoms: Dict[str, List], risk_level: str) -> List[str]:
        """
        Generate clinical recommendations based on detected symptoms.
        
        Args:
            symptoms: Detected symptom categories
            risk_level: Overall risk level
        
        Returns:
            List of recommendations
        """
        recommendations = []
        
        if "respiratory" in symptoms:
            recommendations.append("🫁 Consider respiratory assessment (chest X-ray, spirometry)")
            recommendations.append("📊 Monitor oxygen saturation")
        
        if "cardiac" in symptoms:
            recommendations.append("❤️ Consider ECG and cardiac biomarkers")
            recommendations.append("📈 Continuous cardiac monitoring recommended")
        
        if "fever" in symptoms:
            recommendations.append("🌡️ Blood cultures and infectious disease workup")
            recommendations.append("💊 Consider empiric antipyretics and antibiotics")
        
        if risk_level == "CRITICAL":
            recommendations.insert(0, "🚨 URGENT: Immediate clinical evaluation required")
        
        return recommendations if recommendations else ["Continue routine monitoring"]
    
    def classify_icd_code(self, symptom_description: str) -> List[Dict]:
        """
        Suggest ICD-10 codes for documented symptoms.
        (In production, this would use a more sophisticated mapping)
        
        Args:
            symptom_description: Clinical text
        
        Returns:
            List of suggested ICD-10 codes with confidence
        """
        detected = self.extract_symptoms(symptom_description)
        icd_mappings = {
            "respiratory": [{"code": "R05.9", "description": "Cough, unspecified"}],
            "cardiac": [{"code": "R01.1", "description": "Cardiac murmur"}],
            "fever": [{"code": "R50.9", "description": "Fever, unspecified"}],
            "gastrointestinal": [{"code": "R11.9", "description": "Nausea and vomiting, unspecified"}],
            "neurological": [{"code": "R51.9", "description": "Headache, unspecified"}]
        }
        
        suggested_codes = []
        for category in detected.keys():
            if category in icd_mappings:
                suggested_codes.extend(icd_mappings[category])
        
        return suggested_codes if suggested_codes else []


# Convenience function for quick analysis
def analyze_clinical_text(text: str) -> Dict:
    """
    Quick analysis of clinical text.
    
    Args:
        text: Clinical text to analyze
    
    Returns:
        Analysis results dictionary
    """
    analyzer = ClinicalTextAnalyzer()
    return analyzer.analyze_symptoms(text)


if __name__ == "__main__":
    # Example usage
    print("\n" + "="*70)
    print("Clinical Text Analysis - Examples")
    print("="*70)
    
    analyzer = ClinicalTextAnalyzer()
    
    # Example 1: Respiratory symptoms
    print("\nExample 1: Respiratory Symptoms")
    print("-" * 70)
    text1 = "Patient reports persistent cough and shortness of breath for 3 days. Wheezing noted on exam."
    result1 = analyzer.analyze_symptoms(text1)
    print(f"Text: {text1}")
    print(f"Risk Level: {result1['risk_level']}")
    print(f"Confidence: {result1['confidence_score']:.2%}")
    print("Detected Symptoms:")
    for category, symptoms in result1['symptoms_detected'].items():
        print(f"  {category}: {', '.join(symptoms)}")
    print("Recommendations:")
    for rec in result1['recommendations']:
        print(f"  • {rec}")
    
    # Example 2: Critical symptoms
    print("\nExample 2: Critical Symptoms")
    print("-" * 70)
    text2 = "CRITICAL: Patient with severe chest pain, acute shortness of breath, and syncope episodes."
    result2 = analyzer.analyze_symptoms(text2)
    print(f"Text: {text2}")
    print(f"Risk Level: {result2['risk_level']}")
    print(f"Confidence: {result2['confidence_score']:.2%}")
    print("Recommendations:")
    for rec in result2['recommendations']:
        print(f"  • {rec}")
    
    # Example 3: ICD-10 codes
    print("\nExample 3: ICD-10 Code Suggestions")
    print("-" * 70)
    text3 = "Patient presents with fever, cough, and nausea"
    codes = analyzer.classify_icd_code(text3)
    print(f"Text: {text3}")
    print("Suggested ICD-10 Codes:")
    for code in codes:
        print(f"  • {code['code']}: {code['description']}")
