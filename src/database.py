"""
Database management for storing and retrieving blog posts
"""

import sys
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List

import psycopg2
from psycopg2 import pool
from psycopg2.extras import DictCursor

from src.config import DATABASE_URL
from src.logger import setup_logger

sys.path.insert(0, str(Path(__file__).parent.parent))
logger = setup_logger(__name__)


class SubscriberDatabase:
    """Handle database operations for newsletter subscribers"""

    # Create connection pool at class level (initialized once)
    _connection_pool = None

    def __init__(self, database_url: str = DATABASE_URL):
        self.database_url = database_url
        # Initialize pool only once
        if SubscriberDatabase._connection_pool is None:
            SubscriberDatabase._connection_pool = pool.SimpleConnectionPool(
                minconn=1, maxconn=5, dsn=database_url  # Pass the actual connection string
            )
        self.init_database()

    @contextmanager
    def get_db_cursor(self, dict_cursor=False):
        """Reusable context manager for database operations"""
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor_factory = DictCursor if dict_cursor else None
            cursor = conn.cursor(cursor_factory=cursor_factory) if dict_cursor else conn.cursor()
            yield conn, cursor
        except psycopg2.Error as e:
            logger.error(f"Database error: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                self.close_connection(conn)

    def get_connection(self):
        return SubscriberDatabase._connection_pool.getconn()

    def close_connection(self, conn):
        SubscriberDatabase._connection_pool.putconn(conn)

    def init_database(self):
        """Initialize database schema"""
        # conn = None
        # cursor = None
        try:
            with self.get_db_cursor() as (conn, cursor):
                # conn = self.get_connection()
                # cursor = conn.cursor()

                # Check if table exists FIRST
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT 1 FROM information_schema.tables
                        WHERE table_name = 'subscribers'
                    )
                """)
                table_exists = cursor.fetchone()[0]

                # Create table if it doesn't exist
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS subscribers (
                        id SERIAL PRIMARY KEY,
                        email TEXT NOT NULL UNIQUE,
                        subscribed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.commit()

                # ✅ Print message ONLY if table was just created
                if not table_exists:
                    logger.info("✅ Subscribers table created successfully")

        except (Exception, psycopg2.Error) as error:
            logger.error(f"Error initializing database: {error}")

    def add_subscriber(self, email: str) -> bool:
        """Add a new subscriber to database"""
        try:
            with self.get_db_cursor() as (conn, cursor):
                cursor.execute("""INSERT INTO subscribers (email) VALUES (%s)""", (email,))
                conn.commit()
                return True
        except psycopg2.IntegrityError:
            return False  # Subscriber already exists
        except (Exception, psycopg2.Error) as error:
            logger.error(f"Error adding subscriber: {error}")
            return False

    def get_subscribers(self) -> List[str]:
        """Get list of all subscribers"""
        try:
            with self.get_db_cursor() as (conn, cursor):
                cursor.execute("SELECT email FROM subscribers")
                return [row[0] for row in cursor.fetchall()]
        except (Exception, psycopg2.Error) as error:
            logger.error(f"Error fetching subscribers: {error}")
            return []


class NewsletterDatabase:
    """Handle database operations for blog posts"""

    # Create connection pool at class level (initialized once)
    _connection_pool = None

    def __init__(self, database_url: str = DATABASE_URL):
        self.database_url = database_url
        # Initialize pool only once
        if NewsletterDatabase._connection_pool is None:
            NewsletterDatabase._connection_pool = pool.SimpleConnectionPool(
                minconn=1, maxconn=5, dsn=database_url  # Pass the actual connection string
            )
        self.init_database()

    @contextmanager
    def get_db_cursor(self, dict_cursor=False):
        """Reusable context manager for database operations"""
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor_factory = DictCursor if dict_cursor else None
            cursor = conn.cursor(cursor_factory=cursor_factory) if dict_cursor else conn.cursor()
            yield conn, cursor
        except psycopg2.Error as e:
            logger.error(f"Database error: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                self.close_connection(conn)

    def get_connection(self):
        """Get connection from pool"""
        return NewsletterDatabase._connection_pool.getconn()

    def close_connection(self, conn):
        """Return connection to pool"""
        NewsletterDatabase._connection_pool.putconn(conn)

    def init_database(self):
        """Initialize database schema"""
        try:
            with self.get_db_cursor() as (conn, cursor):
                # Check if table exists FIRST
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT 1 FROM information_schema.tables
                        WHERE table_name = 'blog_posts'
                    )
                """)
                table_exists = cursor.fetchone()[0]

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS blog_posts (
                        id SERIAL PRIMARY KEY,
                        title TEXT NOT NULL,
                        url TEXT,
                        summary TEXT,
                        published_date TEXT,
                        scraped_date TIMESTAMP,
                        author TEXT,
                        tags TEXT[],
                        reading_time INT,
                        included_in_newsletter BOOLEAN DEFAULT FALSE
                    )
                """)
                conn.commit()

                # ✅ Print message ONLY if table was just created
                if not table_exists:
                    logger.info("✅ Blog posts table created successfully")

        except (Exception, psycopg2.Error) as error:
            logger.error(f"Error initializing database: {error}")

    def check_database_connection(self) -> bool:
        """Check if database connection is working"""
        try:
            with self.get_db_cursor() as (conn, cursor):
                cursor.execute("SELECT 1")
                return True
        except (Exception, psycopg2.Error) as error:
            logger.error(f"Database connection failed: {error}")
            return False

    def add_post(
        self,
        title: str,
        url: str,
        summary: str = None,
        published_date: str = None,
        author: str = None,
        tags: str = None,
        reading_time: int = None,
    ) -> bool:
        """Add a new blog post to database"""

        try:
            with self.get_db_cursor() as (conn, cursor):
                cursor.execute(
                    """
                    INSERT INTO blog_posts
                    (title, url, summary, published_date, scraped_date, author, tags, reading_time)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                    (title, url, summary, published_date, datetime.now(), author, tags, reading_time),
                )
                conn.commit()
                return True
        except psycopg2.IntegrityError:
            logger.warning(f"⚠️ Post already exists in database: {title}")
            return False  # Post already exists
        except (Exception, psycopg2.Error) as error:
            logger.error(f"Error adding post: {error}")
            return False

    def get_new_posts(self, hours: int = 24) -> List[Dict]:
        """Get posts from last N hours that haven't been in newsletter"""
        try:
            with self.get_db_cursor(dict_cursor=True) as (conn, cursor):
                cutoff_time = datetime.now() - timedelta(hours=hours)

                cursor.execute(
                    """
                    SELECT * FROM blog_posts
                    WHERE included_in_newsletter = False
                    AND scraped_date > %s
                    ORDER BY published_date DESC
                """,
                    (cutoff_time,),
                )
                return cursor.fetchall()
        except (Exception, psycopg2.Error) as error:
            logger.error(f"Error fetching new posts: {error}")
            return []

    def get_all_posts_title(self) -> List[Dict]:
        """Get all posts title of newsletter"""
        try:
            with self.get_db_cursor(dict_cursor=True) as (conn, cursor):

                cursor.execute("""
                    SELECT title, published_date
                    FROM blog_posts
                    ORDER BY published_date DESC
                """)
                return cursor.fetchall()
        except (Exception, psycopg2.Error) as error:
            logger.error(f"Error fetching all posts title: {error}")
            return []

    def mark_posts_as_sent(self, post_ids: List[int]) -> bool:
        """Mark posts as included in newsletter"""
        try:
            with self.get_db_cursor() as (conn, cursor):
                placeholders = ",".join(["%s"] * len(post_ids))
                query = "UPDATE blog_posts SET included_in_newsletter = TRUE WHERE id IN ({})".format(  # nosec B608
                    placeholders
                )
                cursor.execute(query, tuple(post_ids))
                conn.commit()
                return True
        except (Exception, psycopg2.Error) as e:
            logger.error(f"Error marking posts as sent: {e}")
            return False

    def get_post_count(self) -> int:
        """Get total number of posts in database"""
        try:
            with self.get_db_cursor() as (conn, cursor):
                cursor.execute("SELECT COUNT(*) FROM blog_posts")
                count = cursor.fetchone()[0]
                return count
        except (Exception, psycopg2.Error) as error:
            logger.error(f"Error getting post count: {error}")
            return 0

    def get_post_using_title(self, title: str) -> Dict:
        """Get a single post by title"""
        try:
            with self.get_db_cursor(dict_cursor=True) as (conn, cursor):
                cursor.execute("SELECT * FROM blog_posts WHERE title = %s", (title,))
                return cursor.fetchone()
        except (Exception, psycopg2.Error) as error:
            logger.error(f"Error fetching post by title: {error}")
            return None

    def save_all_posts(self, posts: List[Dict]) -> List[Dict]:
        """Save all posts to database and return updated list with summaries and reading time"""

        saved_count = 0
        total_posts = len(posts)

        for idx, post in enumerate(posts, 1):
            try:
                success = self.add_post(
                    title=post["title"],
                    url=post["url"],
                    summary=post["summary"],
                    published_date=post["published_date"],
                    author=post["author"],
                    tags=post["tags"],
                    reading_time=post["reading_time"],
                )

                # Calculate progress percentage
                progress_pct = (idx / total_posts) * 100

                if success:
                    saved_count += 1
                    status = "✅ SAVED"
                else:
                    status = "⏭️  DUPLICATE"

                # Show progress with percentage
                logger.info(f"[{idx:2d}/{total_posts}] ({progress_pct:5.1f}%) {status} | " f"{post['title'][:55]}...")
            except Exception as e:
                logger.error(f"Error processing post {idx}: {e}")

        return True
