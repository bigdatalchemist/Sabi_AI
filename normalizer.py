# normalizer.py (complete, with duplicate removal)
import re
from config import BOILERPLATE_PATTERNS, PUNCT_MAP

NOISE_LINES = {
    "share", "shares", "share on facebook", "share on twitter", "share on linkedin", 
    "get link", "facebook", "x", "pinterest", "email", "other apps", "share on X",
    "leave a comment", "write a comment", "add a comment", "post a comment", "view comments",
    "share on reddit", "share on whatsapp", "share on telegram", "share on instagram", 
    "share on pinterest", "share via email", "share post", "like post",
    "comments", "post a comment", "no comments", "popular posts", "read more",
    "newer post", "older post", "home post", "labels:", "reactions:", "posted by",
    "share this post", "email this blog", "reactions:", "published by"
}

patterns = [
        r"share\s+this\s+post",
        r"get\s+link",
        r"post\s+a\s+comment",
        r"popular\s+posts",
        r"newer\s+post",
        r"older\s+post",
        r"home\s+post",
    ]

def strip_remaining_html(text: str) -> str:
    return re.sub(r'<[^>]+>', '', text)

def normalise_punctuation(text: str) -> str:
    for old, new in PUNCT_MAP.items():
        text = text.replace(old, new)
    text = re.sub(r'[ \t]+', ' ', text)
    return text

def truncate_at_noise(text: str, min_chars: int = 800, min_lines: int = 15) -> str:
    """Safe truncation – only cuts at unambiguous footer markers after sufficient content."""
    if len(text) < min_chars:
        return text
    lines = text.splitlines()
    if len(lines) < min_lines:
        return text
    for i, line in enumerate(lines):
        if len(line.strip()) > 80:
            continue
        for pat in patterns:
            if re.search(pat, line.lower()):
                prev_blank = (i == 0) or (lines[i-1].strip() == "")
                next_blank = (i == len(lines)-1) or (lines[i+1].strip() == "")
                if prev_blank or next_blank:
                    return "\n".join(lines[:i])
    return text

def remove_noise_lines(text: str) -> str:
    lines = text.splitlines()
    cleaned = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        lower = stripped.lower()
        if lower in NOISE_LINES:
            continue
        if re.match(r'^[\W_]+$', stripped):
            continue
        if len(stripped) < 3 and stripped.isalpha():
            continue
        cleaned.append(line)
    return "\n".join(cleaned)

def remove_popular_posts_section(text: str) -> str:
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if re.search(r'popular posts', line, re.IGNORECASE):
            return "\n".join(lines[:i])
    return text

def remove_boilerplate_lines(text: str) -> str:
    lines = text.splitlines()
    cleaned = []
    for line in lines:
        if not line.strip():
            continue
        is_boilerplate = False
        for pattern in BOILERPLATE_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                is_boilerplate = True
                break
        if not is_boilerplate:
            cleaned.append(line)
    return "\n".join(cleaned)

def remove_duplicate_sentences(text: str) -> str:
    sentences = re.split(r'(?<=[.!?])\s+', text)
    unique = []
    prev = None
    for sent in sentences:
        sent_clean = sent.strip()
        if sent_clean and sent_clean != prev:
            unique.append(sent_clean)
            prev = sent_clean
    return " ".join(unique)

def handle_keywords_section(text: str) -> str:
    # Match a line that starts with "Keywords:" (possibly with spaces)
    # Replace with [SECTION: Keywords] and put the keywords on a new line
    return re.sub(
        r'(?m)^\s*Keywords:\s*(.*)$',
        r'[SECTION: Keywords]\n\n\1',
        text,
        flags=re.IGNORECASE
    )

def merge_broken_lines(text: str) -> str:
    """Merge lines that were artificially broken within a sentence."""
    lines = text.splitlines()
    if len(lines) <= 1:
        return text
    merged = []
    i = 0
    while i < len(lines):
        current = lines[i].rstrip()
        if not current:
            merged.append(current)
            i += 1
            continue
        merged_line = current
        j = i + 1
        while j < len(lines):
            next_line = lines[j].rstrip()
            if not next_line:
                break
            # Stop if merged_line already ends with sentence-ending punctuation
            if re.search(r'[.!?;:]$', merged_line):
                break
            # Also stop if next line looks like a new paragraph (starts with capital and has blank line before? we don't have blank lines)
            # For now, always merge unless punctuation ends.
            merged_line += " " + next_line
            j += 1
        merged.append(merged_line)
        i = j
    return "\n".join(merged)

def restore_paragraphs(text: str) -> str:
    """
    Insert double newlines between speaker turns and after question/answer boundaries.
    """
    # Split into sentences (keeping punctuation)
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
    paragraphs = []
    current_para = []
    
    for sent in sentences:
        # Start a new paragraph after speaker labels like "Essence:" or "Morgan:"
        if re.match(r'^(Essence|Morgan|Interviewer|Speaker|Q|A):', sent.strip()):
            if current_para:
                paragraphs.append(' '.join(current_para))
                current_para = []
        current_para.append(sent)
    
    if current_para:
        paragraphs.append(' '.join(current_para))
    
    # Join paragraphs with double newline
    return '\n\n'.join(paragraphs)

def separate_headers(text: str) -> str:
    """
    Isolate section headers (ABSTRACT, INTRODUCTION, METHODOLOGY, DISCUSSION, CONCLUSION)
    on their own line with double newlines before and after.
    """
    headers = ["ABSTRACT", "INTRODUCTION", "METHODOLOGY", "DISCUSSION", "CONCLUSION"]
    for h in headers:
        # Match header not already preceded by two newlines and not followed by two newlines
        # Use word boundaries to avoid partial matches
        pattern = rf'(?<!\n\n){h}(?!\n\n)'
        # Replace with: double newline + header + double newline
        text = re.sub(pattern, f'\n\n{h}\n\n', text)
    # Clean up potential quadruple newlines
    text = re.sub(r'\n{4,}', '\n\n\n', text)
    return text

