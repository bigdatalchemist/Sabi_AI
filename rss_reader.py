# rss_reader.py - Fetch and parse RSS feed entries, now including author information
import time
from typing import List, Tuple

import requests
from bs4 import BeautifulSoup

from config import RSS_FEED_URL, REQUEST_TIMEOUT
from logger import logger

# RSS feed handling (unchanged but now passes author)
def get_all_posts_from_feed() -> List[Tuple[str, dict]]:
    """Return list of (url, feed_metadata_dict) for all posts."""
    all_posts = []
    start = 1
    max_results = 50
    while True:
        params = {"max-results": max_results, "start-index": start}
        try:
            resp = requests.get(RSS_FEED_URL, params=params, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "xml")
            entries = soup.find_all("entry")
            if not entries:
                break
            for entry in entries:
                title = entry.find("title").get_text(strip=True) if entry.find("title") else ""
                url_tag = entry.find("link", rel="alternate")
                url = url_tag["href"] if url_tag else ""
                published = entry.find("published").get_text(strip=True) if entry.find("published") else ""
                author_tag = entry.find("author")
                author = ""
                if author_tag:
                    name = author_tag.find("name")
                    if name:
                        author = name.get_text(strip=True)
                # categories
                tags = [cat.get_text(strip=True) for cat in entry.find_all("category")]
                if url:
                    feed_metadata = {
                        "title": title,
                        "published": published,
                        "author": author,
                        "tags": tags
                    }
                    all_posts.append((url, feed_metadata))
            if len(entries) < max_results:
                break
            start += max_results
            time.sleep(0.5)
        except Exception as e:
            logger.error(f"RSS pagination error at start={start}: {e}")
            break
    logger.info(f"Found {len(all_posts)} posts in RSS feed.")
    return all_posts
