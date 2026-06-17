# Environment Variables Reference

This document describes all environment variables used by the Newsletter application.

## Required Variables (Must be set)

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
- **For OpenRouter**: Use models like `gpt-3.5-turbo`, `gpt-4`, `claude-3-sonnet`, `mistral-7b`
- **For Ollama (local)**: Use models like `mistral`, `neural-chat`, `phi` (must be installed locally)
- See [OpenRouter models](https://openrouter.ai/models) for available options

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

### Docker Compose Override

For local development, create `docker-compose.override.yml`:

```yaml
version: '3.8'

services:
  postgres:
    environment:
      POSTGRES_PASSWORD: your_local_dev_password

  app:
    environment:
      POSTGRES_HOST: localhost
      POSTGRES_PORT: 5433
      LOCAL_DEVELOPMENT: "TRUE"
      VERBOSE: "TRUE"
```

---

## Setup Instructions by Environment

### Local Development (with Ollama)

```bash
# 1. Copy .env.example to .env
cp .env.example .env

# 2. Edit .env
nano .env

# Set these values:
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
LOCAL_DEVELOPMENT=TRUE
OLLAMA_HOST=localhost:11434
MODEL_NAME=mistral

# 3. Make sure Ollama is running
ollama serve

# 4. In another terminal, pull a model
ollama pull mistral

# 5. Run the app
python -m src.main
```

### Docker Development

```bash
# 1. Copy .env.example to .env
cp .env.example .env

# 2. Edit .env - set Docker-specific values
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
LOCAL_DEVELOPMENT=TRUE
OLLAMA_HOST=host.docker.internal:11434

# 3. Start services
docker-compose up -d

# 4. Check logs
docker-compose logs -f app
```

### Production (GitHub Actions)

1. Go to GitHub repo → Settings → Secrets and variables → Actions
2. Create the following secrets:
   - `POSTGRES_HOST`: Your production database host
   - `POSTGRES_PORT`: 5432
   - `POSTGRES_DB`: newsletter_db
   - `POSTGRES_USER`: newsletter_user
   - `POSTGRES_PASSWORD`: (strong password)
   - `SENDER_EMAIL`: your-email@gmail.com
   - `SENDER_PASSWORD`: (Gmail App Password)
   - `OPENROUTER_API_KEY`: (your API key)
   - `MODEL_NAME`: gpt-3.5-turbo
   - `MAX_POSTS`: 10

3. Reference them in workflow: `${{ secrets.VARIABLE_NAME }}`

---

## Validation & Troubleshooting

### Check Configuration

```bash
# Run health check to validate all env vars
python -m src.health_check

# Expected output:
# ✅ PostgreSQL: OK
# ✅ Gmail: OK
# ✅ OpenRouter AI: OK (or Ollama AI: OK)
```

### Common Issues

**Error: "Missing required environment variables"**
- Check that all required vars in the "Required Variables" section are set
- Run `python -m src.health_check` to see which ones are missing

**Error: "Authentication failed" (Gmail)**
- Verify you're using App Password, not regular Gmail password
- Check that 2FA is enabled on your Gmail account
- Verify the 16-character password is correct

**Error: "Could not connect to OpenRouter"**
- Check that `OPENROUTER_API_KEY` is set correctly
- Verify the API key has not expired
- Check your OpenRouter account for active credits

**Error: "Could not connect to Ollama"**
- Make sure Ollama is running: `ollama serve`
- Verify `OLLAMA_HOST` matches your Ollama server address
- Make sure you've pulled the model: `ollama pull mistral`

---

## Security Best Practices

✅ **DO:**
- Store secrets in `.env` file (excluded from git by `.gitignore`)
- Use strong database passwords (20+ characters with mixed case, numbers, symbols)
- Rotate Gmail App Password periodically
- Use separate App Passwords for each application/environment
- Store GitHub Actions secrets in the repository, not in code

❌ **DON'T:**
- Commit `.env` files to git
- Share passwords or API keys
- Use simple passwords like "password123"
- Log environment variables (especially `SENDER_PASSWORD`)
- Hardcode secrets in source code or configuration files

---

## Reference: Environment Variable Loading

The application loads environment variables in this order:

1. **System environment variables** (highest priority)
2. **`.env` file in project root**
3. **Default values** (if defined in code)
4. **Error** if required variable is missing

This means:
- `.env` file overrides defaults
- System env vars override `.env` (useful for Docker/CI)
- Required vars must be set somewhere

---

## Quick Copy-Paste Templates

### For Local Development

```bash
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=newsletter_db
POSTGRES_USER=newsletter_user
POSTGRES_PASSWORD=dev_password_123
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-16-char-app-password
LOCAL_DEVELOPMENT=TRUE
OLLAMA_HOST=localhost:11434
MODEL_NAME=mistral
MAX_POSTS=20
VERBOSE=TRUE
```

### For GitHub Actions (Production)

```yaml
- name: Run Newsletter Workflow
  env:
    POSTGRES_HOST: ${{ secrets.POSTGRES_HOST }}
    POSTGRES_PORT: ${{ secrets.POSTGRES_PORT }}
    POSTGRES_DB: ${{ secrets.POSTGRES_DB }}
    POSTGRES_USER: ${{ secrets.POSTGRES_USER }}
    POSTGRES_PASSWORD: ${{ secrets.POSTGRES_PASSWORD }}
    SENDER_EMAIL: ${{ secrets.SENDER_EMAIL }}
    SENDER_PASSWORD: ${{ secrets.SENDER_PASSWORD }}
    OPENROUTER_API_KEY: ${{ secrets.OPENROUTER_API_KEY }}
    MODEL_NAME: ${{ secrets.MODEL_NAME }}
    MAX_POSTS: ${{ secrets.MAX_POSTS }}
  run: python -m src.main
```

---

Last updated: 2026-06-16
