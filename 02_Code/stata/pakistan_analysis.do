/*==============================================================================
STATA DO-FILE: Economic Development and Health Outcomes in Pakistan
Author: Data Science Student
Date: December 2024
Purpose: Econometric analysis of the relationship between economic indicators 
         and health outcomes in Pakistan using World Bank data (1990-2020)
==============================================================================*/

clear all
set more off
capture log close
log using "pakistan_analysis.log", replace

/*------------------------------------------------------------------------------
1. DATA PREPARATION
------------------------------------------------------------------------------*/

* Import the processed dataset
import delimited "pakistan_analysis_data.csv", clear

* Display basic information about the dataset
describe
summarize

* Check for missing values
misstable summarize

* Generate time trend variable
gen time_trend = year - 1990

/*------------------------------------------------------------------------------
2. DESCRIPTIVE STATISTICS
------------------------------------------------------------------------------*/

* Summary statistics for key variables
summarize life_expectancy gdp_per_capita health_expenditure urban_population physicians

* Create summary statistics table
estpost summarize life_expectancy gdp_per_capita health_expenditure urban_population physicians
esttab using "descriptive_stats.tex", replace ///
    cells("mean(fmt(2)) sd(fmt(2)) min(fmt(2)) max(fmt(2)) count(fmt(0))") ///
    title("Descriptive Statistics: Pakistan Economic and Health Indicators") ///
    nonumber nomtitle

/*------------------------------------------------------------------------------
3. CORRELATION ANALYSIS
------------------------------------------------------------------------------*/

* Correlation matrix
pwcorr life_expectancy gdp_per_capita health_expenditure urban_population physicians, sig

* Create correlation matrix for export
estpost correlate life_expectancy gdp_per_capita health_expenditure urban_population physicians
esttab using "correlation_matrix.tex", replace ///
    title("Correlation Matrix") ///
    unstack not noobs nonumber

/*------------------------------------------------------------------------------
4. REGRESSION ANALYSIS
------------------------------------------------------------------------------*/

* Model 1: Simple regression - Life Expectancy on Urban Population
regress life_expectancy urban_population
estimates store model1

* Model 2: Simple regression - Life Expectancy on GDP per capita
regress life_expectancy gdp_per_capita
estimates store model2

* Model 3: Multiple regression - Main model
regress life_expectancy urban_population gdp_per_capita health_expenditure if !missing(health_expenditure)
estimates store model3

* Model 4: Alternative specification with time trend
regress life_expectancy urban_population gdp_per_capita time_trend
estimates store model4

/*------------------------------------------------------------------------------
5. MODEL DIAGNOSTICS
------------------------------------------------------------------------------*/

* Re-run main model for diagnostics
regress life_expectancy urban_population gdp_per_capita health_expenditure if !missing(health_expenditure)

* Test for heteroscedasticity (Breusch-Pagan test)
estat hettest

* Test for normality of residuals
predict residuals, residuals
swilk residuals
sktest residuals

* Generate fitted values for plots
predict fitted_values

* VIF test for multicollinearity
estat vif

/*------------------------------------------------------------------------------
6. ROBUSTNESS CHECKS
------------------------------------------------------------------------------*/

* Robust standard errors
regress life_expectancy urban_population gdp_per_capita health_expenditure if !missing(health_expenditure), robust
estimates store model3_robust

* Bootstrap standard errors
bootstrap, reps(1000): regress life_expectancy urban_population gdp_per_capita health_expenditure if !missing(health_expenditure)
estimates store model3_bootstrap

/*------------------------------------------------------------------------------
7. RESULTS TABLE
------------------------------------------------------------------------------*/

* Create comprehensive results table
esttab model1 model2 model3 model4 using "regression_results.tex", replace ///
    b(3) se(3) r2(3) ar2(3) ///
    title("Regression Results: Economic Development and Health Outcomes in Pakistan") ///
    mtitles("Urban Pop" "GDP pc" "Full Model" "With Trend") ///
    addnote("Standard errors in parentheses. * p<0.10, ** p<0.05, *** p<0.01") ///
    star(* 0.10 ** 0.05 *** 0.01)

* Comparison of standard errors
esttab model3 model3_robust using "robustness_check.tex", replace ///
    b(3) se(3) ///
    title("Robustness Check: Standard vs Robust Standard Errors") ///
    mtitles("Standard SE" "Robust SE") ///
    star(* 0.10 ** 0.05 *** 0.01)

/*------------------------------------------------------------------------------
8. HYPOTHESIS TESTING
------------------------------------------------------------------------------*/

