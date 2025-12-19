import re
import os

bib_path = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL/09_Publication/References.bib"
md_path = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL/09_Publication/03_Section_Results.md"

def parse_bib(path):
    db = {}
    with open(path, 'r') as f:
        content = f.read()
    
    entries = content.split('@')
    for entry in entries:
        if not entry.strip(): continue
        
        lines = entry.split('\n')
        key_match = re.match(r'^[a-zA-Z]+\{([^,]+),', lines[0])
        if not key_match: continue
        key = key_match.group(1)
        
        paper_id = None
        author = None
        
        for line in lines:
            if 'Paper_ID' in line:
                m = re.search(r'Paper_ID\s*=\s*\{([^}]+)\}', line)
                if m: paper_id = m.group(1)
            if 'author' in line and not author:
                m = re.search(r'author\s*=\s*\{([^}]+)\}', line)
                if m: 
                    full_authors = m.group(1)
                    first_author = full_authors.split(' and ')[0].strip()
                    # Extract last name
                    if ',' in first_author:
                        last_name = first_author.split(',')[0].strip()
                    else:
                        last_name = first_author.split(' ')[-1].strip()
                    author = last_name

        if paper_id:
            db[paper_id] = {'key': key, 'author': author}
            
    return db

db = parse_bib(bib_path)
print(f"Loaded {len(db)} papers from BibTeX.")

with open(md_path, 'r') as f:
    content = f.read()

# Function to replace citation ID with Key and fix author if present
def replace_citation(match):
    full_match = match.group(0)
    # Check if it's "Author et al. \cite{ID}"
    name_match = re.match(r'([A-Z][a-z]+) et al\. \\cite\{([A-Z0-9]+)\}', full_match)
    
    if name_match:
        cited_name = name_match.group(1)
        paper_id = name_match.group(2)
        
        if paper_id in db:
            correct_key = db[paper_id]['key']
            correct_author = db[paper_id]['author']
            
            if correct_author and cited_name != correct_author:
                print(f"Fixing author mismatch: {cited_name} -> {correct_author} for ID {paper_id} ({correct_key})")
                return f"{correct_author} et al. \\cite{{{correct_key}}}"
            else:
                return f"{cited_name} et al. \\cite{{{correct_key}}}"
        else:
            return full_match # ID not found
            
    # Check if it's just "\cite{ID}"
    cite_match = re.match(r'\\cite\{([A-Z0-9]+)\}', full_match)
    if cite_match:
        paper_id = cite_match.group(1)
        if paper_id in db:
            correct_key = db[paper_id]['key']
            print(f"Replacing ID: {paper_id} -> {correct_key}")
            return f"\\cite{{{correct_key}}}"
            
    return full_match

# Regex to match "Name et al. \cite{ID}" OR "\cite{ID}"
# We need to be careful not to match existing valid citations like \cite{Zhang2023}
# IDs are typically A01, B15, etc. (Short alphanumeric)
# Valid keys are typically AuthorYear (Longer)
# Let's assume IDs are 2-4 chars, starting with A or B usually.

pattern = r'([A-Z][a-z]+ et al\. \\cite\{[A-Z0-9]+\}|\\cite\{[A-Z0-9]+\})'

def callback(match):
    s = match.group(0)
    # Check if the content inside \cite{} looks like an ID (e.g. A01, B15) or a Key (Zhang2023)
    m = re.search(r'\\cite\{([^}]+)\}', s)
    if m:
        inner = m.group(1)
        if inner in db: # It is a known ID
            return replace_citation(match)
        # If it's not in db as an ID, maybe it's already a key or unknown.
        # We leave it alone.
    return s

new_content = re.sub(pattern, callback, content)

if new_content != content:
    with open(md_path, 'w') as f:
        f.write(new_content)
    print("Updated markdown file.")
else:
    print("No changes made.")
