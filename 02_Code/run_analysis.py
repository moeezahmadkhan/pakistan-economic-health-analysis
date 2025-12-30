#!/usr/bin/env python3
"""
Master script to run the complete Pakistan Economic Health Analysis
This script coordinates all analysis components and generates outputs
"""

import os
import sys
import subprocess

def run_analysis():
    """Run the complete analysis pipeline"""
    
    print("="*70)
    print("PAKISTAN ECONOMIC HEALTH ANALYSIS - MASTER SCRIPT")
    print("="*70)
    
    # Change to the correct directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Create output directories
    output_dirs = [
        "../03_Output/tables",
        "../03_Output/data", 
        "../05_Visualizations/exploratory",
        "../05_Visualizations/regression",
        "../05_Visualizations/final"
    ]
    
    for dir_path in output_dirs:
        os.makedirs(dir_path, exist_ok=True)
        print(f"Created directory: {dir_path}")
    
    # Run analysis scripts in sequence
    scripts = [
        ("python/simple_analysis.py", "Exploratory Data Analysis"),
        ("python/regression_analysis.py", "Regression Analysis")
    ]
    
    for script, description in scripts:
        print(f"\n{'-'*50}")
        print(f"Running: {description}")
        print(f"Script: {script}")
        print(f"{'-'*50}")
        
        try:
            # Run the script
            result = subprocess.run([sys.executable, script], 
                                  capture_output=True, text=True, cwd=script_dir)
            
            if result.returncode == 0:
                print(f"✅ {description} completed successfully")
                if result.stdout:
                    print("Output:", result.stdout[:500] + "..." if len(result.stdout) > 500 else result.stdout)
            else:
                print(f"❌ {description} failed")
                print("Error:", result.stderr)
                
        except Exception as e:
            print(f"❌ Error running {script}: {str(e)}")
    
    # Move generated files to appropriate directories
    print(f"\n{'-'*50}")
    print("Organizing output files...")
    print(f"{'-'*50}")
    
    # File movements
    file_moves = [
        ("*.png", "../05_Visualizations/final/"),
        ("*.csv", "../03_Output/data/"),
        ("*.log", "../03_Output/")
    ]
    
    for pattern, destination in file_moves:
        try:
            subprocess.run(f"mv {pattern} {destination} 2>/dev/null || true", 
                         shell=True, cwd=script_dir)
            print(f"Moved {pattern} to {destination}")
        except:
            pass
    
    print(f"\n{'='*70}")
    print("ANALYSIS COMPLETE")
    print("="*70)
    print("\nGenerated files organized in:")
    print("- 03_Output/: Data files and logs")
    print("- 05_Visualizations/: Charts and graphs")
    print("- 04_Reports/: Academic reports")

if __name__ == "__main__":
    run_analysis()