# ReferencePDFExtractor: Extract metadata and content from PDF files, focusing on reference sections.

import pdfplumber
import re
from pathlib import Path

from logger import logger


class ReferencePDFExtractor:

    DEFAULT_PAGES_FROM_END = 20

    def __init__(
        self,
        pages_from_end: int = DEFAULT_PAGES_FROM_END
    ):
        self.pages_from_end = pages_from_end

    @staticmethod
    def _extract_title_from_content(
        content: str
    ) -> str:

        if not content:
            return ""

        lines = content.splitlines()

        candidates = [
            line.strip()
            for line in lines[:10]
            if line.strip()
        ]

        if not candidates:
            return ""

        head = " ".join(candidates[:5])

        match = re.search(
            r'\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            head
        )

        if match:

            title = head[:match.start()].strip()

            title = re.sub(
                r'[,:;]\s*$',
                '',
                title
            )

            if title:
                return title

        return candidates[0]

    @staticmethod
    def _extract_author_from_content(
        content: str
    ) -> str:

        if not content:
            return ""

        lines = content.splitlines()[:10]

        head = "\n".join(lines)

        match = re.search(
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)[*†‡]',
            head
        )

        if match:
            return match.group(1).strip()

        match = re.search(
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\s*$',
            head,
            re.MULTILINE
        )

        if match:
            return match.group(1).strip()

        match = re.search(
            r'(?:by|author:)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            head,
            re.IGNORECASE
        )

        if match:
            return match.group(1).strip()

        return ""

    @staticmethod
    def _extract_date(
        metadata: dict
    ) -> str:

        pub_date = metadata.get(
            "CreationDate",
            ""
        )

        if pub_date.startswith("D:"):

            match = re.search(
                r'D:(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})',
                pub_date
            )

            if match:

                pub_date = (
                    f"{match.group(1)}-"
                    f"{match.group(2)}-"
                    f"{match.group(3)}T"
                    f"{match.group(4)}:"
                    f"{match.group(5)}:"
                    f"{match.group(6)}Z"
                )

        return pub_date

    def extract(
        self,
        pdf_path: str
    ) -> dict:

        metadata = {}

        full_text = []

        title_source_text = []

        with pdfplumber.open(pdf_path) as pdf:

            metadata = pdf.metadata or {}

            total_pages = len(pdf.pages)

            #
            # FIRST FEW PAGES
            # used for title/author recovery
            #
            first_pages = pdf.pages[:5]

            for page in first_pages:

                try:

                    page_text = page.extract_text()

                    if page_text:
                        title_source_text.append(
                            page_text
                        )

                except Exception as e:

                    logger.warning(
                        f"Metadata page extraction "
                        f"failed for {pdf_path}: {e}"
                    )

            #
            # LAST N PAGES
            # used for references
            #
            start_page = max(
                0,
                total_pages - self.pages_from_end
            )

            pages_to_read = pdf.pages[start_page:]

            for page_num, page in enumerate(
                pages_to_read,
                start=start_page + 1
            ):

                try:

                    page_text = page.extract_text()

                    if page_text:
                        full_text.append(page_text)

                except Exception as e:

                    logger.warning(
                        f"Page {page_num} failed "
                        f"in {Path(pdf_path).name}: "
                        f"{e}"
                    )

                    continue

        metadata_text = "\n\n".join(
            title_source_text
        )

        content = "\n\n".join(
            full_text
        )

        title = metadata.get(
            "Title",
            ""
        )

        if (
            not title
            or len(title.strip()) < 10
            or "Microsoft" in title
        ):

            title = self._extract_title_from_content(
                metadata_text
            )

        if not title:

            title = (
                Path(pdf_path)
                .stem
                .replace("_", " ")
                .strip()
            )

        author = metadata.get(
            "Author",
            ""
        )

        if not author:

            author = (
                self._extract_author_from_content(
                    metadata_text
                )
            )

        tags = []

        if metadata.get(
            "Keywords"
        ):

            tags = [
                kw.strip()
                for kw in metadata[
                    "Keywords"
                ].split(",")
            ]

        return {
            "source": "pdf",
            "url": pdf_path,
            "title": title,
            "published": self._extract_date(
                metadata
            ),
            "author": author,
            "tags": tags,
            "language": "en",
            "content": content
        }