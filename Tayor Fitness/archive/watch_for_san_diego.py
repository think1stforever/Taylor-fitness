#!/usr/bin/env python3
"""Monitor log file for San Diego geocoding results."""

import time

log_file = "fresh_run_log.txt"
print("="*80)
print("MONITORING FOR SAN DIEGO CITY GEOCODING")
print("="*80)
print(f"\nWatching: {log_file}")
print("This will alert when San Diego city is geocoded...")
print("Press Ctrl+C to stop monitoring\n")

last_size = 0

try:
    while True:
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            f.seek(last_size)
            new_content = f.read()
            
            if 'San Diego' in new_content:
                lines = new_content.split('\n')
                for line in lines:
                    if 'San Diego' in line:
                        print(f"\n>>> FOUND: {line}")
                        
                        # Check if it has coordinates
                        if '->' in line:
                            coords = line.split('->')[1].strip()
                            print(f"\nSan Diego coordinates: {coords}")
                            
                            # Parse coordinates
                            try:
                                lat_str, lon_str = coords.split(',')
                                lat = float(lat_str.strip())
                                lon = float(lon_str.strip())
                                
                                if 27.5 <= lat <= 28.0 and -98.5 <= lon <= -98.0:
                                    print("  + CORRECT! (San Diego, TX area)")
                                elif 26.3 <= lat <= 26.4 and -98.7 <= lon <= -98.8:
                                    print("  X WRONG! (Rio Grande City coordinates)")
                                else:
                                    print(f"  ? Unknown location - verify manually")
                            except:
                                pass
            
            last_size = f.tell()
        
        time.sleep(5)
        
except KeyboardInterrupt:
    print("\n\nMonitoring stopped.")

except FileNotFoundError:
    print("Log file not found yet. Waiting...")
    time.sleep(10)

