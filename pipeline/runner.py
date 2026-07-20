# runner.py: Core pipeline runner that orchestrates the extraction, preprocessing, normalization, and saving of records. It also manages state to avoid reprocessing sources and handles errors gracefully.
import json
import time
from typing import List, Tuple, Any, Optional, Callable, Dict
from config import OUTPUT_FILE
from normalizer import normalise_content
from schema.standardizer import standardize, validate
from .state import PipelineState
from logger import logger

class PipelineRunner:
    REQUIRED_EXTRACTOR_FIELDS = ["content", "title", "source", "url"]

    def __init__(self, state_file: str, output_file: str = None):
        self.state = PipelineState(state_file)
        self.output_file = output_file or OUTPUT_FILE

    def _validate_extractor_output(self, data: Dict[str, Any]) -> bool:
        """Ensure all required keys are present (not None)."""
        for field in self.REQUIRED_EXTRACTOR_FIELDS:
            if data.get(field) is None:
                logger.error(f"Extractor missing required field: {field}")
                return False
        return True

    def run(self,
            source: str,
            extractor: Any,
            preprocessor: Optional[Callable] = None,
            force: bool = False) -> bool:
        """
        Execute pipeline for a single source.
        Returns True if saved, False if skipped or failed.
        """
        if not force and self.state.is_processed(source):
            logger.info(f"Already processed: {source}")
            return False

        try:
            logger.info(f"Extracting: {source}")
            raw_data = extractor.extract(source)
        except Exception as e:
            logger.error(f"Extraction failed for {source}: {e}", exc_info=True)
            return False

        if not self._validate_extractor_output(raw_data):
            logger.error(f"Extractor returned invalid data for {source}")
            return False

        # Preprocessing (source‑specific)
        if preprocessor:
            try:
                logger.debug("Running preprocessor...")
                title = raw_data.get("title", "")
                raw_data["content"] = preprocessor.clean(raw_data["content"], title=title)
            except Exception as e:
                logger.error(f"Preprocessor failed for {source}: {e}", exc_info=True)
                return False

        # Normalization (shared)
        try:
            logger.debug("Normalizing content...")
            raw_data["content"] = normalise_content(raw_data["content"], source_type="pdf")
        except Exception as e:
            logger.error(f"Normalization failed for {source}: {e}", exc_info=True)
            return False

        # Standardize schema
        try:
            record = standardize(raw_data)
        except Exception as e:
            logger.error(f"Standardization failed for {source}: {e}", exc_info=True)
            return False

        if not validate(record):
            logger.warning(f"Validation failed for {source}: content empty or missing title.")
            return False

        # Save
        try:
            with open(self.output_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        except Exception as e:
            logger.error(f"Failed to write record for {source}: {e}", exc_info=True)
            return False

        # Mark processed
        self.state.mark_processed(source, {
            "title": record["title"],
            "source": record["source"],
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S")
        })
        logger.info(f"Saved: {record['title']}")
        return True

    def run_batch(self,
                  sources: List[str],
                  extractor: Any,
                  preprocessor: Optional[Callable] = None,
                  force: bool = False) -> List[Tuple[str, bool]]:
        """Process multiple sources, return list of (source, success)."""
        results = []
        for src in sources:
            success = self.run(src, extractor, preprocessor, force)
            results.append((src, success))
        return results