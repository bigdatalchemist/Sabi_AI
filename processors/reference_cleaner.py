# ReferenceCleaner: Clean and normalize extracted reference sections from academic documents.

import re


class ReferenceCleaner:
    """
    Light cleaning for reference sections.

    IMPORTANT:
    Do NOT aggressively normalize references.

    Researchers care about:
    - author names
    - years
    - page numbers
    - publishers
    - journal names
    - editions

    Preserve structure whenever possible.
    """

    @staticmethod
    def remove_page_artifacts(text: str) -> str:

        lines = text.splitlines()

        cleaned = []

        for line in lines:

            stripped = line.strip()

            if not stripped:
                cleaned.append("")
                continue

            # Standalone page numbers
            if re.fullmatch(r"\d+", stripped):
                continue

            # OCR page markers
            if re.fullmatch(
                r"page\s+\d+",
                stripped,
                flags=re.IGNORECASE
            ):
                continue

            cleaned.append(line)

        return "\n".join(cleaned)

    @staticmethod
    def normalize_whitespace(text: str) -> str:

        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        # Remove trailing spaces
        text = re.sub(
            r"[ \t]+$",
            "",
            text,
            flags=re.MULTILINE
        )

        # Collapse excessive blank lines
        text = re.sub(
            r"\n{4,}",
            "\n\n\n",
            text
        )

        return text.strip()

    @staticmethod
    def remove_duplicate_lines(text: str) -> str:

        lines = text.splitlines()

        result = []
        previous = None

        for line in lines:

            current = line.strip()

            if (
                current
                and previous
                and current == previous
            ):
                continue

            result.append(line)

            previous = current

        return "\n".join(result)

    @classmethod
    def clean(cls, text: str) -> str:

        if not text:
            return ""

        text = cls.remove_page_artifacts(text)

        text = cls.remove_duplicate_lines(text)

        text = cls.normalize_whitespace(text)

        return text