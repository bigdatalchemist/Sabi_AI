# content_extractor.py
import re
from bs4 import BeautifulSoup
from config import MIN_CONTENT_LENGTH

def extract_main_text_density(soup: BeautifulSoup) -> str:
    """Remove navigation elements, then find the element with the most text."""
    for tag in soup.find_all(["script", "style", "nav", "header", "footer", "aside", "form", "iframe"]):
        tag.decompose()
    for sidebar_class in ['sidebar', 'widget', 'blog-pager', 'post-footer', 'comments']:
        for tag in soup.find_all('div', class_=re.compile(sidebar_class)):
            tag.decompose()
    # Find all block-level candidates
    candidates = soup.find_all(["div", "article", "section", "main", "body"])
    best_elem = None
    best_len = 0
    for elem in candidates:
        text = elem.get_text(separator=" ", strip=True)
        l = len(text)
        if l > best_len:
            best_len = l
            best_elem = elem
    if best_elem and best_len > MIN_CONTENT_LENGTH:
        return best_elem.get_text(separator="\n", strip=True)
    return ""

def extract_article_text(html: str, url: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    
    # Strategy 1: Blogger-specific selectors (most reliable for this blog)
    selectors = [
        "div.post-body.entry-content.float-container",
        "div.post-body.entry-content",
        "div.post-body",
        "div.entry-content",
        "article",
        "main"
    ]
    for selector in selectors:
        elem = soup.select_one(selector)
        if elem:
            text = elem.get_text(separator="\n", strip=True)
            if len(text) > MIN_CONTENT_LENGTH:
                return text
    
    # Strategy 2: Density-based (if selectors fail)
    text = extract_main_text_density(soup)
    if len(text) > MIN_CONTENT_LENGTH:
        return text
    
    # Strategy 3: Last resort – whole body without nav/header/footer
    for tag in soup.find_all(["nav", "header", "footer", "aside", "script", "style"]):
        tag.decompose()
    body = soup.find("body")
    if body:
        text = body.get_text(separator="\n", strip=True)
        if len(text) > MIN_CONTENT_LENGTH:
            return text
    
    # If all fail, return whatever we have (even if short)
    return text if text else ""