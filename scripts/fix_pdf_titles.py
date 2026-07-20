import json
import re

def extract_clean_title(content: str) -> str:
    """Extract a plausible title from the first few lines of content."""
    lines = content.splitlines()
    for line in lines[:10]:
        stripped = line.strip()
        if not stripped:
            continue
        # Skip lines that are just numbers, punctuation, or very short
        if re.match(r'^[\d\W]+$', stripped):
            continue
        if len(stripped) < 10:
            continue
        # Stop at lines that indicate start of abstract or section
        if re.search(r'\b(Abstract|INTRODUCTION|SECTION|Keywords?)\b', stripped, re.IGNORECASE):
            break
        # Clean up common prefixes like ISSN or page numbers
        cleaned = re.sub(r'^\s*[\d\-]+\s*', '', stripped)
        # Remove trailing punctuation that isn't part of the title
        cleaned = re.sub(r'[.:;]$', '', cleaned)
        if cleaned and len(cleaned) > 5:
            return cleaned
    return ""

def main():
    input_file = "data/cleaned/pdf_dataset.jsonl"  
    output_file = "data/cleaned/pdf_dataset_titles_fixed.jsonl"

    try:
        with open(input_file, "r", encoding="utf-8") as f:
            records = [json.loads(line) for line in f]
    except FileNotFoundError:
        print(f"File not found: {input_file}")
        return

    print(f"Loaded {len(records)} records.\n")
    
    for i, rec in enumerate(records):
        print(f"\n[{i+1}/{len(records)}]")
        print(f"Filename: {rec['url'].split('/')[-1]}")
        print(f"Current title: {rec['title']}")
        
        # Get a clean suggested title
        suggested = extract_clean_title(rec['content'])
        if suggested and suggested != rec['title']:
            # Show only first 80 chars of suggested to avoid clutter
            display_suggested = suggested[:80] + "..." if len(suggested) > 80 else suggested
            print(f"Suggested title: {display_suggested}")
        else:
            suggested = None
        
        action = input("Options: [k] keep, [s] use suggested, [m] manually edit, [n] next (keep): ").strip().lower()
        
        if action == 's' and suggested:
            rec['title'] = suggested
            print(f"→ Title updated to: {suggested[:80]}...")
        elif action == 'm':
            new_title = input("Enter new title: ").strip()
            if new_title:
                rec['title'] = new_title
                print(f"→ Title updated to: {new_title[:80]}...")
        elif action == 'k':
            print("→ Keeping current title.")
        else:
            print("→ Keeping current title.")
        
        # Append to output file (safe, incremental)
        with open(output_file, "a", encoding="utf-8") as out:
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print("→ Record saved.")

    print(f"\n✅ Done. Fixed records saved to {output_file}")

if __name__ == "__main__":
    main()