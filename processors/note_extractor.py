import re
from typing import Optional


class NoteExtractor:

    NOTE_HEADINGS = [
        "notes",
        "endnotes",
        "end notes",
        "notes and references",
        "notes and bibliography"
    ]

    STOP_HEADINGS = [
        "references",
        "bibliography",
        "works cited",
        "index",
        "appendix",
        "appendices",
        "glossary",
        "about the author",
        "contributors"
    ]

    @classmethod
    def find_note_start(
        cls,
        content: str
    ) -> Optional[int]:

        if not content:
            return None

        lower_content = content.lower()

        for heading in cls.NOTE_HEADINGS:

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
    def find_note_end(
        cls,
        notes_text: str
    ) -> Optional[int]:

        lower_text = notes_text.lower()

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
                candidates.append(
                    match.start()
                )

        if not candidates:
            return None

        return min(candidates)

    @classmethod
    def extract(
        cls,
        content: str
    ) -> Optional[str]:

        if not content:
            return None

        start = cls.find_note_start(
            content
        )

        if start is None:
            return None

        notes_text = content[start:]

        end = cls.find_note_end(
            notes_text
        )

        if end is not None:
            notes_text = notes_text[:end]

        notes_text = notes_text.strip()

        if len(notes_text) < 30:
            return None

        return notes_text

    @classmethod
    def has_notes(
        cls,
        content: str
    ) -> bool:

        return (
            cls.extract(content)
            is not None
        )