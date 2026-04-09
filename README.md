# ⛏️ CommentMine

**AI-powered market opportunity discovery from public comments**

> The market is telling you what to build. CommentMine listens.

---

## What is this?

CommentMine continuously mines Reddit threads, Amazon reviews, app store ratings and forum posts to find **unfulfilled product needs** — and turns them into scored, actionable business opportunities.

Each opportunity includes: problem statement, volume, urgency score, sentiment, willingness-to-pay, competitor analysis, and a recommended business model.

## Architecture

```
┌─────────────────────────────────────────────┐
│  Frontend (Next.js 14 + Tailwind CSS)       │
│  ├── Landing page (/)                       │
│  └── Dashboard (/dashboard)                 │
│       ├── Stats overview                    │
│       ├── Opportunity cards (sortable)      │
│       └── Opportunity detail modal          │
├─────────────────────────────────────────────┤
│  API Proxy (Next.js rewrites → :8000)       │
├─────────────────────────────────────────────┤
│  Backend (FastAPI)                          │
│  ├── /api/scrape/reddit     POST            │
│  ├── /api/analyze           POST            │
│  ├── /api/opportunities     GET             │
│  ├── /api/opportunities/:id GET/PATCH       │
│  ├── /api/analytics/dashboard GET           │
│  ├── /api/sources           GET/POST/DELETE │
│  └── /api/health            GET             │
├─────────────────────────────────────────────┤
│  Services                                   │
│  ├── Reddit Scraper (PRAW / JSON API)       │
│  ├── AI Provider (OpenAI / Anthropic / Mock)│
│  └── Analysis Pipeline (scoring engine)     │
├─────────────────────────────────────────────┤
│  Database (SQLite)                          │
│  ├── sources                                │
│  ├── raw_comments                           │
│  ├── opportunities                          │
│  └── opportunity_comments (m2m)             │
└─────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- (Optional) OpenAI or Anthropic API key
- (Optional) Reddit API credentials

### 1. Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys (or leave empty to use mock AI provider)

# Start the API server
uvicorn app.main:app --reload --port 8000
```

The API runs at `http://localhost:8000`. Visit `http://localhost:8000/docs` for the interactive Swagger UI.

### 2. Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

Visit `http://localhost:3000` — the landing page. Click **Dashboard** to access the main app.

### 3. First Run

1. Open the Dashboard at `http://localhost:3000/dashboard`
2. Click **"Scrape Reddit"** — this collects comments from relevant subreddits
3. Click **"Analyze Comments"** — the AI processes comments and generates opportunities
4. Browse, sort, and click opportunities to see full details

> **No API keys?** No problem. Without valid keys, the app uses a **mock AI provider** that returns realistic sample opportunities. Perfect for demo purposes.

## Configuration

Edit `backend/.env`:

| Variable               | Description              | Required                    |
| ---------------------- | ------------------------ | --------------------------- |
| `AI_PROVIDER`          | `openai` or `anthropic`  | No (defaults to `openai`)   |
| `OPENAI_API_KEY`       | Your OpenAI API key      | No (falls back to mock)     |
| `ANTHROPIC_API_KEY`    | Your Anthropic API key   | No (falls back to mock)     |
| `REDDIT_CLIENT_ID`     | Reddit app client ID     | No (uses JSON API fallback) |
| `REDDIT_CLIENT_SECRET` | Reddit app client secret | No (uses JSON API fallback) |
| `DATABASE_URL`         | SQLAlchemy database URL  | No (defaults to SQLite)     |

### Getting Reddit API Credentials (optional)

1. Go to https://www.reddit.com/prefs/apps
2. Create a new "script" app
3. Copy the client ID and secret to `.env`

Without Reddit credentials, the scraper uses Reddit's public JSON endpoints (slower, rate-limited, but works).

## API Endpoints

| Method  | Endpoint                   | Description                               |
| ------- | -------------------------- | ----------------------------------------- |
| `GET`   | `/api/health`              | Health check                              |
| `POST`  | `/api/scrape/reddit`       | Scrape subreddits for signal comments     |
| `POST`  | `/api/analyze`             | Run AI analysis on unprocessed comments   |
| `GET`   | `/api/opportunities`       | List opportunities (filterable, sortable) |
| `GET`   | `/api/opportunities/{id}`  | Get opportunity with linked comments      |
| `PATCH` | `/api/opportunities/{id}`  | Update opportunity status                 |
| `GET`   | `/api/analytics/dashboard` | Dashboard statistics                      |
| `GET`   | `/api/sources`             | List data sources                         |
| `POST`  | `/api/sources`             | Add a data source                         |

## How Scoring Works

Each opportunity gets a **Composite Score (0-100)** based on:

| Signal     | Weight | Description                              |
| ---------- | ------ | ---------------------------------------- |
| Volume     | 25%    | Number of mentions (log-scaled)          |
| Urgency    | 30%    | How urgently people want this            |
| Sentiment  | 15%    | Negative sentiment = stronger signal     |
| Confidence | 20%    | AI confidence this is a real opportunity |
| WTP        | 10%    | Willingness-to-pay signal detected       |

## Project Structure

```
CommentMine/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── config.py            # Settings
│   │   ├── database.py          # SQLite + SQLAlchemy
│   │   ├── models.py            # DB models
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── routers/
│   │   │   ├── opportunities.py # CRUD endpoints
│   │   │   ├── sources.py       # Source management
│   │   │   └── analytics.py     # Dashboard + pipeline triggers
│   │   └── services/
│   │       ├── ai_provider.py   # OpenAI/Anthropic/Mock
│   │       ├── scraper.py       # Reddit scraper
│   │       └── analyzer.py      # Analysis pipeline
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── app/
│   │   ├── layout.tsx           # Root layout
│   │   ├── page.tsx             # Landing page
│   │   ├── globals.css          # Tailwind + custom styles
│   │   └── dashboard/
│   │       ├── layout.tsx       # Dashboard sidebar
│   │       └── page.tsx         # Main dashboard
│   ├── package.json
│   ├── next.config.js
│   └── tailwind.config.ts
├── pitch-deck/
│   └── PITCH.md                 # Investor pitch deck
└── README.md
```

## Roadmap

- [x] Reddit scraping (PRAW + JSON API fallback)
- [x] AI analysis pipeline (OpenAI + Anthropic + Mock)
- [x] Opportunity scoring engine
- [x] Dashboard with stats & filtering
- [x] Landing page with pricing
- [x] Pitch deck
- [ ] Scheduled scraping (APScheduler cron)
- [ ] Amazon review scraping
- [ ] App Store review scraping
- [ ] Hacker News & Product Hunt sources
- [ ] Email alerts for high-score opportunities
- [ ] User authentication
- [ ] Stripe billing integration
- [ ] PostgreSQL migration for production

## License

MIT

---

_CommentMine — De markt spreekt. Wij luisteren._
