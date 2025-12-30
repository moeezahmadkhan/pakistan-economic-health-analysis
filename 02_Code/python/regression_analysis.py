#!/usr/bin/env python3
"""
Regression Analysis: Economic Development and Health Outcomes in Pakistan
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.outliers_influence import variance_inflation_factor
import warnings
warnings.filterwarnings('ignore')

def load_and_prepare_data():
    """Load and prepare data for regression analysis"""
    print("Loading and preparing data for regression analysis...")
    
    # Load the dataset
    df = pd.read_csv('WorldBank_Pakistan/API_PAK_DS2_en_csv_v2_3451.csv', skiprows=4)
    
    # Define the indicators we need
    indicators = {
        'Life_expectancy': 'Life expectancy at birth, total (years)',
        'GDP_per_capita': 'GDP per capita (current US$)',
        'Health_expenditure': 'Current health expenditure per capita, PPP (current international $)',
        'Urban_population': 'Urban population (% of total population)',
        'Physicians': 'Physicians (per 1,000 people)',
        'Infant_mortality': 'Mortality rate, infant (per 1,000 live births)',
        'Population_growth': 'Population growth (annual %)'
    }
    
    # Create analysis dataset
    analysis_data = {}
    
    # Get year columns (1990-2020)
    year_cols = [str(year) for year in range(1990, 2021)]
    
    for var_name, indicator_name in indicators.items():
        indicator_row = df[df['Indicator Name'] == indicator_name]
        
        if len(indicator_row) > 0:
            data_row = indicator_row.iloc[0]
            
            # Extract time series data
            time_series = []
            years = []
            
            for year in year_cols:
                if year in data_row.index:
                    value = data_row[year]
                    if pd.notna(value) and value != '':
                        try:
                            time_series.append(float(value))
                            years.append(int(year))
                        except (ValueError, TypeError):
                            time_series.append(np.nan)
                            years.append(int(year))
                    else:
                        time_series.append(np.nan)
                        years.append(int(year))
            
            analysis_data[var_name] = time_series
    
    # Create DataFrame
    analysis_df = pd.DataFrame(analysis_data)
    analysis_df['Year'] = years
    
    # Reorder columns
    cols = ['Year'] + [col for col in analysis_df.columns if col != 'Year']
    analysis_df = analysis_df[cols]
    
    print(f"Dataset created with shape: {analysis_df.shape}")
    print(f"Time period: {analysis_df['Year'].min()} - {analysis_df['Year'].max()}")
    
    return analysis_df

def descriptive_analysis(df):
    """Perform descriptive analysis"""
    print("\n" + "="*60)
    print("DESCRIPTIVE ANALYSIS")
    print("="*60)
    
    # Basic statistics
    desc_stats = df.describe()
    print("\nDescriptive Statistics:")
    print(desc_stats.round(3))
    
    # Missing values
    print("\nMissing Values:")
    missing_vals = df.isnull().sum()
    print(missing_vals)
    
    # Data availability by variable
    print("\nData Availability (non-missing values):")
    for col in df.columns:
        if col != 'Year':
            non_missing = df[col].notna().sum()
            print(f"{col}: {non_missing}/{len(df)} ({non_missing/len(df)*100:.1f}%)")
    
    return desc_stats

def create_correlation_analysis(df):
    """Create correlation analysis"""
    print("\n" + "="*60)
    print("CORRELATION ANALYSIS")
    print("="*60)
    
    # Select numeric columns (exclude Year)
    numeric_cols = [col for col in df.columns if col != 'Year']
    
    # Calculate correlation matrix
    corr_matrix = df[numeric_cols].corr()
    print("\nCorrelation Matrix:")
    print(corr_matrix.round(3))
    
    # Create correlation heatmap
    plt.figure(figsize=(10, 8))
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='RdBu_r', center=0, 
                square=True, fmt='.3f', cbar_kws={'shrink': 0.8})
    plt.title('Correlation Matrix: Pakistan Economic and Health Indicators', 
              fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('correlation_heatmap.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return corr_matrix

def regression_analysis(df):
    """Perform regression analysis"""
    print("\n" + "="*60)
    print("REGRESSION ANALYSIS")
    print("="*60)
    
    # Prepare data for regression
    # Use Life_expectancy as dependent variable
    # Independent variables: Health_expenditure, Urban_population, GDP_per_capita
    
    # Create regression dataset with complete cases
    reg_vars = ['Life_expectancy', 'Health_expenditure', 'Urban_population', 'GDP_per_capita']
    reg_data = df[reg_vars].dropna()
    
    print(f"Regression dataset shape: {reg_data.shape}")
    
    if len(reg_data) < 10:
        print("Insufficient data for regression analysis")
        return None
    
    # Define variables
    y = reg_data['Life_expectancy']
    X = reg_data[['Health_expenditure', 'Urban_population', 'GDP_per_capita']]
    
    # Add constant
    X = sm.add_constant(X)
    
    # Fit the model
    model = sm.OLS(y, X).fit()
    
    print("\n" + "-"*50)
    print("REGRESSION RESULTS")
    print("-"*50)
    print(model.summary())
    
    # Model diagnostics
    print("\n" + "-"*50)
    print("MODEL DIAGNOSTICS")
    print("-"*50)
    
    # VIF test for multicollinearity
    print("\nVariance Inflation Factor (VIF):")
    vif_data = pd.DataFrame()
    vif_data["Variable"] = X.columns[1:]  # Exclude constant
    vif_data["VIF"] = [variance_inflation_factor(X.values, i+1) for i in range(len(X.columns)-1)]
    print(vif_data)
    
    # Interpretation of VIF
    print("\nVIF Interpretation:")
    for _, row in vif_data.iterrows():
        if row['VIF'] > 10:
            print(f"- {row['Variable']}: High multicollinearity (VIF = {row['VIF']:.2f})")
        elif row['VIF'] > 5:
            print(f"- {row['Variable']}: Moderate multicollinearity (VIF = {row['VIF']:.2f})")
        else:
            print(f"- {row['Variable']}: Low multicollinearity (VIF = {row['VIF']:.2f})")
    
    # Heteroscedasticity test
    print("\nBreusch-Pagan Test for Heteroscedasticity:")
    bp_test = het_breuschpagan(model.resid, model.model.exog)
    print(f"Test statistic: {bp_test[0]:.4f}")
    print(f"p-value: {bp_test[1]:.4f}")
    
    if bp_test[1] < 0.05:
        print("Result: Evidence of heteroscedasticity (p < 0.05)")
    else:
        print("Result: No evidence of heteroscedasticity (p >= 0.05)")
    
    # Create diagnostic plots
    create_diagnostic_plots(model)
    
    return model, reg_data

def create_diagnostic_plots(model):
    """Create diagnostic plots for regression model"""
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    fig.suptitle('Regression Diagnostic Plots', fontsize=16, fontweight='bold')
    
    # 1. Residuals vs Fitted
    axes[0,0].scatter(model.fittedvalues, model.resid, alpha=0.7)
    axes[0,0].axhline(y=0, color='red', linestyle='--')
    axes[0,0].set_xlabel('Fitted Values')
    axes[0,0].set_ylabel('Residuals')
    axes[0,0].set_title('Residuals vs Fitted Values')
    axes[0,0].grid(True, alpha=0.3)
    
    # 2. Q-Q plot
    stats.probplot(model.resid, dist="norm", plot=axes[0,1])
    axes[0,1].set_title('Q-Q Plot of Residuals')
    axes[0,1].grid(True, alpha=0.3)
    
    # 3. Scale-Location plot
    standardized_resid = model.resid / np.sqrt(np.var(model.resid))
    axes[1,0].scatter(model.fittedvalues, np.sqrt(np.abs(standardized_resid)), alpha=0.7)
    axes[1,0].set_xlabel('Fitted Values')
    axes[1,0].set_ylabel('√|Standardized Residuals|')
    axes[1,0].set_title('Scale-Location Plot')
    axes[1,0].grid(True, alpha=0.3)
    
    # 4. Histogram of residuals
    axes[1,1].hist(model.resid, bins=10, alpha=0.7, edgecolor='black')
    axes[1,1].set_xlabel('Residuals')
    axes[1,1].set_ylabel('Frequency')
    axes[1,1].set_title('Distribution of Residuals')
    axes[1,1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('regression_diagnostics.png', dpi=300, bbox_inches='tight')
    plt.show()

def alternative_regression_models(df):
    """Try alternative regression models"""
    print("\n" + "="*60)
    print("ALTERNATIVE REGRESSION MODELS")
    print("="*60)
    
    # Model 1: Simple regression with Urban_population only
    reg_data1 = df[['Life_expectancy', 'Urban_population']].dropna()
    
    if len(reg_data1) >= 10:
        print("\nModel 1: Life Expectancy ~ Urban Population")
        print("-" * 45)
        
        y1 = reg_data1['Life_expectancy']
        X1 = sm.add_constant(reg_data1['Urban_population'])
        
        model1 = sm.OLS(y1, X1).fit()
        print(f"R-squared: {model1.rsquared:.4f}")
        print(f"Adj. R-squared: {model1.rsquared_adj:.4f}")
        print(f"F-statistic: {model1.fvalue:.4f} (p-value: {model1.f_pvalue:.4f})")
        
        print("\nCoefficients:")
        for i, coef in enumerate(model1.params):
            var_name = "Constant" if i == 0 else "Urban_population"
            print(f"{var_name}: {coef:.4f} (p-value: {model1.pvalues[i]:.4f})")
    
    # Model 2: Simple regression with GDP per capita
    reg_data2 = df[['Life_expectancy', 'GDP_per_capita']].dropna()
    
    if len(reg_data2) >= 10:
        print("\nModel 2: Life Expectancy ~ GDP per Capita")
        print("-" * 42)
        
        y2 = reg_data2['Life_expectancy']
        X2 = sm.add_constant(reg_data2['GDP_per_capita'])
        
        model2 = sm.OLS(y2, X2).fit()
        print(f"R-squared: {model2.rsquared:.4f}")
        print(f"Adj. R-squared: {model2.rsquared_adj:.4f}")
        print(f"F-statistic: {model2.fvalue:.4f} (p-value: {model2.f_pvalue:.4f})")
        
        print("\nCoefficients:")
        for i, coef in enumerate(model2.params):
            var_name = "Constant" if i == 0 else "GDP_per_capita"
            print(f"{var_name}: {coef:.6f} (p-value: {model2.pvalues[i]:.4f})")

def create_scatter_plots(df):
    """Create scatter plots for key relationships"""
    print("\nCreating scatter plots...")
    
    # Key relationships to plot
    relationships = [
        ('GDP_per_capita', 'Life_expectancy', 'GDP per Capita vs Life Expectancy'),
        ('Urban_population', 'Life_expectancy', 'Urban Population vs Life Expectancy'),
        ('Health_expenditure', 'Life_expectancy', 'Health Expenditure vs Life Expectancy')
    ]
    
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    fig.suptitle('Key Economic-Health Relationships in Pakistan', fontsize=16, fontweight='bold')
    
    for i, (x_var, y_var, title) in enumerate(relationships):
        # Get data without missing values
        plot_data = df[[x_var, y_var]].dropna()
        
        if len(plot_data) > 0:
            axes[i].scatter(plot_data[x_var], plot_data[y_var], alpha=0.7, s=50)
            
            # Add trend line
            if len(plot_data) > 1:
                z = np.polyfit(plot_data[x_var], plot_data[y_var], 1)
                p = np.poly1d(z)
                axes[i].plot(plot_data[x_var], p(plot_data[x_var]), "r--", alpha=0.8)
                
                # Calculate correlation
                corr = plot_data[x_var].corr(plot_data[y_var])
                axes[i].text(0.05, 0.95, f'r = {corr:.3f}', transform=axes[i].transAxes,
                           bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
            
            axes[i].set_xlabel(x_var.replace('_', ' ').title())
            axes[i].set_ylabel(y_var.replace('_', ' ').title())
            axes[i].set_title(title)
            axes[i].grid(True, alpha=0.3)
        else:
            axes[i].text(0.5, 0.5, 'No data available', ha='center', va='center', 
                        transform=axes[i].transAxes)
            axes[i].set_title(f'{title} - No Data')
    
    plt.tight_layout()
    plt.savefig('scatter_plots.png', dpi=300, bbox_inches='tight')
    plt.show()

def main():
    """Main analysis function"""
    print("PAKISTAN ECONOMIC DEVELOPMENT AND HEALTH OUTCOMES")
    print("ECONOMETRIC ANALYSIS")
    print("="*70)
    
    # Load and prepare data
    df = load_and_prepare_data()
    
    # Descriptive analysis
    desc_stats = descriptive_analysis(df)
    
    # Correlation analysis
    corr_matrix = create_correlation_analysis(df)
    
    # Scatter plots
    create_scatter_plots(df)
    
    # Regression analysis
    model, reg_data = regression_analysis(df)
    
    # Alternative models
    alternative_regression_models(df)
    
    # Save processed data
    df.to_csv('pakistan_analysis_data.csv', index=False)
    
    print("\n" + "="*70)
    print("ANALYSIS COMPLETE")
    print("="*70)
    print("\nFiles generated:")
    print("- correlation_heatmap.png")
    print("- regression_diagnostics.png")
    print("- scatter_plots.png")
    print("- pakistan_analysis_data.csv")
    
    # Summary of key findings
    if model is not None:
        print("\n" + "="*70)
        print("KEY FINDINGS SUMMARY")
        print("="*70)
        print(f"Sample size: {len(reg_data)} observations")
        print(f"R-squared: {model.rsquared:.4f}")
        print(f"Adjusted R-squared: {model.rsquared_adj:.4f}")
        print(f"F-statistic: {model.fvalue:.4f} (p-value: {model.f_pvalue:.6f})")
        
        print("\nSignificant predictors (p < 0.05):")
        for i, (coef, pval) in enumerate(zip(model.params[1:], model.pvalues[1:])):
            var_name = model.params.index[i+1]
            if pval < 0.05:
                print(f"- {var_name}: coefficient = {coef:.6f}, p-value = {pval:.6f}")

if __name__ == "__main__":
    main()