#!/usr/bin/env python3
"""
reclean_content_final.py

Reads a JSONL file (e.g., pdf_dataset_final.jsonl) where title and author are already fixed,
cleans only the 'content' field to remove leading metadata, OCR garbage, broken lines,
and adds consistent [SECTION: ...] markers. Writes a new JSONL with the cleaned content.

Usage:
    python reclean_content_final.py --input data/cleaned/pdf_dataset_final.jsonl --output data/cleaned/pdf_dataset_ultraclean1.jsonl
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import List, Optional


# OCR CORRECTIONS (add more as you discover them)
OCR_REPLACEMENTS = [
    # Common misspellings observed in your PDFs
    (r'\bpost([A-Z])', r'post-\1'),           # postSecond → post-Second
    (r'\btorn\b', r'from'),                   # torn → from (common in Biafra doc)
    (r'\btom\b', r'from'),                    # tom → from
    (r'\bnots\b', r'riots'),                  # nots → riots
    (r'\bretum\b', r'return'),
    (r'\barnve\b', r'arrive'),
    (r'\bwestem\b', r'western'),
    (r'\bmatenalist\b', r'materialist'),
    (r'\bgovemment\b', r'government'),
    (r'\bimpenal\b', r'imperial'),
    (r'\bintemal\b', r'internal'),
    (r'\bagncultural\b', r'agricultural'),
    (r'\bpnmanly\b', r'primarily'),
    (r'\bkemel\b', r'kernel'),
    (r'\bhistonographical\b', r'historiographical'),
    (r'\battnbuted\b', r'attributed'),
    (r'\bpnmary\b', r'primary'),
    (r'\bcnticisms\b', r'criticisms'),
    (r'\bauthonties\b', r'authorities'),
    (r'\bventable\b', r'veritable'),
    (r'\bbeneficianes\b', r'beneficiaries'),
    (r'\bexpatnate\b', r'expatriate'),
    (r'\bintermedianes\b', r'intermediaries'),
    (r'\bprepanng\b', r'preparing'),
    (r'\bprospenty\b', r'prosperity'),
    (r'\bseventy\b', r'severity'),
    (r'\baltemative\b', r'alternative'),
    (r'\bdunng\b', r'during'),
    (r'\bdenved\b', r'derived'),
    (r'\bpaupenzed\b', r'pauperized'),
    (r'\btnggers\b', r'triggers'),
    (r'\bdistnbuted\b', r'distributed'),
    (r'\bcontnbuted\r', r'contributed'),
    # Smart quotes and mojibake
    (r'‚Äô', "'"),
    (r'‚Äì', '–'),
    (r'‚Äî', '—'),
    (r'„', '"'),
    (r'“', '"'),
    (r'”', '"'),
    # Specific garbles from the trade-and-politics book
    (r'Sys&s\?', 'Studies'),
    (r'■', ''),
    (r'DU CT! OX', ''),
    (r'ECONO IT E CAL HISTORY', 'Economic History'),
    (r'ERIA ONWUKA', 'Nigeria K. Onwuka'),
]

# METADATA STRIPPING PATTERNS
METADATA_PATTERNS = [
    r'^\s*ISSN\s+[\d\-]+',                     # ISSN lines
    r'^\s*DOI\s+10\.\d+/',                    # DOI lines
    r'^\s*©\s+',                              # Copyright
    r'^\s*(Springer|Elsevier|Taylor & Francis|Oxford University Press)',
    r'^\s*(Volume|Vol\.)\s+\d+',              # Volume lines
    r'^\s*Page\s+\d+\s+of\s+\d+',             # Page X of Y
    r'^\s*OXFORD\s*\*',                       # Oxford press marker
    r'^\s*BLANK\s+PAGE',                      # Blank page markers
    r'^\s*(Department|Faculty|University|Email|E-mail)\b', # common metadata lines
    r'^\s*Corresponding\s+author\b', # Corresponding author lines
    r'^\s*Received\s+\d{4}', # Received date lines
]

def strip_leading_metadata(text: str) -> str:
    """Remove everything before the first section marker or abstract header."""
    lines = text.splitlines()
    start_idx = 0
    
    max_skip = 20  # never skip more than 20 lines

    for i, line in enumerate(lines):
        if i > max_skip:
            return text  # give up and return original if no markers found within first 20 lines
        stripped = line.strip()
        # Stop at first section marker
        if re.match(r'\[SECTION:\s*(ABSTRACT|INTRODUCTION|METHODOLOGY|CONCLUSION|KEYWORDS)\]', stripped, re.I):
            start_idx = i
            break
        # Stop at plain all-caps headers (e.g., "ABSTRACT", "INTRODUCTION")
        if re.match(r'^(ABSTRACT|INTRODUCTION|METHODOLOGY|RESULTS|DISCUSSION|CONCLUSION|KEYWORDS)$', stripped, re.I):
            start_idx = i
            break
        # If we've passed line 15 and still no marker, assume content starts around line 10
        if i >= 15 and len(stripped) > 50 and re.search(r'[a-z]{5,}', stripped):
            # Find the first line that looks like real text (not all-caps, not short)
            start_idx = i
            break
    
    # Also remove any lines that match known metadata patterns (even after start)
    cleaned_lines = []
    for line in lines[start_idx:]:
        if any(re.match(pat, line.strip(), re.I) for pat in METADATA_PATTERNS):
            continue
        cleaned_lines.append(line)

    cleaned_text = '\n'.join(cleaned_lines)

    # FINAL SAFETY CHECK
    if len(cleaned_text) < 300:
        return text  # fallback to original if we stripped too much
    return cleaned_text


# LINE AND CHARACTER CLEANING
def remove_garbage_lines(text: str) -> str:
    """Remove lines that are mostly non-alphanumeric or obvious OCR garbage."""
    lines = text.splitlines()
    cleaned = []
    for line in lines:
        if not line.strip():
            cleaned.append(line)
            continue
        # Remove lines with high proportion of non-printable or symbol characters
        non_alnum = sum(1 for ch in line if not (ch.isalnum() or ch.isspace() or ch in '.,;:!?-_\'"()[]{}'))
        if len(line) > 0 and non_alnum / len(line) > 0.4:
            continue
        # Remove lines that are just repeated punctuation or dashes
        if re.match(r'^[\s\-=*_\.]+$', line):
            continue
        cleaned.append(line)
    return '\n'.join(cleaned)

def fix_hyphenated_line_breaks(text: str) -> str:
    """Join words split by hyphen at line break."""
    return re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)

def merge_broken_lines(text: str) -> str:
    """Merge lines that were broken without a hyphen, but only if they don't end with sentence punctuation."""
    lines = text.splitlines()
    merged = []
    i = 0
    while i < len(lines):
        current = lines[i].rstrip()
        if not current:
            merged.append(current)
            i += 1
            continue
        # Look ahead to merge if current line doesn't end with punctuation
        while i + 1 < len(lines) and not re.search(r'[.!?;:]$', current):
            next_line = lines[i + 1].strip()
            if not next_line:
                break
            # Stop if next line starts with a section marker or all-caps header
            if re.match(r'(\[SECTION:|^(ABSTRACT|INTRODUCTION|METHODOLOGY|CONCLUSION|KEYWORDS)\b)', next_line, re.I):
                break
            current += " " + next_line
            i += 1
        merged.append(current)
        i += 1
    return '\n'.join(merged)

