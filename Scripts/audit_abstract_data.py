import pandas as pd
import os

# Paths
BASE_DIR = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL"
CSV_PATH = os.path.join(BASE_DIR, "07_Synthesis/Tables/S5_Master_Extraction_Cleaned.csv")

def audit_data():
    print("=== DATA AUDIT REPORT ===")
    try:
        df = pd.read_csv(CSV_PATH)
    except Exception as e:
        print(f"Error: {e}")
        return

    # 1. YEAR CHECK
    print(f"\n[1] YEAR RANGE CHECK")
    years = df['E04 - Year'].unique()
    print(f"Years present in dataset: {sorted([str(y) for y in years])}")
    # Abstract claims 2017-2025. If data is only 2022-2025, we need to correct the abstract.

    # 2. ARCHITECTURE CHECK
    print(f"\n[2] ARCHITECTURE DISTRIBUTION")
    print(df['Architecture_Category'].value_counts())

    # 3. GATEWAY INTELLIGENCE DEEP DIVE
    print(f"\n[3] GATEWAY INTELLIGENCE AUDIT")
    # Let's see what's actually in E16 (Adaptive Mechanism)
    print("Top 10 Adaptive Mechanisms (E16_Clean):")
    print(df['E16_Clean'].value_counts().head(10))
    
    # Re-run the passive logic and print the papers
    passive_papers = []
    complex_terms = [
        'attention', 'reputation', 'trust', 'reinforcement', 'game', 'auction', 
        'selection', 'cluster', 'group', 'similarity', 'divergence', 'contribution', 
        'quality', 'bandit', 'actor-critic', 'meta-learning', 'distillation'
    ]
    passive_indicators = ['none', 'not reported', 'not applicable', 'fixed', 'standard fedavg']

    for idx, row in df.iterrows():
        e16 = str(row.get('E16_Clean', '')).lower()
        # Use raw column if clean is missing
        e13 = str(row.get('E13_Clean', row.get('E13 - Edge_Aggregation_Formula', ''))).lower()
        e11 = str(row.get('E11_Clean', row.get('E11 - Aggregation_Method', ''))).lower()
        
        is_passive_mech = any(ind in e16 for ind in passive_indicators)
        has_complex_agg = any(term in e13 for term in complex_terms) or any(term in e11 for term in complex_terms)
        
        if is_passive_mech and not has_complex_agg:
            mech_val = row.get('E16_Clean', 'N/A')
            agg_val = row.get('E13 - Edge_Aggregation_Formula', 'N/A')
            passive_papers.append(f"{row['Paper_ID']} (Mech: {mech_val}, Agg: {str(agg_val)[:30]}...)")

    print(f"\nIdentified {len(passive_papers)} Passive Papers:")
    for p in passive_papers:
        print(f"  - {p}")

    # 4. VALIDATION QUALITY CHECK
    print(f"\n[4] VALIDATION METRIC DISTRIBUTION")
    # Show what values are being categorized
    print(df['E15_Clean'].value_counts().head(10))

    # 5. PERFORMANCE IMPROVEMENT OUTLIERS
    print(f"\n[5] PERFORMANCE IMPROVEMENT STATS")
    imp_data = pd.to_numeric(df['Improvement_FedAvg_Num'], errors='coerce')
    valid_imp = imp_data[imp_data > 0]
    print(f"Count: {len(valid_imp)}")
    print(f"Min: {valid_imp.min()}%")
    print(f"Max: {valid_imp.max()}%")
    print(f"Mean: {valid_imp.mean()}%")
    print(f"Median: {valid_imp.median()}%")
    print("\nTop 5 Highest Improvements:")
    print(valid_imp.sort_values(ascending=False).head(5))

if __name__ == "__main__":
    audit_data()
