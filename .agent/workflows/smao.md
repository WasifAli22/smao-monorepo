---
description: Run the SMAO Social Media Autonomous Orchestrator
---

# SMAO Workflow

This workflow runs the Social Media Autonomous Orchestrator system.

## Prerequisites

1. Python 3.11+ installed
2. Docker Desktop running (for PostgreSQL/Redis)
3. API keys configured in `.env`

## Setup (First Time)

// turbo
1. Install dependencies:
```bash
cd e:\projects\smao
pip install -r requirements.txt
```

2. Copy environment file:
```bash
copy .env.example .env
```

3. Edit `.env` and add your API keys:
   - `OPENAI_API_KEY` - For content generation
   - `TWITTER_*` - Twitter API credentials
   - `TELEGRAM_BOT_TOKEN` - From @BotFather
   - `TELEGRAM_ADMIN_IDS` - Your Telegram user ID

// turbo
4. Start database services:
```bash
docker-compose up -d postgres redis
```

## Running the System

// turbo
### Start API Server
```bash
cd e:\projects\smao
uvicorn app.main:app --reload
```
API will be at: http://localhost:8000
Docs at: http://localhost:8000/docs

// turbo
### Start Telegram Bot (new terminal)
```bash
cd e:\projects\smao
python -m bot.main
```

## Usage

### Via Telegram Bot
1. Message your bot `/start`
2. Send `/generate AI productivity tips`
3. Review content and click Approve/Reject
4. Click Publish to post to Twitter

### Via API
```bash
# Generate content
curl -X POST http://localhost:8000/api/v1/content/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "AI tips", "platform": "twitter", "content_type": "image"}'

# Approve content
curl -X POST http://localhost:8000/api/v1/content/{content_id}/approve

# Publish
curl -X POST http://localhost:8000/api/v1/publish/ \
  -H "Content-Type: application/json" \
  -d '{"content_id": "{id}", "platforms": ["twitter"]}'
```

## Troubleshooting

- **Bot not responding**: Check `TELEGRAM_ADMIN_IDS` matches your user ID
- **API errors**: Ensure Docker services running: `docker-compose ps`
- **Twitter publishing fails**: Verify all 4 Twitter credentials are set
