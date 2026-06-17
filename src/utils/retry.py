import time
from functools import wraps

from src.logger import setup_logger

logger = setup_logger(__name__)


def retry(max_attempts=3, delay=1, backoff=2):
    """
    Decorator for automatic retry with exponential backoff

    Args:
        max_attempts: Maximum number of retry attempts (default: 3)
        delay: Initial delay in seconds (default: 1)
        backoff: Exponential backoff multiplier (default: 2)

    Usage:
        @retry(max_attempts=3, delay=2, backoff=2)
        def send_email(recipient):
            # Will retry up to 3 times with delays: 2s, 4s
            pass
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0

            while attempt < max_attempts:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempt += 1

                    if attempt >= max_attempts:
                        # All attempts exhausted
                        logger.error(f"❌ {func.__name__} failed after {max_attempts} attempts: {e}")
                        raise

                    # Calculate wait time with exponential backoff
                    wait_time = delay * (backoff ** (attempt - 1))
                    logger.warning(
                        f"⚠️  Attempt {attempt}/{max_attempts} failed for {func.__name__}. "
                        f"Retrying in {wait_time}s... ({type(e).__name__}: {str(e)[:50]})"
                    )
                    time.sleep(wait_time)

        return wrapper

    return decorator
