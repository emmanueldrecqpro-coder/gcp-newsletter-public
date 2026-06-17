import os
import time

from openrouter import OpenRouter

from src.config import CHAT_CONTENT_MESSAGE_IMPROVE, CHAT_CONTENT_MESSAGE_SUMMARY
from src.logger import setup_logger
from src.utils.article import get_reading_time

logger = setup_logger(__name__)


def improve_summary(summary: str) -> str:
    """Improve the summary by making it more engaging and clear"""
    try:
        with OpenRouter(api_key=os.getenv("OPENROUTER_API_KEY")) as client:

            response = client.chat.send(
                model=os.getenv("MODEL_NAME"),
                messages=[
                    {
                        "role": "user",
                        "content": f"""
                        {CHAT_CONTENT_MESSAGE_IMPROVE}

                        Summary is : {summary}
                        """,
                    }
                ],
                stream=False,
            )

        # ! DEBUG
        if os.getenv("VERBOSE") == "TRUE":
            logger.debug(f"DEBUG improved response: {response.choices[0].message.content}\n")

        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.warning(f"Summary improvement failed (returning original): {e}")
        return ""


def summarize_text(title: str, article_text: str, idx: int, total: int) -> str:
    """Summarize text using openrouter"""

    logger.info(f"Start summarizing article {idx + 1} of {total} articles...")
    logger.info(f"Article title: {title[:60]}...")
    start_time = time.perf_counter()

    try:
        with OpenRouter(api_key=os.getenv("OPENROUTER_API_KEY")) as client:
            response = client.chat.send(
                model=os.getenv("MODEL_NAME"),
                messages=[
                    {
                        "role": "user",
                        "content": f"""
                        {CHAT_CONTENT_MESSAGE_SUMMARY}

                        Text to summarize:
                        {article_text}""",
                    }
                ],
                temperature=0.0,  # Deterministic
                top_p=0.9,
                stream=False,
            )

            logger.info("Summarization completed successfully.")

            response_text = response.choices[0].message.content

            # ! DEBUG
            if os.getenv("VERBOSE") == "TRUE":
                logger.debug(f"DEBUG Raw response: {response_text}\n")

            improved_summary = improve_summary(response_text)

            end_time = time.perf_counter()
            elapsed = end_time - start_time
            logger.info(f"Summarization time: {elapsed:.2f} seconds")

            return improved_summary if improved_summary else response_text.strip()

    except Exception as e:
        logger.warning(f"AI summarization failed (will use fallback): {e}")
        return ""


def summarize_posts(posts: list):
    """Summarize all posts in the list using AI"""

    updated_posts = []

    total_posts = len(posts)
    for idx, post in enumerate(posts):

        # Summarize the article text using AI
        summary = summarize_text(post.get("title", ""), post.get("article_text", ""), idx, total_posts)

        if summary == "":
            summary = post.get("article_text", "")[:500] + "..."  # Fallback to raw text if summary is empty
            status = "❌ NOT SUMMARIZED"
        else:
            status = "✅ SUMMARIZED"

        # add progress bar for summary text with ai
        # Calculate progress percentage
        progress_pct = (idx / total_posts) * 100

        # Show progress with percentage
        logger.info(f"[{idx:2d}/{total_posts}] ({progress_pct:5.1f}%) {status} | " f"{post['title'][:55]}...")

        if post and summary:
            post["summary"] = summary

        post["reading_time"] = get_reading_time(post.get("article_text", ""))

        if post:
            updated_posts.append(post)

    return updated_posts
