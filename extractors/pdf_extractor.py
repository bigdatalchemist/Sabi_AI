import pdfplumber
import re
from .base import Extractor

class PDFExtractor(Extractor):

    @staticmethod
    def _extract_title_from_content(content: str) -> str:
        """Extract title from first few lines: everything before the author name."""
        if not content:
            return ""
        lines = content.splitlines()
        # Take first 10 non‑empty lines to avoid going too far
        candidates = [l.strip() for l in lines[:10] if l.strip()]
        if not candidates:
            return ""
        # Join first 5 lines – enough for most titles
        head = " ".join(candidates[:5])
        # Look for author pattern: capitalized word followed by capitalized word(s)
        # e.g., "Daniel Olisa Iweze"
        match = re.search(r'\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)', head)
        if match:
            title = head[:match.start()].strip()
            # Remove trailing punctuation like colons or commas
            title = re.sub(r'[,:;]\s*$', '', title)
            if title:
                return title
        # Fallback: take the first line
        return candidates[0]

    @staticmethod
    def extract_author_from_content(content: str) -> str:
        if not content:
            return ""
        lines = content.splitlines()[:10]
        head = "\n".join(lines)
        # Pattern: name with at least one lowercase letter after first capital letter, followed by another capitalized word (handles middle initials)
        match = re.search(r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)[*†‡]', head)
        if match:
            return match.group(1).strip()
        match = re.search(r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\s*$', head, re.MULTILINE)
        if match:
            return match.group(1).strip()
        match = re.search(r'(?:by|author:)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)', head, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return ""

    def extract(self, pdf_path: str) -> dict:
        full_text = []
        metadata = {}
        with pdfplumber.open(pdf_path) as pdf:
            if pdf.metadata:
                metadata = pdf.metadata
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    full_text.append(page_text)
        content = "\n\n".join(full_text)

        # Title
        title = metadata.get("Title", "")
        if not title or len(title.strip()) < 10 or "Microsoft" in title:
            title = self._extract_title_from_content(content)
        if not title:
            title = pdf_path.split("/")[-1].replace(".pdf", "").replace("_", " ").strip()

        # Author
        author = metadata.get("Author", "")
        if not author:
            author = self.extract_author_from_content(content)
        if author:
            author = re.sub(r'\s+', ' ', author).strip()
            # Simple sanity: must contain at least one space (first last)
            if len(author.split()) < 2:
                author = ""

        # Date
        pub_date = metadata.get("CreationDate", "")
        if pub_date.startswith("D:"):
            match = re.search(r'D:(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})', pub_date)
            if match:
                pub_date = f"{match.group(1)}-{match.group(2)}-{match.group(3)}T{match.group(4)}:{match.group(5)}:{match.group(6)}Z"

        # Tags
        tags = []
        if metadata.get("Keywords"):
            tags = [kw.strip() for kw in metadata["Keywords"].split(",")]

        data = {
            "source": "pdf",
            "url": pdf_path,
            "title": title,
            "published": pub_date,
            "author": author,
            "tags": tags,
            "language": "en",
            "content": content
        }

        # Safety: ensure all required keys
        for key in Extractor.REQUIRED_KEYS:
            if key not in data:
                data[key] = "" if key != "tags" else []
        return data