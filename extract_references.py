# Extract references from PDFs and save as JSONL records.

import json
import hashlib
from pathlib import Path

from extractors.reference_pdf_extractor import ReferencePDFExtractor
from processors.reference_extractor import ReferenceExtractor
from processors.reference_cleaner import ReferenceCleaner


PDF_LIST = r"data/txt/pdf/pdf_list.txt"
OUTPUT_FILE = r"data/cleaned/references2.jsonl"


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


def build_reference_record(pdf_data, references_text):

    doc_id = generate_doc_id(
        pdf_data["url"]
    )

    return {
        "doc_id": doc_id,
        "record_type": "reference",
        "title": pdf_data.get("title", ""),
        "author": pdf_data.get("author", ""),
        "source": pdf_data.get("source", ""),
        "url": pdf_data.get("url", ""),
        "published": pdf_data.get("published", ""),
        "language": pdf_data.get("language", "en"),
        "tags": pdf_data.get("tags", []),
        "content": references_text
    }


def process_pdf(pdf_path):

    try:

        pdf_data = ReferencePDFExtractor().extract(
            pdf_path
        )

        references = ReferenceExtractor.extract(
            pdf_data["content"]
        )

        if not references:
            print(
                f"✗ No references: "
                f"{Path(pdf_path).name}"
            )
            return None

        references = (
            ReferenceCleaner.clean(
                references
            )
        )

        record = build_reference_record(
            pdf_data,
            references
        )

        print(
            f"✓ References found: "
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