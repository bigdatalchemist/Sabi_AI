import re
import yaml
from pathlib import Path

class PDFCleaner:
    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = Path(__file__).parent / "config" / "pdf_cleanup_patterns.yaml"
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        # Compile patterns with re.IGNORECASE where appropriate
        self.remove_patterns = [re.compile(p, re.MULTILINE | re.IGNORECASE) for p in self.config.get('remove_patterns', [])]
        self.noise_line_patterns = [re.compile(p, re.MULTILINE) for p in self.config.get('noise_line_patterns', [])]
        # OCR replacements: apply case-insensitively
        self.ocr_replacements = self.config.get('ocr_replacements', [])

    def clean(self, text: str, title: str = "") -> str:
        # Step 1: Generic fixes (always safe)
        text = self._fix_hyphenated_line_breaks(text)
        text = self._fix_missing_space_after_period(text)
        text = self._remove_page_number_lines(text)
        text = self._remove_separator_lines(text)
        text = self._remove_copyright_lines(text)

        # Step 2: Apply OCR replacements (case‑insensitive)
        for rep in self.ocr_replacements:
            pattern = rep['pattern']
            replacement = rep['replacement']
            # Apply case‑insensitive replacement
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

        # Step 3: Remove URLs / DOIs (optional)
        text = re.sub(r'https?://\S+|doi:\S+', '', text, flags=re.IGNORECASE)

        # Step 4: Remove title line if it appears within the first 10 lines (exact match)
        if title:
            lines = text.splitlines()
            title_lower = title.lower()
            for i, line in enumerate(lines[:10]):
                if title_lower in line.lower():
                    del lines[i]
                    break
            text = "\n".join(lines)

        # Step 5: Remove noise lines (from config)
        for pat in self.noise_line_patterns:
            text = pat.sub('', text)

        # Step 6: Remove specific patterns (from config)
        for pat in self.remove_patterns:
            text = pat.sub('', text)

        # Step 7: Cut off at "Notes", "References", "Bibliography" (case‑insensitive)
        for section in self.config.get("cutoff_sections", []):
            # Look for section heading on its own line (optional colon)
            pattern = rf'\n\s*{re.escape(section)}\s*:?\s*\n'
            parts = re.split(pattern, text, flags=re.IGNORECASE)
            if len(parts) > 1:
                text = parts[0]
                break

        # Step 8: Clean up multiple blank lines
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()

    # ---------- Static helpers (generic, safe) ----------
    @staticmethod
    def _fix_hyphenated_line_breaks(text: str) -> str:
        return re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)

    @staticmethod
    def _fix_missing_space_after_period(text: str) -> str:
        # Add space when period at end of line is followed by a capital letter on next line
        return re.sub(r'(?<=\.)\n(?=[A-Z])', ' ', text)

    @staticmethod
    def _remove_page_number_lines(text: str) -> str:
        # Remove lines that are only a number (e.g., "42" or "- 2 -")
        return re.sub(r'(?m)^\s*-?\s*\d+\s*-?\s*$', '', text)

    @staticmethod
    def _remove_separator_lines(text: str) -> str:
        # Remove lines of only dashes, equals, underscores, asterisks
        return re.sub(r'(?m)^\s*[-=*_]{3,}\s*$', '', text)

    @staticmethod
    def _remove_copyright_lines(text: str) -> str:
        # Remove any line containing the copyright symbol
        return re.sub(r'(?m)^.*©.*$', '', text)