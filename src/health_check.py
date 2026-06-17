"""
Health check utility - verify all systems are operational
"""

import os
import sys
from pathlib import Path
from typing import Dict

import requests

from src.logger import setup_logger

sys.path.insert(0, str(Path(__file__).parent.parent))

logger = setup_logger(__name__)


def check_database() -> bool:
    """Check if PostgreSQL database is accessible"""
    try:
        from src.database import NewsletterDatabase

        db = NewsletterDatabase()
        count = db.check_database_connection()
        if count:
            logger.info("✅ Database: OK (connection successful)")
        return True
    except Exception as e:
        logger.error(f"❌ Database: FAILED ({type(e).__name__}: {str(e)[:50]})")
        return False


def check_email() -> bool:
    """Check if email credentials are valid"""
    try:
        from src.config import SENDER_EMAIL, SENDER_PASSWORD

        if not SENDER_EMAIL or not SENDER_PASSWORD:
            raise ValueError("Email credentials not configured")

        logger.info(f"✅ Email config: OK ({SENDER_EMAIL})")
        return True
    except Exception as e:
        logger.error(f"❌ Email config: FAILED ({type(e).__name__}: {str(e)[:50]})")
        return False


def check_ollama() -> bool:
    """Check if Ollama AI model is available"""
    try:
        from ollama import list

        models = list()

        if models:
            logger.info(f"✅ Ollama AI: OK (model {os.getenv('MODEL_NAME')} available)")
            return True
        else:
            logger.warning("⚠️  Ollama AI: Degraded (no response)")
            return False
    except Exception as e:
        logger.warning(f"⚠️  Ollama AI: NOT AVAILABLE ({type(e).__name__})")
        logger.warning(f"Ollama error details: {str(e)}")
        return False


def check_openrouter() -> bool:
    """Check if OpenRouter AI model is available"""
    try:
        from openrouter import OpenRouter

        with OpenRouter(api_key=os.getenv("OPENROUTER_API_KEY")) as client:
            response = client.chat.send(
                model=os.getenv("MODEL_NAME"), messages=[{"role": "user", "content": "ping"}], stream=False
            )

        if response and response.choices[0].message.content:
            logger.info(f"✅ OpenRouter AI: OK (model {os.getenv('MODEL_NAME')} available)")
            return True
        else:
            logger.warning("⚠️  OpenRouter AI: Degraded (no response)")
            return False
    except Exception as e:
        logger.warning(f"⚠️  OpenRouter AI: NOT AVAILABLE ({type(e).__name__})")
        logger.warning(f"OpenRouter error details: {str(e)}")
        return False


def check_gcp_blog() -> bool:
    """Check if GCP blog RSS feed is accessible"""
    try:

        from src.config import GCP_BLOG_URL

        response = requests.get(GCP_BLOG_URL, timeout=5)  # Timeout de 5 secondes
        if response.status_code == 200:
            logger.info(f"✅ GCP Blog: OK ({GCP_BLOG_URL}) (connection successful)")
            return True
        else:
            logger.warning(f"⚠️ GCP Blog: Degraded ({GCP_BLOG_URL}) (response code: {response.status_code})")
            return False
    except requests.exceptions.RequestException as e:
        logger.error(f"❌ GCP Blog: FAILED ({GCP_BLOG_URL}). Erreur : {e}")
        return False


def verify_setup() -> Dict[str, bool]:
    """
    Run all health checks

    Returns:
        Dictionary with system status
    """
    logger.info("\n" + "=" * 60)
    logger.info("🏥 Running System Health Checks...")
    logger.info("=" * 60 + "\n")

    ai = None
    if os.getenv("LOCAL_DEVELOPMENT") == "TRUE":
        ai = check_ollama()
    else:
        ai = check_openrouter()

    status = {"database": check_database(), "email": check_email(), "ai": ai, "gcp_blog": check_gcp_blog()}

    logger.info("=" * 60)

    # Summary
    all_ok = all(status.values())
    if all_ok:
        logger.info("✅ All systems operational! Ready to run.")
    else:
        failed = [k for k, v in status.items() if not v]
        logger.warning(f"⚠️  Some systems unavailable: {', '.join(failed)}")

    logger.info("=" * 60 + "\n")

    return status


if __name__ == "__main__":
    status = verify_setup()

    # Exit with error code if critical systems failed
    if not (status["database"] and status["email"]):
        sys.exit(1)

    sys.exit(0)
