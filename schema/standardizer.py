# Standardizer module: takes raw records from extractors and converts them to a standard format.
from typing import Dict, Any, List

STANDARD_FIELDS = ["source", "url", "title", "published", "author", "tags", "language", "content"]

def standardize(raw: Dict[str, Any]) -> Dict[str, Any]:
    """
    Takes a raw dictionary from any extractor and returns a standardised record.
    """
    return {
        "source": raw.get("source", "unknown"),
        "url": raw.get("url", ""),
        "title": raw.get("title", "Untitled"),
        "published": raw.get("published", ""),
        "author": raw.get("author", ""),
        "tags": raw.get("tags", []),
        "language": raw.get("language", "en"),
        "content": raw.get("content", "")
    }

def validate(record: Dict[str, Any]) -> bool:
    """Basic validation: content must be non‑empty, title must exist."""
    return bool(record.get("content", "").strip()) and bool(record.get("title"))