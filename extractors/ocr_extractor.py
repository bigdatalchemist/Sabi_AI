# ocr_extractor.py: Extracts text from images and scanned PDFs using OCR (pytesseract). It handles both single image files and multi-page PDFs, ensuring that all required keys are present in the output data structure, even if some metadata is missing.
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
from .base import Extractor

class OCRExtractor(Extractor):
    def extract(self, file_path: str) -> dict:
        text_parts = []
        lower_path = file_path.lower()

        if lower_path.endswith(".pdf"):
            images = convert_from_path(file_path)
            for img in images:
                text_parts.append(pytesseract.image_to_string(img))
        else:
            img = Image.open(file_path)
            text_parts.append(pytesseract.image_to_string(img))

        full_text = "\n\n".join(text_parts).strip()
        title = file_path.split("/")[-1].split(".")[0]

        data = {
            "source": "ocr",
            "url": file_path,
            "title": title,
            "published": "",
            "author": "",
            "tags": [],
            "language": "en",
            "content": full_text
        }

        # --- NEW: ensure all required keys exist ---
        for key in Extractor.REQUIRED_KEYS:
            if key not in data:
                data[key] = "" if key != "tags" else []
        # -----------------------------------------

        return data