# Social Media Autonomous Orchestrator (SMAO)
## Complete System Architecture & Implementation Plan

> **Tech Stack:** Python 3.11+ | FastAPI | PostgreSQL | Redis | Celery

---

## Executive Summary

SMAO is an autonomous AI agent system designed to manage the end-to-end content lifecycle for social media marketing. It handles ideation, content creation, asset generation, validation, and publishing across multiple platforms.

```mermaid
flowchart LR
    A[User Request / Trend Signal] --> B[Strategy Engine]
    B --> C{Content Type}
    C -->|Image| D[Image Pipeline]
    C -->|Video| E[Video Pipeline]
    C -->|Text| F[Copy Engine]
    D & E & F --> G[Validation Layer]
    G --> H[Publishing Queue]
    H --> I[Platform APIs]
```

---

## 🛠️ Recommended Tools & Services

### Core Stack

| Component | Tool | Why |
|-----------|------|-----|
| **Backend Framework** | FastAPI | Async, fast, auto-docs, Pydantic validation |
| **Database** | PostgreSQL + SQLAlchemy | Robust, JSONB support for flexible content storage |
| **Cache/Queue** | Redis | Pub/sub for real-time, queue for scheduled posts |
| **Task Queue** | Celery | Background jobs for publishing, scheduling |
| **AI/LLM** | OpenAI GPT-4 / Claude API | Content generation, ideation, copy writing |
| **Image Generation** | Replicate (FLUX/SDXL) or OpenAI DALL-E 3 | High-quality image generation via API |
| **Video Generation** | Runway ML API / Kling AI | Text-to-video, motion graphics |

### Social Platform APIs

| Platform | SDK/Library |
|----------|-------------|
| Twitter/X | `tweepy` (v2 API) |
| LinkedIn | `linkedin-api` / Official API |
| Instagram | Meta Graph API via `facebook-sdk` |
| TikTok | TikTok for Developers API |

### Management Interface Options

| Option | Pros | Cons | Best For |
|--------|------|------|----------|
| **🤖 Telegram Bot** | Mobile-first, real-time notifications, inline buttons, free | Limited rich UI | Quick approvals, on-the-go management |
| **🌐 Streamlit Dashboard** | Rapid development, Python-native, beautiful charts | Single-user, not production-grade | Prototyping, internal tools |
| **⚡ FastAPI + React Admin** | Full control, scalable, professional | More dev time | Production-grade system |
| **📱 n8n / Make.com** | No-code, visual workflows | Vendor lock-in | Non-technical users |

> **💡 Recommendation:** Start with **Telegram Bot** for MVP (fastest to build), then add **Streamlit Dashboard** for analytics/content preview.

---

## Project Structure (Python)

