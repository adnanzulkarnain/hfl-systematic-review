import pandas as pd
import os
import re
import numpy as np

# Paths
BASE_DIR = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL"
CSV_PATH = os.path.join(BASE_DIR, "07_Synthesis/Tables/S5_Master_Extraction_Cleaned.csv")

def validate_stats():
    print("=== VALIDATING OTHER STATISTICS ===")
    try:
        df = pd.read_csv(CSV_PATH)
    except Exception as e:
        print(f"Error: {e}")
        return

    total = len(df)
    print(f"Total Papers: {total}")

    # 1. Validation Quality Gap (E15)
    # "Only 16.1% ... employ explicit validation accuracy metrics"
    # "69.4% use other unspecified mechanisms"
    # "14.5% rely on gradient similarity"
    
    print("\n[1] Validation Quality Gap (E15)")
    e15_counts = df['E15 - Quality_Metric'].fillna('Unspecified').astype(str).str.lower()
    
    val_acc_count = e15_counts[e15_counts.str.contains('validation accuracy|validation loss|val_acc|val_loss')].count()
    grad_sim_count = e15_counts[e15_counts.str.contains('gradient similarity|cosine similarity|euclidean distance')].count()
    # Unspecified is the rest? Or explicit "unspecified"?
    # The text says "69.4% use other unspecified mechanisms".
    # Let's just print the raw counts of keywords.
    
    print(f"   - 'Validation Accuracy/Loss' mentions: {val_acc_count} ({val_acc_count/total*100:.1f}%)")
    print(f"   - 'Gradient/Cosine Similarity' mentions: {grad_sim_count} ({grad_sim_count/total*100:.1f}%)")
    
    # 2. Reproducibility Crisis (E38)
    # "88.7% provide only partial validation"
    # "None report comprehensive statistical validation"
    print("\n[2] Reproducibility (E38 - Statistical Significance)")
    e38_counts = df['E38 - Statistical_Significance'].fillna('Not reported').astype(str).str.lower()
    
    not_reported = e38_counts[e38_counts.str.contains('not reported|none|n/a')].count()
    partial = total - not_reported # Assuming if it's reported, it's at least partial?
    # Or maybe "partial validation" refers to something else?
    # Let's look for "t-test", "confidence interval", "p-value".
    
    stats_tests = e38_counts[e38_counts.str.contains('t-test|p-value|confidence interval|significance')].count()
    print(f"   - 'Not Reported': {not_reported} ({not_reported/total*100:.1f}%)")
    print(f"   - Mentions Statistical Tests: {stats_tests} ({stats_tests/total*100:.1f}%)")

    # 3. Convergence (E33)
    # "median 102 versus 150 rounds"
    print("\n[3] Convergence Rounds (E33)")
    # Try to extract numbers
    rounds = []
    for val in df['E33 - Convergence_Rounds'].dropna():
        nums = re.findall(r'\d+', str(val))
        if nums:
            rounds.extend([int(n) for n in nums])
    
    if rounds:
        print(f"   - Median Rounds extracted: {np.median(rounds)}")
        print(f"   - Mean Rounds extracted: {np.mean(rounds):.1f}")
    else:
        print("   - No rounds data extracted.")

    # 4. Accuracy Improvement (E36)
    # "mean 8.60%"
    print("\n[4] Improvement vs FedAvg (E36)")
    improvements = []
    for val in df['E36 - Improvement_vs_FedAvg'].dropna():
        # Look for percentages like "5.4%", "+5.4 pp", "5.4"
        # Clean string
        val_clean = str(val).replace('%', '').replace('pp', '').replace('+', '')
        # Find float
        match = re.search(r'\d+\.\d+', val_clean)
        if match:
            improvements.append(float(match.group()))
            
    if improvements:
        print(f"   - Mean Improvement: {np.mean(improvements):.2f}%")
        print(f"   - Median Improvement: {np.median(improvements):.2f}%")
        print(f"   - Count: {len(improvements)}")

if __name__ == "__main__":
    validate_stats()
