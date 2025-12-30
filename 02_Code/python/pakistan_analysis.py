#!/usr/bin/env python3
"""
Data Science Assignment: Economic Growth and Health Outcomes in Pakistan
Author: Data Science Student
Date: December 2024

This script analyzes the relationship between economic development and health outcomes
in Pakistan using World Bank data from 1960-2024.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.outliers_influence import variance_inflation_factor
import warnings
warnings.filterwarnings('ignore')

# Set style for plots
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

def load_and_clean_data():
    """Load and clean the World Bank Pakistan dataset"""
    print("Loading World Bank Pakistan dataset...")
    
    # Load the main dataset
    df = pd.read_csv('WorldBank_Pakistan/API_PAK_DS2_en_csv_v2_3451.csv', skiprows=4)
    
    # Transpose the data to have years as rows and indicators as columns
    df_transposed = df.set_index(['Country Name', 'Country Code', 'Indicator Name', 'Indicator Code']).T
    df_transposed.index = pd.to_numeric(df_transposed.index, errors='coerce')
    df_transposed = df_transposed.dropna()
    
    # Reset index to make years a column
    df_clean = df_transposed.reset_index()
    df_clean.rename(columns={'index': 'Year'}, inplace=True)
    
    # Flatten column names
    df_clean.columns = [col[3] if isinstance(col, tuple) else col for col in df_clean.columns]
    
    return df_clean

def select_variables(df):
    """Select relevant variables for the analysis"""
    
    # Key economic and health indicators
    variables = {
        'Year': 'Year',
        'GDP_per_capita': 'NY.GDP.PCAP.CD',  # GDP per capita (current US$)
        'Life_expectancy': 'SP.DYN.LE00.IN',  # Life expectancy at birth, total (years)
        'Health_expenditure': 'SH.XPD.CHEX.PP.CD',  # Current health expenditure per capita, PPP
        'Infant_mortality': 'SP.DYN.IMRT.IN',  # Mortality rate, infant (per 1,000 live births)
        'Urban_population': 'SP.URB.TOTL.IN.ZS',  # Urban population (% of total population)
        'Education_expenditure': 'SE.XPD.TOTL.GD.ZS',  # Government expenditure on education, total (% of GDP)
        'Physicians': 'SH.MED.PHYS.ZS',  # Physicians (per 1,000 people)
        'Population_growth': 'SP.POP.GROW'  # Population growth (annual %)
    }
    
    # Create analysis dataset
    analysis_df = pd.DataFrame()
    analysis_df['Year'] = df['Year']
    
    for var_name, indicator_code in variables.items():
        if var_name != 'Year' and indicator_code in df.columns:
            analysis_df[var_name] = pd.to_numeric(df[indicator_code], errors='coerce')
    
    # Filter for years with sufficient data (1990-2020)
    analysis_df = analysis_df[(analysis_df['Year'] >= 1990) & (analysis_df['Year'] <= 2020)]
    
    return analysis_df

def descriptive_statistics(df):
    """Generate descriptive statistics"""
    print("\n" + "="*60)
    print("DESCRIPTIVE STATISTICS")
    print("="*60)
    
    # Basic statistics
    desc_stats = df.describe()
    print("\nBasic Descriptive Statistics:")
    print(desc_stats.round(3))
    
    # Missing values
    print("\nMissing Values:")
    missing_vals = df.isnull().sum()
    print(missing_vals[missing_vals > 0])
    
    return desc_stats

def create_visualizations(df):
    """Create visualizations for the data"""
    print("\nCreating visualizations...")
    
    # Set up the plotting area
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Pakistan Economic and Health Indicators (1990-2020)', fontsize=16, fontweight='bold')
    
    # Plot 1: Life Expectancy over time
    axes[0,0].plot(df['Year'], df['Life_expectancy'], marker='o', linewidth=2, markersize=4)
    axes[0,0].set_title('Life Expectancy Trend')
    axes[0,0].set_xlabel('Year')
    axes[0,0].set_ylabel('Life Expectancy (years)')
    axes[0,0].grid(True, alpha=0.3)
    
    # Plot 2: GDP per capita over time
    axes[0,1].plot(df['Year'], df['GDP_per_capita'], marker='s', linewidth=2, markersize=4, color='green')
    axes[0,1].set_title('GDP per Capita Trend')
    axes[0,1].set_xlabel('Year')
    axes[0,1].set_ylabel('GDP per Capita (US$)')
    axes[0,1].grid(True, alpha=0.3)
    
    # Plot 3: Health Expenditure vs Life Expectancy
    valid_data = df.dropna(subset=['Health_expenditure', 'Life_expectancy'])
    if len(valid_data) > 0:
        axes[1,0].scatter(valid_data['Health_expenditure'], valid_data['Life_expectancy'], 
                         alpha=0.7, s=50)
        axes[1,0].set_title('Health Expenditure vs Life Expectancy')
        axes[1,0].set_xlabel('Health Expenditure per Capita (PPP)')
        axes[1,0].set_ylabel('Life Expectancy (years)')
        axes[1,0].grid(True, alpha=0.3)
    
    # Plot 4: Urban Population vs Life Expectancy
    valid_data2 = df.dropna(subset=['Urban_population', 'Life_expectancy'])
    if len(valid_data2) > 0:
        axes[1,1].scatter(valid_data2['Urban_population'], valid_data2['Life_expectancy'], 
                         alpha=0.7, s=50, color='red')
        axes[1,1].set_title('Urban Population vs Life Expectancy')
        axes[1,1].set_xlabel('Urban Population (%)')
        axes[1,1].set_ylabel('Life Expectancy (years)')
        axes[1,1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('pakistan_indicators_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()

def correlation_analysis(df):
    """Perform correlation analysis"""
    print("\n" + "="*60)
    print("CORRELATION ANALYSIS")
    print("="*60)
    
    # Select numeric columns only
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    numeric_cols = [col for col in numeric_cols if col != 'Year']
    
    # Calculate correlation matrix
    corr_matrix = df[numeric_cols].corr()
    print("\nCorrelation Matrix:")
    print(corr_matrix.round(3))
    
    # Create correlation heatmap
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, 
                square=True, fmt='.3f', cbar_kws={'shrink': 0.8})
    plt.title('Correlation Matrix of Economic and Health Indicators', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('correlation_matrix.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return corr_matrix

def regression_analysis(df):
    """Perform regression analysis"""
    print("\n" + "="*60)
    print("REGRESSION ANALYSIS")
    print("="*60)
    
    # Prepare data for regression (remove missing values)
    reg_data = df[['Life_expectancy', 'Health_expenditure', 'Urban_population', 'Physicians']].dropna()
    
    if len(reg_data) < 10:
        print("Insufficient data for regression analysis")
        return None
    
    # Define dependent and independent variables
    y = reg_data['Life_expectancy']
    X = reg_data[['Health_expenditure', 'Urban_population', 'Physicians']]
    
    # Add constant term
    X = sm.add_constant(X)
    
    # Fit the model
    model = sm.OLS(y, X).fit()
    
    print("\nRegression Results:")
    print(model.summary())
    
    # Check for multicollinearity (VIF)
    print("\n" + "-"*40)
    print("MULTICOLLINEARITY TEST (VIF)")
    print("-"*40)
    
    vif_data = pd.DataFrame()
    vif_data["Variable"] = X.columns[1:]  # Exclude constant
    vif_data["VIF"] = [variance_inflation_factor(X.values, i+1) for i in range(len(X.columns)-1)]
    print(vif_data)
    
    # Heteroscedasticity test
    print("\n" + "-"*40)
    print("HETEROSCEDASTICITY TEST")
    print("-"*40)
    
    bp_test = het_breuschpagan(model.resid, model.model.exog)
    print(f"Breusch-Pagan test statistic: {bp_test[0]:.4f}")
    print(f"p-value: {bp_test[1]:.4f}")
    
    if bp_test[1] < 0.05:
        print("Evidence of heteroscedasticity (p < 0.05)")
    else:
        print("No evidence of heteroscedasticity (p >= 0.05)")
    
    # Residual plots
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    # Residuals vs Fitted
    axes[0].scatter(model.fittedvalues, model.resid, alpha=0.7)
    axes[0].axhline(y=0, color='red', linestyle='--')
    axes[0].set_xlabel('Fitted Values')
    axes[0].set_ylabel('Residuals')
    axes[0].set_title('Residuals vs Fitted Values')
    axes[0].grid(True, alpha=0.3)
    
    # Q-Q plot
    stats.probplot(model.resid, dist="norm", plot=axes[1])
    axes[1].set_title('Q-Q Plot of Residuals')
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('regression_diagnostics.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return model

def main():
    """Main analysis function"""
    print("PAKISTAN ECONOMIC DEVELOPMENT AND HEALTH OUTCOMES ANALYSIS")
    print("="*70)
    
    # Load and prepare data
    df_raw = load_and_clean_data()
    df_analysis = select_variables(df_raw)
    
    print(f"\nDataset shape: {df_analysis.shape}")
    print(f"Time period: {df_analysis['Year'].min()} - {df_analysis['Year'].max()}")
    
    # Descriptive statistics
    desc_stats = descriptive_statistics(df_analysis)
    
    # Visualizations
    create_visualizations(df_analysis)
    
    # Correlation analysis
    corr_matrix = correlation_analysis(df_analysis)
    
    # Regression analysis
    model = regression_analysis(df_analysis)
    
    print("\n" + "="*70)
    print("ANALYSIS COMPLETE")
    print("="*70)
    print("\nFiles generated:")
    print("- pakistan_indicators_analysis.png")
    print("- correlation_matrix.png") 
    print("- regression_diagnostics.png")

if __name__ == "__main__":
    main()