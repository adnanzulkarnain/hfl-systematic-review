import pandas as pd
import os
import numpy as np

# Paths
BASE_DIR = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL"
CSV_PATH = os.path.join(BASE_DIR, "07_Synthesis/Tables/S5_Master_Extraction_Cleaned.csv")
LOG_PATH = os.path.join(BASE_DIR, "07_Synthesis/Logs/Abstract_Data_Validation_Log.txt")

def log_message(message, file_obj):
    print(message)
    file_obj.write(message + "\n")

def main():
    print(f"Validating Abstract Data...")
    
    try:
        df = pd.read_csv(CSV_PATH)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    with open(LOG_PATH, 'w') as log_file:
        log_message("=== ABSTRACT DATA VALIDATION LOG ===", log_file)
        log_message(f"Total Papers Analyzed: {len(df)}", log_file)
        log_message("-" * 40, log_file)

        # 1. Architecture Dominance
        # Claim: "96.8% of implementations adopting three-tier client-edge-cloud architectures"
        # Logic: Count '3-Tier' in Architecture_Category
        arch_counts = df['Architecture_Category'].value_counts()
        tier3_count = arch_counts.get('3-Tier', 0)
        tier3_pct = (tier3_count / len(df)) * 100
        
        log_message(f"1. ARCHITECTURE DOMINANCE", log_file)
        log_message(f"   - 3-Tier Count: {tier3_count}", log_file)
        log_message(f"   - Total Papers: {len(df)}", log_file)
        log_message(f"   - Percentage: {tier3_pct:.2f}%", log_file)
        log_message(f"   - Validated Claim: {tier3_pct:.1f}%", log_file)
        log_message("-" * 40, log_file)

        # 2. Gateway Intelligence Gap
        # Claim: "50% of implementations reduce gateways to passive relays"
        # Logic: Check E16 (Adaptive Mechanism) and E13 (Edge Aggregation)
        # Passive if:
        # 1. Adaptive Mechanism is None/Not Reported/Fixed
        # 2. AND Aggregation does not contain complex intelligence keywords
        
        passive_count = 0
        passive_papers = []
        
        complex_terms = [
            'attention', 'reputation', 'trust', 'reinforcement', 'game', 'auction', 
            'selection', 'cluster', 'group', 'similarity', 'divergence', 'contribution', 
            'quality', 'bandit', 'actor-critic', 'meta-learning', 'distillation'
        ]
        
        passive_indicators = ['none', 'not reported', 'not applicable', 'fixed', 'standard fedavg']

        for idx, row in df.iterrows():
            e16 = str(row.get('E16_Clean', '')).lower()
            e13 = str(row.get('E13_Clean', '')).lower()
            e11 = str(row.get('E11_Clean', '')).lower() # Description
            
            is_passive_mech = False
            # Check if mechanism is explicitly passive or missing
            if any(ind in e16 for ind in passive_indicators):
                is_passive_mech = True
            
            # Even if mechanism is "Not Reported", check if Aggregation Formula/Desc implies intelligence
            has_complex_agg = False
            if any(term in e13 for term in complex_terms) or any(term in e11 for term in complex_terms):
                has_complex_agg = True
            
            # If mechanism is passive/missing AND aggregation is simple -> Passive Gateway
            if is_passive_mech and not has_complex_agg:
                passive_count += 1
                passive_papers.append(row.get('Paper_ID', 'Unknown'))
                
        passive_pct = (passive_count / len(df)) * 100
        
        log_message(f"2. GATEWAY INTELLIGENCE GAP", log_file)
        log_message(f"   - Methodology: Count papers with Passive/None Adaptive Mechanism AND no complex keywords in Aggregation.", log_file)
        log_message(f"   - Passive Gateway Count: {passive_count}", log_file)
        log_message(f"   - Papers: {', '.join(passive_papers[:10])}...", log_file)
        log_message(f"   - Percentage: {passive_pct:.2f}%", log_file)
        log_message(f"   - Validated Claim: {passive_pct:.1f}%", log_file)
        log_message("-" * 40, log_file)

        # 3. Validation Quality Gap
        # Claim: "87.1% avoid explicit accuracy-based validation"
        # Logic: Count papers where Validation_Category is NOT 'Accuracy-based'
        
        def categorize_val(text):
            text = str(text).lower()
            if "reputation" in text or "trust" in text: return "Reputation/Trust-based"
            if "similarity" in text or "cosine" in text or "divergence" in text: return "Similarity/Divergence-based"
            if "accuracy" in text or "precision" in text or "f1" in text: return "Accuracy-based"
            if "loss" in text or "error" in text: return "Loss-based"
            if text == "not reported": return "Not Reported"
            return "Other"

        val_cats = df['E15_Clean'].apply(categorize_val)
        accuracy_based_count = val_cats.value_counts().get('Accuracy-based', 0)
        non_accuracy_count = len(df) - accuracy_based_count
        non_accuracy_pct = (non_accuracy_count / len(df)) * 100
        
        log_message(f"3. VALIDATION QUALITY GAP", log_file)
        log_message(f"   - Accuracy-based Validation Count: {accuracy_based_count}", log_file)
        log_message(f"   - Non-Accuracy (Gap) Count: {non_accuracy_count}", log_file)
        log_message(f"   - Percentage: {non_accuracy_pct:.2f}%", log_file)
        log_message(f"   - Validated Claim: {non_accuracy_pct:.1f}%", log_file)
        log_message("-" * 40, log_file)

        # 4. Performance Improvement
        # Claim: "Average improvement of 8.34% over baselines"
        # Logic: Calculate mean of Improvement_FedAvg_Num, filtering out 0 or NaN
        
        imp_data = pd.to_numeric(df['Improvement_FedAvg_Num'], errors='coerce')
        valid_imp = imp_data[imp_data > 0] # Only positive improvements reported
        mean_imp = valid_imp.mean()
        
        log_message(f"4. PERFORMANCE IMPROVEMENT", log_file)
        log_message(f"   - Valid Data Points: {len(valid_imp)}", log_file)
        log_message(f"   - Mean Improvement: {mean_imp:.4f}%", log_file)
        log_message(f"   - Validated Claim: {mean_imp:.2f}%", log_file)
        log_message("-" * 40, log_file)

if __name__ == "__main__":
    main()
