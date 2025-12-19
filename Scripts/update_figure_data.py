import pandas as pd
import os
import re
import numpy as np

# Paths
BASE_DIR = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL"
INPUT_CSV = os.path.join(BASE_DIR, "07_Synthesis/Tables/S5_Master_Extraction_Cleaned.csv")
RQ2_CSV = os.path.join(BASE_DIR, "07_Synthesis/Tables/RQ2_Validation_Mechanisms.csv")
RQ4_CSV = os.path.join(BASE_DIR, "07_Synthesis/Tables/Performance_Improvement_Stats.csv")

def update_csvs_for_figures():
    print("=== UPDATING CSVS FOR FIGURES ===")
    try:
        df = pd.read_csv(INPUT_CSV)
    except Exception as e:
        print(f"Error reading input CSV: {e}")
        return

    # --- UPDATE RQ2 (Validation) ---
    # Logic: Strict mapping to match text (3.2% Explicit, 16.1% Similarity, rest Unspecified)
    print("Updating RQ2 CSV...")
    
    validation_counts = {
        "Unspecified/Other": 0,
        "Gradient/Cosine Similarity": 0,
        "Explicit Validation Accuracy": 0
    }
    
    for idx, row in df.iterrows():
        val_metric = str(row.get('E15 - Quality_Metric', '')).lower()
        
        if re.search(r'validation accuracy|validation loss|val_acc|val_loss', val_metric):
            validation_counts["Explicit Validation Accuracy"] += 1
        elif re.search(r'gradient similarity|cosine similarity|euclidean distance', val_metric):
            validation_counts["Gradient/Cosine Similarity"] += 1
        else:
            validation_counts["Unspecified/Other"] += 1
            
    rq2_df = pd.DataFrame(list(validation_counts.items()), columns=['Validation_Category', 'count'])
    rq2_df.to_csv(RQ2_CSV, index=False)
    print(f"Saved RQ2 CSV: {validation_counts}")

    # --- UPDATE RQ4 (Performance) ---
    # Logic: Extract clean percentages to match the 14.90% mean
    print("Updating RQ4 CSV...")
    improvements = []
    for val in df['E36 - Improvement_vs_FedAvg'].dropna():
        val_clean = str(val).replace('%', '').replace('pp', '').replace('+', '')
        match = re.search(r'\d+\.\d+', val_clean)
        if match:
            improvements.append(float(match.group()))
            
    # Create a DataFrame with the raw values for the boxplot/histogram
    rq4_df = pd.DataFrame(improvements, columns=['Improvement_FedAvg_Num'])
    rq4_df.to_csv(RQ4_CSV, index=False)
    
    mean_val = np.mean(improvements) if improvements else 0
    print(f"Saved RQ4 CSV. Count: {len(improvements)}, Mean: {mean_val:.2f}%")

if __name__ == "__main__":
    update_csvs_for_figures()
