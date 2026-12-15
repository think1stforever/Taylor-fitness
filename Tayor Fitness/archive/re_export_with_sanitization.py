#!/usr/bin/env python3
"""Re-export the analysis results with XML sanitization to fix Excel corruption."""

from gym_analysis import GymAnalysisSystem

print("="*80)
print("RE-EXPORTING WITH SANITIZATION")
print("="*80)

# The analysis is complete and data is cached
# We just need to trigger a re-export

print("\nDeleting corrupted Excel file...")
import os

if os.path.exists('texas_gym_analysis.xlsx'):
    os.remove('texas_gym_analysis.xlsx')
    print("+ Deleted texas_gym_analysis.xlsx")

print("\nInitializing system...")
system = GymAnalysisSystem()

print("\nRe-running analysis (will use ALL cached data)...")
system.analyze_towns()

print("\n+ Analysis loaded from cache")
print(f"  Towns: {len(system.towns)}")
print(f"  Gyms: {len(system.gyms)}")

print("\nExporting with sanitization...")
system.export_to_excel()
system.save_manifest()

print("\n" + "="*80)
print("EXPORT COMPLETE!")
print("="*80)
print("\nFile: texas_gym_analysis.xlsx")
print("  - All XML-unsafe characters sanitized")
print("  - Should open in Excel without errors")
print("\nVerify by running: python verify_25_random_cities.py")

