# AI Email Campaign Optimizer

Production-ready full-stack application for uploading historical email campaign data, surfacing analytics, and generating Gemini-powered subject lines, email copy, and send-time recommendations.

## Architecture Overview

Backend:
- `backend/main.py`: FastAPI app, CORS, global error handling
- `backend/database.py`: PostgreSQL (Supabase) or SQLite schema, indexes, connection management
- `backend/routes/`: API endpoints for campaigns, analytics, and optimizations
- `backend/services/`: CSV ingestion, analytics engine, Gemini integration with response caching

Frontend:
- `frontend/src/pages/`: Upload, dashboard, optimize, results, and history pages
- `frontend/src/components/`: Dashboard, optimization, layout, and shared UI building blocks
- `frontend/src/hooks/`: React Query hooks for campaigns, analytics, and optimization flows
- `frontend/src/api/client.ts`: Axios client and endpoint bindings

Data flow:
1. Upload CSV or load bundled sample data
2. Backend validates rows, calculates rates, stores campaigns, refreshes segment stats
3. Dashboard reads analytics from server-side calculations
4. Optimization request combines historical baseline data with Gemini responses
5. Gemini output is JSON-validated, retried once on malformed responses, and cached in the database
6. Results and history can be revisited, and actual performance can be recorded later

## Local Setup

### Backend

```bash
cd /Users/venishatrivedi/Documents/AI Email Campaign Optimizer/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload --port 8000
```

Required backend environment variables:

```env
GEMINI_API_KEY=your_gemini_api_key_here
DATABASE_URL=./email_optimizer.db
CORS_ORIGINS=http://localhost:3000
MAX_CAMPAIGNS_PER_UPLOAD=500
GEMINI_MODEL=gemini-2.5-flash-lite
LOG_LEVEL=INFO
```

For local development, leave `DATABASE_URL=./email_optimizer.db` to use SQLite.

For Supabase locally, set:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres
SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
```

Get a free Gemini API key at https://aistudio.google.com (no credit card required).

### Frontend

```bash
cd /Users/venishatrivedi/Documents/AI Email Campaign Optimizer/frontend
npm install
cp .env.local.example .env.local
npm start
```

Frontend environment variables:

```env
REACT_APP_API_BASE_URL=http://localhost:8000
```

## Testing

Backend:

```bash
cd /Users/venishatrivedi/Documents/AI Email Campaign Optimizer/backend
pytest
```

Frontend:

```bash
cd /Users/venishatrivedi/Documents/AI Email Campaign Optimizer/frontend
npm test -- --watch=false
```

## Deployment

Recommended stack (all have free tiers):

| Layer | Service |
|---|---|
| Frontend | Vercel |
| Backend | Render |
| Database | Supabase PostgreSQL |
| AI | Google AI Studio (Gemini) |

### 1. Supabase (Database)

1. Create a project at https://supabase.com
2. Copy the **Database URI** from Project Settings → Database → Connection string → URI
3. Replace `[YOUR-PASSWORD]` with your database password
4. Tables are created automatically on backend startup via `init_db()`

### 2. Render Backend (free alternative to Railway)

1. Go to https://render.com → sign in with GitHub
2. **New → Blueprint** (uses `render.yaml`) or **New Web Service**
3. Connect repo `AI-Email-Campaign-Optimizer`, set **Root Directory** to `backend`
4. Add environment variables:

```
GEMINI_API_KEY=your_key_from_aistudio.google.com
DATABASE_URL=postgresql://postgres.YOUR_REF:YOUR_PASSWORD@aws-0-us-east-1.pooler.supabase.com:6543/postgres
CORS_ORIGINS=https://your-app.vercel.app
GEMINI_MODEL=gemini-2.5-flash-lite
MAX_CAMPAIGNS_PER_UPLOAD=500
LOG_LEVEL=INFO
```

Use Supabase **Connection pooling → Transaction mode** URI (port `6543`), not the direct `db.xxx.supabase.co` URL.

Render uses `backend/Procfile`:

```Procfile
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

Copy your Render URL (e.g. `https://email-campaign-optimizer-api.onrender.com`).

**If deploy fails:** confirm Root Directory is `backend`, env vars are set, and the latest code is pushed to GitHub.

### 3. Vercel Frontend

1. Go to https://vercel.com → import the GitHub repo
2. Set **Root Directory** to `frontend`
3. Add environment variable:

```
REACT_APP_API_BASE_URL=https://your-render-service.onrender.com
```

4. Deploy, then go back to Render and set `CORS_ORIGINS` to your Vercel URL

`frontend/vercel.json` handles SPA rewrites to `index.html`.

## API Overview

- `POST /api/campaigns/upload`: secure CSV upload
- `POST /api/campaigns/load-sample`: load bundled sample campaigns
- `GET /api/campaigns`: searchable campaign listing
- `GET /api/analytics/summary`: summary metrics
- `GET /api/analytics/segment-breakdown`: segment performance
- `GET /api/analytics/send-time-heatmap`: send-time matrix
- `GET /api/analytics/trends`: monthly open-rate trends
- `POST /api/optimize/generate`: Gemini-powered optimization workflow
- `GET /api/optimize/history`: prior optimizations
- `GET /api/optimize/{session_id}`: reopen a saved optimization
- `POST /api/optimize/update-actuals`: store actual campaign outcomes
