import re
import collections

bib_path = "/Users/macbook/Library/CloudStorage/GoogleDrive-adnan.zulkarnain@ubhinus.ac.id/My Drive/S3 UM/LOGIC_Blueprint_Files/FINAL/09_Publication/References.bib"

with open(bib_path, 'r') as f:
    content = f.read()

# Extract keys and Paper_IDs
entries = re.findall(r'@\w+\{([^,]+),', content)
paper_ids = re.findall(r'Paper_ID\s*=\s*\{([^}]+)\}', content)

print(f"Total entries found: {len(entries)}")
print(f"Total Paper_IDs found: {len(paper_ids)}")

# Check for duplicate keys
key_counts = collections.Counter(entries)
duplicates = [key for key, count in key_counts.items() if count > 1]

if duplicates:
    print("\nDuplicate Keys found:")
    for key in duplicates:
        print(f"- {key} (Count: {key_counts[key]})")
else:
    print("\nNo duplicate keys found.")

# Map Paper_ID to Key (handling duplicates)
# We need to parse entry by entry to associate Paper_ID with Key
entry_pattern = re.compile(r'@\w+\{([^,]+),(.*?)Paper_ID\s*=\s*\{([^}]+)\}', re.DOTALL)
# This regex is a bit fragile if Paper_ID is not at the end or if there are nested braces.
# Let's do a simpler line-by-line state machine parser.

key_to_paper_id = {}
paper_id_to_key = {}
current_key = None

lines = content.split('\n')
for line in lines:
    line = line.strip()
    if line.startswith('@'):
        match = re.match(r'@\w+\{([^,]+),', line)
        if match:
            current_key = match.group(1)
    elif 'Paper_ID' in line and current_key:
        match = re.search(r'Paper_ID\s*=\s*\{([^}]+)\}', line)
        if match:
            pid = match.group(1)
            key_to_paper_id[current_key] = pid
            # If key is duplicate, we might overwrite, but we want to detect that.
            if pid in paper_id_to_key:
                print(f"Warning: Paper_ID {pid} already mapped to {paper_id_to_key[pid]}")
            paper_id_to_key[pid] = current_key

print("\nPaper_ID Mapping (First 10):")
for pid in list(paper_id_to_key.keys())[:10]:
    print(f"{pid} -> {paper_id_to_key[pid]}")

# Check specifically for Zhang2023
print("\nChecking Zhang2023:")
zhang_entries = [i for i, x in enumerate(entries) if x == 'Zhang2023']
print(f"Zhang2023 appears at indices: {zhang_entries}")

