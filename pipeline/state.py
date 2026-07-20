# state.py - Manage pipeline state, including processed URLs and metadata, with persistence to a JSON file
import json
import time
from typing import Set, Dict, Optional

from logger import logger

# State management (processed URLs + pipeline state)
class PipelineState:
    def __init__(self, state_file: str):
        self.state_file = state_file
        self.processed_urls: Set[str] = set()
        self.url_metadata: Dict[str, dict] = {}  # store extra info per URL
        self.last_run_timestamp: Optional[str] = None
        self.load()

    def load(self):
        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.processed_urls = set(data.get("processed_urls", []))
                self.url_metadata = data.get("url_metadata", {})
                self.last_run_timestamp = data.get("last_run_timestamp")
            logger.info(f"Loaded state: {len(self.processed_urls)} URLs processed")
        except FileNotFoundError:
            logger.info("No existing state file. Starting fresh.")
        except json.JSONDecodeError:
            logger.warning("State file corrupted. Starting fresh.")

    def save(self):
        data = {
            "processed_urls": list(self.processed_urls),
            "url_metadata": self.url_metadata,
            "last_run_timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.debug("State saved")

    def is_processed(self, url: str) -> bool:
        return url in self.processed_urls

    def mark_processed(self, url: str, metadata: dict):
        self.processed_urls.add(url)
        self.url_metadata[url] = metadata
        # Save incrementally (or you can save after each batch)
        self.save()