def format_numbered_lists(text: str) -> str:
    """
    Ensure each numbered list item (e.g., "1. ", "2. ") starts on a new line
    with a blank line before it (except the first).
    """
    # Insert a blank line before any numbered item that is not already preceded by a newline
    # The pattern \d+\.\s matches "1. ", "2. ", etc.
    text = re.sub(r'(?<!\n)(\d+\.\s)', r'\n\n\1', text)
    # Remove extra blank lines that might appear at the very start
    text = re.sub(r'^\n+', '', text)
    return text

def fix_common_errors(text: str) -> str:
    """Correct common PDF/OCR artifacts."""
    # Fix missing hyphen in "postSecond" → "post-Second"
    text = re.sub(r'\bpost([A-Z])', r'post-\1', text)
    # Fix "settling up" → "setting up"
    text = text.replace("settling up", "setting up")
    # Fix other known errors (add as you discover them)
    return text

def fix_pdf_double_newlines(text: str) -> str:
    """
    Replace double newlines that appear between a word and a number
    (or between two words) with a single space.
    This is a last‑resort fix for PDF column/line breaks.
    """
    # Pattern: any two or more newlines (with optional spaces/tabs)
    # that are between alphanumeric characters (including numbers)
    # or between a word and a number.
    text = re.sub(r'(?<=[a-zA-Z0-9])\s*\n\s*\n\s*(?=[a-zA-Z0-9])', ' ', text)
    # Also handle cases where the double newline appears after a colon or comma
    text = re.sub(r'(?<=[.,:;])\s*\n\s*\n\s*(?=[a-zA-Z0-9])', ' ', text)
    return text

def mark_sections(text: str) -> str:
    """Wrap section headers with [SECTION: ...] markers."""
     # List of common section headers (case‑insensitive)
    section_patterns = [
        r'^abstract\b', r'^introduction\b', r'^methodology\b', r'^results\b',
         r'^discussion\b', r'^conclusion\b', r'^acknowledgements?\b', r'^references\b'
    ]
    for pat in section_patterns:
        # Match header at start of line, not preceded by a word character,
        # and not followed by a word character (word boundary)
        regex = re.compile(r'(?m)(?<!\w)(' + pat + r')(?!\w)(?:\s*:)?\s*$', re.IGNORECASE)
        text = regex.sub(r'[SECTION: \1]\n\n', text)
    return text

# def mark_sections(text: str) -> str:
#     """Robust section detection for messy PDF text."""

#     def replace_section(match):
#         return f"\n\n[SECTION: {match.group(1).upper()}]\n\n"

#     return re.sub(
#         r'(?<!\[SECTION:\s)(Abstract|Introduction|Methodology|Results|Discussion|Conclusion|References)\b',
#         replace_section,
#         text,
#         flags=re.IGNORECASE
#     )

def normalize_section_case(text: str) -> str:
    def replace(match):
        inner = match.group(1).strip()
        # Convert to title case (e.g., "methodology" -> "Methodology")
        inner = inner[0].upper() + inner[1:].lower()
        return f"[SECTION: {inner}]"
    return re.sub(r'\[SECTION:\s*(.*?)\]', replace, text, flags=re.IGNORECASE)

def collapse_newlines(text: str, source_type: str = "generic") -> str:
    text = text.replace('\r\n', '\n').replace('\r', '\n')

    if source_type == "pdf":
        # PDF-safe: preserve paragraph structure
        text = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)   # merge broken lines
        text = re.sub(r'\n{3,}', '\n\n', text)         # normalize spacing
    else:
        # Web/RSS: more aggressive cleanup
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r'[ \t]+(\n)', r'\1', text)
        text = re.sub(r'(\n)[ \t]+', r'\1', text)

    return text.strip()

def normalise_content(text: str, source_type: str = "generic") -> str:
    text = strip_remaining_html(text)
    text = normalise_punctuation(text)
    text = truncate_at_noise(text)
    text = remove_popular_posts_section(text)
    text = remove_noise_lines(text)
    text = remove_boilerplate_lines(text)
    text = remove_duplicate_sentences(text)
    text = handle_keywords_section(text)

    # Source‑specific preprocessing
    if source_type == "pdf":
        # Force section separation before merging lines
        text = mark_sections(text)          # adds [SECTION: ...] markers
    else:
        text = separate_headers(text)
        text = format_numbered_lists(text)
    
    text = normalize_section_case(text)

    # Common steps for all sources
    text = merge_broken_lines(text)
    text = restore_paragraphs(text)
    text = fix_common_errors(text)

    # PDF‑specific double‑newline fix (for all sources actually)
    text = fix_pdf_double_newlines(text)

    # Remove leading numbers and trailing view counts (generic)
    text = re.sub(r'^\d+\s+(?=[A-Z])', '', text)
    text = re.sub(r'\s+\d+(?:\.\d+)?[kK]?\s+Views\s*$', '', text)

    text = collapse_newlines(text, source_type=source_type)

    # Fail‑safe: ensure PDF sections have markers
    if source_type == "pdf" and "[SECTION:" not in text:
        text = re.sub(
            r'\b(Abstract|Introduction|Conclusion)\b',
            lambda m: f"\n[SECTION: {m.group(1).upper()}]\n",
            text,
            flags=re.IGNORECASE
        )

    # Clean up section marker formatting
    text = re.sub(r'\[\s*SECTION:\s*(.*?)\s*\]', r'[SECTION: \1]', text)
    return text.strip()