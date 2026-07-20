import re
import pdfplumber

from pathlib import Path
from datetime import datetime


class BookNotePDFExtractor:

    NOTES_PATTERNS = [

        r'^\s*notes\s*$',
        r'^\s*endnotes\s*$',
        r'^\s*chapter\s+notes\s*$',
        r'^\s*notes\s+and\s+references\s*$',

    ]

    STOP_PATTERNS = [

        r'^\s*bibliography\s*$',
        r'^\s*references\s*$',
        r'^\s*works\s+cited\s*$',
        r'^\s*index\s*$',
        r'^\s*appendix\s*$',
        r'^\s*appendices\s*$',
        r'^\s*glossary\s*$',
        r'^\s*about\s+the\s+author\s*$',

    ]

    def __init__(self):

        pass

    def _safe_extract_text(
        self,
        page
    ):

        try:

            text = page.extract_text()

            if text:

                return text

        except Exception:

            pass

        try:

            text = page.extract_text_simple()

            if text:

                return text

        except Exception:

            pass

        return ""

    def _is_notes_heading(
        self,
        text
    ):

        first_lines = "\n".join(
            text.splitlines()[:20]
        )

        for pattern in self.NOTES_PATTERNS:

            if re.search(
                pattern,
                first_lines,
                re.IGNORECASE | re.MULTILINE
            ):
                return True

        return False

    def _is_stop_heading(
        self,
        text
    ):

        first_lines = "\n".join(
            text.splitlines()[:20]
        )

        for pattern in self.STOP_PATTERNS:

            if re.search(
                pattern,
                first_lines,
                re.IGNORECASE | re.MULTILINE
            ):
                return True

        return False

    def _find_notes_start(
        self,
        pages_text
    ):

        for page_num, text in enumerate(
            pages_text
        ):

            if self._is_notes_heading(
                text
            ):

                return page_num

        return None

    def _find_notes_end(
        self,
        pages_text,
        start_page
    ):

        for page_num in range(
            start_page + 1,
            len(pages_text)
        ):

            if self._is_stop_heading(
                pages_text[page_num]
            ):

                return page_num

        return len(
            pages_text
        )

    def _extract_metadata(
        self,
        pdf_path
    ):

        file_name = Path(
            pdf_path
        ).stem

        return {

            "title":
            file_name.replace(
                "_",
                " "
            ),

            "author":
            "",

            "published":
            datetime.utcnow()
            .strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            ),

            "language":
            "en"

        }

    def extract(
        self,
        pdf_path
    ):

        pdf_path = str(
            pdf_path
        )

        metadata = (
            self._extract_metadata(
                pdf_path
            )
        )

        pages_text = []

        with pdfplumber.open(
            pdf_path
        ) as pdf:

            total_pages = len(
                pdf.pages
            )

            print(
                f"Scanning "
                f"{total_pages} pages..."
            )

            for page in pdf.pages:

                text = (
                    self._safe_extract_text(
                        page
                    )
                )

                pages_text.append(
                    text
                )

        notes_start = (
            self._find_notes_start(
                pages_text
            )
        )

        if notes_start is None:

            return {

                "source": "pdf",

                "url": pdf_path,

                "title":
                metadata["title"],

                "author":
                metadata["author"],

                "published":
                metadata[
                    "published"
                ],

                "language":
                metadata[
                    "language"
                ],

                "content": ""

            }

        notes_end = (
            self._find_notes_end(
                pages_text,
                notes_start
            )
        )

        print(
            f"Notes start: "
            f"{notes_start + 1}"
        )

        print(
            f"Notes end: "
            f"{notes_end}"
        )

        notes_text = "\n\n".join(

            pages_text[
                notes_start:
                notes_end
            ]

        )

        return {

            "source":
            "pdf",

            "url":
            pdf_path,

            "title":
            metadata[
                "title"
            ],

            "author":
            metadata[
                "author"
            ],

            "published":
            metadata[
                "published"
            ],

            "language":
            metadata[
                "language"
            ],

            "content":
            notes_text

        }