#!/usr/bin/env python3
"""Clean up and archive all non-essential files."""

import os
import shutil
from pathlib import Path

print("="*80)
print("CLEANING UP AND ARCHIVING FILES")
print("="*80)

# Create archive directory
archive_dir = "archive"
if not os.path.exists(archive_dir):
    os.makedirs(archive_dir)
    print(f"\nCreated archive directory: {archive_dir}")

# Files to KEEP in main directory
essential_files = {
    # Core scripts
    'gym_analysis.py',
    'config.json',
    'requirements.txt',
    'README.md',
    
    # Final verification scripts
    'comprehensive_verification.py',
    'final_complete_verification.py',
    
    # Final CSV logs
    'coordinate_fixes_final.csv',
    'census_coordinate_fixes_log.csv',
    
    # Final Excel files
    'texas_gym_analysis.xlsx',
    'texas_gym_analysis_with_projections.xlsx',
    
    # ZIP code database
    'texas_cities_zip_codes.json',
    'texas_cities_zip_codes_complete.json'
}

# Get all files in current directory
all_files = [f for f in os.listdir('.') if os.path.isfile(f)]

# Categorize files
to_archive = []
to_keep = []

for file in all_files:
    if file in essential_files:
        to_keep.append(file)
    elif file.endswith(('.py', '.md', '.csv', '.txt', '.json', '.xlsx')):
        # Archive scripts, docs, CSVs, configs, and old Excel files
        if file not in ['cleanup_and_archive.py']:  # Don't archive self
            to_archive.append(file)

print(f"\n{len(essential_files)} essential files to keep")
print(f"{len(to_archive)} files to archive")

# Archive files
print("\nArchiving files...")
archived_count = 0

for file in to_archive:
    try:
        source = file
        dest = os.path.join(archive_dir, file)
        shutil.move(source, dest)
        archived_count += 1
        if archived_count <= 10:
            print(f"  Archived: {file}")
    except Exception as e:
        print(f"  Error archiving {file}: {e}")

if archived_count > 10:
    print(f"  ... and {archived_count - 10} more files")

print(f"\nTotal archived: {archived_count}")

# Show what's left
print("\n" + "="*80)
print("REMAINING FILES IN MAIN DIRECTORY")
print("="*80)

remaining_files = [f for f in os.listdir('.') if os.path.isfile(f)]
remaining_files.sort()

print("\nPython scripts:")
for f in remaining_files:
    if f.endswith('.py'):
        print(f"  {f}")

print("\nCSV files:")
for f in remaining_files:
    if f.endswith('.csv'):
        print(f"  {f}")

print("\nExcel files:")
for f in remaining_files:
    if f.endswith('.xlsx'):
        print(f"  {f}")

print("\nOther files:")
for f in remaining_files:
    if not f.endswith(('.py', '.csv', '.xlsx')):
        print(f"  {f}")

print("\n" + "="*80)
print("CLEANUP COMPLETE")
print("="*80)
print(f"\nMain directory: {len(remaining_files)} files")
print(f"Archive directory: {archived_count} files")