```
e:\projects\smao\
├── .agent/
│   └── workflows/
│       └── smao.md                    # Agentic workflow instructions
├── app/
│   ├── __init__.py
│   ├── main.py                        # FastAPI application entry
│   ├── config.py                      # Settings & environment vars
│   ├── database.py                    # SQLAlchemy setup
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── content.py             # Content generation endpoints
│   │   │   ├── publish.py             # Publishing endpoints
│   │   │   ├── analytics.py           # Analytics endpoints
│   │   │   └── webhooks.py            # Platform webhooks
│   │   └── deps.py                    # Dependency injection
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── orchestrator.py            # Main SMAO agent brain
│   │   ├── state_machine.py           # Workflow state management
│   │   └── scheduler.py               # Post scheduling logic
│   │
│   ├── tools/                         # Agent tools (function calling)
│   │   ├── __init__.py
│   │   ├── search_trends.py           # Trend research tool
│   │   ├── generate_image.py          # Image generation tool
│   │   ├── generate_video.py          # Video generation tool
│   │   ├── generate_copy.py           # Caption/copy generation
│   │   └── validate_content.py        # Content validation
│   │
│   ├── adapters/                      # Platform-specific adapters
│   │   ├── __init__.py
│   │   ├── base.py                    # Abstract base adapter
│   │   ├── twitter.py                 # Twitter/X adapter
│   │   ├── linkedin.py                # LinkedIn adapter
│   │   ├── instagram.py               # Instagram adapter
│   │   └── tiktok.py                  # TikTok adapter
│   │
│   ├── models/                        # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── brand.py                   # Brand configuration
│   │   ├── content.py                 # Generated content
│   │   ├── post.py                    # Published posts
│   │   └── schedule.py                # Scheduled items
│   │
│   ├── schemas/                       # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── content.py
│   │   └── publish.py
│   │
│   └── services/                      # Business logic
│       ├── __init__.py
│       ├── ai_service.py              # LLM interactions
│       ├── image_service.py           # Image generation
│       └── video_service.py           # Video generation
│
├── bot/                               # Telegram Bot interface
│   ├── __init__.py
│   ├── main.py                        # Bot entry point
│   ├── handlers/
│   │   ├── commands.py                # /start, /generate, /publish
│   │   ├── callbacks.py               # Inline button handlers
│   │   └── conversations.py           # Multi-step flows
│   └── keyboards.py                   # Inline keyboard layouts
│
├── dashboard/                         # Streamlit dashboard (optional)
│   ├── app.py
│   ├── pages/
│   │   ├── 1_📊_Analytics.py
│   │   ├── 2_📝_Content.py
│   │   └── 3_⚙️_Settings.py
│   └── components/
│
├── workers/                           # Celery background tasks
│   ├── __init__.py
│   ├── celery_app.py
│   └── tasks/
│       ├── publish_task.py            # Scheduled publishing
│       └── analytics_task.py          # Fetch engagement metrics
│
├── config/
│   ├── brand_identity.yaml            # Brand configuration
│   ├── platforms.yaml                 # Platform API configs
│   └── prompts/                       # LLM prompt templates
│       ├── ideation.txt
│       ├── image_prompt.txt
│       └── caption.txt
│
├── tests/
│   ├── test_tools/
│   ├── test_adapters/
│   └── test_api/
│
├── .env.example                       # Environment template
├── requirements.txt
├── docker-compose.yml                 # Full stack deployment
├── Dockerfile
└── README.md
```

---

## Implementation Steps

### Phase 1: Foundation Setup (Day 1-2)
```
[ ] Step 1.1: Initialize project with uv/poetry
[ ] Step 1.2: Set up FastAPI with basic health endpoint
[ ] Step 1.3: Configure PostgreSQL + SQLAlchemy models
[ ] Step 1.4: Set up Redis + Celery
[ ] Step 1.5: Create .env configuration
[ ] Step 1.6: Docker Compose for local development
```

### Phase 2: Core Agent Tools (Day 3-5)
```
[ ] Step 2.1: Implement AI service (OpenAI/Claude wrapper)
[ ] Step 2.2: Build search_trends tool (web scraping + API)
[ ] Step 2.3: Build generate_copy tool (LLM-based)
[ ] Step 2.4: Build generate_image tool (Replicate/DALL-E)
[ ] Step 2.5: Build generate_video tool (Runway API)
[ ] Step 2.6: Build validate_content tool
```

### Phase 3: Platform Adapters (Day 6-7)
```
[ ] Step 3.1: Create base adapter interface
[ ] Step 3.2: Twitter/X adapter with tweepy
[ ] Step 3.3: LinkedIn adapter
[ ] Step 3.4: Instagram adapter (Graph API)
[ ] Step 3.5: TikTok adapter
```

### Phase 4: Orchestrator & State Machine (Day 8-9)
```
[ ] Step 4.1: Design state machine with transitions
[ ] Step 4.2: Implement orchestrator agent
[ ] Step 4.3: Content generation pipeline
[ ] Step 4.4: Approval workflow
[ ] Step 4.5: Scheduling system
```

### Phase 5: Management Interfaces (Day 10-12)
```
[ ] Step 5.1: Telegram Bot - Core commands
[ ] Step 5.2: Telegram Bot - Approval flow with inline buttons
[ ] Step 5.3: Telegram Bot - Real-time notifications
[ ] Step 5.4: Streamlit Dashboard - Content preview
[ ] Step 5.5: Streamlit Dashboard - Analytics view
```

