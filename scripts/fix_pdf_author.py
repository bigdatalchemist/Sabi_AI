import json
import re

def extract_clean_author(content: str) -> str:
    """Extract a plausible author from the first few lines of content."""
    
    lines = content.splitlines()[:15]  # Look at top 15 lines

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        # Skip lines with obvious section keywords
        if re.search(r'\b(Abstract|INTRODUCTION|SECTION|Keywords?)\b', stripped, re.IGNORECASE):
            continue

        # Remove URLs or DOI noise
        stripped = re.sub(r'https?://\S+', '', stripped)

        # Remove trailing symbols like *, †
        stripped = re.sub(r'[\*\†\‡]+$', '', stripped)

        # Remove extra whitespace
        stripped = " ".join(stripped.split())

        # Match typical author patterns (2–3 capitalized words)
        match = re.match(r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})$', stripped)
        if match:
            return match.group(1)

        # Match "by Author Name"
        match = re.search(r'\bby\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})', stripped, re.IGNORECASE)
        if match:
            return match.group(1)

    return ""


def clean_author(author: str) -> str:
    """Final cleanup and validation."""
    if not author:
        return ""

    # Remove section leakage
    author = re.sub(r'\b(Abstract|Introduction)\b.*', '', author, flags=re.IGNORECASE)

    # Remove non-name characters
    author = re.sub(r'[^A-Za-z\s]', '', author)

    author = " ".join(author.split())

    # Final validation: must look like a name
    if not re.match(r'^[A-Z][a-z]+(\s+[A-Z][a-z]+){1,2}$', author):
        return ""

    return author


def main():
    input_file = "data/cleaned/pdf_dataset_titles_fixed.jsonl"
    output_file = "data/cleaned/pdf_dataset_authors_fixed.jsonl"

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
        print(f"Current author: {rec.get('author', '')}")

        suggested = extract_clean_author(rec['content'])
        suggested = clean_author(suggested)

        if suggested and suggested != rec.get('author', ''):
            print(f"Suggested author: {suggested}")
        else:
            suggested = None

        action = input("Options: [k] keep, [s] use suggested, [m] manually edit, [n] next (keep): ").strip().lower()

        if action == 's' and suggested:
            rec['author'] = suggested
            print(f"→ Author updated to: {suggested}")
        elif action == 'm':
            new_author = input("Enter author name: ").strip()
            if new_author:
                rec['author'] = new_author
                print(f"→ Author updated to: {new_author}")
        elif action == 'k':
            print("→ Keeping current author.")
        else:
            print("→ Keeping current author.")

        # Save incrementally
        with open(output_file, "a", encoding="utf-8") as out:
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")

        print("→ Record saved.")

    print(f"\n Done. Fixed records saved to {output_file}")


if __name__ == "__main__":
    main()