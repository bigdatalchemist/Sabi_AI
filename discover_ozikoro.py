# discover_ozikoro.py
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
from typing import List, Set

BASE_URL = "https://ozikoro.com"
SEARCH_QUERY = "anioma"
SEARCH_URL = f"{BASE_URL}/?s={SEARCH_QUERY}"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0"
REQUEST_DELAY = 1.0  # seconds between page requests

def get_soup(url: str) -> BeautifulSoup:
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    return BeautifulSoup(resp.text, "html.parser")

def extract_article_links(soup: BeautifulSoup) -> List[str]:
    """
    Find all links to individual posts.
    Typical WordPress search result: <h2 class="entry-title"><a href="...">
    """
    links = []
    # Look for article titles inside h2 with typical classes
    for title_elem in soup.find_all("h2", class_="entry-title"):
        a = title_elem.find("a", href=True)
        if a:
            href = a["href"]
            if href.startswith(BASE_URL) or href.startswith("/"):
                abs_url = urljoin(BASE_URL, href)
                links.append(abs_url)
    # Fallback: any a inside article tag
    for article in soup.find_all("article"):
        a = article.find("a", href=True)
        if a and a["href"] not in links:
            abs_url = urljoin(BASE_URL, a["href"])
            links.append(abs_url)
    return links

def get_next_page_url(soup: BeautifulSoup) -> str | None:
    """Find the 'Next' pagination link."""
    next_link = soup.find("a", text=lambda t: t and "Next" in t)
    if not next_link:
        next_link = soup.find("a", class_="next")
    if next_link and next_link.get("href"):
        return urljoin(BASE_URL, next_link["href"])
    return None

def discover_ozikoro_urls() -> Set[str]:
    all_urls = set()
    current_url = SEARCH_URL
    page = 1
    print(f"Starting discovery from {SEARCH_URL}")
    while current_url:
        print(f"Fetching search page {page}: {current_url}")
        soup = get_soup(current_url)
        page_urls = extract_article_links(soup)
        new_urls = set(page_urls) - all_urls
        if new_urls:
            print(f"  Found {len(new_urls)} new article URLs")
            all_urls.update(new_urls)
        else:
            print("  No new URLs found – stopping pagination.")
            break
        current_url = get_next_page_url(soup)
        if current_url:
            time.sleep(REQUEST_DELAY)
        page += 1
    print(f"Discovery finished. Total unique article URLs: {len(all_urls)}")
    return all_urls

if __name__ == "__main__":
    urls = discover_ozikoro_urls()
    with open("ozikoro_urls.txt", "w", encoding="utf-8") as f:
        for url in sorted(urls):
            f.write(url + "\n")
    print("URLs saved to ozikoro_urls.txt")