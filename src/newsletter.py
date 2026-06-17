"""
Newsletter generation from blog posts
"""

import sys
from datetime import datetime
from pathlib import Path
from typing import Dict

from jinja2 import Template

from src.config import MAX_POSTS_PER_NEWSLETTER, TEMPLATES_DIR
from src.database import NewsletterDatabase
from src.logger import setup_logger

logger = setup_logger(__name__)

sys.path.insert(0, str(Path(__file__).parent.parent))


class NewsletterGenerator:
    """Generate HTML newsletter from blog posts"""

    def __init__(self, template_path: Path = None):
        if template_path is None:
            template_path = TEMPLATES_DIR / "newsletter.html"
        self.template_path = template_path
        self.db = NewsletterDatabase()
        self.template = self._load_template()

    def _load_template(self) -> Template:
        """Load and compile the HTML template"""
        if not self.template_path.exists():
            return self._default_template()

        with open(self.template_path, "r", encoding="utf-8") as f:
            return Template(f.read())

    def _default_template(self) -> Template:
        """Return default template if custom one doesn't exist"""
        default_html = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .container { max-width: 600px; margin: 0 auto; padding: 20px; }
        .header { background-color: #1f2937; color: white; padding: 20px; text-align: center; }
        .post { border-left: 4px solid #4285f4; padding: 15px; margin: 15px 0; background-color: #f9fafb; }
        .post-title { font-size: 18px; font-weight: bold; color: #1f2937; }
        .post-meta { font-size: 12px; color: #6b7280; margin: 5px 0; }
        .post-summary { font-size: 14px; color: #4b5563; margin: 10px 0; }
        .post-link { display: inline-block; margin-top: 10px;
                    padding: 8px 15px;
                    background-color: #4285f4;
                    color: white;
                    text-decoration: none;
                    border-radius: 4px;
        }
        .footer {   text-align: center;
                    font-size: 12px;
                    color: #9ca3af;
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #e5e7eb;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📰 GCP Blog Digest</h1>
            <p>{{ issue_date }}</p>
        </div>

        <div class="content">
            <h2>Latest Posts</h2>
            {% for post in posts %}
            <div class="post">
                <div class="post-title">{{ post.title }}</div>
                {% if post.author %}
                <div class="post-meta">By {{ post.author }} • {{ post.published_date }}</div>
                {% endif %}
                {% if post.summary %}
                <div class="post-summary">{{ post.summary }}</div>
                {% endif %}
                {% if post.url %}
                <a href="{{ post.url }}" class="post-link">Read Full Post →</a>
                {% endif %}
            </div>
            {% endfor %}
        </div>

        <div class="footer">
            <p>GCP Blog Digest - Auto-generated newsletter</p>
            <p><a href="#" style="color: #4285f4; text-decoration: none;">Unsubscribe</a></p>
        </div>
    </div>
</body>
</html>"""
        return Template(default_html)

    def generate(self, hours: int = 24) -> Dict:
        """Generate newsletter from recent posts"""
        posts = self.db.get_new_posts(hours)

        # Limit posts
        posts = posts[:MAX_POSTS_PER_NEWSLETTER]

        if not posts:
            return None

        posts_list = []

        # Format tags for display (currently as comma-separated string, can be improved to badges later)
        for post in posts:
            post["tags"] = ", ".join(post.get("tags", []))
            posts_list.append(post)

        html = self.template.render(
            posts=posts_list, issue_date=datetime.now().strftime("%B %d, %Y"), post_count=len(posts_list)
        )

        if html:
            logger.info(f"Newsletter generated with {len(posts_list)} posts")
            # Save to file for testing
            output_path = TEMPLATES_DIR / "newsletter_output.html"
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(html)
            logger.info(f"Newsletter saved to {output_path}")
        else:
            logger.info("No new posts to send")

        return {"html": html, "post_ids": [p["id"] for p in posts_list], "post_count": len(posts)}


# def main():
#     """Test newsletter generation"""
#     generator = NewsletterGenerator()
#     newsletter = generator.generate()

#     if newsletter:
#         logger.info(f"Newsletter generated with {newsletter['post_count']} posts")
#         # Save to file for testing
#         output_path = TEMPLATES_DIR / "newsletter_output.html"
#         with open(output_path, 'w', encoding='utf-8') as f:
#             f.write(newsletter['html'])
#         logger.info(f"Newsletter saved to {output_path}")
#     else:
#         logger.info("No new posts to send")


# if __name__ == "__main__":
#     main()
