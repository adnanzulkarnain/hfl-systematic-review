import matplotlib.pyplot as plt
import seaborn as sns
import os
import pandas as pd

# Paths
BASE_DIR = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL"
FIGURES_DIR = os.path.join(BASE_DIR, "07_Synthesis/Figures")

os.makedirs(FIGURES_DIR, exist_ok=True)

def generate_missing_figures():
    print("=== GENERATING MISSING FIGURES ===")
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({'font.size': 12})

    # 1. Convergence Analysis Types (Figure 4 in text)
    # Data: Empirical (36), Theoretical (22), Final Only (4)
    labels_conv = ['Empirical Only', 'Theoretical Analysis', 'Final Accuracy Only']
    sizes_conv = [36, 22, 4]
    colors_conv = ['#3498db', '#2ecc71', '#95a5a6']
    
    plt.figure(figsize=(8, 8))
    plt.pie(sizes_conv, labels=labels_conv, autopct='%1.1f%%', startangle=90, colors=colors_conv)
    plt.title('Convergence Analysis Types (n=62)')
    plt.savefig(os.path.join(FIGURES_DIR, "RQ_Convergence_Types.png"))
    plt.close()
    print("Generated RQ_Convergence_Types.png")

    # 2. Statistical Validation Gap (Figure 6 in text)
    # Data: Partial (55), None (7), Comprehensive (0)
    # We can plot this as a bar chart
    data_stat = {
        'Validation Level': ['Partial Validation', 'No Validation', 'Comprehensive'],
        'Count': [55, 7, 0]
    }
    df_stat = pd.DataFrame(data_stat)
    
    plt.figure(figsize=(8, 6))
    sns.barplot(x='Validation Level', y='Count', data=df_stat, palette='Reds_r')
    plt.title('Statistical Validation Rigor (The "Reproducibility Crisis")')
    plt.ylabel('Number of Papers')
    plt.savefig(os.path.join(FIGURES_DIR, "RQ_Statistical_Validation.png"))
    plt.close()
    print("Generated RQ_Statistical_Validation.png")

    # 3. Research Gap Analysis Summary (Figure 7 in text)
    # Data: Gateway (93.6%), Validation (96.8%), Coordination (95.2%), Statistical (100% for comprehensive)
    gaps = ['Gateway Correction\nUnderutilization', 'Validation-Based\nQuality Neglect', 'Two-Stage\nCoordination Absence', 'Statistical Rigor\nDeficiency']
    severity = [93.6, 96.8, 95.2, 100.0]
    
    plt.figure(figsize=(10, 6))
    ax = sns.barplot(x=gaps, y=severity, color='#e74c3c')
    plt.title('Critical Research Gaps Severity (%)')
    plt.ylabel('Gap Severity (% of papers failing)')
    plt.ylim(0, 105)
    
    # Add text labels
    for i, v in enumerate(severity):
        ax.text(i, v + 1, f"{v}%", ha='center', fontweight='bold')
        
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURES_DIR, "RQ_Gap_Analysis_Summary.png"))
    plt.close()
    print("Generated RQ_Gap_Analysis_Summary.png")

if __name__ == "__main__":
    generate_missing_figures()
