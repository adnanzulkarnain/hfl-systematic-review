import pandas as pd
import os
import re

# Paths
BASE_DIR = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL"
CSV_PATH = os.path.join(BASE_DIR, "07_Synthesis/Tables/S5_Master_Extraction_Cleaned.csv")

def validate_intro():
    print("=== INTRODUCTION DATA VALIDATION (STRICT) ===")
    try:
        df = pd.read_csv(CSV_PATH)
    except Exception as e:
        print(f"Error: {e}")
        return

    total_papers = len(df)
    print(f"Total Papers: {total_papers}")

    # 3. Datasets (STRICT CHECK)
    print(f"\n[3] Datasets Usage (Strict Regex)")
    mnist_count = 0
    cifar10_count = 0
    fmnist_count = 0
    femnist_count = 0
    
    for idx, row in df.iterrows():
        d = str(row.get('E21 - Datasets_Used', '')).lower()
        
        # Clean up common variations to make regex easier
        d_clean = d.replace('-', ' ').replace('_', ' ')
        
        # Check for Fashion-MNIST
        # Matches: "fashion mnist", "f mnist", "fashionmnist", "fmnist"
        if re.search(r'\bfashion\s*mnist\b|\bf\s*mnist\b|\bfashionmnist\b|\bfmnist\b', d_clean):
            fmnist_count += 1
            
        # Check for FEMNIST
        if re.search(r'\bfemnist\b', d_clean):
            femnist_count += 1
            
        # Check for CIFAR-10
        if re.search(r'\bcifar\s*10\b', d_clean):
            cifar10_count += 1
            
        # Check for MNIST (Strict)
        # Must NOT be preceded by 'fashion', 'f', 'fe', 'e' (for EMNIST)
        # Actually, simpler: check for 'mnist' as a whole word, 
        # BUT we must ensure it's not part of 'fashion mnist' or 'femnist'
        
        # Strategy: Remove 'fashion mnist', 'f mnist', 'femnist', 'emnist' from the string first
        d_for_mnist = d_clean
        d_for_mnist = re.sub(r'\bfashion\s*mnist\b|\bf\s*mnist\b|\bfashionmnist\b|\bfmnist\b', '', d_for_mnist)
        d_for_mnist = re.sub(r'\bfemnist\b', '', d_for_mnist)
        d_for_mnist = re.sub(r'\bemnist\b', '', d_for_mnist)
        
        if re.search(r'\bmnist\b', d_for_mnist):
            mnist_count += 1

    print(f"   - MNIST (Strict): {mnist_count} ({mnist_count/total_papers*100:.1f}%)")
    print(f"   - CIFAR-10: {cifar10_count} ({cifar10_count/total_papers*100:.1f}%)")
    print(f"   - Fashion-MNIST: {fmnist_count} ({fmnist_count/total_papers*100:.1f}%)")
    print(f"   - FEMNIST: {femnist_count} ({femnist_count/total_papers*100:.1f}%)")

if __name__ == "__main__":
    validate_intro()
