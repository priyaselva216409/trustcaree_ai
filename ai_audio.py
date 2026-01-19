"""
AI Audio Module - Speech-to-Text and Clinical Voice Analysis
Processes patient audio input (voice descriptions, vital sign readings) 
and extracts clinical information using speech recognition and signal processing.
"""

from typing import Dict, List, Tuple
import json
import warnings
import numpy as np

warnings.filterwarnings("ignore")

# Try to import audio processing libraries
try:
    import librosa
    import soundfile as sf
    HAS_LIBROSA = True
except ImportError:
    HAS_LIBROSA = False

try:
    from scipy import signal
    from scipy.fft import fft
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False


class ClinicalAudioAnalyzer:
    """
    Analyzes clinical audio input for vital sign extraction and symptom identification.
    
    Features:
    - Extracts numbers and vital signs from transcribed speech
    - Analyzes audio signal characteristics (cough frequency, breathiness, etc.)
    - Detects urgency from speech patterns
    - Calculates audio-based risk indicators
    """
    
    def __init__(self):
        """Initialize the audio analyzer."""
        self.has_librosa = HAS_LIBROSA
        self.has_scipy = HAS_SCIPY
        self.sample_rate = 16000  # Standard medical audio rate
        self.vital_keywords = {
            "heart_rate": ["heart rate", "bpm", "beats per minute", "pulse"],
            "spo2": ["oxygen", "spo2", "saturation", "o2"],
            "temperature": ["temperature", "temp", "fever", "celsius", "fahrenheit"],
            "respiration": ["respiration", "breathing", "respiratory rate", "breath"],
            "blood_pressure": ["blood pressure", "bp", "systolic", "diastolic"]
        }
        
        self.urgency_indicators = {
            "critical": ["emergency", "critical", "urgent", "severe", "immediately"],
            "high": ["concerning", "abnormal", "significant", "alert"],
            "medium": ["moderate", "noticeable", "slight concern"],
            "low": ["stable", "normal", "fine", "okay"]
        }
    
    def transcribe_audio_mock(self, audio_text: str) -> str:
        """
        Mock transcription (in production, use Whisper or cloud STT).
        
        Args:
            audio_text: Raw audio transcription text
        
        Returns:
            Cleaned transcription
        """
        return audio_text.lower().strip()
    
    def extract_numbers(self, text: str) -> List[Tuple[str, int]]:
        """
        Extract numeric values and their context from text.
        
        Args:
            text: Transcribed text
        
        Returns:
            List of (context, number) tuples
        """
        import re
        
        numbers = re.findall(r'(\w+)\s+(?:is\s+)?(\d+(?:\.\d+)?)', text)
        return [(context, float(num)) for context, num in numbers]
    
    def extract_vitals_from_speech(self, audio_transcription: str) -> Dict:
        """
        Extract vital signs from transcribed speech.
        
        Example:
            "Patient's heart rate is 85 beats per minute, SpO2 is 96 percent"
            -> {"heart_rate": 85, "spo2": 96}
        
        Args:
            audio_transcription: Transcribed audio text
        
        Returns:
            Dictionary of extracted vital signs
        """
        transcription = self.transcribe_audio_mock(audio_transcription)
        extracted_vitals = {}
        
        # Look for patterns: "X is Y" where X is a vital and Y is a number
        import re
        
        # Heart rate patterns
        hr_match = re.search(r'heart\s+rate[:\s]+(\d+)', transcription)
        if hr_match:
            extracted_vitals["heart_rate"] = int(hr_match.group(1))
        
        # SpO2 patterns
        spo2_match = re.search(r'spo2[:\s]+(\d+)', transcription)
        if not spo2_match:
            spo2_match = re.search(r'oxygen\s+(?:saturation|sat)[:\s]+(\d+)', transcription)
        if spo2_match:
            extracted_vitals["spo2"] = int(spo2_match.group(1))
        
        # Temperature patterns
        temp_match = re.search(r'temperature[:\s]+(\d+\.?\d*)', transcription)
        if temp_match:
            extracted_vitals["temperature"] = float(temp_match.group(1))
        
        # Respiration patterns
        resp_match = re.search(r'respiration(?:ary)?\s+(?:rate)?[:\s]+(\d+)', transcription)
        if not resp_match:
            resp_match = re.search(r'breathing[:\s]+(\d+)', transcription)
        if resp_match:
            extracted_vitals["respiration"] = int(resp_match.group(1))
        
        # Blood pressure patterns
        bp_match = re.search(r'blood\s+pressure[:\s]+(\d+)\s*[\/\-]\s*(\d+)', transcription)
        if bp_match:
            extracted_vitals["blood_pressure"] = {
                "systolic": int(bp_match.group(1)),
                "diastolic": int(bp_match.group(2))
            }
        
        return extracted_vitals
    
    def assess_urgency_from_speech(self, audio_transcription: str) -> Tuple[str, float]:
        """
        Determine urgency level from tone and keywords in speech.
        
        Args:
            audio_transcription: Transcribed text
        
        Returns:
            Tuple of (urgency_level, confidence_score)
        """
        text_lower = audio_transcription.lower()
        
        # Check for urgency indicators
        for urgency_level in ["critical", "high", "medium", "low"]:
            for indicator in self.urgency_indicators[urgency_level]:
                if indicator in text_lower:
                    confidence = 0.75 + (len(text_lower.split()) / 200.0)
                    confidence = min(confidence, 0.95)
                    return urgency_level.upper(), round(confidence, 3)
        
        return "LOW", 0.5
    
    def analyze_voice_description(self, audio_transcription: str) -> Dict:
        """
        Comprehensive analysis of patient voice description.
        
        Args:
            audio_transcription: Patient's voice input (transcribed to text)
        
        Returns:
            Dictionary with extracted vitals, urgency, and recommendations
        """
        extracted_vitals = self.extract_vitals_from_speech(audio_transcription)
        urgency_level, confidence = self.assess_urgency_from_speech(audio_transcription)
        
        return {
            "raw_transcription": audio_transcription,
            "extracted_vitals": extracted_vitals,
            "urgency_level": urgency_level,
            "confidence_score": confidence,
            "recommendations": self._generate_voice_recommendations(extracted_vitals, urgency_level)
        }
    
    def _generate_voice_recommendations(self, vitals: Dict, urgency: str) -> List[str]:
        """
        Generate recommendations based on extracted vitals and urgency.
        
        Args:
            vitals: Extracted vital signs
            urgency: Urgency level
        
        Returns:
            List of recommendations
        """
        recommendations = []
        
        if urgency == "CRITICAL":
            recommendations.append("🚨 CRITICAL: Immediate physician evaluation needed")
        elif urgency == "HIGH":
            recommendations.append("⚠️ HIGH PRIORITY: Prompt evaluation required")
        
        if vitals.get("heart_rate"):
            hr = vitals["heart_rate"]
            if hr > 120:
                recommendations.append("❤️ Tachycardia detected - cardiac assessment recommended")
            elif hr < 50:
                recommendations.append("❤️ Bradycardia detected - consider ECG")
        
        if vitals.get("spo2"):
            spo2 = vitals["spo2"]
            if spo2 < 94:
                recommendations.append("🫁 Low oxygen saturation - supplemental O2 may be needed")
        
        if vitals.get("temperature"):
            temp = vitals["temperature"]
            if temp > 38.5:
                recommendations.append("🌡️ High fever - infection workup indicated")
        
        return recommendations if recommendations else ["Continue monitoring"]
    
    def detect_speech_urgency_tone(self, audio_transcription: str) -> Dict:
        """
        Analyze speech patterns indicating urgency from transcribed text.
        
        Args:
            audio_transcription: Transcribed audio
        
        Returns:
            Dictionary with urgency indicators
        """
        text_lower = audio_transcription.lower()
        
        # Check for verbal indicators
        exclamation_count = audio_transcription.count("!")
        caps_ratio = sum(1 for c in audio_transcription if c.isupper()) / max(len(audio_transcription), 1)
        
        urgency_score = min((exclamation_count * 0.3 + caps_ratio * 0.7), 1.0)
        
        return {
            "tone_urgency_score": round(urgency_score, 2),
            "exclamations_detected": exclamation_count,
            "capitalization_ratio": round(caps_ratio, 2),
            "estimated_stress_level": "HIGH" if urgency_score > 0.7 else "NORMAL"
        }
    
    def analyze_audio_signal(self, audio_data: np.ndarray, sr: int = 16000) -> Dict:
        """
        Analyze audio signal characteristics for clinical indicators.
        Detects: cough frequency, breathing patterns, vocal distress.
        
        Args:
            audio_data: Audio signal as numpy array
            sr: Sample rate (default: 16000 Hz)
        
        Returns:
            Dictionary with audio analysis results
        """
        if not self.has_librosa or not self.has_scipy:
            return {"error": "librosa and scipy required for audio analysis"}
        
        try:
            import librosa
            from scipy import signal as sp_signal
            
            analysis = {}
            
            # Extract features
            # 1. Zero crossing rate (speech activity detection)
            zcr = librosa.feature.zero_crossing_rate(audio_data)[0]
            analysis["mean_zcr"] = float(np.mean(zcr))
            analysis["is_speech"] = float(np.mean(zcr)) > 0.1
            
            # 2. MFCC (Mel-frequency cepstral coefficients) - voice characteristics
            mfcc = librosa.feature.mfcc(y=audio_data, sr=sr, n_mfcc=13)
            analysis["mfcc_mean"] = float(np.mean(mfcc))
            analysis["mfcc_std"] = float(np.std(mfcc))
            
            # 3. Spectral centroid (brightness of sound - hoarseness indicator)
            spectral_centroid = librosa.feature.spectral_centroid(y=audio_data, sr=sr)[0]
            analysis["spectral_centroid"] = float(np.mean(spectral_centroid))
            analysis["voice_quality"] = "clear" if np.mean(spectral_centroid) > 2000 else "hoarse/strained"
            
            # 4. Cough detection (frequency analysis)
            cough_frequency = self._detect_cough_frequency(audio_data, sr)
            analysis["cough_frequency_hz"] = cough_frequency
            analysis["has_cough"] = cough_frequency > 0
            
            # 5. Energy-based speech segmentation
            energy = librosa.feature.melspectrogram(y=audio_data, sr=sr)
            energy_db = librosa.power_to_db(energy, ref=np.max)
            analysis["mean_energy_db"] = float(np.mean(energy_db))
            analysis["energy_variance"] = float(np.var(energy_db))
            
            # 6. Respiratory indicators
            respiratory_score = self._analyze_respiratory_patterns(audio_data, sr)
            analysis["respiratory_distress_score"] = respiratory_score
            analysis["breathing_difficulty"] = "high" if respiratory_score > 0.7 else "normal"
            
            return analysis
        
        except Exception as e:
            return {"error": str(e), "status": "fallback_mode"}
    
    def _detect_cough_frequency(self, audio_data: np.ndarray, sr: int) -> float:
        """
        Detect cough frequency in audio signal.
        Coughs typically have energy in 500 Hz - 2 kHz range with sharp transients.
        
        Args:
            audio_data: Audio signal
            sr: Sample rate
        
        Returns:
            Detected cough frequency (Hz) or 0 if no cough
        """
        if not self.has_scipy:
            return 0.0
        
        try:
            from scipy.fft import fft
            
            # Apply windowed FFT
            frequencies = np.fft.fftfreq(len(audio_data), 1/sr)
            fft_vals = np.abs(fft(audio_data))
            
            # Look for energy in typical cough frequency range (500-2000 Hz)
            cough_range = (frequencies > 500) & (frequencies < 2000)
            cough_energy = np.max(fft_vals[cough_range]) if np.any(cough_range) else 0
            
            # Detect if there's significant energy in cough range
            total_energy = np.max(fft_vals)
            cough_ratio = cough_energy / (total_energy + 1e-6)
            
            if cough_ratio > 0.3:
                # Find dominant frequency in cough range
                peak_idx = np.argmax(fft_vals[cough_range])
                cough_freqs = frequencies[cough_range]
                detected_freq = cough_freqs[peak_idx]
                return float(detected_freq)
            
            return 0.0
        
        except Exception:
            return 0.0
    
    def _analyze_respiratory_patterns(self, audio_data: np.ndarray, sr: int) -> float:
        """
        Analyze respiratory patterns from audio.
        Returns a score 0.0-1.0 indicating respiratory distress level.
        
        Args:
            audio_data: Audio signal
            sr: Sample rate
        
        Returns:
            Respiratory distress score (0.0-1.0)
        """
        if not self.has_librosa:
            return 0.5  # Default middle score
        
        try:
            import librosa
            
            # Spectral flatness (breathiness indicator)
            spectral_flatness = librosa.feature.spectral_flatness(y=audio_data)[0]
            
            # High spectral flatness = breathiness = respiratory distress
            distress_score = float(np.mean(spectral_flatness))
            
            return min(distress_score, 1.0)
        
        except Exception:
            return 0.5


