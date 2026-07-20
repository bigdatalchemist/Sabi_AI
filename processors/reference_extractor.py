# ReferenceExtractor: Extract bibliography/reference sections from academic documents.

import re
from typing import Optional


class ReferenceExtractor:
    """
    Extract bibliography/reference sections from academic documents.

    Returns the entire references section as raw text.

    Example:
        references = ReferenceExtractor.extract(content)

        if references:
            print(references)
    """

    REFERENCE_HEADINGS = [
        "references",
        "reference",
        "bibliography",
        "works cited",
        "literature cited",
        "sources",
        "further reading",
        "selected references",
        "reference list",
        "list of references",
        "references cited",
        "cited references",
        "contributors to this work"
    ]

    STOP_HEADINGS = [
        "appendix",
        "appendices",
        "index",
        "glossary",
        "about the author",
        "author biography",
        "author's biography",
        "contributors",
        "notes",
        "endnotes"
    ]

    @classmethod
    def find_reference_start(cls, content: str) -> Optional[int]:
        if not content:
            return None

        lower_content = content.lower()

        for heading in cls.REFERENCE_HEADINGS:

            pattern = (
                rf"^\s*"
                rf"{re.escape(heading)}"
                rf"\s*[:.]?\s*$"
            )

            match = re.search(
                pattern,
                lower_content,
                flags=re.MULTILINE
            )

            if match:
                return match.start()

        return None

    @classmethod
    def find_reference_end(
        cls,
        reference_text: str
    ) -> Optional[int]:

        lower_text = reference_text.lower()

        candidates = []

        for heading in cls.STOP_HEADINGS:

            pattern = (
                rf"^\s*"
                rf"{re.escape(heading)}"
                rf"\s*[:.]?\s*$"
            )

            match = re.search(
                pattern,
                lower_text,
                flags=re.MULTILINE
            )

            if match:
                candidates.append(match.start())

        if not candidates:
            return None

        return min(candidates)

    @classmethod
    def extract(cls, content: str) -> Optional[str]:

        if not content:
            return None

        start = cls.find_reference_start(content)

        if start is None:
            return None

        references_text = content[start:]

        end = cls.find_reference_end(
            references_text
        )

        if end is not None:
            references_text = references_text[:end]

        references_text = references_text.strip()

        if len(references_text) < 30:
            return None

        return references_text

    @classmethod
    def has_references(cls, content: str) -> bool:
        return cls.extract(content) is not None