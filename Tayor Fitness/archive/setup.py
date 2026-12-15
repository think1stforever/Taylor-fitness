#!/usr/bin/env python3
"""
Setup script for Texas Gym Investment Analysis System
"""

import subprocess
import sys
import os


def install_requirements():
    """Install required packages."""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("+ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"X Failed to install requirements: {e}")
        return False


def create_directories():
    """Create necessary directories."""
    print("Creating directories...")
    try:
        os.makedirs("raw", exist_ok=True)
        os.makedirs("raw/overpass", exist_ok=True)
        os.makedirs("raw/routes", exist_ok=True)
        print("+ Directories created successfully")
        return True
    except Exception as e:
        print(f"X Failed to create directories: {e}")
        return False


def verify_setup():
    """Verify the setup is working."""
    print("Verifying setup...")
    try:
        # Test imports
        import requests
        import pandas
        import geopandas
        import shapely
        import overpy
        import openpyxl
        
        print("+ All required packages are available")
        return True
    except ImportError as e:
        print(f"X Missing package: {e}")
        return False


def main():
    """Main setup function."""
    print("Texas Gym Investment Analysis System - Setup")
    print("=" * 50)
    
    success = True
    
    # Install requirements
    if not install_requirements():
        success = False
    
    # Create directories
    if not create_directories():
        success = False
    
    # Verify setup
    if not verify_setup():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("+ Setup completed successfully!")
        print("\nNext steps:")
        print("1. Run: python test_system.py")
        print("2. Run: python gym_analysis.py")
    else:
        print("X Setup failed. Please check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