### Phase 6: Testing & Deployment (Day 13-14)
```
[ ] Step 6.1: Unit tests for all tools
[ ] Step 6.2: Integration tests for adapters
[ ] Step 6.3: E2E test: generate → approve → publish
[ ] Step 6.4: Deploy to VPS/Cloud
[ ] Step 6.5: Set up monitoring (Sentry, logs)
```

---

## API Endpoints (FastAPI)

### Content Generation

```python
POST /api/v1/content/generate
{
    "topic": "AI productivity tips",
    "platform": "twitter",
    "content_type": "image",  # image | video | text | carousel
    "brand_id": "uuid"
}

# Response
{
    "content_id": "uuid",
    "status": "generated",
    "content": {
        "caption": "🚀 Transform your workflow...",
        "hashtags": ["#AI", "#productivity"],
        "image_url": "https://..."
    }
}
```

### Publishing

```python
POST /api/v1/publish
{
    "content_id": "uuid",
    "platforms": ["twitter", "linkedin"],
    "schedule_time": "2026-02-09T10:00:00Z"  # null for immediate
}

POST /api/v1/publish/{content_id}/approve
POST /api/v1/publish/{content_id}/reject
```

### Analytics

```python
GET /api/v1/analytics/posts?start_date=2026-02-01
GET /api/v1/analytics/engagement/{post_id}
```

---

## Telegram Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Initialize bot, link account |
| `/generate <topic>` | Generate content for topic |
| `/schedule` | View scheduled posts |
| `/analytics` | Quick engagement summary |
| `/settings` | Configure brand, platforms |

### Approval Flow (Inline Buttons)

```
🆕 New Content Ready!

📱 Platform: Twitter
📝 Caption: "🚀 Transform your workflow with AI..."
🏷️ Tags: #AI #productivity

[📷 Preview Image]

[✅ Approve] [✏️ Edit] [❌ Reject]
[📅 Schedule] [🔄 Regenerate]
```

---

## Key Dependencies

```txt
# requirements.txt

# Core Framework
fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.3
pydantic-settings==2.1.0

# Database
sqlalchemy==2.0.25
asyncpg==0.29.0
alembic==1.13.1

# Cache & Queue
redis==5.0.1
celery==5.3.6

# AI & ML
openai==1.10.0
anthropic==0.18.0
replicate==0.22.0

# Social APIs
tweepy==4.14.0
facebook-sdk==3.1.0
httpx==0.26.0

# Telegram Bot
python-telegram-bot==20.7

# Dashboard
streamlit==1.30.0

# Utilities
python-dotenv==1.0.0
pyyaml==6.0.1
Pillow==10.2.0
```

---

## Environment Variables

```env
# .env.example

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/smao

# Redis
REDIS_URL=redis://localhost:6379/0

# AI Services
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
REPLICATE_API_TOKEN=r8_...

# Social Platforms
TWITTER_API_KEY=...
TWITTER_API_SECRET=...
TWITTER_ACCESS_TOKEN=...
TWITTER_ACCESS_SECRET=...

LINKEDIN_CLIENT_ID=...
LINKEDIN_CLIENT_SECRET=...

META_ACCESS_TOKEN=...
INSTAGRAM_ACCOUNT_ID=...

# Telegram Bot
TELEGRAM_BOT_TOKEN=...
TELEGRAM_ADMIN_IDS=123456789,987654321

# App Settings
SECRET_KEY=your-secret-key
DEBUG=true
```

---

## Next Steps

1. **Approve this plan** → I'll create the project structure
2. **Choose priority interface** → Telegram Bot first, or Dashboard?
3. **Set up API keys** → Which platforms should we integrate first?

---

## Quick Start Commands

```bash
# Create project
cd e:\projects\smao
uv init  # or: python -m venv venv

# Install dependencies
uv pip install -r requirements.txt

# Start services
docker-compose up -d postgres redis

# Run FastAPI
uvicorn app.main:app --reload

# Run Telegram Bot
python -m bot.main

# Run Celery Worker
celery -A workers.celery_app worker --loglevel=info
```
