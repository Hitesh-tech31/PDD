# RechargeMe — Smart Power Sharing Platform

Full-stack peer-to-peer and partner venue power-sharing platform connecting low-battery users with nearby verified lenders, students, shops, cafes, and libraries.

```text
React Web Application (frontend/) ───┐
                                     ├── FastAPI Backend (backend/) ─── MongoDB Atlas (2dsphere)
React Native Mobile App (mobile/) ───┘
```

## Project Structure

- **`frontend/`** — React 18 + Vite + Tailwind CSS + React-Leaflet (OpenStreetMap) + Recharts + Axios
- **`backend/`** — Python FastAPI + Pydantic v2 + PyMongo Async API (`2dsphere` geospatial queries) + Argon2id + JWT rotation
- **`mobile/`** — Reserved for Phase 2 React Native (Expo) app with integration guide (`mobile/README.md`)
- **`docs/`** — Architecture, API documentation, and database schema

## Key Features

- **Landing Page & Auth**: Responsive SaaS landing page, registration, login, logout, forgot/reset password, JWT access + rotating refresh tokens with reuse detection.
- **Interactive Explore Map**: OpenStreetMap + Leaflet discovery, browser GPS + backend-proxied address search (Geoapify / OpenRouteService / Nominatim fallback), walking ETA + polyline route, multi-filter discovery (device, connector, wattage tier, radius, sharing terms, availability, min rating, keyword).
- **Privacy First**: Public map markers are deterministically jittered within the owner's privacy radius. Exact meeting instructions, coordinates, and opted-in phone numbers unlock only after lender approval.
- **Charger Management**: Full CRUD, interactive map pin picker with reverse geocoding, optional Cloudinary image upload or URL fallback, one-click availability toggle, active-session delete guard.
- **Borrow Request & PIN Verification**: `Pending → Approved / Declined / Cancelled → Active → Completed` state machine with atomic double-booking lock, 4-digit encrypted Pickup & Return PINs, attempt capping, and mutual 1–5 star reviews that recalculate trust scores.
- **Live Dashboard & Analytics**: Active session card with live elapsed timer, battery rescues counter, weekly activity chart, connector distribution, peak borrowing hours, day-of-week activity, trust rating trend, custom date ranges, and estimated kWh / CO₂ impact—all backed strictly by MongoDB data.
- **Profile & Settings**: Profile editing, avatar upload, review history, notification & privacy controls, password change, JSON personal data export, and account deletion.

## Quick Start

### 1. Backend
```bash
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1   # Windows PowerShell (or source venv/bin/activate)
pip install -r requirements.txt
cp .env.example .env          # Configure MONGODB_URI and optional API keys
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
- API Docs (Swagger): http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/api/health

Optional local dev seed data:
```bash
python scripts/seed_demo_data.py
```

### 2. Frontend
Requires Node.js 18+ LTS:
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
- Web App: http://localhost:5173

## Testing

```bash
# Backend (pytest + httpx)
cd backend
.\venv\Scripts\pytest.exe -v

# Frontend (Vitest + Testing Library)
cd frontend
npm test
```

Set `TEST_MONGODB_URI` to run backend tests against a real isolated MongoDB instance instead of the in-memory test double.

## Documentation

- [Architecture](docs/architecture.md)
- [API Documentation](docs/api-documentation.md)
- [Database Schema](docs/database-schema.md)
- [Mobile Integration Guide](mobile/README.md)
