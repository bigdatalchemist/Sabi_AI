# config.py - Central configuration for the blog extraction pipeline
import logging
try:
    from langdetect import detect 
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False
    logging.warning("langdetect not installed. Language detection disabled.")
    
# Configuration
RSS_FEED_URL = "https://nigerdeltapeople.com/aniocha-north/feed/"
OUTPUT_FILE = "data/test/pdf_dataset.jsonl"
STATE_FILE = "pipeline_state_main3.json"
LOG_FILE = "extraction_main3.log"
MIN_CONTENT_LENGTH = 100          # characters
MAX_RETRIES = 3
REQUEST_TIMEOUT = 15
INITIAL_DELAY = 1.0               # seconds
MAX_DELAY = 10.0                  # seconds
DELAY_ADJUST_FACTOR = 0.1         # how much to adapt based on response time

# Boilerplate patterns (regex)
BOILERPLATE_PATTERNS = [
    r"(?i)posted\s+by\s+\w+",               # "Posted by John"
    r"(?i)labels:\s*.*$",                   # "Labels: history, culture"
    r"(?i)share\s+this\s+post",             # "Share this post"
    r"(?i)no\s+comments",                   # "No comments"
    r"(?i)reactions:",                      # "Reactions:"
    r"(?i)email\s+this\s+blog",             # "Email this blog"
    r"(?i)newer\s+post",                    # "Newer Post"
    r"(?i)older\s+post",                    # "Older Post"
    r"(?i)home\s+post",                     # "Home post"
    r"^\s*$",                               # empty lines (handled separately)
]

# Normalise punctuation mapping
PUNCT_MAP = {
    "‘": "'", "’": "'", "“": '"', "”": '"',
    "–": "-", "—": "-", "…": "...",
    " ": " ",   # non-breaking space
}
