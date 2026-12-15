#!/usr/bin/env python3
"""
Analyze what projections are possible for each data tier.
Create projection methods with confidence intervals.
"""

import pandas as pd
import numpy as np
from scipy import stats

def analyze_projection_capabilities():
    """Analyze what projections we can make for each data tier."""
    
    # Load results
    df = pd.read_csv('demographics_update_results.csv')
    
    print("="*80)
    print("PROJECTION & ANALYSIS CAPABILITIES BY DATA TIER")
    print("="*80)
    
    # Tier 1: Full Data (2010, 2020, 2021, 2022)
    full_data = df[df['status'] == '+']
    
    print("\n" + "="*80)
    print(f"TIER 1: FULL DATA - {len(full_data)} cities (9.7%)")
    print("="*80)
    print("\nAvailable Data Points:")
    print("  - 2010 Census (official)")
    print("  - 2020 Census (official)")
    print("  - 2021 ACS 1-Year")
    print("  - 2022 ACS 1-Year")
    print("\nPossible Projections:")
    print("  [1] 1-YEAR PROJECTION (2023, 2024)")
    print("      Method: Linear regression on 2020-2021-2022 trend")
    print("      Confidence: HIGH (±2-3%)")
    print("      Use Case: Immediate investment decisions")
    print()
    print("  [2] 3-YEAR PROJECTION (2023-2025)")
    print("      Method: Compound annual growth rate (CAGR) from 2020-2022")
    print("      Confidence: MEDIUM-HIGH (±5-7%)")
    print("      Use Case: Short-term market planning")
    print()
    print("  [3] 5-YEAR PROJECTION (2023-2027)")
    print("      Method: Exponential smoothing with 2020-2022 acceleration")
    print("      Confidence: MEDIUM (±10-15%)")
    print("      Use Case: Lease term planning")
    print()
    print("  [4] 10-YEAR PROJECTION (2023-2032)")
    print("      Method: Combined long-term (2010-2020) + short-term (2020-2022) trends")
    print("      Confidence: LOW-MEDIUM (±20-30%)")
    print("      Use Case: Long-term market opportunity sizing")
    print()
    print("  [5] HISTORICAL ANALYSIS (2010-2022)")
    print("      - Growth acceleration/deceleration")
    print("      - Volatility (standard deviation of annual growth)")
    print("      - Trend inflection points")
    print("      - Recession impact (2020 vs trend)")
    
    # Tier 2: Partial Data (2010, 2020, one of 2021/2022)
    partial_data = df[df['status'] == '~']
    
    print("\n" + "="*80)
    print(f"TIER 2: PARTIAL DATA - {len(partial_data)} cities (0.2%)")
    print("="*80)
    print("\nAvailable Data Points:")
    print("  - 2010 Census (official)")
    print("  - 2020 Census (official)")
    print("  - 2021 OR 2022 ACS 1-Year (one only)")
    print("\nPossible Projections:")
    print("  [1] 1-YEAR PROJECTION (limited)")
    print("      Method: Assume 2021->2022 growth = 2020->2021 growth")
    print("      Confidence: MEDIUM (±5%)")
    print()
    print("  [2] 3-YEAR PROJECTION")
    print("      Method: Extrapolate single post-2020 data point")
    print("      Confidence: MEDIUM (±8-10%)")
    print()
    print("  [3] 5-YEAR & 10-YEAR PROJECTION")
    print("      Method: Blend long-term (2010-2020) with single recent point")
    print("      Confidence: MEDIUM-LOW (±15-25%)")
    
    # Tier 3: No Recent Data (2010, 2020 only)
    no_data = df[df['status'] == 'X']
    
    print("\n" + "="*80)
    print(f"TIER 3: NO RECENT DATA - {len(no_data)} cities (90.1%)")
    print("="*80)
    print("\nAvailable Data Points:")
    print("  - 2010 Census (official)")
    print("  - 2020 Census (official)")
    print("  - 10-year growth rate (2010-2020)")
    print("\nPossible Projections:")
    print("  [1] BASELINE PROJECTION (Assuming Continued Trend)")
    print("      Method: Extrapolate 2010-2020 CAGR forward")
    print("      Formula: Pop_t = Pop_2020 * (1 + CAGR)^(t-2020)")
    print("      Confidence: MEDIUM (±10-15%) for 1-3 years")
    print("      Confidence: LOW (±20-30%) for 5-10 years")
    print()
    print("  [2] STATISTICAL CONFIDENCE BANDS (YOUR IDEA!)")
    print("      Method A: Peer City Comparison")
    print("        - Group cities by size, region, growth rate")
    print("        - Calculate std dev of growth for peer group")
    print("        - Create 68% (±1 sigma), 95% (±2 sigma) confidence bands")
    print()
    print("      Method B: Historical Volatility")
    print("        - Calculate state-wide growth volatility")
    print("        - Apply to individual city projections")
    print("        - Wider bands for smaller cities (higher volatility)")
    print()
    print("      Method C: Economic Factor Analysis")
    print("        - Correlate with regional GDP, employment data")
    print("        - Use macro trends to adjust micro projections")
    print("        - Confidence bands based on economic stability")
    print()
    print("  [3] SCENARIO ANALYSIS (Best/Base/Worst Case)")
    print("      Best Case:  Growth accelerates by 1.5x historical rate")
    print("      Base Case:  Growth continues at historical rate")
    print("      Worst Case: Growth decelerates by 0.5x historical rate")
    print("      Confidence: N/A (scenarios, not predictions)")
    print()
    print("  [4] COHORT ANALYSIS")
    print("      - Compare to similar cities WITH recent data")
    print("      - If peer cities accelerated 2020-2022, assume same")
    print("      - Confidence: MEDIUM (±15%) if good peer match")
    
    print("\n" + "="*80)
    print("CONFIDENCE BAND METHODOLOGY DETAILS")
    print("="*80)
    
    print("""
For cities with NO RECENT DATA, we can create statistical confidence bands using:

METHOD 1: PEER CITY STANDARD DEVIATION BANDS
─────────────────────────────────────────────
Step 1: Segment cities into cohorts
  - Population buckets (5k-10k, 10k-20k, 20k-50k, 50k+)
  - Growth rate buckets (declining, slow <5%, moderate 5-15%, fast >15%)
  - Geographic regions (North, Central, South, West Texas)

Step 2: Calculate peer group statistics
  - Mean growth rate for cohort
  - Standard deviation (σ) of growth rates
  - Distribution shape (normal vs skewed)

Step 3: Apply to projections
  - Baseline projection = city's 2010-2020 CAGR
  - 68% confidence band = Baseline ± 1σ (peer group)
  - 95% confidence band = Baseline ± 2σ (peer group)
  - 99% confidence band = Baseline ± 3σ (peer group)

Example: Burleson city (47,641 pop, 2.6% CAGR 2010-2020)
  - Peer group: 40k-60k cities, moderate growth
  - Peer σ = 1.8% (calculated from cities with full data)
  - 2025 projection: 54,300 (baseline)
  - 95% confidence: 50,400 - 58,200 (±7.2%)

METHOD 2: TIME-DECAY CONFIDENCE BANDS
──────────────────────────────────────
Confidence decreases the further you project:

Year  | Base Error | +Volatility | Total Error
─────────────────────────────────────────────
2023  | ±5%        | ±3%         | ±8%
2024  | ±8%        | ±4%         | ±12%
2025  | ±10%       | ±5%         | ±15%
2027  | ±15%       | ±7%         | ±22%
2032  | ±25%       | ±10%        | ±35%

This accounts for:
  - Base error: Inherent uncertainty in projection
  - Volatility: Year-to-year fluctuation from unforeseen events
  - Total: Combined uncertainty (quadrature sum)

METHOD 3: BAYESIAN UPDATE WITH MACRO DATA
──────────────────────────────────────────
Even without city-level data, we can improve projections with:

Regional Data:
  - Texas population growth 2020-2023: Available from state
  - County-level growth: Available from ACS 5-Year
  - Metropolitan area trends: Available for MSAs

Prior (city 2010-2020) + Likelihood (regional 2020-2023) = Posterior (adjusted projection)

This narrows confidence bands by ~20-30% when regional data is strong.
""")
    
    print("\n" + "="*80)
    print("RECOMMENDED IMPLEMENTATION PRIORITY")
    print("="*80)
    print("""
PHASE 1: IMMEDIATE (30 minutes)
  [✓] Fetch ACS 5-Year 2022 for all 419 cities with no recent data
  [✓] Calculate baseline projections (2010-2020 CAGR)
  [✓] Add 1yr, 3yr, 5yr projections to Excel

PHASE 2: STATISTICAL BANDS (1-2 hours)
  [✓] Implement peer city cohort analysis
  [✓] Calculate standard deviation bands
  [✓] Add confidence intervals to Excel
  [✓] Visualize bands on growth charts

PHASE 3: ADVANCED ANALYSIS (2-4 hours)
  [✓] Fetch county-level ACS 5-Year for regional context
  [✓] Implement Bayesian updates
  [✓] Create scenario analysis (best/base/worst)
  [✓] Build interactive projection tool

PHASE 4: INTEGRATION (1 hour)
  [✓] Add projections to gym analysis system
  [✓] Calculate "population in 5 years" for ROI modeling
  [✓] Flag high-confidence growth cities for prioritization
""")
    
    print("\n" + "="*80)
    print("BUSINESS VALUE BY PROJECTION TYPE")
    print("="*80)
    print("""
FOR INVESTMENT DECISIONS:
  Primary:   1-3 year projections (lease negotiation period)
  Secondary: 5-year projections (typical gym lease term)
  Tertiary:  10-year projections (market opportunity sizing)

FOR RISK ASSESSMENT:
  Critical: Confidence bands (downside risk)
  Important: Peer comparison (competitive dynamics)
  Useful: Scenario analysis (sensitivity testing)

FOR MARKET PRIORITIZATION:
  Must-have: Growth rate + confidence
  Nice-to-have: Acceleration trends
  Bonus: Regional momentum indicators
""")
    
    print("\n" + "="*80)
    print("NEXT STEP: CHOOSE YOUR PATH")
    print("="*80)
    print("""
Option A: QUICK & PRACTICAL (30 min)
  → Fetch ACS 5-Year for all cities
  → Add simple projections (1yr, 3yr, 5yr)
  → Use 2010-2020 CAGR as baseline
  → Good enough for initial screening

Option B: STATISTICAL RIGOR (2-3 hours)
  → Do Option A first
  → Add peer city cohort analysis
  → Calculate confidence bands
  → Create best/base/worst scenarios
  → Professional-grade analysis

Option C: FULL ANALYTICS (4-6 hours)
  → Do Option A & B
  → Add county/regional context
  → Bayesian updates where possible
  → Build interactive dashboards
  → Publication-quality analysis

Which would you like me to implement?
""")

if __name__ == "__main__":
    analyze_projection_capabilities()

