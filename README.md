# AI Email Campaign Optimizer

This prototype helps a marketer plan the next email using past campaign results. It combines historical open and click rates with Gemini suggestions for subject lines, copy and send times.

**Python · FastAPI · Pydantic · React · TypeScript · Gemini · SQLite / PostgreSQL**

![Dashboard showing campaign averages, segment comparisons and send times for 30 sample campaigns](docs/dashboard.jpg)

## Try the sample workflow

1. Start the [backend and frontend](#local-setup). Choose **Load Sample Data (30 campaigns)** on the upload page. You can explore the dashboard without a Gemini key.
2. Compare open rates by segment and inspect the send-time heatmap. The screenshot above uses bundled sample data.
3. Choose **New Campaign**, enter a goal and offer, then select **Generate Optimization**. This step requires a Gemini API key for uncached suggestions.
4. Review five subject lines, three copy variations and a suggested send time. After sending the campaign separately, record actual open and click rates to compare them with the estimates.

<details>
<summary>See the campaign form with an example brief</summary>

![Example campaign brief for a winter member preview](docs/optimize.jpg)

</details>

## What happens when Gemini returns a bad response?

The [request helper](backend/services/gemini_service.py) handles subject lines, copy and send times separately. Each step has its own retry budget.

| Response | Application behavior |
| --- | --- |
| Valid cached result | Revalidate and reuse it. Entries expire after 72 hours. |
| Invalid cached result | Ignore it and request a fresh result. |
| Malformed JSON | Log a warning and retry once. A second parsing failure stops that step. |
| Valid JSON with missing fields or invalid values | Return a service error without retrying or caching it. |
| Timeout reported by the model client | Return a service error without another application-level attempt. |

The [response schemas](backend/services/gemini_responses.py) check fields, counts and ranges before caching. For example, a predicted open rate of 125% fails validation. A prediction of 25% can pass even if it is poorly supported.

The [tests](backend/tests/test_gemini_service.py) use simulated model responses. The next evaluation is to have marketers review whether suggestions fit the brief and compare estimates with observed outcomes. Campaign lift has not been established.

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

Run each command block from the repository root in a separate terminal. Use Python 3.11 and Node.js with npm. Keep API keys in the backend environment.

### Backend

```bash
cd backend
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

Create a Gemini API key in [Google AI Studio](https://aistudio.google.com) and add it to `backend/.env` for generation.

### Frontend

```bash
cd frontend
npm ci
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
cd backend
source venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest -q
```

Frontend:

```bash
cd frontend
npm test -- --watch=false
```

## Deployment

Deployment options

| Layer | Service |
|---|---|
| Frontend | Vercel |
| Backend | Fly.io |
| Database | Supabase PostgreSQL |
| AI | Google AI Studio (Gemini) |

### 1. Supabase (Database)

1. Create a project at https://supabase.com
2. Copy the **Connection pooling → Transaction mode** URI (port `6543`)
3. Replace `[YOUR-PASSWORD]` with your database password
4. Tables are created automatically on backend startup via `init_db()`

Example pooler URL:

```env
DATABASE_URL=postgresql://postgres.YOUR_REF:YOUR_PASSWORD@aws-0-us-east-1.pooler.supabase.com:6543/postgres
```

### 2. Fly.io Backend (free, no Render needed)

Everything is already configured in `backend/Dockerfile`, `backend/fly.toml`, and `.github/workflows/deploy-backend.yml`.

**One-time setup**

1. Create an account at https://fly.io
2. Install the CLI:

```bash
curl -L https://fly.io/install.sh | sh
```

3. Log in and create the app:

```bash
fly auth login
cd backend
fly launch --no-deploy --copy-config --name ai-email-campaign-optimizer-api --region iad
```

4. Set secrets (reads from your local `backend/.env`):

```bash
# In backend/.env, set CORS_ORIGINS to your Vercel URL first, e.g.:
# CORS_ORIGINS=https://your-app.vercel.app

./set-fly-secrets.sh
fly deploy
```

5. Enable GitHub auto-deploy:
   - Fly.io dashboard → Account → Access Tokens → Create token
   - GitHub repo → Settings → Secrets → Actions → New secret `FLY_API_TOKEN`
   - Push to `main` and the workflow deploys automatically

Example API URL for the configured app name

```text
https://ai-email-campaign-optimizer-api.fly.dev
```

Test: `https://ai-email-campaign-optimizer-api.fly.dev/health`

### 3. Vercel Frontend

1. Go to https://vercel.com → import the GitHub repo
2. Set **Root Directory** to `frontend`
3. Add environment variable:

```
REACT_APP_API_BASE_URL=https://ai-email-campaign-optimizer-api.fly.dev
```

4. Redeploy Vercel, then confirm `CORS_ORIGINS` in Fly secrets matches your Vercel URL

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
