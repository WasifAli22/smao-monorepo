# SMAO - Social Media Autonomous Orchestrator

An autonomous AI agent for managing social media content lifecycle.

## Features

- 🤖 AI-powered content generation (text, images, videos)
- 🐦 Twitter/X integration (priority)
- 📱 Telegram bot for management & approvals
- 📊 Analytics dashboard (Streamlit)
- ⏰ Scheduled posting with Celery

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your API keys

# Start services
docker-compose up -d

# Run API
uvicorn app.main:app --reload

# Run Telegram Bot
python -m bot.main
```

## Project Structure

```
smao/
├── app/           # FastAPI backend
├── bot/           # Telegram bot
├── workers/       # Celery tasks
├── config/        # Configuration files
└── tests/         # Test suite
```

## API Documentation

Once running, visit: http://localhost:8000/docs
