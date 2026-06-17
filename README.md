# GCP Blog Newsletter

Automated newsletter application that scrapes the Google Cloud Platform official blog and sends curated content to subscribers using AI-powered summarization.

## 🎯 Features

- **📡 RSS Feed Parsing**: Automatically fetches latest posts from GCP official blog RSS feed
- **🧠 AI-Powered Summarization**: Summarize articles using either local Ollama or cloud-based OpenRouter
- **💾 Duplicate Prevention**: PostgreSQL database prevents duplicate posts from being sent
- **📧 Beautiful HTML Emails**: Professional HTML emails with post summaries and metadata
- **🚀 Fully Automated**: GitHub Actions workflow for scheduled newsletter sending (no server needed)
- **🐳 Docker Ready**: Complete Docker & docker-compose setup for easy deployment
- **🔍 Health Checks**: Built-in system verification to ensure all components are working
- **📊 Flexible AI**: Choose between local Ollama (free) or cloud OpenRouter (production)
- **💰 Free to Deploy**: $0 deployment cost with GitHub Actions

## 📁 Project Structure

```
projet-newsletter/
├── .github/
│   └── workflows/
│       └── workflow.yml                  # GitHub Actions CI/CD pipeline
├── src/
│   ├── main.py                          # Complete workflow orchestration
│   ├── scraper.py                       # RSS feed parser for GCP blog
│   ├── newsletter.py                    # HTML newsletter generator
│   ├── email_sender.py                  # Email delivery via Gmail SMTP
│   ├── database.py                      # PostgreSQL operations (posts & subscribers)
│   ├── config.py                        # Centralized configuration from env vars
│   ├── health_check.py                  # System verification utility
│   ├── logger.py                        # Structured logging setup
│   ├── ai_openrouter.py                 # OpenRouter API integration (cloud AI)
│   ├── ai_ollama.py                     # Ollama integration (local AI)
│   └── utils/                           # Helper utilities
├── templates/
│   └── newsletter.html                  # Jinja2 HTML email template
├── Dockerfile                           # Multi-stage Docker build
├── docker-compose.yml                   # PostgreSQL + app services
├── requirements.txt                     # Python 3.11 dependencies
├── pyproject.toml                       # Code quality tool configuration
├── .env.example                         # Environment variables template
├── ENV_VARIABLES.md                     # Detailed environment reference
└── README.md                            # This file
```

## ⚙️ Architecture Overview

```
┌─────────────────┐
│  GitHub Actions │ (Scheduled or manual)
└────────┬────────┘
         │
         ▼
┌──────────────────┐
│   main.py        │ (Workflow orchestration)
└────────┬─────────┘
         │
    ┌────┴────┬─────────┬──────────┐
    ▼         ▼         ▼          ▼
┌────────┐ ┌───────┐ ┌────────┐ ┌──────┐
│Scraper │ │ AI    │ │Database│ │Email │
│(RSS)   │ │(Local │ │(Postgres)│Sender│
│        │ │or     │ │        │ │(SMTP)│
│        │ │Cloud) │ │        │ │      │
└────────┘ └───────┘ └────────┘ └──────┘
    │         │         │          │
    │ RSS     │ Summary │ Store    │ Send
    │ Posts   │ Text    │ Posts    │
    └────────────────────────────────┘
         Newsletter HTML
```

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.8+
- Git account (for GitHub Actions)
- Gmail account (for sending emails)

#### Local setup
- Docker

#### Cloud setup
- OpenRouter API Key
- Neon SQL Database credentials

### 2. Local Setup

```bash
# Clone or navigate to project
cd projet-newsletter

# Create virtual environment
python -m venv venv

# Activate environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Settings

#### Environment Variables Reference

This document describes all environment variables used by the Newsletter application.

###### Required Variables (Must be set)

### Database Configuration

| Variable | Type | Example | Description |
|----------|------|---------|-------------|
| `POSTGRES_HOST` | string | `localhost` | PostgreSQL server hostname. Use `postgres` when running in Docker |
| `POSTGRES_PORT` | integer | `5432` | PostgreSQL server port |
| `POSTGRES_DB` | string | `newsletter_db` | Database name to create and use |
| `POSTGRES_USER` | string | `newsletter_user` | PostgreSQL username |
| `POSTGRES_PASSWORD` | string | `your_secure_password_here` | PostgreSQL password (use strong password!) |

### Email Configuration (Gmail SMTP)

| Variable | Type | Example | Description |
|----------|------|---------|-------------|
| `SENDER_EMAIL` | string | `your-email@gmail.com` | Gmail account to send newsletters from |
| `SENDER_PASSWORD` | string | `xxxx xxxx xxxx xxxx` | Gmail App Password (16-char, NOT regular password) |

**⚠️ Important**: 
- You MUST enable 2-Factor Authentication on your Gmail account
- Generate an App Password at: https://myaccount.google.com → App passwords
- Use the 16-character app password, NOT your regular Gmail password

---

## Optional Variables (Have defaults or are feature-specific)

### AI/Summarization Configuration

| Variable | Type | Default | Example | Description |
|----------|------|---------|---------|-------------|
| `LOCAL_DEVELOPMENT` | string | `FALSE` | `TRUE` | Set to `TRUE` to use Ollama for local development. Set to `FALSE` or empty for production mode with OpenRouter |
| `OPENROUTER_API_KEY` | string | (none) | `sk_openrouter_xxx...` | API key for OpenRouter AI service (required if not using LOCAL_DEVELOPMENT) |
| `MODEL_NAME` | string | (none) | `gpt-3.5-turbo` or `mistral-7b` | AI model to use for summarization. See notes below |
| `VERBOSE` | string | `FALSE` | `TRUE` | Set to `TRUE` for detailed debug logging |

**Model Selection**:
- **For OpenRouter (cloud)**: Use models like `gpt-3.5-turbo`, `gpt-4`, `claude-3-sonnet`, `mistral-7b`.
- **For Ollama (local)**: Use models like `mistral`, `neural-chat`, `phi` (must be installed locally).
- See [OpenRouter models](https://openrouter.ai/models) for available options.

### OpenRouter API key setup

To use OpenRouter (production mode) an API key is required. Steps:
1. Create an account at https://openrouter.ai and obtain an API key.
2. Add the key to your `.env` file:

```bash
OPENROUTER_API_KEY=sk_openrouter_your_key_here
MODEL_NAME=gpt-3.5-turbo
```

3. For GitHub Actions, store the key as a secret: `OPENROUTER_API_KEY` (Repository Settings → Secrets → Actions). Reference it in workflows with `${{ secrets.OPENROUTER_API_KEY }}`.

Notes:
- Keep the key secret and do not commit it.
- Monitor usage and billing on your OpenRouter dashboard.
- If running locally without OpenRouter, set `LOCAL_DEVELOPMENT=TRUE` to use Ollama instead.

### Newsletter Configuration

| Variable | Type | Default | Example | Description |
|----------|------|---------|---------|-------------|
| `MAX_POSTS` | integer | `20` | `10` | Maximum number of blog posts to include in each newsletter |

---

## Configuration Files

### .env File Structure

Create a `.env` file in the project root with all required variables:

```bash
# ===== PostgreSQL Configuration =====
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=newsletter_db
POSTGRES_USER=newsletter_user
POSTGRES_PASSWORD=your_secure_password_here

