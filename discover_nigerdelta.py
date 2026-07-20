# discover_nigerdelta.py
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time
from typing import List, Set

BASE_URL = "https://nigerdeltapeople.com"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0"
REQUEST_DELAY = 1.0

# Anioma local government areas 
LGA_URLS = [
    "https://nigerdeltapeople.com/aniocha-north/",
    "https://nigerdeltapeople.com/aniocha-south/",
    "https://nigerdeltapeople.com/oshimili-north/",
    "https://nigerdeltapeople.com/oshimili-south/",
    "https://nigerdeltapeople.com/ndokwa-east/",
    "https://nigerdeltapeople.com/ndokwa-west/",
    "https://nigerdeltapeople.com/ika-north-east/",
    "https://nigerdeltapeople.com/ika-south/",
    "https://nigerdeltapeople.com/ukwuani/",
]

def get_soup(url: str) -> BeautifulSoup:
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    return BeautifulSoup(resp.text, "html.parser")

def extract_article_links_from_category(soup: BeautifulSoup) -> Set[str]:
    """Extract links to kingdom/article pages from a category page."""
    links = set()
    # Common patterns: <h2 class="entry-title"> <a href="...">
    for title in soup.find_all(["h2", "h3"], class_="entry-title"):
        a = title.find("a", href=True)
        if a:
            href = a["href"]
            if "/kingdom" in href or "/kingdom/" in href:
                links.add(urljoin(BASE_URL, href))
    # Also look for any link inside article elements
    for article in soup.find_all("article"):
        a = article.find("a", href=True)
        if a:
            href = a["href"]
            if "/kingdom" in href:
                links.add(urljoin(BASE_URL, href))
    return links

def discover_nigerdelta_urls() -> Set[str]:
    all_urls = set()
    for lga_url in LGA_URLS:
        print(f"Processing category: {lga_url}")
        soup = get_soup(lga_url)
        page_urls = extract_article_links_from_category(soup)
        new_urls = page_urls - all_urls
        if new_urls:
            print(f"  Found {len(new_urls)} new URLs from {lga_url}")
            all_urls.update(new_urls)
        else:
            print(f"  No new URLs from {lga_url}")
        time.sleep(REQUEST_DELAY)
    print(f"Total unique URLs from nigerdeltapeople.com: {len(all_urls)}")
    return all_urls

if __name__ == "__main__":
    urls = discover_nigerdelta_urls()
    with open("nigerdelta_urls.txt", "w", encoding="utf-8") as f:
        for url in sorted(urls):
            f.write(url + "\n")
    print("URLs saved to nigerdelta_urls.txt")