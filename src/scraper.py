"""
RSS feed parser for GCP official blog
"""

import sys
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Dict, List, Optional

import feedparser
import requests
from bs4 import BeautifulSoup

from src.config import GCP_BLOG_URL
from src.database import NewsletterDatabase
from src.logger import setup_logger

sys.path.insert(0, str(Path(__file__).parent.parent))
logger = setup_logger(__name__)


class HTMLStripper(HTMLParser):
    def __init__(self):
        super().__init__()
        self.reset()
        self.strict = False
        self.convert_charrefs = True
        self.text = []

    def handle_data(self, data):
        self.text.append(data)

    def get_data(self):
        return "".join(self.text)


class GCPBlogScraper:
    """Parse RSS feed from Google Cloud Platform official blog"""

    def __init__(self, feed_url: str = GCP_BLOG_URL):
        self.feed_url = feed_url
        self.db = NewsletterDatabase()

    def scrape_posts(self, max_posts: int, posts_title_from_db: List[str] = None) -> List[Dict]:
        """Parse blog posts from RSS feed"""
        try:
            logger.info(f"Fetching RSS feed from {self.feed_url}...")
            feed = feedparser.parse(self.feed_url)

            if feed.status == 200 and feed.entries:
                logger.info(f"Successfully fetched feed: {len(feed.entries)} entries found.")

            if feed.bozo:
                logger.warning(f"⚠️ Warning: Feed parsing issue: {feed.bozo_exception}")

            return self.get_new_posts_from_feed(max_posts, feed, posts_title_from_db) if feed.entries else []

        except Exception as e:
            logger.error(f"Error fetching feed: {e}")
            return []

    def get_new_posts_from_feed(self, max_posts: int, feed, posts_title_from_db: List[str]) -> List[Dict]:
        """Get new posts from feed that are not in database"""
        new_posts = []
        for entry in feed.entries:
            try:
                # Check if post title already exists in database to avoid duplicates
                # We check both title and published date to be more robust against posts with same title
                post_in_db = False
                for post_title in posts_title_from_db:
                    if entry.get("title", "") == post_title[0] and entry.get("published", "") == post_title[1]:
                        post_in_db = True
                        break

                if post_in_db:
                    continue  # Skip duplicates

                post = self._extract_post_data(entry)

                if post is None:
                    continue  # Skip if post is None (e.g. duplicate or parsing error)

                post["tags"] = [tag.term for tag in entry.get("tags", [])]

                if post:
                    new_posts.append(post)
            except Exception as e:
                logger.error(f"Error extracting post: {e}")
                continue

        return new_posts

    def _extract_post_data(self, entry) -> Optional[Dict]:
        """Extract data from RSS entry"""
        try:
            title = entry.get("title", "")

            url = entry.get("link", "")
            summary = entry.get("summary", "")

            # Remove HTML tags from summary
            if summary:
                stripper = HTMLStripper()
                stripper.feed(summary)
                summary = stripper.get_data()[:500]  # Limit to 500 chars

            # Parse published date
            published_date = None
            if hasattr(entry, "published"):
                published_date = entry.published
            elif hasattr(entry, "published_parsed"):
                published_date = datetime(*entry.published_parsed[:6]).isoformat()

            # Get author
            author = entry.get("author", "")

            article_text = self.parse_url(url) if url else None

            if not title or not url:
                return None

            return {
                "title": title,
                "url": url,
                "summary": summary,
                "article_text": article_text,
                "author": author,
                "published_date": published_date,
            }

        except Exception as e:
            logger.error(f"Error parsing entry: {e}")
            return None

    def parse_url(self, url: str) -> Optional[str]:
        """Parse a page URL to extract all relevant text content from the article"""
        try:
            logger.info(f"Fetching new article content from {url}...")
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            # Utiliser BeautifulSoup pour analyser le code HTML
            soup = BeautifulSoup(response.text, "html.parser")

            article_body = soup.find(class_="c-blog-post__content") or soup.find("article")

            if article_body:
                # Remove "Related articles" section using track-metadata-module attribute
                related_section = article_body.find(attrs={"track-metadata-module": "related articles"})
                if related_section:
                    related_section.decompose()

                article_text = article_body.get_text(separator=" ", strip=True)
            else:
                # Fallback: extract all text if specific article body not found
                article_text = soup.get_text(separator=" ", strip=True)

            return article_text

        except Exception as e:
            logger.error(f"Error parsing URL: {e}")
            return None

    def scrape(self, max_posts: int, posts_title_from_db: List[str] = None) -> int:
        """Scrape posts"""
        posts = self.scrape_posts(max_posts, posts_title_from_db)

        if not posts:
            logger.info("No posts found in feed!")
            return 0

        logger.info(f"📥 Processing {len(posts)} posts from feed...")
        logger.info("=" * 60)
        logger.info("✅ Scraping complete!")

        return posts
