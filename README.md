# AI Email Campaign Optimizer

Production-ready full-stack application for uploading historical email campaign data, surfacing analytics, and generating Claude-powered subject lines, email copy, and send-time recommendations.

## Architecture Overview

Backend:
- `backend/main.py`: FastAPI app, CORS, global error handling
- `backend/database.py`: SQLite schema, indexes, connection management
- `backend/routes/`: API endpoints for campaigns, analytics, and optimizations
- `backend/services/`: CSV ingestion, analytics engine, Claude integration with SQLite caching

Frontend:
- `frontend/src/pages/`: Upload, dashboard, optimize, results, and history pages
- `frontend/src/components/`: Dashboard, optimization, layout, and shared UI building blocks
- `frontend/src/hooks/`: React Query hooks for campaigns, analytics, and optimization flows
- `frontend/src/api/client.ts`: Axios client and endpoint bindings

Data flow:
1. Upload CSV or load bundled sample data
2. Backend validates rows, calculates rates, stores campaigns, refreshes segment stats
3. Dashboard reads analytics from server-side calculations
4. Optimization request combines historical baseline data with Claude responses
5. Claude output is JSON-validated, retried once on malformed responses, and cached in SQLite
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
ANTHROPIC_API_KEY=your_claude_api_key_here
DATABASE_URL=./email_optimizer.db
CORS_ORIGINS=http://localhost:3000
MAX_CAMPAIGNS_PER_UPLOAD=500
CLAUDE_MODEL=claude-3-5-sonnet-20241022
LOG_LEVEL=INFO
```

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

### Railway Backend

Deploy the `backend/` directory.

Environment variables:
- `ANTHROPIC_API_KEY`
- `DATABASE_URL`
- `CORS_ORIGINS`
- `MAX_CAMPAIGNS_PER_UPLOAD`
- `CLAUDE_MODEL`
- `LOG_LEVEL`

Railway uses `backend/Procfile`:

```Procfile
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

### Vercel Frontend

Deploy the `frontend/` directory.

Set:
- `REACT_APP_API_BASE_URL=https://your-railway-backend.railway.app`

`frontend/vercel.json` handles SPA rewrites to `index.html`.

## API Overview

- `POST /api/campaigns/upload`: secure CSV upload
- `POST /api/campaigns/load-sample`: load bundled sample campaigns
- `GET /api/campaigns`: searchable campaign listing
- `GET /api/analytics/summary`: summary metrics
- `GET /api/analytics/segment-breakdown`: segment performance
- `GET /api/analytics/send-time-heatmap`: send-time matrix
- `GET /api/analytics/trends`: monthly open-rate trends
- `POST /api/optimize/generate`: Claude-powered optimization workflow
- `GET /api/optimize/history`: prior optimizations
- `GET /api/optimize/{session_id}`: reopen a saved optimization
- `POST /api/optimize/update-actuals`: store actual campaign outcomes
