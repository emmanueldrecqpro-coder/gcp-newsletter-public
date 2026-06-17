"""
Complete workflow of the newsletter
"""

import os
import sys
from pathlib import Path

from src import ai_ollama, ai_openrouter
from src.database import NewsletterDatabase, SubscriberDatabase
from src.email_sender import main as send_test_email
from src.health_check import verify_setup
from src.logger import setup_logger
from src.newsletter import NewsletterGenerator
from src.scraper import GCPBlogScraper

sys.path.insert(0, str(Path(__file__).parent))

logger = setup_logger(__name__)
logger.info("=" * 60)
logger.info("GCP Newsletter - Complete Workflow")
logger.info("=" * 60)

# ? Step 0: Verify system setup
logger.info("[0/7] Verifying system setup...\n")
setup_results = verify_setup()

if not all(setup_results.values()):
    logger.error("❌ System setup verification failed. Please fix the issues above before running the workflow.")
    sys.exit(1)

# ? Step 1: Clear old data and scrape fresh posts
logger.info("[1/7] Scraping GCP blog...\n")
db = NewsletterDatabase()
# db.db_path.unlink(missing_ok=True)  # Delete old database
db.init_database()  # Create fresh database

posts_title_from_db = db.get_all_posts_title()  # This will be empty at this point

scraper = GCPBlogScraper()

max_posts_env_var = os.getenv("MAX_POSTS", 20)
max_posts = int(max_posts_env_var) if isinstance(max_posts_env_var, str) and max_posts_env_var.isdigit() else 20
posts = scraper.scrape(max_posts=max_posts, posts_title_from_db=posts_title_from_db)

if not posts:
    logger.error("No new posts found for the newsletter.")
    sys.exit(0)

# ? Step 2: Summarize articles using AI
logger.info("\n[2/7] Summarize articles using AI...\n")

if os.getenv("LOCAL_DEVELOPMENT") == "TRUE":
    logger.info("Using Ollama for summarization (local development mode)")
    summarize_posts = ai_ollama.summarize_posts(posts)
else:
    logger.info("Using OpenRouter for summarization (production mode)")
    summarize_posts = ai_openrouter.summarize_posts(posts)

# ? Step 3: Save posts to database (with summaries)
logger.info("\n[3/7] Saving posts to database...\n")
saved_posts = db.save_all_posts(posts)

# ? Step 4: Generate newsletter
logger.info("\n\n[4/7] Generating newsletter HTML...\n")
generator = NewsletterGenerator()
newsletter = generator.generate()

if newsletter:
    logger.info(f"✅ Newsletter generated with {newsletter['post_count']} posts")
else:
    logger.error("❌ No newsletter generated")
    sys.exit(1)

# ? Step 5: Set up test subscribers
logger.info("\n\n[5/7] Getting subscribers from database...\n")

# Get newletter subscribers from database
subscriber_db = SubscriberDatabase()
subscriber_db.init_database

test_email = os.environ.get("TEST_SUBSCRIBER_EMAIL")

subscriber_db.add_subscriber(test_email)

subscribers = subscriber_db.get_subscribers()
logger.info(f"✅ Subscribers: {subscribers}")

# ? Step 6: Send newsletter to subscribers (simulated)
email_sender = NewsletterGenerator()
logger.info("\n\n[6/7] Sending test newsletter...\n")
email_sender.generate()  # This will send the newsletter to all subscribers
logger.info(f"✅ Newsletter sent to {len(subscribers)} subscribers")
send_test_email(subscribers)  # This will read the generated newsletter HTML and send it to subscribers

# ? Step 7: Mark posts as sent (simulated)
logger.info("\n\n[7/7] Marking posts as sent...")
db.mark_posts_as_sent(newsletter["post_ids"])
logger.info(f"✅ {len(newsletter['post_ids'])} posts marked as sent")

logger.info("\n" + "=" * 60)
logger.info("✅ Workflow completed successfully!")
logger.info("=" * 60)
