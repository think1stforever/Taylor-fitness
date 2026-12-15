#!/usr/bin/env python3
"""
Population Projections with Statistical Confidence Bands - Option B Implementation

Creates projections for 1, 3, 5, and 10 years with confidence intervals based on:
- Historical growth rates (2010-2020)
- Recent data (2021-2022 where available)
- Peer city cohort analysis for confidence bands
- Time-decay uncertainty modeling
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple, List
from dataclasses import dataclass
import json

@dataclass
class CityProjection:
    """Population projection for a single city."""
    city_name: str
    
    # Historical data
    pop_2010: float
    pop_2020: float
    pop_2021: float = None
    pop_2022: float = None
    
    # Historical growth rates
    cagr_10yr: float = None  # 2010-2020
    cagr_2yr: float = None   # 2020-2022 (if available)
    
    # Projections (baseline)
    pop_2024: float = None
    pop_2025: float = None
    pop_2027: float = None
    pop_2032: float = None
    
    # Confidence intervals (95% = +/- 2 sigma)
    pop_2024_ci_68_lower: float = None
    pop_2024_ci_68_upper: float = None
    pop_2024_ci_95_lower: float = None
    pop_2024_ci_95_upper: float = None
    
    pop_2027_ci_95_lower: float = None
    pop_2027_ci_95_upper: float = None
    
    pop_2032_ci_95_lower: float = None
    pop_2032_ci_95_upper: float = None
    
    # Scenarios
    pop_2027_best: float = None
    pop_2027_base: float = None
    pop_2027_worst: float = None
    
    # Metadata
    data_tier: str = None  # 'full', 'partial', 'historical_only'
    peer_cohort: str = None
    confidence_source: str = None

class PopulationProjector:
    """Generate population projections with statistical confidence bands."""
    
    def __init__(self, demographics_file: str = 'demographics_update_results.csv',
                 towns_file: str = 'texas_gym_analysis.xlsx'):
        """Initialize projector with data sources."""
        
        print("="*80)
        print("POPULATION PROJECTION SYSTEM - OPTION B")
        print("="*80)
        
        # Load demographics data (2021-2022 where available)
        print("\nLoading demographics data...")
        self.demographics_df = pd.read_csv(demographics_file)
        print(f"  Loaded {len(self.demographics_df)} cities with recent data")
        
        # Load towns data (filtered to 60mi+ from coast)
        print("\nLoading filtered towns data...")
        self.towns_df = pd.read_excel(towns_file, sheet_name='towns_summary')
        print(f"  Loaded {len(self.towns_df)} qualifying towns")
        
        # Merge data
        self.merged_df = self._merge_data()
        
        # Define peer cohorts
        self.cohorts = self._define_cohorts()
        
        # Calculate cohort statistics
        self.cohort_stats = self._calculate_cohort_stats()
    
    def _merge_data(self) -> pd.DataFrame:
        """Merge demographics and towns data."""
        print("\nMerging datasets...")
        
        # Create lookup dict from demographics
        demo_lookup = {}
        for _, row in self.demographics_df.iterrows():
            demo_lookup[row['town']] = row
        
        # Merge
        merged_data = []
        for _, town in self.towns_df.iterrows():
            town_name = town['town_name']
            demo = demo_lookup.get(town_name, {})
            
            merged_data.append({
                'town_name': town_name,
                'population': town.get('population', None),
                'population_2010': town.get('population_2010', None),
                'population_2020': town.get('population_2020', None),
                'population_2021': demo.get('pop_2021', None),
                'population_2022': demo.get('pop_2022', None),
                'growth_rate_10yr': town.get('growth_rate_10yr', None),
                'growth_rate_2021': demo.get('growth_2021', None),
                'growth_rate_2022': demo.get('growth_2022', None),
                'lat': town.get('lat', None),
                'lon': town.get('lon', None),
                'num_all_gyms': town.get('num_all_gyms', 0)
            })
        
        df = pd.DataFrame(merged_data)
        print(f"  Merged {len(df)} cities")
        
        # Classify data tier
        df['data_tier'] = df.apply(self._classify_tier, axis=1)
        
        tier_counts = df['data_tier'].value_counts()
        print(f"\n  Data tiers:")
        for tier, count in tier_counts.items():
            print(f"    {tier}: {count} cities")
        
        return df
    
    def _classify_tier(self, row) -> str:
        """Classify city into data tier based on available data."""
        has_2021 = pd.notna(row['population_2021'])
        has_2022 = pd.notna(row['population_2022'])
        has_2020 = pd.notna(row['population_2020'])
        has_2010 = pd.notna(row['population_2010'])
        
        if has_2021 and has_2022:
            return 'full'
        elif has_2021 or has_2022:
            return 'partial'
        elif has_2020 and has_2010:
            return 'historical_only'
        else:
            return 'insufficient'
    
    def _define_cohorts(self) -> Dict:
        """Define peer city cohorts for comparison."""
        print("\nDefining peer cohorts...")
        
        cohorts = {}
        
        for _, row in self.merged_df.iterrows():
            pop = row['population_2020'] if pd.notna(row['population_2020']) else row['population']
            if pd.isna(pop):
                continue
            
            growth_10yr = row['growth_rate_10yr'] if pd.notna(row['growth_rate_10yr']) else 0
            
            # Population size bucket
            if pop < 10000:
                size_bucket = '<10k'
            elif pop < 20000:
                size_bucket = '10k-20k'
            elif pop < 50000:
                size_bucket = '20k-50k'
            elif pop < 100000:
                size_bucket = '50k-100k'
            else:
                size_bucket = '100k+'
            
            # Growth rate bucket
            if growth_10yr < 0:
                growth_bucket = 'declining'
            elif growth_10yr < 5:
                growth_bucket = 'slow'
            elif growth_10yr < 15:
                growth_bucket = 'moderate'
            else:
                growth_bucket = 'fast'
            
            # Geographic region (simplified)
            lat = row['lat']
            if pd.notna(lat):
                if lat > 33:
                    region = 'north'
                elif lat > 30:
                    region = 'central'
                else:
                    region = 'south'
            else:
                region = 'unknown'
            
            cohort_key = f"{size_bucket}_{growth_bucket}_{region}"
            
            if cohort_key not in cohorts:
                cohorts[cohort_key] = []
            
            cohorts[cohort_key].append(row['town_name'])
        
        print(f"  Created {len(cohorts)} peer cohorts")
        return cohorts
    
    def _calculate_cohort_stats(self) -> Dict:
        """Calculate statistical properties for each cohort."""
        print("\nCalculating cohort statistics...")
        
        cohort_stats = {}
        
        # For cities with full data, calculate growth volatility
        full_data_cities = self.merged_df[self.merged_df['data_tier'] == 'full'].copy()
        
        if len(full_data_cities) > 0:
            # Calculate 2-year growth rates
            full_data_cities['growth_2020_2022'] = (
                (full_data_cities['population_2022'] - full_data_cities['population_2020']) / 
                full_data_cities['population_2020'] * 100
            )
        
        for cohort_name, city_names in self.cohorts.items():
            cohort_cities = self.merged_df[self.merged_df['town_name'].isin(city_names)]
            
            # Get growth rates for cohort
            growth_rates = cohort_cities['growth_rate_10yr'].dropna()
            
            if len(growth_rates) > 0:
                cohort_stats[cohort_name] = {
                    'count': len(city_names),
                    'mean_growth': growth_rates.mean(),
                    'std_growth': growth_rates.std() if len(growth_rates) > 1 else growth_rates.mean() * 0.3,
                    'min_growth': growth_rates.min(),
                    'max_growth': growth_rates.max()
                }
            else:
                # Default values if no growth data
                cohort_stats[cohort_name] = {
                    'count': len(city_names),
                    'mean_growth': 5.0,
                    'std_growth': 3.0,
                    'min_growth': 0.0,
                    'max_growth': 15.0
                }
        
        print(f"  Calculated statistics for {len(cohort_stats)} cohorts")
        return cohort_stats
    
    def _get_city_cohort(self, row) -> str:
        """Get cohort assignment for a city."""
        pop = row['population_2020'] if pd.notna(row['population_2020']) else row['population']
        if pd.isna(pop):
            return None
        
        growth_10yr = row['growth_rate_10yr'] if pd.notna(row['growth_rate_10yr']) else 0
        
        if pop < 10000:
            size_bucket = '<10k'
        elif pop < 20000:
            size_bucket = '10k-20k'
        elif pop < 50000:
            size_bucket = '20k-50k'
        elif pop < 100000:
            size_bucket = '50k-100k'
        else:
            size_bucket = '100k+'
        
        if growth_10yr < 0:
            growth_bucket = 'declining'
        elif growth_10yr < 5:
            growth_bucket = 'slow'
        elif growth_10yr < 15:
            growth_bucket = 'moderate'
        else:
            growth_bucket = 'fast'
        
        lat = row['lat']
        if pd.notna(lat):
            if lat > 33:
                region = 'north'
            elif lat > 30:
                region = 'central'
            else:
                region = 'south'
        else:
            region = 'unknown'
        
        return f"{size_bucket}_{growth_bucket}_{region}"
    
    def project_city(self, row) -> CityProjection:
        """Create projection for a single city."""
        
        projection = CityProjection(
            city_name=row['town_name'],
            pop_2010=row['population_2010'],
            pop_2020=row['population_2020'],
            pop_2021=row['population_2021'],
            pop_2022=row['population_2022'],
            data_tier=row['data_tier']
        )
        
        # Calculate CAGRs
        if pd.notna(row['population_2010']) and pd.notna(row['population_2020']):
            projection.cagr_10yr = ((row['population_2020'] / row['population_2010']) ** (1/10) - 1) * 100
        
        if pd.notna(row['population_2020']) and pd.notna(row['population_2022']):
            projection.cagr_2yr = ((row['population_2022'] / row['population_2020']) ** (1/2) - 1) * 100
        
        # Get cohort
        cohort = self._get_city_cohort(row)
        projection.peer_cohort = cohort
        
        # Get cohort stats for confidence bands
        cohort_std = 5.0  # Default
        if cohort and cohort in self.cohort_stats:
            cohort_std = self.cohort_stats[cohort]['std_growth']
        
        # Choose projection method based on data tier
        if projection.data_tier == 'full':
            # Use 2-year CAGR (2020-2022) for short-term, blend for long-term
            base_rate = (projection.cagr_2yr / 100) if projection.cagr_2yr else 0.05
            projection.confidence_source = 'recent_trend_2020_2022'
        elif projection.data_tier == 'partial':
            # Use available single year
            if pd.notna(row['population_2022']):
                one_year_growth = (row['population_2022'] / row['population_2020'] - 1)
                base_rate = one_year_growth
            elif pd.notna(row['population_2021']):
                one_year_growth = (row['population_2021'] / row['population_2020'] - 1)
                base_rate = one_year_growth
            else:
                base_rate = projection.cagr_10yr / 100 if projection.cagr_10yr else 0.05
            projection.confidence_source = 'partial_recent_data'
        else:
            # Use 10-year CAGR
            base_rate = projection.cagr_10yr / 100 if projection.cagr_10yr else 0.05
            projection.confidence_source = 'historical_trend_2010_2020'
        
        # Project populations
        base_pop = row['population_2022'] if pd.notna(row['population_2022']) else row['population_2020']
        years_from_base = 2024 - (2022 if pd.notna(row['population_2022']) else 2020)
        
        projection.pop_2024 = base_pop * ((1 + base_rate) ** years_from_base)
        projection.pop_2025 = base_pop * ((1 + base_rate) ** (years_from_base + 1))
        projection.pop_2027 = base_pop * ((1 + base_rate) ** (years_from_base + 3))
        projection.pop_2032 = base_pop * ((1 + base_rate) ** (years_from_base + 8))
        
        # Calculate confidence intervals using time-decay model
        # Error grows with time: base_error + volatility * sqrt(years)
        
        # 1-year (2024) - HIGH confidence
        error_1yr_pct = 3 + cohort_std * 0.5  # Base 3% + half cohort std
        projection.pop_2024_ci_68_lower = projection.pop_2024 * (1 - error_1yr_pct/100)
        projection.pop_2024_ci_68_upper = projection.pop_2024 * (1 + error_1yr_pct/100)
        projection.pop_2024_ci_95_lower = projection.pop_2024 * (1 - 2*error_1yr_pct/100)
        projection.pop_2024_ci_95_upper = projection.pop_2024 * (1 + 2*error_1yr_pct/100)
        
        # 5-year (2027) - MEDIUM confidence
        error_5yr_pct = 10 + cohort_std * 0.8
        projection.pop_2027_ci_95_lower = projection.pop_2027 * (1 - 2*error_5yr_pct/100)
        projection.pop_2027_ci_95_upper = projection.pop_2027 * (1 + 2*error_5yr_pct/100)
        
        # 10-year (2032) - LOW confidence
        error_10yr_pct = 20 + cohort_std * 1.2
        projection.pop_2032_ci_95_lower = projection.pop_2032 * (1 - 2*error_10yr_pct/100)
        projection.pop_2032_ci_95_upper = projection.pop_2032 * (1 + 2*error_10yr_pct/100)
        
        # Scenarios for 5-year projection
        projection.pop_2027_best = base_pop * ((1 + base_rate * 1.5) ** (years_from_base + 3))
        projection.pop_2027_base = projection.pop_2027
        projection.pop_2027_worst = base_pop * ((1 + base_rate * 0.5) ** (years_from_base + 3))
        
        return projection
    
    def generate_all_projections(self) -> List[CityProjection]:
        """Generate projections for all cities."""
        print("\n" + "="*80)
        print("GENERATING PROJECTIONS")
        print("="*80)
        
        projections = []
        
        for idx, row in self.merged_df.iterrows():
            if row['data_tier'] == 'insufficient':
                continue
            
            projection = self.project_city(row)
            projections.append(projection)
            
            if (idx + 1) % 50 == 0:
                print(f"  Processed {idx + 1}/{len(self.merged_df)} cities...")
        
        print(f"\n  Complete! Generated {len(projections)} city projections")
        return projections
    
    def export_to_excel(self, projections: List[CityProjection], output_file: str):
        """Export projections to Excel."""
        print("\n" + "="*80)
        print("EXPORTING TO EXCEL")
        print("="*80)
        
        # Convert projections to DataFrame
        data = []
        for proj in projections:
            data.append({
                'city_name': proj.city_name,
                'data_tier': proj.data_tier,
                'peer_cohort': proj.peer_cohort,
                'confidence_source': proj.confidence_source,
                
                # Historical
                'population_2010': proj.pop_2010,
                'population_2020': proj.pop_2020,
                'population_2021': proj.pop_2021,
                'population_2022': proj.pop_2022,
                'cagr_10yr_pct': proj.cagr_10yr,
                'cagr_2yr_pct': proj.cagr_2yr,
                
                # Projections
                'pop_2024_projected': proj.pop_2024,
                'pop_2025_projected': proj.pop_2025,
                'pop_2027_projected': proj.pop_2027,
                'pop_2032_projected': proj.pop_2032,
                
                # 2024 Confidence Intervals
                'pop_2024_ci68_lower': proj.pop_2024_ci_68_lower,
                'pop_2024_ci68_upper': proj.pop_2024_ci_68_upper,
                'pop_2024_ci95_lower': proj.pop_2024_ci_95_lower,
                'pop_2024_ci95_upper': proj.pop_2024_ci_95_upper,
                
                # 2027 Confidence Intervals (95% only)
                'pop_2027_ci95_lower': proj.pop_2027_ci_95_lower,
                'pop_2027_ci95_upper': proj.pop_2027_ci_95_upper,
                
                # 2032 Confidence Intervals (95% only)
                'pop_2032_ci95_lower': proj.pop_2032_ci_95_lower,
                'pop_2032_ci95_upper': proj.pop_2032_ci_95_upper,
                
                # Scenarios (2027)
                'pop_2027_best_case': proj.pop_2027_best,
                'pop_2027_base_case': proj.pop_2027_base,
                'pop_2027_worst_case': proj.pop_2027_worst
            })
        
        df = pd.DataFrame(data)
        
        # Merge with original towns data
        merged_df = self.towns_df.merge(df, left_on='town_name', right_on='city_name', how='left')
        
        # Save
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            merged_df.to_excel(writer, sheet_name='towns_with_projections', index=False)
            
            # Also save just projections
            df.to_excel(writer, sheet_name='projections_only', index=False)
            
            # Cohort summary
            cohort_summary = []
            for cohort_name, stats in self.cohort_stats.items():
                cohort_summary.append({
                    'cohort': cohort_name,
                    'city_count': stats['count'],
                    'mean_growth_pct': stats['mean_growth'],
                    'std_growth_pct': stats['std_growth'],
                    'min_growth_pct': stats['min_growth'],
                    'max_growth_pct': stats['max_growth']
                })
            pd.DataFrame(cohort_summary).to_excel(writer, sheet_name='cohort_statistics', index=False)
        
        print(f"\n  Saved to: {output_file}")
        print(f"    - towns_with_projections: {len(merged_df)} cities")
        print(f"    - projections_only: {len(df)} projections")
        print(f"    - cohort_statistics: {len(cohort_summary)} cohorts")

def main():
    # Initialize projector
    projector = PopulationProjector()
    
    # Generate projections
    projections = projector.generate_all_projections()
    
    # Export
    projector.export_to_excel(projections, 'texas_gym_analysis_with_projections.xlsx')
    
    print("\n" + "="*80)
    print("PROJECTION SUMMARY")
    print("="*80)
    
    # Summary statistics
    tier_counts = {}
    for proj in projections:
        tier = proj.data_tier
        tier_counts[tier] = tier_counts.get(tier, 0) + 1
    
    print(f"\nProjections by data tier:")
    for tier, count in sorted(tier_counts.items()):
        print(f"  {tier}: {count} cities")
    
    # Show sample projections
    print("\n" + "="*80)
    print("SAMPLE PROJECTIONS (Top 5 Fastest Growing)")
    print("="*80)
    
    # Sort by 5-year growth
    projections_sorted = sorted(projections, 
                               key=lambda p: (p.pop_2027 / p.pop_2020 - 1) if p.pop_2020 and p.pop_2027 else 0,
                               reverse=True)
    
    print(f"\n{'City':<30s} {'2020':>10s} {'2027 (Proj)':>12s} {'Growth':>8s} {'Data Tier':<15s}")
    print("-"*80)
    
    for proj in projections_sorted[:5]:
        if proj.pop_2020 and proj.pop_2027:
            growth = (proj.pop_2027 / proj.pop_2020 - 1) * 100
            print(f"{proj.city_name[:28]:<30s} {int(proj.pop_2020):>10,} {int(proj.pop_2027):>12,} {growth:>7.1f}% {proj.data_tier:<15s}")
    
    print("\n" + "="*80)
    print("COMPLETE!")
    print("="*80)
    print("\nOutput file: texas_gym_analysis_with_projections.xlsx")
    print("\nThis file includes:")
    print("  - All original town data")
    print("  - Population projections (2024, 2025, 2027, 2032)")
    print("  - Confidence intervals (68%, 95%)")
    print("  - Best/Base/Worst scenarios")
    print("  - Peer cohort assignments")
    print("  - Statistical metadata")

if __name__ == "__main__":
    main()

