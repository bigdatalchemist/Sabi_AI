# base.py: Defines the abstract base class for all extractors, ensuring a consistent interface for content extraction from various sources (PDFs, web pages, OCR, etc.).
from abc import ABC, abstractmethod
from typing import Dict, Any

class Extractor(ABC):
    REQUIRED_KEYS = ["source", "url", "title", "published", "author", "tags", "language", "content"]
    """
    Base class for all source‑specific extractors.
    Every extractor must implement the extract method.
    """
    @abstractmethod
    def extract(self, source: str) -> Dict[str, Any]:
        """
        Extract content and metadata from the given source.

        Args:
            source: Path to file (PDF, image) or URL (web, RSS feed).

        Returns:
            A dictionary with at least the following keys:
            {
                "source": str,      # e.g., "pdf", "ocr", "web"
                "url": str,         # original source identifier
                "title": str,
                "published": str,   # can be empty string
                "author": str,
                "tags": list,
                "language": str,
                "content": str      # raw text (will be cleaned later)
            }
        """
        pass