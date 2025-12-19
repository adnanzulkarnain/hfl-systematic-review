import pandas as pd
import os
import re

# Paths
BASE_DIR = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL"
INPUT_CSV = os.path.join(BASE_DIR, "07_Synthesis/Tables/S5_Master_Extraction_Cleaned.csv")
OUTPUT_CSV = os.path.join(BASE_DIR, "07_Synthesis/Tables/RQ5_Top_Datasets.csv")

def regenerate_dataset_table():
    print("=== REGENERATING DATASET TABLE (STRICT) ===")
    try:
        df = pd.read_csv(INPUT_CSV)
    except Exception as e:
        print(f"Error reading input CSV: {e}")
        return

    # Initialize counters
    counts = {
        "MNIST": 0,
        "CIFAR-10": 0,
        "Fashion-MNIST": 0,
        "CIFAR-100": 0,
        "SVHN": 0,
        "FEMNIST": 0,
        "EMNIST": 0,
        "Shakespeare": 0,
        "GTSRB": 0,
        "Cityscapes": 0,
        "CamVid": 0,
        "ImageNet": 0
    }

    for idx, row in df.iterrows():
        d = str(row.get('E21 - Datasets_Used', '')).lower()
        d_clean = d.replace('-', ' ').replace('_', ' ')

        # 1. Fashion-MNIST
        if re.search(r'\bfashion\s*mnist\b|\bf\s*mnist\b|\bfashionmnist\b|\bfmnist\b', d_clean):
            counts["Fashion-MNIST"] += 1

        # 2. FEMNIST
        if re.search(r'\bfemnist\b', d_clean):
            counts["FEMNIST"] += 1

        # 3. EMNIST (distinct from FEMNIST)
        if re.search(r'\bemnist\b', d_clean) and not re.search(r'\bfemnist\b', d_clean):
             counts["EMNIST"] += 1

        # 4. CIFAR-10
        if re.search(r'\bcifar\s*10\b', d_clean):
            counts["CIFAR-10"] += 1

        # 5. CIFAR-100
        if re.search(r'\bcifar\s*100\b', d_clean):
            counts["CIFAR-100"] += 1

        # 6. SVHN
        if re.search(r'\bsvhn\b', d_clean):
            counts["SVHN"] += 1

        # 7. Shakespeare
        if re.search(r'\bshakespeare\b', d_clean):
            counts["Shakespeare"] += 1

        # 8. GTSRB
        if re.search(r'\bgtsrb\b', d_clean):
            counts["GTSRB"] += 1

        # 9. Cityscapes
        if re.search(r'\bcityscapes\b', d_clean):
            counts["Cityscapes"] += 1

        # 10. CamVid
        if re.search(r'\bcamvid\b', d_clean):
            counts["CamVid"] += 1
            
        # 11. ImageNet
        if re.search(r'\bimagenet\b', d_clean):
            counts["ImageNet"] += 1

        # 12. MNIST (Strict)
        # Remove 'fashion mnist', 'f mnist', 'femnist', 'emnist' from the string first
        d_for_mnist = d_clean
        d_for_mnist = re.sub(r'\bfashion\s*mnist\b|\bf\s*mnist\b|\bfashionmnist\b|\bfmnist\b', '', d_for_mnist)
        d_for_mnist = re.sub(r'\bfemnist\b', '', d_for_mnist)
        d_for_mnist = re.sub(r'\bemnist\b', '', d_for_mnist)
        
        if re.search(r'\bmnist\b', d_for_mnist):
            counts["MNIST"] += 1

    # Create DataFrame
    result_df = pd.DataFrame(list(counts.items()), columns=['Dataset', 'count'])
    
    # Sort by count descending
    result_df = result_df.sort_values(by='count', ascending=False)
    
    # Filter out zero counts
    result_df = result_df[result_df['count'] > 0]

    print("\nGenerated Table:")
    print(result_df)

    # Save to CSV
    result_df.to_csv(OUTPUT_CSV, index=False)
    print(f"\nSaved to {OUTPUT_CSV}")

if __name__ == "__main__":
    regenerate_dataset_table()
