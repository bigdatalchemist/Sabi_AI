# OCRCleaner module: cleans common artifacts from OCR text before normalization.
import re

class OCRCleaner:
    @staticmethod
    def clean(text: str) -> str:
        """Remove common OCR artifacts."""
        # Fix common OCR errors: "rn" -> "m", "ri" -> "n", etc. (customize as needed)
        text = re.sub(r'\brn\b', 'm', text)
        text = re.sub(r'\bri\b', 'n', text)

        # Remove stray characters (e.g., random punctuation at line ends)
        text = re.sub(r'[^\w\s.,!?;:-]', '', text)

        # Normalize multiple spaces
        text = re.sub(r' +', ' ', text)
        return text