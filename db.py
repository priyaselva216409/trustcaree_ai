"""
Database Module - Clinical Audit Logging
Handles all database operations for TrustCare AI, including audit logs for accountability
and clinical decision traceability. Essential for healthcare compliance (HIPAA, GDPR).
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, Any, Optional, List
import os


class ClinicalAuditLog:
    """
    Manages clinical audit logs in SQLite database.
    Ensures accountability and traceability of all AI recommendations and clinical decisions.
    """
    
    DB_PATH = "audit.db"
    
    def __init__(self, db_path: str = "audit.db"):
        """
        Initialize audit log database.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize database with clinical_logs table if it doesn't exist."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create clinical logs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS clinical_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    patient_id TEXT NOT NULL,
                    vitals TEXT NOT NULL,
                    ai_diagnosis TEXT,
                    reasoning_trace TEXT,
                    doctor_feedback TEXT DEFAULT 'Pending',
                    confidence_score REAL,
                    rule_override BOOLEAN DEFAULT 0,
                    action_taken TEXT,
                    notes TEXT
                )
            ''')
            
            # Create patient profiles table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS patient_profiles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT UNIQUE NOT NULL,
                    name TEXT,
                    age INTEGER,
                    gender TEXT,
                    medical_history TEXT,
                    allergies TEXT,
                    current_medications TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT
                )
            ''')
            
            # Create session logs table (for tracking user interactions)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS session_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    user_id TEXT,
                    action TEXT,
                    patient_id TEXT,
                    ip_address TEXT,
                    status TEXT DEFAULT 'Success'
                )
            ''')
            
            conn.commit()
            conn.close()
            print(f"✓ Database initialized: {self.db_path}")
        
        except Exception as e:
            print(f"✗ Error initializing database: {e}")
            raise
    
    def log_clinical_session(
        self,
        patient_id: str,
        vitals: Dict[str, float],
        ai_diagnosis: str,
        reasoning_trace: List[str],
        confidence_score: float = 0.0,
        rule_override: bool = False,
        doctor_feedback: str = "Pending",
        action_taken: str = None,
        notes: str = None
    ) -> bool:
        """
        Log a clinical session with AI diagnosis and reasoning.
        
        Args:
            patient_id: Unique patient identifier
            vitals: Dictionary of vital signs {heart_rate, spo2, respiration, temperature}
            ai_diagnosis: AI model's diagnosis/recommendation
            reasoning_trace: List of reasoning steps taken
            confidence_score: Confidence score of AI prediction (0.0-1.0)
            rule_override: Whether symbolic rules overrode AI prediction
            doctor_feedback: Doctor's feedback on the diagnosis
            action_taken: Clinical action taken based on diagnosis
            notes: Additional clinical notes
        
        Returns:
            Boolean indicating success
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Convert vitals dict to JSON string
            vitals_json = json.dumps(vitals)
            reasoning_json = json.dumps(reasoning_trace)
            timestamp = datetime.now().isoformat()
            
            cursor.execute('''
                INSERT INTO clinical_logs 
                (timestamp, patient_id, vitals, ai_diagnosis, reasoning_trace, 
                 doctor_feedback, confidence_score, rule_override, action_taken, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                timestamp,
                patient_id,
                vitals_json,
                ai_diagnosis,
                reasoning_json,
                doctor_feedback,
                confidence_score,
                rule_override,
                action_taken,
                notes
            ))
            
            conn.commit()
            conn.close()
            return True
        
        except Exception as e:
            print(f"✗ Error logging clinical session: {e}")
            return False
    
    def get_patient_logs(self, patient_id: str) -> List[Dict]:
        """
        Retrieve all logs for a specific patient.
        
        Args:
            patient_id: Patient identifier
        
        Returns:
            List of log entries as dictionaries
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM clinical_logs 
                WHERE patient_id = ? 
                ORDER BY timestamp DESC
            ''', (patient_id,))
            
            rows = cursor.fetchall()
            conn.close()
            
            # Convert to list of dicts
            return [dict(row) for row in rows]
        
        except Exception as e:
            print(f"✗ Error retrieving patient logs: {e}")
            return []
    
    def get_all_logs(self, limit: int = 100) -> List[Dict]:
        """
        Retrieve all clinical logs (with optional limit).
        
        Args:
            limit: Maximum number of logs to retrieve
        
        Returns:
            List of log entries
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM clinical_logs 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in rows]
        
        except Exception as e:
            print(f"✗ Error retrieving logs: {e}")
            return []
    
    def update_doctor_feedback(self, log_id: int, feedback: str, action: str = None) -> bool:
        """
        Update doctor feedback for a logged session (for human-in-the-loop validation).
        
        Args:
            log_id: ID of the log entry
            feedback: Doctor's feedback
            action: Clinical action taken
        
        Returns:
            Boolean indicating success
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            update_query = 'UPDATE clinical_logs SET doctor_feedback = ?'
            params = [feedback]
            
            if action:
                update_query += ', action_taken = ?'
                params.append(action)
            
            update_query += ' WHERE id = ?'
            params.append(log_id)
            
            cursor.execute(update_query, params)
            conn.commit()
            conn.close()
            return True
        
        except Exception as e:
            print(f"✗ Error updating feedback: {e}")
            return False
    
    def create_patient_profile(
        self,
        patient_id: str,
        name: str,
        age: int,
        gender: str,
        medical_history: str = None,
        allergies: str = None,
        medications: str = None
    ) -> bool:
        """
        Create a patient profile.
        
        Args:
            patient_id: Unique patient identifier
            name: Patient name
            age: Patient age
            gender: Patient gender
            medical_history: Medical history
            allergies: Known allergies
            medications: Current medications
        
        Returns:
            Boolean indicating success
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            timestamp = datetime.now().isoformat()
            
            cursor.execute('''
                INSERT OR REPLACE INTO patient_profiles
                (patient_id, name, age, gender, medical_history, allergies, 
                 current_medications, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                patient_id, name, age, gender, medical_history, allergies,
                medications, timestamp, timestamp
            ))
            
            conn.commit()
            conn.close()
            return True
        
        except Exception as e:
            print(f"✗ Error creating patient profile: {e}")
            return False
    
    def get_patient_profile(self, patient_id: str) -> Optional[Dict]:
        """
        Retrieve a patient profile.
        
        Args:
            patient_id: Patient identifier
        
        Returns:
            Patient profile as dictionary or None
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM patient_profiles 
                WHERE patient_id = ?
            ''', (patient_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            return dict(row) if row else None
        
        except Exception as e:
            print(f"✗ Error retrieving patient profile: {e}")
            return None
    
    def log_session_activity(
        self,
        user_id: str,
        action: str,
        patient_id: str = None,
        ip_address: str = None,
        status: str = "Success"
    ) -> bool:
        """
        Log user session activity (for audit trail).
        
        Args:
            user_id: ID of user performing action
            action: Description of action taken
            patient_id: Associated patient ID
            ip_address: Source IP address
            status: Status of action (Success, Error, etc.)
        
        Returns:
            Boolean indicating success
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            timestamp = datetime.now().isoformat()
            
            cursor.execute('''
                INSERT INTO session_logs
                (timestamp, user_id, action, patient_id, ip_address, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (timestamp, user_id, action, patient_id, ip_address, status))
            
            conn.commit()
            conn.close()
            return True
        
        except Exception as e:
            print(f"✗ Error logging session activity: {e}")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get database statistics for dashboard.
        
        Returns:
            Dictionary with statistics
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get total logs
            cursor.execute("SELECT COUNT(*) FROM clinical_logs")
            total_logs = cursor.fetchone()[0]
            
            # Get total patients
            cursor.execute("SELECT COUNT(DISTINCT patient_id) FROM clinical_logs")
            total_patients = cursor.fetchone()[0]
            
            # Get rule overrides
            cursor.execute("SELECT COUNT(*) FROM clinical_logs WHERE rule_override = 1")
            rule_overrides = cursor.fetchone()[0]
            
            # Get critical status logs
            cursor.execute("SELECT COUNT(*) FROM clinical_logs WHERE ai_diagnosis LIKE '%CRITICAL%'")
            critical_cases = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                "total_clinical_logs": total_logs,
                "total_unique_patients": total_patients,
                "symbolic_rule_overrides": rule_overrides,
                "critical_cases_logged": critical_cases
            }
        
        except Exception as e:
            print(f"✗ Error getting statistics: {e}")
            return {}


# Convenience functions (legacy compatibility)
def init_db():
    """Initialize database (legacy function)."""
    audit_log = ClinicalAuditLog()
    return audit_log


def log_session(patient_id: str, vitals: Dict, diagnosis: str, trace: List, feedback: str = "Pending"):
    """Log a clinical session (legacy function)."""
    audit_log = ClinicalAuditLog()
    return audit_log.log_clinical_session(
        patient_id=patient_id,
        vitals=vitals,
        ai_diagnosis=diagnosis,
        reasoning_trace=trace,
        doctor_feedback=feedback
    )


if __name__ == "__main__":
    # Example usage
    print("\n" + "="*70)
    print("Clinical Audit Log - Example Usage")
    print("="*70)
    
    # Initialize database
    audit_log = ClinicalAuditLog()
    
    # Create patient profile
    audit_log.create_patient_profile(
        patient_id="PT-2026-001",
        name="John Smith",
        age=45,
        gender="Male",
        medical_history="Hypertension, Type 2 Diabetes",
        allergies="Penicillin",
        medications="Metformin, Lisinopril"
    )
    
    # Log a clinical session
    vitals = {
        "heart_rate": 85,
        "spo2": 96.5,
        "respiration": 18,
        "temperature": 37.2
    }
    
    reasoning = [
        "Checking SpO2 threshold",
        "SpO2 within normal range (>94%)",
        "Heart rate normal",
        "Temperature normal",
        "Using AI prediction: STABLE"
    ]
    
    audit_log.log_clinical_session(
        patient_id="PT-2026-001",
        vitals=vitals,
        ai_diagnosis="STABLE",
        reasoning_trace=reasoning,
        confidence_score=0.92,
        rule_override=False,
        doctor_feedback="Approved",
        action_taken="Continue monitoring"
    )
    
    print("\n✓ Patient profile created and session logged")
    
    # Retrieve and display
    logs = audit_log.get_patient_logs("PT-2026-001")
    print(f"\nRetrieved {len(logs)} log(s) for patient PT-2026-001")
    
    if logs:
        log = logs[0]
        print(f"  Timestamp: {log['timestamp']}")
        print(f"  Diagnosis: {log['ai_diagnosis']}")
        print(f"  Confidence: {log['confidence_score']:.2%}")
    
    # Get statistics
    stats = audit_log.get_statistics()
    print(f"\nDatabase Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
