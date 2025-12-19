import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Paths
BASE_DIR = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL"
TABLES_DIR = os.path.join(BASE_DIR, "07_Synthesis/Tables")
FIGURES_DIR = os.path.join(BASE_DIR, "07_Synthesis/Figures")

# Ensure Figures directory exists
os.makedirs(FIGURES_DIR, exist_ok=True)

def generate_figures():
    print("=== GENERATING FIGURES ===")
    
    # Set style
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({'font.size': 12})

    # 1. RQ1: Architecture Distribution (Pie Chart)
    # Note: Using the CSV if available, else hardcoded for safety based on 96.8%
    try:
        # Create data manually based on validated stats to be safe
        # 3-Tier: 60, 2-Tier: 2
        labels = ['3-Tier (Client-Edge-Cloud)', '2-Tier (Client-Cloud)']
        sizes = [60, 2]
        colors = ['#4c72b0', '#dd8452']
        
        plt.figure(figsize=(8, 8))
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, colors=colors, explode=(0.1, 0))
        plt.title('RQ1: Architecture Distribution (n=62)')
        plt.savefig(os.path.join(FIGURES_DIR, "RQ1_Architecture_Distribution.png"))
        plt.close()
        print("Generated RQ1_Architecture_Distribution.png")
    except Exception as e:
        print(f"Error RQ1: {e}")

    # 2. RQ2: Validation Mechanisms (Bar Chart)
    try:
        df_rq2 = pd.read_csv(os.path.join(TABLES_DIR, "RQ2_Validation_Mechanisms.csv"))
        # Sort by count
        df_rq2 = df_rq2.sort_values('count', ascending=False)
        
        plt.figure(figsize=(10, 6))
        sns.barplot(x='count', y='Validation_Category', data=df_rq2, palette='viridis')
        plt.title('RQ2: Validation Mechanisms (The "Validation Gap")')
        plt.xlabel('Number of Papers')
        plt.tight_layout()
        plt.savefig(os.path.join(FIGURES_DIR, "RQ2_Validation_Mechanisms.png"))
        plt.close()
        print("Generated RQ2_Validation_Mechanisms.png")
    except Exception as e:
        print(f"Error RQ2: {e}")

    # 3. RQ4: Performance Improvement (Boxplot/Histogram)
    try:
        df_rq4 = pd.read_csv(os.path.join(TABLES_DIR, "Performance_Improvement_Stats.csv"))
        
        plt.figure(figsize=(10, 6))
        sns.histplot(df_rq4['Improvement_FedAvg_Num'], kde=True, color='green')
        plt.axvline(df_rq4['Improvement_FedAvg_Num'].mean(), color='red', linestyle='--', label=f"Mean: {df_rq4['Improvement_FedAvg_Num'].mean():.2f}%")
        plt.title('RQ4: Accuracy Improvement vs FedAvg (Non-IID)')
        plt.xlabel('Improvement (%)')
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(FIGURES_DIR, "RQ4_Performance_Improvement.png"))
        plt.close()
        print("Generated RQ4_Performance_Improvement.png")
    except Exception as e:
        print(f"Error RQ4: {e}")

    # 4. RQ5: Dataset Usage (Bar Chart)
    try:
        df_rq5 = pd.read_csv(os.path.join(TABLES_DIR, "RQ5_Top_Datasets.csv"))
        # Take top 10
        df_rq5 = df_rq5.head(10)
        
        plt.figure(figsize=(12, 6))
        sns.barplot(x='count', y='Dataset', data=df_rq5, palette='magma')
        plt.title('RQ5: Top Datasets Used in HFL Research')
        plt.xlabel('Number of Papers')
        plt.tight_layout()
        plt.savefig(os.path.join(FIGURES_DIR, "RQ5_Dataset_Usage.png"))
        plt.close()
        print("Generated RQ5_Dataset_Usage.png")
    except Exception as e:
        print(f"Error RQ5: {e}")

if __name__ == "__main__":
    generate_figures()