def normalize_whitespace(text: str) -> str:
    """Collapse multiple spaces, tabs, and newlines."""
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

# SECTION MARKER INSERTION
def is_valid_section_context(line: str) -> bool:
    """Check if a line is likely a true section header."""
    stripped = line.strip()

    # Must be short (headers are short)
    if len(stripped) > 40:
        return False

    # Must not contain many lowercase words (sentences do)
    if sum(1 for w in stripped.split() if w.islower()) > 2:
        return False

    # Must not continue into a long sentence
    if re.search(r'\b(of|the|and|in)\b', stripped, re.IGNORECASE):
        return False

    return True

def add_section_markers(text: str) -> str:
    """Insert [SECTION: ...] markers before common section headers."""
    # We look for lines that match common section names and are in a valid context
    lines = text.splitlines()
    result = []
    # List of headers and their canonical labels
    headers = {
        r'^abstract\b': 'ABSTRACT',
        r'^introduction\b': 'INTRODUCTION',
        r'^methodology\b': 'METHODOLOGY',
        r'^results\b': 'RESULTS',
        r'^discussion\b': 'DISCUSSION',
        r'^conclusion\b': 'CONCLUSION',
    }
    for line in lines:
        stripped = line.strip().lower()

        matched = False
        for key, label in headers.items():
            if stripped.startswith(key) and is_valid_section_context(line):
                result.append(f"\n\n[SECTION: {label}]\n\n")
                matched = True
                break

        result.append(line)

    return "\n".join(result)

