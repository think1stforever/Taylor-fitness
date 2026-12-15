#!/usr/bin/env python3
"""Monitor the progress of the gym analysis re-run."""

import os
import time
from datetime import datetime, timedelta

print("="*80)
print("MONITORING GYM ANALYSIS RE-RUN PROGRESS")
print("="*80)

log_file = "rerun_log.txt"
start_time = time.time()

print(f"\nMonitoring log file: {log_file}")
print("Checking every 30 seconds...")
print("\nPress Ctrl+C to stop monitoring (analysis will continue)\n")

last_size = 0
cities_processed = 0

try:
    while True:
        if os.path.exists(log_file):
            current_size = os.path.getsize(log_file)
            
            if current_size > last_size:
                # Read new content
                with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                    f.seek(last_size)
                    new_content = f.read()
                    
                    # Count cities processed
                    cities_processed = new_content.count("Processing ") + new_content.count("Geocoded")
                    
                    # Show last few lines
                    lines = new_content.strip().split('\n')
                    recent_lines = lines[-5:] if len(lines) >= 5 else lines
                    
                    elapsed = time.time() - start_time
                    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Elapsed: {elapsed/60:.1f} min")
                    print("Recent output:")
                    for line in recent_lines:
                        if line.strip():
                            print(f"  {line[:100]}")
                
                last_size = current_size
            else:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Waiting for updates...")
        else:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Waiting for log file to be created...")
        
        time.sleep(30)
        
except KeyboardInterrupt:
    print("\n\nMonitoring stopped. Analysis continues in background.")
    print(f"To check final results, run: python check_status.py")


