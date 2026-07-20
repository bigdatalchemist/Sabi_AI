import json
import re
import argparse


# ---------- PATTERNS ---------- #

JOURNAL_PATTERNS = [
    r'^\s*(International Journal.*)$',
    r'Volume\s+\d+.*',
    r'ISSN[:\s]+\d+',
    r'www\.\S+',
]

PAGE_PATTERNS = [
    r'^\d+\s*\|\s*Page',
    r'^\d+\s*Page$',
]

CITATION_PATTERNS = [
    r'^\d+\s+[A-Z][a-z]+,',
    r'\bop\. cit\.',
    r'\bff\.\s*\d+',
]

INDEX_PATTERN = re.compile(r'^([A-Z][a-z]+,?\s+\d+\.?)$')


# ---------- CLEANING FUNCTIONS ---------- #

def fix_pdf_artifacts(text):
    # Remove (cid:x) artifacts
    text = re.sub(r'\(cid:\d+\)', '', text)

    # Remove control chars EXCEPT newline and tab
    text = re.sub(r'[^\x20-\x7E\n\t]', '', text)

    return text

def remove_journal_noise(text):
    lines = text.splitlines()
    cleaned = []

    for line in lines:
        if any(re.search(p, line, re.IGNORECASE) for p in JOURNAL_PATTERNS):
            continue
        cleaned.append(line)

    return "\n".join(cleaned)


def remove_page_artifacts(text):
    lines = text.splitlines()
    cleaned = []
    for line in lines:
        if any(re.match(p, line.strip()) for p in PAGE_PATTERNS):
            continue
        cleaned.append(line)
    return "\n".join(cleaned)


def remove_citations(text):
    lines = text.splitlines()
    cleaned = []

    for line in lines:
        # Remove full citation lines
        if re.match(r'^\d+\s+[A-Z][a-z]+,', line.strip(), re.IGNORECASE):
            continue

        # Remove inline citation fragments safely
        line = re.sub(r'\bop\. cit\.', '', line, flags=re.IGNORECASE)
        line = re.sub(r'\bff\.\s*\d+', '', line, flags=re.IGNORECASE)

        cleaned.append(line)

    return "\n".join(cleaned)

def remove_index_sections(text):
    lines = text.splitlines()
    cleaned = []
    index_like_count = 0

    for line in lines:
        if INDEX_PATTERN.match(line.strip()):
            index_like_count += 1
        else:
            cleaned.append(line)

    # If too many index-like lines, drop them entirely
    if index_like_count > 10:
        return "\n".join(cleaned)

    return text


def normalize_spacing(text):
    # Only fix excessive spaces, don't destroy structure
    text = re.sub(r'[ \t]+', ' ', text)

    # Preserve existing newlines
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()


# ---------- MAIN CLEAN FUNCTION ---------- #

def clean_content(text):
    text = fix_pdf_artifacts(text)
    text = remove_journal_noise(text)
    text = remove_page_artifacts(text)
    text = remove_citations(text)
    text = remove_index_sections(text)
    text = normalize_spacing(text)

    return text


# ---------- PIPELINE ---------- #

def safe_load(line, line_num):
    try:
        return json.loads(line)
    except json.JSONDecodeError as e:
        print(f"[ERROR] Line {line_num}: {e}")

        # Attempt repair
        try:
            fixed = line.replace('\n', ' ').replace('\r', ' ')
            return json.loads(fixed)
        except:
            print(f"[SKIPPED] Line {line_num} could not be repaired")
            return None

def process_file(input_path, output_path):
    count = 0

    with open(input_path, 'r', encoding='utf-8') as infile, \
         open(output_path, 'w', encoding='utf-8') as outfile:

        for line_num, line in enumerate(infile, 1):
            try:       
                record = safe_load(line, line_num)
                if record is None:
                    continue

                content = record.get("content", "")

                if content:
                    cleaned = clean_content(content)

                    # SAFETY CHECK (do not destroy content)
                    if len(cleaned) < 200:
                        print(f"[WARNING] Line {line_num}: cleaning too aggressive, reverting")
                        cleaned = content

                    record["content"] = cleaned

                outfile.write(json.dumps(record, ensure_ascii=False) + "\n")
                count += 1

            except Exception as e:
                print(f"[ERROR] Line {line_num}: {e}")

    print(f"\n✅ Done. Processed {count} records.")


# ---------- CLI ---------- #

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--output", required=True, help="Output JSONL file")

    args = parser.parse_args()

    process_file(args.input, args.output)