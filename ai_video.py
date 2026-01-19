"""
AI Video Module - Remote Photoplethysmography (rPPG) Simulation
Simulates live heart rate data extraction from video feed using rPPG techniques.
Generates realistic vital sign data with noise for medical device simulation.
"""

import numpy as np
from typing import Generator, Dict, List
from datetime import datetime, timedelta
import time


class rPPGSimulator:
    """
    Remote Photoplethysmography (rPPG) Simulator
    
    Simulates heart rate extraction from video frames using color channel analysis.
    In real scenarios, this would process actual video frames and extract PPG signals.
    For this demo, we generate realistic synthetic data with physiological noise patterns.
    """
    
    def __init__(
        self,
        base_heart_rate: float = 72.0,
        heart_rate_min: float = 60.0,
        heart_rate_max: float = 100.0,
        noise_std: float = 2.0,
        noise_frequency: float = 0.1,
        respiratory_modulation: bool = True
    ):
        """
        Initialize rPPG simulator with physiological parameters.
        
        Args:
            base_heart_rate: Baseline heart rate in BPM (default: 72)
            heart_rate_min: Minimum simulated HR (default: 60)
            heart_rate_max: Maximum simulated HR (default: 100)
            noise_std: Standard deviation of Gaussian noise (default: 2.0)
            noise_frequency: Frequency of low-frequency noise/drift (default: 0.1)
            respiratory_modulation: Add respiratory sinus arrhythmia (RSA) effect (default: True)
        """
        self.base_heart_rate = base_heart_rate
        self.heart_rate_min = heart_rate_min
        self.heart_rate_max = heart_rate_max
        self.noise_std = noise_std
        self.noise_frequency = noise_frequency
        self.respiratory_modulation = respiratory_modulation
        
        # State tracking
        self.time_elapsed = 0.0
        self.sample_count = 0
        self.signal_history = []
        self.timestamp_start = datetime.now()
        
    def add_gaussian_noise(self, value: float) -> float:
        """
        Add realistic Gaussian noise to simulate sensor uncertainty.
        
        Args:
            value: Base value to add noise to
        
        Returns:
            Value with added Gaussian noise
        """
        noise = np.random.normal(0, self.noise_std)
        return value + noise
    
    def add_low_frequency_noise(self, time_point: float) -> float:
        """
        Add low-frequency baseline drift simulating lighting changes or motion artifacts.
        
        Args:
            time_point: Current time point in seconds
        
        Returns:
            Low-frequency noise component
        """
        # Create smooth drift using sine wave
        drift = 3.0 * np.sin(self.noise_frequency * time_point / 60.0)
        return drift
    
    def add_respiratory_modulation(self, time_point: float, base_value: float) -> float:
        """
        Add respiratory sinus arrhythmia (RSA) - heart rate variation due to breathing.
        Typical respiration rate is 12-20 breaths per minute (0.2-0.33 Hz).
        
        Args:
            time_point: Current time point in seconds
            base_value: Base heart rate value
        
        Returns:
            Heart rate modulated by respiration
        """
        if not self.respiratory_modulation:
            return base_value
        
        # Respiratory rate typically 15 breaths/min = 0.25 Hz
        respiration_frequency = 0.25
        rsa_amplitude = 2.0  # ±2 BPM variation
        
        rsa = rsa_amplitude * np.sin(2 * np.pi * respiration_frequency * time_point)
        return base_value + rsa
    
    def generate_ppg_signal(self, duration_seconds: int = 60, sample_rate: float = 30.0) -> Generator[Dict, None, None]:
        """
        Generate realistic PPG signal (heart rate data) over time.
        This simulates continuous monitoring with realistic variations and noise.
        
        Args:
            duration_seconds: Duration of simulation in seconds (default: 60)
            sample_rate: Sampling rate in Hz (default: 30 = one sample per 2 seconds)
        
        Yields:
            Dictionary containing simulated vital sign data at each time point
        """
        sample_interval = 1.0 / sample_rate
        time_point = 0.0
        
        for sample_idx in range(int(duration_seconds * sample_rate)):
            # Calculate elapsed time
            self.time_elapsed = sample_idx * sample_interval
            time_point = self.time_elapsed
            
            # Start with base heart rate
            heart_rate = self.base_heart_rate
            
            # Add respiratory modulation (physiological variation)
            if self.respiratory_modulation:
                heart_rate = self.add_respiratory_modulation(time_point, heart_rate)
            
            # Add low-frequency baseline drift
            baseline_drift = self.add_low_frequency_noise(time_point)
            
            # Add Gaussian noise (sensor noise)
            heart_rate = self.add_gaussian_noise(heart_rate)
            
            # Clamp to realistic range
            heart_rate = np.clip(heart_rate, self.heart_rate_min, self.heart_rate_max)
            
            # Calculate confidence score based on signal quality
            # Simulate varying signal quality (in real rPPG, this depends on lighting, motion, etc.)
            signal_quality = 0.8 + 0.15 * np.sin(self.noise_frequency * time_point / 30.0)
            signal_quality = np.clip(signal_quality, 0.0, 1.0)
            
            # Calculate corresponding SpO2 (normally correlates with HR and quality)
            # Add slight variation to SpO2 as well
            base_spo2 = 97.0
            spo2_variation = 0.5 * np.sin(self.noise_frequency * time_point / 60.0)
            spo2 = base_spo2 + spo2_variation + np.random.normal(0, 0.3)
            spo2 = np.clip(spo2, 94.0, 100.0)
            
            # Calculate timestamp
            current_timestamp = self.timestamp_start + timedelta(seconds=self.time_elapsed)
            
            # Store in history
            self.signal_history.append({
                "time_point": time_point,
                "heart_rate": round(heart_rate, 1),
                "spo2": round(spo2, 1),
                "signal_quality": round(signal_quality, 3),
                "timestamp": current_timestamp.isoformat()
            })
            
            self.sample_count += 1
            
            yield {
                "sample_number": self.sample_count,
                "time_elapsed_seconds": round(time_point, 2),
                "heart_rate_bpm": round(heart_rate, 1),
                "spo2_percent": round(spo2, 1),
                "signal_quality": round(signal_quality, 3),
                "timestamp": current_timestamp.isoformat(),
                "confidence_score": round(signal_quality, 2)
            }
    
    def get_signal_history(self) -> List[Dict]:
        """
        Get complete signal history.
        
        Returns:
            List of all generated signal samples
        """
        return self.signal_history
    
    def get_statistics(self) -> Dict:
        """
        Calculate statistics from generated signal.
        
        Returns:
            Dictionary containing signal statistics
        """
        if not self.signal_history:
            return {}
        
        hrs = [s["heart_rate"] for s in self.signal_history]
        spo2s = [s["spo2"] for s in self.signal_history]
        qualities = [s["signal_quality"] for s in self.signal_history]
        
        return {
            "heart_rate_mean": round(np.mean(hrs), 1),
            "heart_rate_std": round(np.std(hrs), 1),
            "heart_rate_min": round(np.min(hrs), 1),
            "heart_rate_max": round(np.max(hrs), 1),
            "spo2_mean": round(np.mean(spo2s), 1),
            "spo2_std": round(np.std(spo2s), 1),
            "signal_quality_mean": round(np.mean(qualities), 3),
            "total_samples": len(self.signal_history)
        }
    
    def reset(self):
        """Reset simulator state for new simulation."""
        self.time_elapsed = 0.0
        self.sample_count = 0
        self.signal_history = []
        self.timestamp_start = datetime.now()


