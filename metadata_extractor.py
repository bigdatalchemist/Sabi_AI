# metadata_extractor.py - Extract metadata from blog post HTML and feed data
from bs4 import BeautifulSoup
from config import LANGDETECT_AVAILABLE
from urllib.parse import urlparse
import re

# Only import detect if available
if LANGDETECT_AVAILABLE:
    from langdetect import detect
# Metadata extraction
def extract_metadata_from_html(html: str, url: str, feed_metadata: dict) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    source_domain = urlparse(url).netloc 
    metadata = {
        "source": source_domain,
        "url": url,
        "title": feed_metadata.get("title", ""),
        "published": feed_metadata.get("published", ""),
        "author": "",
        "tags": [],
        "language": "en" if not LANGDETECT_AVAILABLE else None
    }

    # If title is empty, try to extract from HTML
    if not metadata["title"]:
        # Try <title> tag
        title_tag = soup.find("title")
        if title_tag:
            metadata["title"] = title_tag.get_text(strip=True)
        else:
            # Fallback to first <h1>
            h1_tag = soup.find("h1")
            if h1_tag:
                metadata["title"] = h1_tag.get_text(strip=True)

    # Extract published date from HTML if feed_metadata didn't provide it
    if not metadata["published"]:
        # Look for common meta tags
        date_meta_selectors = [
            'meta[property="article:published_time"]',
            'meta[name="article:published_time"]',
            'meta[property="og:published_time"]',
            'meta[name="og:published_time"]',
            'meta[name="date"]',
            'meta[name="pubdate"]',
            'meta[name="publish_date"]',
            'meta[name="dc.date"]',
            'meta[name="dcterms.created"]',
        ]
        for selector in date_meta_selectors:
            tag = soup.select_one(selector)
            if tag and tag.get("content"):
                metadata["published"] = tag["content"].strip()
                break
        
        # If still not found, look for visible date elements (common classes)
        if not metadata["published"]:
            date_elem = soup.find("time", class_=re.compile(r"date|published|entry-date"))
            if date_elem and date_elem.get("datetime"):
                metadata["published"] = date_elem["datetime"]
            elif date_elem:
                metadata["published"] = date_elem.get_text(strip=True)
        
        # Fallback: look for any element with class containing "date" or "publish"
        if not metadata["published"]:
            for cls in ["date", "published", "publish-date", "entry-date", "post-date"]:
                elem = soup.find(class_=re.compile(cls, re.I))
                if elem:
                    metadata["published"] = elem.get_text(strip=True)
                    break

    # Try to find author from HTML
    author_elem = soup.find("meta", attrs={"name": "author"})
    if author_elem and author_elem.get("content"):
        metadata["author"] = author_elem["content"]
    else:
        # Blogger often puts author in a link with rel="author"
        author_link = soup.find("link", rel="author")
        if author_link and author_link.get("title"):
            metadata["author"] = author_link["title"]
        else:
            # Fallback: from feed (if provided)
            metadata["author"] = feed_metadata.get("author", "")

    # Extract tags/categories from HTML (Blogger uses 'labels')
    labels_div = soup.find("div", class_="post-labels")
    if labels_div:
        label_links = labels_div.find_all("a")
        metadata["tags"] = [a.get_text(strip=True) for a in label_links if a.get_text(strip=True)]
    else:
        # Alternative: meta keywords
        keywords = soup.find("meta", attrs={"name": "keywords"})
        if keywords and keywords.get("content"):
            metadata["tags"] = [kw.strip() for kw in keywords["content"].split(",")]

    # Language detection
    if LANGDETECT_AVAILABLE and metadata["language"] is None:
        try:
            # Use the extracted text content (pass it or re-extract)
            # For simplicity, we'll detect from the HTML's visible text
            text_sample = soup.get_text(separator=" ", strip=True)[:2000]
            metadata["language"] = detect(text_sample)
        except Exception:
            metadata["language"] = "unknown"

    return metadata