def normalize_section_markers(text: str) -> str:
    """Ensure consistent spacing inside markers."""
    return re.sub(r'\[\s*SECTION:\s*(.*?)\s*\]', r'[SECTION: \1]', text)


# MAIN CLEANING FUNCTION
def clean_content(raw_content: str) -> str:
    """Apply all cleaning steps in the correct order."""
    if not raw_content:
        return ""
    
    text = raw_content
    
    # 1. Apply OCR corrections
    for pattern, repl in OCR_REPLACEMENTS:
        text = re.sub(pattern, repl, text, flags=re.IGNORECASE)
    
    # 2. Fix hyphenated line breaks
    text = fix_hyphenated_line_breaks(text)
    
    # 3. Remove garbage lines (OCR artifacts)
    text = remove_garbage_lines(text)
    
    # 4. Strip leading metadata (before section markers)
    text = strip_leading_metadata(text)
    
    # 5. Merge broken lines (now that metadata is gone)
    text = merge_broken_lines(text)
    
    # 6. Add section markers
    text = add_section_markers(text)
    # catch inline sections (critical improvement)
    text = re.sub(
    r'(?<!\[SECTION:\s)(?:^|\n)\s*(Abstract|Introduction|Methodology|Results|Discussion|Conclusion)\b\s+',
    r'\n\n[SECTION: \1]\n\n',
    text,
    flags=re.IGNORECASE
    )
    text = normalize_section_markers(text)
    
    # 7. Final whitespace cleanup
    text = normalize_whitespace(text)
    
    return text


# SCRIPT ENTRY POINT
def main():
    parser = argparse.ArgumentParser(description="Re-clean content in JSONL without touching title/author")
    parser.add_argument("--input", required=True, help="Input JSONL file (with good titles/authors)")
    parser.add_argument("--output", required=True, help="Output JSONL file with cleaned content")
    args = parser.parse_args()
    
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}")
        sys.exit(1)
    
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    processed = 0
    with open(input_path, 'r', encoding='utf-8') as infile, \
         open(output_path, 'w', encoding='utf-8') as outfile:
        
        for line_num, line in enumerate(infile, 1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"Warning: Line {line_num} JSON error: {e}")
                continue
            
            original_content = record.get("content", "")

            if original_content:
                cleaned = clean_content(original_content)

                # 🔥 VALIDATION LAYER
                if len(cleaned) < 200:
                    print(f"Warning: very short content at line {line_num}, using fallback")
                    cleaned = original_content

                if "[SECTION:" not in cleaned:
                    print(f"Warning: no sections detected at line {line_num}")

                record["content"] = cleaned
            else:
                print(f"Warning: Record {line_num} has empty content, skipping cleaning")
            
            outfile.write(json.dumps(record, ensure_ascii=False) + "\n")
            processed += 1
            if processed % 10 == 0:
                print(f"Processed {processed} records...")
    
    print(f"Done. Cleaned {processed} records written to {output_path}")

if __name__ == "__main__":
    main()