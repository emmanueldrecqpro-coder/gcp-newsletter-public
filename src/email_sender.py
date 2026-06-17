"""
Email sending functionality for newsletter distribution
"""

import smtplib
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import List

from src.config import NEWSLETTER_SUBJECT, SENDER_EMAIL, SENDER_PASSWORD, SMTP_PORT, SMTP_SERVER
from src.database import NewsletterDatabase
from src.logger import setup_logger
from src.utils.retry import retry

logger = setup_logger(__name__)


sys.path.insert(0, str(Path(__file__).parent.parent))


class NewsletterEmailSender:
    """Send newsletter emails to subscribers"""

    def __init__(
        self,
        smtp_server: str = SMTP_SERVER,
        smtp_port: int = SMTP_PORT,
        sender_email: str = SENDER_EMAIL,
        sender_password: str = SENDER_PASSWORD,
    ):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.db = NewsletterDatabase()

    @retry(max_attempts=3, delay=2, backoff=2)
    def send_email(self, recipient: str, subject: str, html_body: str) -> bool:
        """Send a single email"""
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.sender_email
            message["To"] = recipient

            # Attach HTML content
            html_part = MIMEText(html_body, "html")
            message.attach(html_part)

            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=10) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, recipient, message.as_string())

            logger.info(f"✅ Email sent to {recipient}")
            return True

        except smtplib.SMTPAuthenticationError:
            logger.error("❌ Authentication failed. Check email and password.")
            return False
        except Exception as e:
            logger.error(f"❌ Error sending email to {recipient}: {e}")
            return False

    def send_newsletter(self, html_body: str, subscribers: List[str], subject: str = NEWSLETTER_SUBJECT) -> dict:
        """Send newsletter to all subscribers"""
        results = {"sent": 0, "failed": 0, "skipped": 0}

        if not subscribers:
            logger.info("No subscribers found!")
            return results

        logger.info(f"Sending newsletter to {len(subscribers)} subscribers...")

        for subscriber in subscribers:
            if not subscriber or not self._is_valid_email(subscriber):
                logger.info(f"- Skipped invalid email: {subscriber}")
                results["skipped"] += 1
                continue

            if self.send_email(subscriber, subject, html_body):
                results["sent"] += 1
            else:
                results["failed"] += 1

        logger.info("\nNewsletter sending complete:")
        logger.info(f"  Sent: {results['sent']}")
        logger.info(f"  Failed: {results['failed']}")
        logger.info(f"  Skipped: {results['skipped']}")

        return results

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        """Basic email validation"""
        return "@" in email and "." in email.split("@")[1]


def main(subscribers: List[str] = None):
    """Test email sending"""

    # Read generated newsletter HTML file
    newsletter_html_path = Path(__file__).parent.parent / "templates" / "newsletter_output.html"

    if newsletter_html_path.exists():
        with open(newsletter_html_path, "r", encoding="utf-8") as f:
            test_html = f.read()
    else:
        logger.info(f"Test HTML file not found at {newsletter_html_path}, using default test content.")
        test_html = "<h1>Test Newsletter</h1><p>This is a simple test email.</p>"

    # Send test email
    sender = NewsletterEmailSender()

    # Uncomment to actually send (requires valid Gmail credentials)
    sender.send_newsletter(test_html, subscribers, subject="Newsletter Test")

    # logger.info(f"Test mode: Would send to {len(subscriber_list)} subscribers")
    logger.info(f"Subscribers: {subscribers}")


if __name__ == "__main__":
    main()
