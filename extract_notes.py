# Extract notes from PDFs and save as JSONL records.

import json
import hashlib
from pathlib import Path

from processors.note_extractor import NoteExtractor
from processors.note_cleaner import NoteCleaner
from extractors.note_pdf_extractor import NotePDFExtractor
from extractors.book_note_pdf_extractor import BookNotePDFExtractor
from extractors.footnote_pdf_extractor import FootnotePDFExtractor

PDF_LIST = r"data/txt/pdf/pdf_list2.txt"
OUTPUT_FILE = r"data/cleaned/notes.jsonl"


def read_pdf_paths(file_path):
    with open(file_path, "r", encoding="utf-8-sig") as f:
        return [
            line.strip()
            for line in f
            if line.strip()
        ]


def generate_doc_id(pdf_path):
    """
    Stable doc_id based on filename.
    """

    filename = Path(pdf_path).stem.lower()

    filename = (
        filename
        .replace(" ", "_")
        .replace("-", "_")
    )

    return filename


def build_note_record(
    pdf_data,
    notes_text
):

    doc_id = generate_doc_id(
        pdf_data["url"]
    )

    return {
        "doc_id": doc_id,
        "record_type": "note",
        "title": pdf_data.get(
            "title",
            ""
        ),
        "author": pdf_data.get(
            "author",
            ""
        ),
        "source": pdf_data.get(
            "source",
            ""
        ),
        "url": pdf_data.get(
            "url",
            ""
        ),
        "published": pdf_data.get(
            "published",
            ""
        ),
        "language": pdf_data.get(
            "language",
            "en"
        ),
        "tags": pdf_data.get(
            "tags",
            []
        ),
        "content": notes_text
    }


def process_pdf(pdf_path):

    try:

        import pdfplumber

        with pdfplumber.open(
            pdf_path
        ) as pdf:

            total_pages = len(
                pdf.pages
            )

        if total_pages > 150:

            extractor = (
                BookNotePDFExtractor()
            )

        else:

            extractor = (
                NotePDFExtractor()
            )

        pdf_data = extractor.extract(
            pdf_path
        )


        notes = (
            NoteExtractor.extract(
                pdf_data["content"]
            )
        )

        if not notes:

            print(
                f"✗ No notes: "
                f"{Path(pdf_path).name}"
            )

            return None

        notes = (
            NoteCleaner.clean(
                notes
            )
        )

        record = (
            build_note_record(
                pdf_data,
                notes
            )
        )

        print(
            f"✓ Notes found: "
            f"{Path(pdf_path).name}"
        )

        return record

    except Exception as e:

        print(
            f"✗ Error processing "
            f"{pdf_path}: {e}"
        )

        return None


def main():

    pdf_paths = read_pdf_paths(
        PDF_LIST
    )

    found = 0
    missing = 0

    output_path = Path(
        OUTPUT_FILE
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as outfile:

        for pdf_path in pdf_paths:

            record = process_pdf(
                pdf_path
            )

            if record:

                outfile.write(
                    json.dumps(
                        record,
                        ensure_ascii=False
                    )
                    + "\n"
                )

                found += 1

            else:

                missing += 1

    print("\n==========")
    print(f"Found: {found}")
    print(f"Missing: {missing}")
    print(
        f"Saved to: "
        f"{OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()