#!/usr/bin/env python3
"""
Visualization script for Texas Gym Investment Analysis results
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


def load_results():
    """Load the analysis results from Excel file."""
    try:
        # Load towns data
        towns_df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
        
        # Load gyms data
        gyms_df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')
        
        return towns_df, gyms_df
    except Exception as e:
        print(f"Error loading results: {e}")
        return None, None


def create_summary_charts(towns_df):
    """Create summary visualization charts."""
    # Set up the plotting style
    plt.style.use('default')
    sns.set_palette("husl")
    
    # Create figure with subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Texas Gym Investment Analysis - Summary', fontsize=16, fontweight='bold')
    
    # 1. Gym count by town
    ax1 = axes[0, 0]
    towns_df_sorted = towns_df.sort_values('num_all_gyms', ascending=True)
    bars = ax1.barh(towns_df_sorted['town_name'], towns_df_sorted['num_all_gyms'])
    ax1.set_xlabel('Number of Gyms')
    ax1.set_title('Gyms Found by Town')
    ax1.grid(axis='x', alpha=0.3)
    
    # Color bars based on competition level
    for i, (bar, bucket) in enumerate(zip(bars, towns_df_sorted['gym_bucket'])):
        if bucket == '0-1':
            bar.set_color('green')  # Low competition
        elif bucket == '2-3':
            bar.set_color('orange')  # Moderate competition
        else:
            bar.set_color('red')  # High competition
    
    # 2. Population vs gym count scatter
    ax2 = axes[0, 1]
    scatter = ax2.scatter(towns_df['population'], towns_df['num_all_gyms'], 
                         s=100, alpha=0.7, c=range(len(towns_df)), cmap='viridis')
    ax2.set_xlabel('Population')
    ax2.set_ylabel('Number of Gyms')
    ax2.set_title('Population vs Gym Count')
    ax2.grid(True, alpha=0.3)
    
    # Add town labels
    for i, town in enumerate(towns_df['town_name']):
        ax2.annotate(town, (towns_df.iloc[i]['population'], towns_df.iloc[i]['num_all_gyms']),
                    xytext=(5, 5), textcoords='offset points', fontsize=8)
    
    # 3. Distance to coast vs gym count
    ax3 = axes[1, 0]
    scatter2 = ax3.scatter(towns_df['drive_minutes_to_coast'], towns_df['num_all_gyms'],
                          s=100, alpha=0.7, c=range(len(towns_df)), cmap='plasma')
    ax3.set_xlabel('Drive Time to Coast (minutes)')
    ax3.set_ylabel('Number of Gyms')
    ax3.set_title('Distance from Coast vs Gym Count')
    ax3.grid(True, alpha=0.3)
    
    # Add town labels
    for i, town in enumerate(towns_df['town_name']):
        ax3.annotate(town, (towns_df.iloc[i]['drive_minutes_to_coast'], towns_df.iloc[i]['num_all_gyms']),
                    xytext=(5, 5), textcoords='offset points', fontsize=8)
    
    # 4. Competition level distribution
    ax4 = axes[1, 1]
    bucket_counts = towns_df['gym_bucket'].value_counts()
    colors = ['green' if x == '0-1' else 'orange' if x == '2-3' else 'red' for x in bucket_counts.index]
    wedges, texts, autotexts = ax4.pie(bucket_counts.values, labels=bucket_counts.index, 
                                      autopct='%1.0f%%', colors=colors, startangle=90)
    ax4.set_title('Competition Level Distribution')
    
    # Add legend
    legend_labels = ['Low Competition (0-1)', 'Moderate Competition (2-3)', 'High Competition (6+)']
    ax4.legend(wedges, legend_labels, loc="center left", bbox_to_anchor=(1, 0, 0.5, 1))
    
    plt.tight_layout()
    plt.savefig('gym_analysis_summary.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("Summary chart saved as 'gym_analysis_summary.png'")


def create_investment_recommendations(towns_df):
    """Create investment recommendation chart."""
    # Categorize towns by investment potential
    def get_investment_tier(row):
        if row['gym_bucket'] == '0-1':
            return 'High Potential'
        elif row['gym_bucket'] == '2-3':
            return 'Moderate Potential'
        else:
            return 'High Competition'
    
    towns_df['investment_tier'] = towns_df.apply(get_investment_tier, axis=1)
    
    # Create the chart
    plt.figure(figsize=(12, 8))
    
    # Color mapping
    color_map = {'High Potential': 'green', 'Moderate Potential': 'orange', 'High Competition': 'red'}
    colors = [color_map[tier] for tier in towns_df['investment_tier']]
    
    # Create scatter plot
    scatter = plt.scatter(towns_df['population'], towns_df['num_all_gyms'], 
                         s=200, c=colors, alpha=0.7, edgecolors='black', linewidth=1)
    
    # Add town labels
    for i, town in enumerate(towns_df['town_name']):
        plt.annotate(town, (towns_df.iloc[i]['population'], towns_df.iloc[i]['num_all_gyms']),
                    xytext=(10, 10), textcoords='offset points', fontsize=10, fontweight='bold')
    
    plt.xlabel('Population', fontsize=12)
    plt.ylabel('Number of Gyms', fontsize=12)
    plt.title('Gym Investment Potential by Town', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    
    # Add legend
    legend_elements = [plt.scatter([], [], c=color, s=100, label=tier, alpha=0.7) 
                      for tier, color in color_map.items()]
    plt.legend(handles=legend_elements, loc='upper left')
    
    # Add text box with recommendations
    recommendation_text = """
    Investment Recommendations:
    
    HIGH POTENTIAL (Green):
    • El Paso, Arlington, Plano
    • Low competition, good opportunity
    
    MODERATE POTENTIAL (Orange):
    • Lubbock
    • Some competition, evaluate carefully
    
    HIGH COMPETITION (Red):
    • Austin, Dallas, San Antonio, etc.
    • Saturated market, not recommended
    """
    
    plt.text(0.02, 0.98, recommendation_text, transform=plt.gca().transAxes, 
             fontsize=9, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    plt.tight_layout()
    plt.savefig('investment_recommendations.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("Investment recommendations chart saved as 'investment_recommendations.png'")


def print_summary_table(towns_df):
    """Print a formatted summary table."""
    print("\n" + "="*80)
    print("TEXAS GYM INVESTMENT ANALYSIS - SUMMARY TABLE")
    print("="*80)
    
    # Sort by investment potential
    def get_sort_key(row):
        if row['gym_bucket'] == '0-1':
            return (0, -row['population'])  # High potential, then by population
        elif row['gym_bucket'] == '2-3':
            return (1, -row['population'])  # Moderate potential
        else:
            return (2, -row['population'])  # High competition
    
    towns_df['sort_key'] = towns_df.apply(get_sort_key, axis=1)
    towns_sorted = towns_df.sort_values('sort_key')
    
    print(f"{'Town':<15} {'Population':<12} {'Gyms':<6} {'Bucket':<8} {'Coast (min)':<12} {'Recommendation'}")
    print("-"*80)
    
    for _, row in towns_sorted.iterrows():
        if row['gym_bucket'] == '0-1':
            rec = "HIGH POTENTIAL"
        elif row['gym_bucket'] == '2-3':
            rec = "MODERATE"
        else:
            rec = "HIGH COMPETITION"
        
        print(f"{row['town_name']:<15} {row['population']:<12,} {row['num_all_gyms']:<6} "
              f"{row['gym_bucket']:<8} {row['drive_minutes_to_coast']:<12} {rec}")


def main():
    """Main visualization function."""
    print("Texas Gym Investment Analysis - Visualization")
    print("="*50)
    
    # Load results
    towns_df, gyms_df = load_results()
    
    if towns_df is None:
        print("Error: Could not load results. Make sure 'texas_gym_analysis.xlsx' exists.")
        return
    
    print(f"Loaded data for {len(towns_df)} towns and {len(gyms_df)} gyms")
    
    # Create visualizations
    print("\nCreating summary charts...")
    create_summary_charts(towns_df)
    
    print("\nCreating investment recommendations...")
    create_investment_recommendations(towns_df)
    
    # Print summary table
    print_summary_table(towns_df)
    
    print(f"\nVisualization complete! Check the generated PNG files.")
    print(f"Total towns analyzed: {len(towns_df)}")
    print(f"Total gyms found: {len(gyms_df)}")


if __name__ == "__main__":
    main()