def simulate_live_heart_rate_stream(
    duration_seconds: int = 60,
    base_heart_rate: float = 72.0,
    noise_factor: float = 2.0
) -> Generator[Dict, None, None]:
    """
    Simulate live heart rate stream with realistic noise and variations.
    
    This is the main function for generating continuous vital sign data
    that looks like real medical sensor output.
    
    Args:
        duration_seconds: Duration of stream in seconds
        base_heart_rate: Baseline heart rate in BPM
        noise_factor: Intensity of noise (1.0 = realistic, 0.0 = perfect signal)
    
    Yields:
        Dictionary with heart rate data at each time point
    
    Example:
        >>> for sample in simulate_live_heart_rate_stream(duration_seconds=30):
        ...     print(f"HR: {sample['heart_rate_bpm']} BPM")
    """
    simulator = rPPGSimulator(
        base_heart_rate=base_heart_rate,
        noise_std=noise_factor,
        respiratory_modulation=True
    )
    
    yield from simulator.generate_ppg_signal(duration_seconds=duration_seconds)


def get_continuous_vitals_stream(
    duration_seconds: int = 60,
    stream_rate: float = 1.0  # Hz (1 sample per second)
) -> Generator[Dict, None, None]:
    """
    Generate continuous vital signs stream combining HR, SpO2, and respiration.
    
    Args:
        duration_seconds: Duration of stream
        stream_rate: Sampling rate in Hz
    
    Yields:
        Dictionary with multiple vital signs
    """
    simulator = rPPGSimulator(
        base_heart_rate=72.0,
        noise_std=2.0,
        respiratory_modulation=True
    )
    
    # Adjust sample rate based on stream_rate
    sample_interval = 1.0 / stream_rate
    
    for sample in simulator.generate_ppg_signal(duration_seconds=duration_seconds):
        # Add additional vitals
        sample["respiration_bpm"] = round(15 + 2 * np.sin(0.1 * sample["time_elapsed_seconds"]), 1)
        sample["temperature_celsius"] = 37.2 + np.random.normal(0, 0.1)
        
        yield sample


if __name__ == "__main__":
    # Example 1: Basic heart rate simulation
    print("=" * 70)
    print("EXAMPLE 1: Basic Heart Rate Stream (30 seconds)")
    print("=" * 70)
    
    sample_count = 0
    for sample in simulate_live_heart_rate_stream(duration_seconds=30, base_heart_rate=72, noise_factor=2.0):
        sample_count += 1
        if sample_count % 3 == 0:  # Print every 3rd sample
            print(f"Sample {sample['sample_number']}: "
                  f"HR={sample['heart_rate_bpm']} BPM, "
                  f"SpO2={sample['spo2_percent']}%, "
                  f"Quality={sample['signal_quality']:.2f}")
    
    # Example 2: Signal statistics
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Signal Statistics")
    print("=" * 70)
    
    simulator = rPPGSimulator(base_heart_rate=75, noise_std=2.5)
    for _ in simulator.generate_ppg_signal(duration_seconds=60):
        pass
    
    stats = simulator.get_statistics()
    print(f"Heart Rate - Mean: {stats['heart_rate_mean']} BPM, "
          f"Std: {stats['heart_rate_std']} BPM, "
          f"Range: {stats['heart_rate_min']}-{stats['heart_rate_max']} BPM")
    print(f"SpO2 - Mean: {stats['spo2_mean']}%, Std: {stats['spo2_std']}%")
    print(f"Signal Quality - Mean: {stats['signal_quality_mean']:.3f}")
    print(f"Total Samples: {stats['total_samples']}")
