# RechargeMe Backend (FastAPI + MongoDB Atlas)

Central platform-independent REST API serving both the React web application and the future React Native mobile app.

## Setup

```bash
cd backend
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env with your MongoDB Atlas URI and optional API keys
```

Run the server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- Health Check: `http://localhost:8000/api/health`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Optional Local Dev Seed Data

Do **not** run in production:
```bash
python scripts/seed_demo_data.py
```

## Automated Tests

Runs against an isolated in-memory async MongoDB double by default, or against a real isolated MongoDB test database when `TEST_MONGODB_URI` is set:

```bash
pytest -v
```
