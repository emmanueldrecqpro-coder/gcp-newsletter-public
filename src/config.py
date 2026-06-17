"""
Configuration settings for the Newsletter application
"""

import os
from pathlib import Path


def validate_env_vars():
    """Check if all required environment variables are set"""
    required_vars = [
        "POSTGRES_HOST",
        "POSTGRES_PORT",
        "POSTGRES_DB",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
        "SENDER_EMAIL",
        "SENDER_PASSWORD",
    ]

    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        raise ValueError(
            "❌ Missing required environment variables:\n  "
            + "\n  ".join(missing_vars)
            + "\n\nSet these in your .env file or GitHub Actions secrets"
        )


# Call validation at module load
try:
    validate_env_vars()
except ValueError as e:
    print(e)
    exit(1)

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / "templates"

CHAT_CONTENT_MESSAGE_SUMMARY = """
                    You are a journalist tasked with summarizing a technical blog post for a newsletter audience.
                    Summarize the following text in a direct and concise manner (do not use bullet points or lists).
                    Do not include any introductory phrases or meta-commentary.
                    Only output the summary as a standalone paragraph.
                    This summary will be used in a newsletter, so it should be clear and engaging.
                    """

CHAT_CONTENT_MESSAGE_IMPROVE = """
                    You are a reviewer tasked to only remove introductory phrases or meta-commentary from the given summary.
                    Do not change anything if the summary do not contain any introductory phrases or meta-commentary.
                    """

# PostgreSQL configuration
POSTGRES_HOST = os.getenv("POSTGRES_HOST")
POSTGRES_PORT = os.getenv("POSTGRES_PORT")
POSTGRES_DB = os.getenv("POSTGRES_DB")
POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")

# Database connection string
DATABASE_URL = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

# Blog configuration
GCP_BLOG_URL = "https://cloudblog.withgoogle.com/rss/"
SCRAPE_INTERVAL_HOURS = 24  # Hours between scrapes

# Email configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
NEWSLETTER_SUBJECT = "Weekly GCP Blog Digest"

# Newsletter settings
MAX_POSTS_PER_NEWSLETTER = 10
TIMEZONE = "UTC"
