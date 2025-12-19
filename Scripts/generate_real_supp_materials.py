import pandas as pd
import os

# Paths
input_csv = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL/09_Publication/Phase5_Quality_Assessment_Scores.csv"
output_dir = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL/09_Publication/Supplementary_Materials"

# Read the input CSV
try:
    df = pd.read_csv(input_csv)
    print(f"Successfully read {len(df)} rows from {input_csv}")
except Exception as e:
    print(f"Error reading CSV: {e}")
    exit(1)

# --- 1. S6_Quality_Assessment_Scores.csv ---
# Filter for included papers
# We assume 'Decision' column exists and has 'INCLUDE'
included_df = df[df['Decision'].str.upper() == 'INCLUDE'].copy()

# Select relevant columns for S6
qa_columns = [
    'Paper_ID',
    'QA1_Objective_Score',
    'QA2_Architecture_Score',
    'QA3_Mechanism_Score',
    'QA4_Baselines_Score',
    'QA5_Convergence_Score',
    'QA6_Datasets_Score',
    'QA7_NonIID_Score',
    'QA8_Statistical_Score',
    'QA9_Overhead_Score',
    'QA10_Reproducibility_Score',
    'Total_Score'
]

# Rename columns to match the desired format (QA1, QA2, etc.)
rename_map = {
    'QA1_Objective_Score': 'QA1',
    'QA2_Architecture_Score': 'QA2',
    'QA3_Mechanism_Score': 'QA3',
    'QA4_Baselines_Score': 'QA4',
    'QA5_Convergence_Score': 'QA5',
    'QA6_Datasets_Score': 'QA6',
    'QA7_NonIID_Score': 'QA7',
    'QA8_Statistical_Score': 'QA8',
    'QA9_Overhead_Score': 'QA9',
    'QA10_Reproducibility_Score': 'QA10'
}

s6_df = included_df[qa_columns].rename(columns=rename_map)

# Save S6
s6_path = os.path.join(output_dir, "S6_Quality_Assessment_Scores.csv")
s6_df.to_csv(s6_path, index=False)
print(f"Created S6_Quality_Assessment_Scores.csv with {len(s6_df)} papers.")


# --- 2. S8_Excluded_Papers_List.csv ---
# Filter for excluded papers
excluded_df = df[df['Decision'].str.upper() == 'EXCLUDE'].copy()

# Select relevant columns for S8
s8_columns = ['Paper_ID', 'Title', 'Exclusion_Primary_Reason']
s8_rename = {'Exclusion_Primary_Reason': 'Reason_for_Exclusion'}

s8_df = excluded_df[s8_columns].rename(columns=s8_rename)

# Save S8
s8_path = os.path.join(output_dir, "S8_Excluded_Papers_List.csv")
s8_df.to_csv(s8_path, index=False)
print(f"Created S8_Excluded_Papers_List.csv with {len(s8_df)} papers.")