# ===== Email Configuration (Gmail SMTP) =====
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=xxxx xxxx xxxx xxxx

# ===== AI Configuration =====
# Choose ONE mode:
# Option 1: Local development with Ollama
LOCAL_DEVELOPMENT=FALSE
OLLAMA_HOST=host.docker.internal:11434
TEST_SUBSCRIBER_EMAIL=subsriber-email@domain.com

# Option 2: Production with OpenRouter
OPENROUTER_API_KEY=sk_openrouter_xxx...
MODEL_NAME=gpt-3.5-turbo

# ===== Optional Settings =====
MAX_POSTS=20
VERBOSE=FALSE
```


### 4. Test Locally

```bash
# Test scraper
python -m src.scraper

# Test newsletter generation
python -m src.newsletter

# Test database
python -c "from src.database import NewsletterDatabase; db = NewsletterDatabase(); print(f'Posts in DB: {db.get_post_count()}')"
```

### 5. Add Subscribers

To add one subscriber to your newsletter you can use this variable. \

   ```bash
   TEST_SUBSCRIBER_EMAIL=subsriber-1@email.com
   ```

or you can insert more subscribers using this SQL request \

   ```sql
   INSERT INTO subscribers (email) 
   VALUES 
      ('subsriber-1@email.com'),
      ('subsriber-2@email.com'),
      ('subsriber-3@email.com');
   ```

## 🔐 Gmail Setup (Required for Sending Emails)

1. Enable 2-Factor Authentication on your Gmail account
2. Create an App Password:
   - Go to [Google Account](https://myaccount.google.com)
   - Security → App passwords
   - Select Mail and Windows Computer
   - Copy the generated 16-character password

3. Use this password in `config.py` (NOT your regular Gmail password)

## 🤖 GitHub Actions Setup (Fully Automated)

1. Push code to GitHub repo:
   ```bash
   git add .
   git commit -m "Initial commit"
   git push
   ```

2. Set up GitHub Secrets:
   - Go to GitHub repo → Settings → Secrets and variables → Actions
   - Create two secrets:
     - `SENDER_EMAIL`: your-email@gmail.com
     - `SENDER_PASSWORD`: your-16-char-app-password

3. Enable Actions (if not already enabled)

4. The workflow will run automatically every Monday at 9 AM UTC
   - Edit the cron schedule in `.github/workflows/newsletter.yml` to change timing

## 📧 Email Template

The newsletter uses a professional HTML template in `templates/newsletter.html`. Customize:
- Colors
- Logo/header text
- Footer links
- Post styling

## 🔧 Configuration Options

Edit `config.py` to customize:
- Blog URL to scrape
- Email sending settings
- Scraping interval
- Max posts per newsletter
- Timezone

## 🐛 Troubleshooting

### Issue: "Authentication failed"
- Verify Gmail App Password (not regular password)
- Check 2FA is enabled
- Verify email in `config.py`

### Issue: "No posts found"
- Check blog URL is accessible
- Run scraper with debugging: `python -m src.scraper`
- Verify HTML selectors work with current blog structure

### Issue: GitHub Actions fails
- Check secrets are set correctly
- Review workflow logs: Actions → Latest run
- Verify `.github/workflows/newsletter.yml` syntax


## 🤝 Contributing

Found issues or want to improve? Feel free to:
1. Report bugs
2. Suggest features
3. Submit improvements

## 📄 License

MIT - Feel free to use and modify

## 📞 Support

For issues, check the [GitHub Issues](https://github.com) page or review `PROJECT_PLAN.md` for implementation guidance.

---

**Happy Newsletter Building! 🚀**

Built with ❤️ for the GCP community
