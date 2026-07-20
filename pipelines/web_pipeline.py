# main.py (modified)
import json
import time
import argparse
from config import OUTPUT_FILE, STATE_FILE, MIN_CONTENT_LENGTH
from content_extractor import extract_article_text
from fetcher import fetch_with_retry_and_throttle
from logger import logger
from metadata_extractor import extract_metadata_from_html
from normalizer import normalise_content
from rate_limiter import AdaptiveRateLimiter
from rss_reader import get_all_posts_from_feed
from pipeline.state import PipelineState

def load_urls_from_file(filepath: str):
    with open(filepath, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def process_urls(urls, state, rate_limiter, feed_metadata=None):
    """Process a list of URLs, optionally with feed metadata."""
    new_count = 0
    for url in urls:
        if state.is_processed(url):
            logger.debug(f"Skipping already processed: {url}")
            continue

        logger.info(f"Processing: {url}")

        rate_limiter.wait()
        html = fetch_with_retry_and_throttle(url, rate_limiter)
        if not html:
            logger.error(f"Skipping {url} – could not fetch HTML")
            continue

        text = extract_article_text(html, url)
        if not text or len(text) < MIN_CONTENT_LENGTH:
            logger.warning(f"Content too short for {url} (len={len(text) if text else 0})")
            continue

        text = normalise_content(text)
        metadata = extract_metadata_from_html(html, url, feed_metadata or {})
        metadata["content"] = text

        with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(metadata, ensure_ascii=False) + "\n")

        state.mark_processed(url, {
            "title": metadata["title"],
            "published": metadata.get("published", ""),
            "tags": metadata.get("tags", []),
            "content_length": len(text),
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S")
        })
        new_count += 1
        logger.info(f"Saved and recorded: {url}")
    return new_count

def main():
    parser = argparse.ArgumentParser(description="Extract blog posts from RSS feed or URL list.")
    parser.add_argument("--urls", type=str, help="Path to a text file containing one URL per line")
    parser.add_argument("--output", type=str, help="Override OUTPUT_FILE")
    parser.add_argument("--state", type=str, help="Override STATE_FILE")
    args = parser.parse_args()

    # Determine output and state files
    output_file = args.output if args.output else OUTPUT_FILE   # OUTPUT_FILE from config
    state_file = args.state if args.state else STATE_FILE       # STATE_FILE from config

    state = PipelineState(state_file)
    rate_limiter = AdaptiveRateLimiter()

    if args.urls:
        # Mode 2: Process a list of URLs from file
        urls = load_urls_from_file(args.urls)
        logger.info(f"Loaded {len(urls)} URLs from {args.urls}")
        new_count = process_urls(urls, state, rate_limiter)
        logger.info(f"Pipeline finished. New posts saved: {new_count}")
    else:
        # Mode 1: Original RSS feed mode
        all_posts = get_all_posts_from_feed()
        logger.info(f"Total posts in feed: {len(all_posts)}")
        new_count = 0
        for url, feed_metadata in all_posts:
            if state.is_processed(url):
                logger.debug(f"Skipping already processed: {url}")
                continue
            logger.info(f"Processing: {feed_metadata.get('title')} - {url}")
            rate_limiter.wait()
            html = fetch_with_retry_and_throttle(url, rate_limiter)
            if not html:
                logger.error(f"Skipping {url} – could not fetch HTML")
                continue
            text = extract_article_text(html, url)
            if not text or len(text) < MIN_CONTENT_LENGTH:
                logger.warning(f"Content too short for {url} (len={len(text) if text else 0})")
                continue
            text = normalise_content(text)
            metadata = extract_metadata_from_html(html, url, feed_metadata)
            metadata["content"] = text
            with open(output_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(metadata, ensure_ascii=False) + "\n")
            state.mark_processed(url, {
                "title": metadata["title"],
                "published": metadata["published"],
                "tags": metadata["tags"],
                "content_length": len(text),
                "processed_at": time.strftime("%Y-%m-%d %H:%M:%S")
            })
            new_count += 1
            logger.info(f"Saved and recorded: {url}")
        logger.info(f"Pipeline finished. New posts saved: {new_count}")

    logger.info(f"Total processed URLs according to state: {len(state.processed_urls)}")

if __name__ == "__main__":
    main()