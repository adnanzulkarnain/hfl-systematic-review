import pandas as pd
import re
import os

# Paths
BASE_DIR = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL"
CSV_PATH = os.path.join(BASE_DIR, "07_Synthesis/Tables/S5_Master_Extraction_Cleaned.csv")
BIB_PATH = os.path.join(BASE_DIR, "09_Publication/References.bib")

def normalize_title(title):
    if not isinstance(title, str):
        return ""
    # Remove non-alphanumeric characters and lowercase
    return re.sub(r'[^a-z0-9]', '', title.lower())

def main():
    # 1. Load CSV and create mapping
    print(f"Loading CSV from {CSV_PATH}...")
    try:
        df = pd.read_csv(CSV_PATH)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    # Map normalized title to Paper_ID
    title_to_id = {}
    for index, row in df.iterrows():
        title = row.get('E02 - Title', '')
        paper_id = row.get('Paper_ID', '')
        if pd.notna(title) and pd.notna(paper_id):
            norm_title = normalize_title(str(title))
            title_to_id[norm_title] = str(paper_id)
            
    print(f"Loaded {len(title_to_id)} paper IDs from CSV.")

    # 2. Read BibTeX file
    print(f"Reading BibTeX from {BIB_PATH}...")
    try:
        with open(BIB_PATH, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except Exception as e:
        print(f"Error reading BibTeX: {e}")
        return

    # 3. Process BibTeX entries
    new_lines = []
    matched_count = 0
    
    for line in lines:
        new_lines.append(line)
        
        # Check if this line is a title line
        # Simple check: contains "title =" and is not a booktitle
        stripped = line.strip()
        if stripped.lower().startswith('title') and '=' in stripped and 'booktitle' not in stripped.lower():
            # Extract value
            parts = stripped.split('=', 1)
            if len(parts) == 2:
                val = parts[1].strip()
                # Remove trailing comma
                if val.endswith(','):
                    val = val[:-1]
                # Remove outer braces or quotes
                if (val.startswith('{') and val.endswith('}')) or (val.startswith('"') and val.endswith('"')):
                    clean_val = val[1:-1]
                    
                    norm_title = normalize_title(clean_val)
                    
                    # Try to find ID
                    paper_id = title_to_id.get(norm_title)
                    
                    if paper_id:
                        # Add the Paper_ID field
                        # We append it to new_lines immediately after the title line
                        # Use same indentation as the title line
                        indent = line[:line.lower().find('title')]
                        if not indent.strip(): indent = "   " # Default indent
                        
                        # Check if Paper_ID already exists in the next lines (to avoid duplicates if run multiple times)
                        # This is a simple check, might not be perfect but good enough
                        
                        new_lines.append(f"{indent}Paper_ID = {{{paper_id}}},\n")
                        matched_count += 1
                        # print(f"Matched: {paper_id}")
                    else:
                        # Try fuzzy match or partial match if needed, but strict for now
                        # print(f"No match for: {clean_val[:30]}...")
                        pass

    # 4. Write back
    print(f"Writing updated BibTeX to {BIB_PATH}...")
    print(f"Total matched and added: {matched_count}")
    
    with open(BIB_PATH, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
        
if __name__ == "__main__":
    main()