* Re-run main model
regress life_expectancy urban_population gdp_per_capita health_expenditure if !missing(health_expenditure)

* Test individual coefficients
test urban_population = 0
test gdp_per_capita = 0
test health_expenditure = 0

* Joint significance test
test urban_population gdp_per_capita health_expenditure

* Test for structural break at year 2000
gen post2000 = (year >= 2000)
gen urban_post2000 = urban_population * post2000
gen gdp_post2000 = gdp_per_capita * post2000

regress life_expectancy urban_population gdp_per_capita health_expenditure post2000 urban_post2000 gdp_post2000 if !missing(health_expenditure)
test post2000 urban_post2000 gdp_post2000

/*------------------------------------------------------------------------------
9. PREDICTIONS AND POLICY SIMULATIONS
------------------------------------------------------------------------------*/

* Re-run main model
regress life_expectancy urban_population gdp_per_capita health_expenditure if !missing(health_expenditure)

* Predict life expectancy for different scenarios
* Scenario 1: 10% increase in health expenditure
gen health_exp_10pct = health_expenditure * 1.1
predict le_scenario1, xb
replace le_scenario1 = _b[_cons] + _b[urban_population]*urban_population + _b[gdp_per_capita]*gdp_per_capita + _b[health_expenditure]*health_exp_10pct

* Scenario 2: 5 percentage point increase in urbanization
gen urban_plus5 = urban_population + 5
predict le_scenario2, xb
replace le_scenario2 = _b[_cons] + _b[urban_population]*urban_plus5 + _b[gdp_per_capita]*gdp_per_capita + _b[health_expenditure]*health_expenditure

* Display policy simulation results
summarize life_expectancy le_scenario1 le_scenario2 if !missing(health_expenditure)

/*------------------------------------------------------------------------------
10. EXPORT RESULTS
------------------------------------------------------------------------------*/

* Export dataset with predictions
export delimited using "pakistan_results.csv", replace

* Create final summary
display "==================================================================="
display "FINAL RESULTS SUMMARY"
display "==================================================================="
display "Sample size: " e(N)
display "R-squared: " e(r2)
display "Adjusted R-squared: " e(r2_a)
display "F-statistic: " e(F)
display "Prob > F: " Ftail(e(df_m), e(df_r), e(F))

/*------------------------------------------------------------------------------
11. ADDITIONAL ANALYSIS FOR ACADEMIC REPORT
------------------------------------------------------------------------------*/

* Time series plots (if needed)
twoway (line life_expectancy year) (line gdp_per_capita year, yaxis(2)), ///
    title("Pakistan: Life Expectancy and GDP per Capita Over Time") ///
    ytitle("Life Expectancy (years)") ///
    ytitle("GDP per Capita (US$)", axis(2)) ///
    legend(label(1 "Life Expectancy") label(2 "GDP per Capita"))
graph export "time_series_plot.png", replace

* Scatter plot with regression line
twoway (scatter life_expectancy urban_population) (lfit life_expectancy urban_population), ///
    title("Life Expectancy vs Urban Population") ///
    xtitle("Urban Population (% of total)") ///
    ytitle("Life Expectancy (years)")
graph export "scatter_urban_life.png", replace

* Residual plots
regress life_expectancy urban_population gdp_per_capita health_expenditure if !missing(health_expenditure)
predict residuals_final, residuals
predict fitted_final

twoway scatter residuals_final fitted_final, ///
    title("Residuals vs Fitted Values") ///
    xtitle("Fitted Values") ///
    ytitle("Residuals") ///
    yline(0, lcolor(red) lpattern(dash))
graph export "residuals_plot.png", replace

log close

/*==============================================================================
END OF DO-FILE

This Stata do-file provides:
1. Data preparation and cleaning
2. Descriptive statistics
3. Correlation analysis
4. Multiple regression models
5. Model diagnostics (heteroscedasticity, normality, multicollinearity)
6. Robustness checks
7. Hypothesis testing
8. Policy simulations
9. Results export
10. Visualization

Key findings will be exported to:
- pakistan_analysis.log (complete log)
- regression_results.tex (main results table)
- descriptive_stats.tex (summary statistics)
- correlation_matrix.tex (correlation matrix)
- pakistan_results.csv (data with predictions)
- Various PNG files for plots

The analysis addresses the research question: "How do economic development 
indicators influence health outcomes in Pakistan?" using rigorous econometric
methods appropriate for time series data.
==============================================================================*/