def analyze_patient_voice_input(audio_text: str) -> Dict:
    """
    Quick analysis of patient voice input.
    
    Args:
        audio_text: Transcribed voice input from patient
    
    Returns:
        Analysis results with extracted vitals and recommendations
    """
    analyzer = ClinicalAudioAnalyzer()
    return analyzer.analyze_voice_description(audio_text)


if __name__ == "__main__":
    # Example usage
    print("\n" + "="*70)
    print("Clinical Audio Analysis - Examples")
    print("="*70)
    
    analyzer = ClinicalAudioAnalyzer()
    
    # Example 1: Normal vital signs report
    print("\nExample 1: Patient Voice Report - Normal Vitals")
    print("-" * 70)
    audio1 = "Patient states heart rate is 72 beats per minute, SpO2 is 97 percent, temperature is 37.2 celsius"
    result1 = analyzer.analyze_voice_description(audio1)
    print(f"Transcription: {audio1}")
    print(f"Extracted Vitals: {result1['extracted_vitals']}")
    print(f"Urgency Level: {result1['urgency_level']}")
    print("Recommendations:")
    for rec in result1['recommendations']:
        print(f"  • {rec}")
    
    # Example 2: Critical symptoms
    print("\nExample 2: Patient Voice Report - Critical")
    print("-" * 70)
    audio2 = "URGENT! Patient has severe chest pain! Heart rate is 125! Oxygen saturation is 91%! Needs immediate help!"
    result2 = analyzer.analyze_voice_description(audio2)
    print(f"Transcription: {audio2}")
    print(f"Extracted Vitals: {result2['extracted_vitals']}")
    print(f"Urgency Level: {result2['urgency_level']}")
    print("Recommendations:")
    for rec in result2['recommendations']:
        print(f"  • {rec}")
    
    # Example 3: Speech tone analysis
    print("\nExample 3: Speech Tone Analysis")
    print("-" * 70)
    audio3 = "Patient reports fever with temperature at 38.8 degrees celsius"
    tone = analyzer.detect_speech_urgency_tone(audio3)
    print(f"Transcription: {audio3}")
    print(f"Tone Urgency Score: {tone['tone_urgency_score']}")
    print(f"Estimated Stress Level: {tone['estimated_stress_level']}")
