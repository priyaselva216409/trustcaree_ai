#!/usr/bin/env python3
"""
TrustCare AI - Quick Start Script
Installs dependencies and launches the dashboard
"""

import subprocess
import sys
import os
import platform

def print_banner():
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║                    TrustCare AI v1.0                      ║
    ║          Clinical Decision Support System                 ║
    ║     Neuro-Symbolic Reasoning + Neural Networks            ║
    ╚═══════════════════════════════════════════════════════════╝
    """)

def check_python_version():
    """Verify Python 3.8+"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        sys.exit(1)
    print(f"✓ Python {sys.version.split()[0]}")

def install_dependencies():
    """Install required packages"""
    print("\n📦 Installing dependencies...")
    print("   (This may take 5-10 minutes on first run)")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"
        ])
        print("✓ Dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"❌ Installation failed: {e}")
        sys.exit(1)

def launch_streamlit():
    """Launch Streamlit dashboard"""
    print("\n🚀 Launching TrustCare AI Dashboard...")
    print("   App will open at http://localhost:8501")
    print("   Press Ctrl+C to stop\n")
    
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])

def main():
    print_banner()
    
    # Verify environment
    check_python_version()
    
    # Install dependencies
    install_dependencies()
    
    # Launch app
    launch_streamlit()

if __name__ == "__main__":
    main()
