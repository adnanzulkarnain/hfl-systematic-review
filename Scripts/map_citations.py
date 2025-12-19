import re
import os

# Paths
BASE_DIR = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL"
BIB_PATH = os.path.join(BASE_DIR, "09_Publication/References.bib")
INTRO_PATH = os.path.join(BASE_DIR, "09_Publication/01_Section_Introduction.md")

def map_citations():
    print("=== CITATION MAPPING ===")
    
    # 1. Parse BibTeX to get Key -> Paper_ID mapping
    bib_map = {}
    try:
        with open(BIB_PATH, 'r') as f:
            content = f.read()
            # Regex to find @article{Key, ... Paper_ID = {ID}}
            # This is a bit complex because Paper_ID is inside the entry.
            # Let's split by @
            entries = content.split('@')[1:]
            for entry in entries:
                lines = entry.split('\n')
                key = lines[0].split('{')[1].split(',')[0].strip()
                paper_id = None
                for line in lines:
                    if 'Paper_ID' in line:
                        # Extract ID inside {}
                        match = re.search(r'Paper_ID\s*=\s*{([^}]+)}', line)
                        if match:
                            paper_id = match.group(1)
                            break
                
                if paper_id:
                    bib_map[key] = paper_id
                    
    except Exception as e:
        print(f"Error reading BibTeX: {e}")
        return

    print(f"Found {len(bib_map)} mapped citations.")
    
    # 2. Read Introduction
    with open(INTRO_PATH, 'r') as f:
        intro_text = f.read()
        
    # 3. Find citations in text (Format: (AuthorYear) or [ref])
    # We look for patterns like (McMahan2017) or (Wu2023)
    # And replace them with [Paper_ID] if in map, or [ref] if not.
    
    # Regex for (AuthorYear)
    # Assuming citations are like (NameYear) or (NameYear, NameYear)
    
    def replace_citation(match):
        citation_block = match.group(1) # Content inside parens
        refs = [r.strip() for r in citation_block.split(',')]
        new_refs = []
        
        for r in refs:
            if r in bib_map:
                new_refs.append(f"[{bib_map[r]}]")
            else:
                # Keep original if not found, or change to [ref]?
                # User said: "if indeed need ref but not in bib, write [ref]"
                # But (McMahan2017) is a specific ref.
                # If it's not in our HFL dataset, it's likely a general ref.
                # I will leave general refs as [ref] if requested, or keep (NameYear) if it's a standard citation style.
                # User instruction: "jika memang butuh referensi tetapi belum ada pada references.bib sebaiknya ditulis seperti ini [ref]"
                # So if (McMahan2017) is not in bib, replace with [ref].
                new_refs.append("[ref]")
                
        return " ".join(new_refs)

    # This regex is risky if it matches normal text in parens.
    # Let's target specific known citations from the text first to be safe.
    # Or use a pattern that looks like a citation key (Capital letter, letters, 4 digits).
    
    # Better approach: Iterate through the bib_map keys and replace them in the text.
    # Then handle the remaining (NameYear) patterns.
    
    new_text = intro_text
    
    # First, replace known keys
    for key, pid in bib_map.items():
        # Replace (Key) -> ([PID])
        new_text = new_text.replace(f"({key})", f"[{pid}]")
        # Replace (Key, -> ([PID],
        new_text = new_text.replace(f"({key},", f"[{pid}],")
        # Replace , Key) -> , [PID])
        new_text = new_text.replace(f", {key})", f", [{pid}])")
        # Replace Key inside text if used as noun? Usually citations are in parens.
        
    # Now handle remaining (NameYear) that were not replaced.
    # Regex: \([A-Z][a-zA-Z]+20[12][0-9]\)
    # This matches (Name2017) to (Name2029)
    
    def sub_unknown(m):
        # Check if it's already a [PID]
        if '[' in m.group(0): return m.group(0)
        return "[ref]"
        
    # new_text = re.sub(r'\([A-Z][a-zA-Z]+20[12][0-9]\)', sub_unknown, new_text)
    
    # Actually, let's just print the mapping for now so I can manually verify/apply in the edit step.
    # Automated replacement is dangerous without review.
    
    print("\nMapping to apply:")
    for key, pid in bib_map.items():
        if key in intro_text:
            print(f"Found {key} -> Replace with [{pid}]")
            
    # Also check for [ref] placeholders
    ref_count = intro_text.count('[ref]')
    print(f"\nExisting [ref] placeholders: {ref_count}")

if __name__ == "__main__":
    map_citations()
