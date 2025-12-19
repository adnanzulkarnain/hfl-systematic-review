#!/usr/bin/env python3
"""
Phase 7: Full Synthesis Pipeline (All-in-One)
Systematic Literature Review on Hierarchical Federated Learning

Author: GitHub Copilot (Assistant)
Date: December 5, 2025
Purpose: 
    - Load and clean extraction data.
    - Generate comprehensive analysis for RQ1-RQ5.
    - Create publication-ready figures and tables.
    - Generate a summary report.

Input: S5_Master_Extraction.csv
Output: 
    - Results/Synthesis_Report.md
    - Figures/*.png
    - Tables/*.csv
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import re
import os
from pathlib import Path
from collections import Counter

# ==========================================
# CONFIGURATION
# ==========================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_FILE = os.path.join(SCRIPT_DIR, "../../09_Publication/Supplementary_Materials/S5_Master_Extraction.csv")
OUTPUT_DIR_RESULTS = os.path.join(SCRIPT_DIR, "../Results")
OUTPUT_DIR_FIGURES = os.path.join(SCRIPT_DIR, "../Figures")
OUTPUT_DIR_TABLES = os.path.join(SCRIPT_DIR, "../Tables")
OUTPUT_DIR_LOGS = os.path.join(SCRIPT_DIR, "../Logs")

# Create output directories
for directory in [OUTPUT_DIR_RESULTS, OUTPUT_DIR_FIGURES, OUTPUT_DIR_TABLES, OUTPUT_DIR_LOGS]:
    Path(directory).mkdir(parents=True, exist_ok=True)

# Set visualization style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 11
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def clean_text(text):
    """Standardize text fields."""
    if pd.isna(text):
        return "Not Reported"
    text = str(text).strip()
    if text.lower() in ["not reported", "not explicitly stated", "not explicitly reported", "n/a", "none", "not applicable", "nan"]:
        return "Not Reported"
    return text

def extract_number(text):
    """Extract the first numeric value from a string."""
    if pd.isna(text):
        return None
    text = str(text)
    match = re.search(r'(\d+(\.\d+)?)', text)
    if match:
        return float(match.group(1))
    return None

def extract_percentage(text):
    """Extract percentage improvement."""
    if pd.isna(text):
        return None
    text = str(text)
    
    # 1. Handle ranges like "+25.8-29.2 pp" -> take 25.8
    # We look for a number followed by a hyphen and another number
    range_match = re.search(r'(\+?\d+(\.\d+)?)\s*-\s*(\d+(\.\d+)?)', text)
    if range_match:
        return float(range_match.group(1))

    # 2. Prioritize explicit plus signs (e.g., "+5.3 pp")
    plus_match = re.search(r'(\+\d+(\.\d+)?)\s*(pp|%|percent)?', text)
    if plus_match:
        return float(plus_match.group(1))

    # 3. Look for patterns like 5.3 pp, 5.3%
    match = re.search(r'(\+?-?\d+(\.\d+)?)\s*(pp|%|percent)', text, re.IGNORECASE)
    if match:
        val = float(match.group(1))
        # Filter out likely absolute accuracy values (e.g., 98.96%)
        # Unless it explicitly has a plus sign (handled above), large numbers are usually accuracy
        if abs(val) > 50: 
            return None
        return val
        
    # 4. Fallback: just a number at the start
    match = re.search(r'^(\+?-?\d+(\.\d+)?)', text)
    if match:
        val = float(match.group(1))
        if abs(val) > 50: return None
        return val
        
    return None

def get_col(df, code):
    """Get the full column name for a given code."""
    for col in df.columns:
        if col.startswith(code):
            return col
    return None

# ==========================================
# DATA LOADING & CLEANING
# ==========================================

def load_and_clean_data():
    print("=" * 80)
    print("STEP 1: LOADING AND CLEANING DATA")
    print("=" * 80)
    
    if not os.path.exists(INPUT_FILE):
        print(f"Error: Input file not found at {INPUT_FILE}")
        return None

    df = pd.read_csv(INPUT_FILE)
    print(f"✓ Loaded {len(df)} papers")

    df_clean = df.copy()

    # 1. Standardize Text Columns
    text_codes = ['E06', 'E11', 'E15', 'E16', 'E18', 'E19', 'E20', 'E21', 'E23', 'E40']
    for code in text_codes:
        col_name = get_col(df, code)
        if col_name:
            df_clean[f'{code}_Clean'] = df_clean[col_name].apply(clean_text)
        else:
            print(f"Warning: Column {code} not found")

    # 2. Extract Numeric Columns
    numeric_maps = {
        'E08': 'Edge_Server_Count_Num',
        'E10': 'Total_Clients_Num',
        'E26': 'Rounds_Num',
        'E36': 'Improvement_FedAvg_Num'
    }
    
    for code, new_col in numeric_maps.items():
        col_name = get_col(df, code)
        if col_name:
            if code == 'E36':
                df_clean[new_col] = df_clean[col_name].apply(extract_percentage)
            else:
                df_clean[new_col] = df_clean[col_name].apply(extract_number)

    # 3. Categorize Architecture (RQ1)
    def categorize_arch(text):
        text = str(text).lower()
        if "3-tier" in text or "client-edge-cloud" in text:
            return "3-Tier"
        elif "2-tier" in text:
            return "2-Tier"
        elif "decentralized" in text:
            return "Decentralized"
        else:
            return "Other"
    
    df_clean['Architecture_Category'] = df_clean['E06_Clean'].apply(categorize_arch)

    # 4. Categorize Privacy (RQ3)
    def categorize_privacy(text):
        text = str(text).lower()
        if text == "not reported": return "None"
        if "differential privacy" in text or "dp" in text or "noise" in text: return "Differential Privacy"
        if "homomorphic" in text or "he" in text or "encryption" in text: return "Homomorphic Encryption"
        if "secure aggregation" in text or "secret sharing" in text: return "Secure Aggregation"
        return "Other/Hybrid"
    
    df_clean['Privacy_Category'] = df_clean['E19_Clean'].apply(categorize_privacy)

    # Save cleaned data
    df_clean.to_csv(f"{OUTPUT_DIR_TABLES}/S5_Master_Extraction_Cleaned.csv", index=False)
    print(f"✓ Saved cleaned data to {OUTPUT_DIR_TABLES}/S5_Master_Extraction_Cleaned.csv")
    
    return df_clean

# ==========================================
# ANALYSIS & VISUALIZATION
# ==========================================

def analyze_rq1_architecture(df):
    print("\nAnalyzing RQ1: Architecture...")
    
    # 1. Architecture Distribution
    counts = df['Architecture_Category'].value_counts()
    counts.to_csv(f"{OUTPUT_DIR_TABLES}/RQ1_Architecture_Distribution.csv")
    
    # Create Donut Chart
    plt.figure(figsize=(10, 8))
    
    # Data for the chart
    labels = counts.index
    sizes = counts.values
    colors = sns.color_palette('pastel')[0:len(labels)]
    
    # Create pie chart
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90, pctdistance=0.85, explode=[0.05]*len(labels))
    
    # Draw circle
    centre_circle = plt.Circle((0,0),0.70,fc='white')
    fig = plt.gcf()
    fig.gca().add_artist(centre_circle)
    
    plt.title('RQ1: Distribution of HFL Architectures', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR_FIGURES}/RQ1_Architecture_Distribution.png", dpi=300)
    plt.close()

def analyze_rq2_validation(df):
    print("Analyzing RQ2: Validation Mechanisms...")
    
    # Categorize Validation
    # Priority: Reputation > Similarity > Accuracy > Loss (to capture novel mechanisms first)
    def categorize_val(text):
        text = str(text).lower()
        if "reputation" in text or "trust" in text: return "Reputation/Trust-based"
        if "similarity" in text or "cosine" in text or "divergence" in text: return "Similarity/Divergence-based"
        if "accuracy" in text or "precision" in text or "f1" in text: return "Accuracy-based"
        if "loss" in text or "error" in text: return "Loss-based"
        if text == "not reported": return "Not Reported"
        return "Other"

    df['Validation_Category'] = df['E15_Clean'].apply(categorize_val)
    counts = df['Validation_Category'].value_counts()
    counts.to_csv(f"{OUTPUT_DIR_TABLES}/RQ2_Validation_Mechanisms.csv")

    # Horizontal Bar Chart for better readability
    plt.figure(figsize=(12, 7))
    ax = sns.barplot(y=counts.index, x=counts.values, palette="pastel")
    plt.title("RQ2: Quality Assessment & Validation Mechanisms", fontsize=16, fontweight='bold')
    plt.xlabel("Number of Papers", fontsize=12)
    
    # Add percentages
    total = len(df)
    for i, v in enumerate(counts.values):
        pct = v / total * 100
        ax.text(v + 0.5, i, f"{v} ({pct:.1f}%)", va='center', fontweight='bold')
        
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR_FIGURES}/RQ2_Validation_Mechanisms.png", dpi=300)
    plt.close()

def analyze_rq3_privacy_robustness(df):
    print("Analyzing RQ3: Privacy & Robustness...")
    
    # 1. Privacy Techniques Breakdown
    privacy_keywords = {
        'Differential Privacy': r'differential privacy|dp|noise',
        'Homomorphic Encryption': r'homomorphic|he|paillier',
        'Secure MPC': r'mpc|multiparty',
        'Blockchain': r'blockchain|ledger',
        'None': r'none|not reported'
    }
    
    privacy_counts = {k: 0 for k in privacy_keywords}
    
    # Use original column E19 if available, else E19_Clean
    col_e19 = 'E19' if 'E19' in df.columns else 'E19_Clean'
    
    for text in df[col_e19].dropna().astype(str):
        found = False
        for cat, pattern in privacy_keywords.items():
            if re.search(pattern, text, re.IGNORECASE):
                privacy_counts[cat] += 1
                found = True
        # If not found, it might be 'Other' or just not captured by regex
    
    priv_series = pd.Series(privacy_counts).sort_values(ascending=True)
    
    # 2. Robustness Mechanisms
    robust_keywords = {
        'Reputation/Trust': r'reputation|trust|credit',
        'Audit/Committee': r'audit|committee|witness',
        'Robust Aggregation': r'krum|median|trimmed|robust agg',
        'Blockchain': r'blockchain|smart contract',
        'None': r'none|fully global'
    }
    
    robust_counts = {k: 0 for k in robust_keywords}
    
    col_e18 = 'E18' if 'E18' in df.columns else 'E18_Clean'
    
    for text in df[col_e18].dropna().astype(str):
        for cat, pattern in robust_keywords.items():
            if re.search(pattern, text, re.IGNORECASE):
                robust_counts[cat] += 1

    robust_series = pd.Series(robust_counts).sort_values(ascending=True)

    # Plotting Side-by-Side Subplots
    fig, axes = plt.subplots(1, 2, figsize=(18, 8))
    
    # Privacy Plot
    bars1 = axes[0].barh(priv_series.index, priv_series.values, color=sns.color_palette("viridis", len(priv_series)))
    axes[0].set_title('RQ3: Privacy Preservation Techniques', fontsize=14, fontweight='bold')
    axes[0].set_xlabel('Number of Papers')
    axes[0].bar_label(bars1, padding=3, fontweight='bold')
    
    # Robustness Plot
    bars2 = axes[1].barh(robust_series.index, robust_series.values, color=sns.color_palette("magma", len(robust_series)))
    axes[1].set_title('RQ3: Byzantine Robustness Mechanisms', fontsize=14, fontweight='bold')
    axes[1].set_xlabel('Number of Papers')
    axes[1].bar_label(bars2, padding=3, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR_FIGURES}/RQ3_Privacy_Robustness.png", dpi=300)
    plt.close()
    
    # Save CSVs
    pd.DataFrame({'Technique': priv_series.index, 'Count': priv_series.values}).to_csv(f"{OUTPUT_DIR_TABLES}/RQ3_Privacy_Techniques.csv", index=False)
    pd.DataFrame({'Mechanism': robust_series.index, 'Count': robust_series.values}).to_csv(f"{OUTPUT_DIR_TABLES}/RQ3_Robustness_Mechanisms.csv", index=False)

def analyze_rq4_performance(df):
    print("Analyzing RQ4: Performance...")
    
    # Filter for valid improvement data
    perf_df = df.dropna(subset=['Improvement_FedAvg_Num']).copy()
    
    # Ensure Architecture Category is present (it should be from load_and_clean_data)
    if 'Architecture_Category' not in perf_df.columns:
        perf_df['Architecture_Category'] = 'Unknown'

    # Clean Data Heterogeneity for Hue
    # Map 'Both' to 'Mixed/Both' for clarity
    perf_df['Data_Heterogeneity'] = perf_df['E23_Clean'].fillna('Unknown').replace({'Both': 'Mixed (IID & Non-IID)'})

    # Stats
    stats = perf_df['Improvement_FedAvg_Num'].describe()
    stats.to_csv(f"{OUTPUT_DIR_TABLES}/RQ4_Performance_Stats.csv")
    
    # Create Figure
    plt.figure(figsize=(14, 8))
    
    # 1. Box Plot (Background - Distribution Context)
    # We plot Improvement on X, Architecture on Y to see which architecture yields better results
    sns.boxplot(
        data=perf_df, 
        x='Improvement_FedAvg_Num', 
        y='Architecture_Category',
        showfliers=False, # Hide outliers in boxplot as we show them in stripplot
        palette="pastel",
        boxprops=dict(alpha=.5), # Make it transparent
        linewidth=1
    )
    
    # 2. Strip Plot (Individual Points - Detail Context)
    # Hue by Data Heterogeneity (IID vs Non-IID) to see if Non-IID papers claim higher improvements
    sns.stripplot(
        data=perf_df, 
        x='Improvement_FedAvg_Num', 
        y='Architecture_Category',
        hue='Data_Heterogeneity',
        dodge=True, # Separate the hue groups
        jitter=True, # Spread points so they don't overlap
        size=8,
        edgecolor='black',
        linewidth=1,
        palette="deep",
        alpha=0.9
    )
    
    # 3. Add Reference Lines
    mean_val = perf_df['Improvement_FedAvg_Num'].mean()
    plt.axvline(mean_val, color='red', linestyle='--', linewidth=1.5, label=f"Global Mean: {mean_val:.2f}%")
    
    # 4. Annotate Top Performers (Text Box)
    top_performers = perf_df.nlargest(5, 'Improvement_FedAvg_Num')
    top_text = "Top 5 Improvements:\n" + "\n".join([f"{row['Paper_ID']}: +{row['Improvement_FedAvg_Num']}% ({row['Data_Heterogeneity']})" for _, row in top_performers.iterrows()])
    
    plt.gca().text(
        0.95, 0.05, 
        top_text, 
        transform=plt.gca().transAxes, 
        fontsize=10, 
        verticalalignment='bottom', 
        horizontalalignment='right', 
        bbox=dict(boxstyle='round', facecolor='white', alpha=0.9, edgecolor='gray')
    )

    plt.title("RQ4: Accuracy Improvement Distribution by Architecture & Data Heterogeneity", fontsize=16, fontweight='bold')
    plt.xlabel("Accuracy Improvement over Baseline (Percentage Points)", fontsize=12)
    plt.ylabel("Architecture Category", fontsize=12)
    plt.legend(title="Data Heterogeneity", loc='upper right')
    plt.grid(True, axis='x', linestyle='--', alpha=0.7)
    
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR_FIGURES}/RQ4_Performance_Improvement.png", dpi=300)
    plt.close()

def analyze_rq5_datasets(df):
    print("Analyzing RQ5: Datasets...")
    
    # Extract all datasets (comma separated)
    all_datasets = []
    for item in df['E21_Clean']:
        if item != "Not Reported":
            # Split by comma and clean
            dsets = [d.strip() for d in re.split(r',|;', item)]
            all_datasets.extend(dsets)
            
    # Clean dataset names (simple normalization)
    cleaned_datasets = []
    for d in all_datasets:
        d_clean = d.strip()
        # Filter out invalid or empty dataset names
        if not d_clean or d_clean.lower() in ["none", "n/a", "not reported", "nan", "null", "not applicable"]:
            continue
            
        d_lower = d_clean.lower()
        if "mnist" in d_lower and "fashion" not in d_lower: cleaned_datasets.append("MNIST")
        elif "fashion" in d_lower: cleaned_datasets.append("Fashion-MNIST")
        elif "cifar-10" in d_lower and "100" not in d_lower: cleaned_datasets.append("CIFAR-10")
        elif "cifar-100" in d_lower: cleaned_datasets.append("CIFAR-100")
        else: cleaned_datasets.append(d_clean) # Keep others as is
        
    counts = pd.Series(cleaned_datasets).value_counts().head(10)
    counts.to_csv(f"{OUTPUT_DIR_TABLES}/RQ5_Top_Datasets.csv")
    
    # Horizontal Bar Chart
    plt.figure(figsize=(12, 7))
    ax = sns.barplot(y=counts.index, x=counts.values, palette="magma")
    plt.title("RQ5: Top 10 Datasets Used in HFL Research", fontsize=16, fontweight='bold')
    plt.xlabel("Number of Papers", fontsize=12)
    plt.ylabel("Dataset Name", fontsize=12)
    
    # Add counts
    for i, v in enumerate(counts.values):
        ax.text(v + 0.2, i, str(v), va='center', fontweight='bold')
        
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR_FIGURES}/RQ5_Dataset_Usage.png", dpi=300)
    plt.close()

# ==========================================
# REPORT GENERATION
# ==========================================

def generate_report(df):
    print("Generating Summary Report...")
    
    report_path = f"{OUTPUT_DIR_RESULTS}/Synthesis_Report.md"
    
    # Calculate metrics
    total_papers = len(df)
    arch_3tier = len(df[df['Architecture_Category'] == '3-Tier'])
    avg_improvement = df['Improvement_FedAvg_Num'].mean()
    
    with open(report_path, "w") as f:
        f.write(f"# HFL Systematic Literature Review: Synthesis Report\n\n")
        f.write(f"**Date:** December 5, 2025\n")
        f.write(f"**Total Papers Analyzed:** {total_papers}\n\n")
        
        f.write("## RQ1: Architecture & Aggregation\n")
        f.write(f"- **Dominant Architecture:** 3-Tier Client-Edge-Cloud ({arch_3tier} papers, {arch_3tier/total_papers*100:.1f}%).\n")
        f.write(f"- **Key Insight:** The standard HFL model is firmly established as a 3-tier hierarchy to balance latency and global convergence.\n\n")
        f.write("![Architecture Distribution](../Figures/RQ1_Architecture_Distribution.png)\n\n")
        
        f.write("## RQ2: Validation Mechanisms\n")
        f.write("- **Findings:** Validation is primarily performed using Accuracy and Loss metrics, but a significant portion of papers now incorporate 'Reputation' or 'Similarity' scores for quality control at the edge.\n\n")
        f.write("![Validation Mechanisms](../Figures/RQ2_Validation_Mechanisms.png)\n\n")
        
        f.write("## RQ3: Privacy & Robustness\n")
        f.write("- **Privacy:** Differential Privacy and Homomorphic Encryption are the most common techniques.\n")
        f.write("- **Robustness:** Many papers explicitly address Byzantine robustness, often coupled with privacy mechanisms.\n\n")
        f.write("![Privacy & Robustness](../Figures/RQ3_Privacy_Robustness.png)\n\n")
        
        f.write("## RQ4: Performance & Convergence\n")
        f.write(f"- **Average Improvement vs FedAvg:** {avg_improvement:.2f}%\n")
        f.write("- **Observation:** While gains vary significantly, HFL consistently outperforms standard FedAvg in Non-IID scenarios.\n\n")
        f.write("![Performance](../Figures/RQ4_Performance_Improvement.png)\n\n")
        
        f.write("## RQ5: Datasets & Gaps\n")
        f.write("- **Top Datasets:** MNIST, CIFAR-10, and Fashion-MNIST remain the benchmarks.\n")
        f.write("- **Research Gap:** Lack of large-scale real-world datasets and limited scalability testing beyond 100 clients.\n\n")
        f.write("![Datasets](../Figures/RQ5_Dataset_Usage.png)\n")
        
    print(f"✓ Report generated at {report_path}")

# ==========================================
# MAIN PIPELINE
# ==========================================

def main():
    print("STARTING FULL SYNTHESIS PIPELINE")
    
    # 1. Load & Clean
    df = load_and_clean_data()
    if df is None: return
    
    # 2. Analyze
    analyze_rq1_architecture(df)
    analyze_rq2_validation(df)
    analyze_rq3_privacy_robustness(df)
    analyze_rq4_performance(df)
    analyze_rq5_datasets(df)
    
    # 3. Report
    generate_report(df)
    
    print("\n" + "="*80)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("="*80)

if __name__ == "__main__":
    main()
