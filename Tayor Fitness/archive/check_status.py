#!/usr/bin/env python3
"""Check the status of the gym analysis run."""

import json
from pathlib import Path
from datetime import datetime

def check_status():
    """Check current status of the analysis."""
    
    print("=" * 70)
    print("GYM ANALYSIS STATUS CHECK")
    print("=" * 70)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Check if manifest exists
    manifest_file = Path('raw/manifest.json')
    if manifest_file.exists():
        with open(manifest_file, 'r') as f:
            manifest = json.load(f)
        
        print("Last Completed Run:")
        print(f"  Timestamp: {manifest.get('timestamp', 'Unknown')}")
        print(f"  Towns analyzed: {manifest.get('towns_analyzed', 0)}")
        print(f"  Gyms found: {manifest.get('total_gyms_found', 0)}")
        print(f"  API calls used: {manifest.get('api_calls_used', 0)}")
        print()
    else:
        print("No previous run found")
        print()
    
    # Check if output file exists
    output_file = Path('texas_gym_analysis.xlsx')
    if output_file.exists():
        mod_time = datetime.fromtimestamp(output_file.stat().st_mtime)
        print(f"Output file exists: texas_gym_analysis.xlsx")
        print(f"  Last modified: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Check file size
        size_mb = output_file.stat().st_size / (1024 * 1024)
        print(f"  File size: {size_mb:.2f} MB")
        print()
    else:
        print("Output file not yet created")
        print()
    
    # Check geocoding cache
    geocoding_dir = Path('raw/geocoding')
    if geocoding_dir.exists():
        cache_files = list(geocoding_dir.glob('*.json'))
        print(f"Geocoding cache: {len(cache_files)} cities")
    
    # Check raw API cache
    overpass_dir = Path('raw/overpass')
    if overpass_dir.exists():
        overpass_files = list(overpass_dir.glob('*.json'))
        print(f"API response cache: {overpass_files} responses")
    
    print()
    print("=" * 70)
    print()
    print("To monitor progress in real-time:")
    print("  - Check file modification time of texas_gym_analysis.xlsx")
    print("  - Watch the console output if script is visible")
    print()

if __name__ == '__main__':
    check_status()


