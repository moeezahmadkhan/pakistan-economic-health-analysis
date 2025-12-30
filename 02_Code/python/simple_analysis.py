#!/usr/bin/env python3
"""
Simple Pakistan Economic and Health Analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

def load_data():
    """Load and examine the World Bank Pakistan dataset"""
    print("Loading World Bank Pakistan dataset...")
    
    # Load the main dataset
    df = pd.read_csv('WorldBank_Pakistan/API_PAK_DS2_en_csv_v2_3451.csv', skiprows=4)
    
    print(f"Dataset shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()[:10]}...")  # Show first 10 columns
    
    return df

def examine_data_structure(df):
    """Examine the structure of the data"""
    print("\n" + "="*50)
    print("DATA STRUCTURE EXAMINATION")
    print("="*50)
    
    print(f"Dataset shape: {df.shape}")
    print(f"\nColumn names:")
    for i, col in enumerate(df.columns):
        print(f"{i}: {col}")
        if i > 15:  # Show first 16 columns
            print("...")
            break
    
    print(f"\nFirst few rows:")
    print(df.head())
    
    print(f"\nSample indicators:")
    print(df['Indicator Name'].head(20).tolist())

def create_analysis_dataset(df):
    """Create a focused dataset for analysis"""
    print("\n" + "="*50)
    print("CREATING ANALYSIS DATASET")
    print("="*50)
    
    # Key indicators we want to analyze
    target_indicators = [
        'Life expectancy at birth, total (years)',
        'GDP per capita (current US$)',
        'Current health expenditure per capita, PPP (current international $)',
        'Urban population (% of total population)',
        'Physicians (per 1,000 people)',
        'Mortality rate, infant (per 1,000 live births)',
        'Population growth (annual %)'
    ]
    
    # Filter for these indicators
    analysis_data = df[df['Indicator Name'].isin(target_indicators)].copy()
    
    print(f"Found {len(analysis_data)} rows for target indicators")
    print("Available indicators:")
    for indicator in analysis_data['Indicator Name'].unique():
        print(f"- {indicator}")
    
    return analysis_data

def create_time_series_analysis(df):
    """Create time series analysis for key indicators"""
    print("\n" + "="*50)
    print("TIME SERIES ANALYSIS")
    print("="*50)
    
    # Get year columns (numeric columns)
    year_cols = [col for col in df.columns if col.isdigit() and int(col) >= 1990 and int(col) <= 2020]
    year_cols.sort()
    
    print(f"Analyzing years: {year_cols[:5]}...{year_cols[-5:]}")
    
    # Create a simplified dataset
    indicators_of_interest = [
        'Life expectancy at birth, total (years)',
        'GDP per capita (current US$)',
        'Urban population (% of total population)'
    ]
    
    # Filter data
    filtered_df = df[df['Indicator Name'].isin(indicators_of_interest)].copy()
    
    # Create time series plots
    fig, axes = plt.subplots(len(indicators_of_interest), 1, figsize=(12, 4*len(indicators_of_interest)))
    if len(indicators_of_interest) == 1:
        axes = [axes]
    
    for i, indicator in enumerate(indicators_of_interest):
        indicator_data = filtered_df[filtered_df['Indicator Name'] == indicator]
        
        if len(indicator_data) > 0:
            # Get the data row
            data_row = indicator_data.iloc[0]
            
            # Extract year data
            years = []
            values = []
            
            for year in year_cols:
                if year in data_row.index:
                    value = data_row[year]
                    if pd.notna(value) and value != '':
                        try:
                            years.append(int(year))
                            values.append(float(value))
                        except (ValueError, TypeError):
                            continue
            
            if len(years) > 0 and len(values) > 0:
                axes[i].plot(years, values, marker='o', linewidth=2, markersize=4)
                axes[i].set_title(f'{indicator}', fontsize=12, fontweight='bold')
                axes[i].set_xlabel('Year')
                axes[i].grid(True, alpha=0.3)
                
                # Print some statistics
                print(f"\n{indicator}:")
                print(f"  Data points: {len(values)}")
                print(f"  Range: {min(values):.2f} - {max(values):.2f}")
                if len(values) > 1:
                    print(f"  Average annual change: {(values[-1] - values[0]) / len(values):.2f}")
            else:
                axes[i].text(0.5, 0.5, 'No data available', ha='center', va='center', transform=axes[i].transAxes)
                axes[i].set_title(f'{indicator} - No Data', fontsize=12)
    
    plt.tight_layout()
    plt.savefig('pakistan_time_series.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_summary_statistics(df):
    """Create summary statistics for key indicators"""
    print("\n" + "="*50)
    print("SUMMARY STATISTICS")
    print("="*50)
    
    # Key indicators for summary
    key_indicators = [
        'Life expectancy at birth, total (years)',
        'GDP per capita (current US$)',
        'Urban population (% of total population)',
        'Mortality rate, infant (per 1,000 live births)'
    ]
    
    # Get recent years data (2010-2020)
    recent_years = [str(year) for year in range(2010, 2021)]
    
    summary_data = []
    
    for indicator in key_indicators:
        indicator_row = df[df['Indicator Name'] == indicator]
        
        if len(indicator_row) > 0:
            data_row = indicator_row.iloc[0]
            
            # Collect recent values
            recent_values = []
            for year in recent_years:
                if year in data_row.index:
                    value = data_row[year]
                    if pd.notna(value) and value != '':
                        try:
                            recent_values.append(float(value))
                        except (ValueError, TypeError):
                            continue
            
            if len(recent_values) > 0:
                summary_data.append({
                    'Indicator': indicator,
                    'Count': len(recent_values),
                    'Mean': np.mean(recent_values),
                    'Std': np.std(recent_values),
                    'Min': np.min(recent_values),
                    'Max': np.max(recent_values),
                    'Latest': recent_values[-1] if recent_values else None
                })
    
    # Create summary DataFrame
    summary_df = pd.DataFrame(summary_data)
    
    if len(summary_df) > 0:
        print("\nSummary Statistics (2010-2020):")
        print(summary_df.round(2))
        
        # Save to CSV
        summary_df.to_csv('pakistan_summary_statistics.csv', index=False)
        print("\nSummary statistics saved to 'pakistan_summary_statistics.csv'")
    else:
        print("No data available for summary statistics")

def main():
    """Main analysis function"""
    print("PAKISTAN ECONOMIC AND HEALTH INDICATORS ANALYSIS")
    print("="*60)
    
    # Load data
    df = load_data()
    
    # Examine structure
    examine_data_structure(df)
    
    # Create analysis dataset
    analysis_df = create_analysis_dataset(df)
    
    # Time series analysis
    create_time_series_analysis(df)
    
    # Summary statistics
    create_summary_statistics(df)
    
    print("\n" + "="*60)
    print("ANALYSIS COMPLETE")
    print("="*60)
    print("\nFiles generated:")
    print("- pakistan_time_series.png")
    print("- pakistan_summary_statistics.csv")

if __name__ == "__main__":
    main()