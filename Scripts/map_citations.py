import re
import os

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIB_PATH = os.path.join(BASE_DIR, "References.bib")
INTRO_PATH = os.path.join(BASE_DIR, "01_Section_Introduction.md")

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
                # If not in BibTeX, use generic placeholder
                new_refs.append("[ref]")
                
        return " ".join(new_refs)


    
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
