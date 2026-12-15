import json

with open('raw/manifest.json', 'r') as f:
    manifest = json.load(f)

print("="*80)
print("API USAGE CHECK")
print("="*80)

print(f"\nTimestamp: {manifest['timestamp']}")
print(f"API calls used in this run: {manifest['api_calls_used']}")
print(f"API calls remaining: {manifest['api_calls_remaining']}")
print(f"Towns analyzed: {manifest['towns_analyzed']}")
print(f"Gyms found: {manifest['total_gyms_found']}")

print("\nFrom FINAL_RUN.log:")
print("  API calls: 6,225")
print("  Timestamp: 2025-10-31 17:10:34")

if manifest['api_calls_used'] == 6225:
    print("\n+ Manifest matches log - this is the good run with ZIP codes!")
else:
    print(f"\n? Manifest shows {manifest['api_calls_used']} calls (different from log)")

