# 🧬 DUALOPS.AI — Backend Setup Guide

## Tech Stack
- **Framework:** Python FastAPI (async)
- **Database:** SQLite (dev) → PostgreSQL (production)
- **Auth:** JWT (access + refresh tokens)
- **Password:** bcrypt hashing
- **ORM:** SQLAlchemy (async)

---

## ⚡ Quick Start (5 minutes)

### Step 1 — Clone / Navigate to backend
```bash
cd dualops/backend
```

### Step 2 — Create virtual environment
```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate
```

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Setup environment
```bash
cp .env.example .env
# Edit .env if needed (defaults work for development)
```

### Step 5 — Run the server
```bash
uvicorn app.main:app --reload --port 8000
```

### Step 6 — Open API Docs
```
http://localhost:8000/api/docs
```

---

## 📁 Project Structure

```
backend/
├── app/
│   ├── main.py                  ← FastAPI app entry point
│   ├── core/
│   │   ├── config.py            ← Environment settings
│   │   ├── security.py          ← JWT + bcrypt
│   │   └── dependencies.py      ← Auth middleware
│   ├── db/
│   │   └── database.py          ← DB connection + sessions
│   ├── models/
│   │   ├── user.py              ← Users table
│   │   ├── live_feed.py         ← Feed events table
│   │   └── operator_session.py  ← Battle sessions table
│   ├── schemas/
│   │   └── schemas.py           ← Pydantic request/response models
│   └── api/routes/
│       ├── auth.py              ← Register, Login, Refresh, Logout
│       ├── users.py             ← Profile, Leaderboard
│       ├── operators.py         ← Operator management
│       └── feed.py              ← Live battle feed
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🔐 API Endpoints

### Authentication
| Method | Endpoint              | Description           | Auth Required |
|--------|----------------------|-----------------------|---------------|
| POST   | /api/auth/register   | Create new operator   | ❌            |
| POST   | /api/auth/login      | Login + get tokens    | ❌            |
| POST   | /api/auth/refresh    | Refresh access token  | ❌            |
| POST   | /api/auth/logout     | Logout                | ✅            |
| GET    | /api/auth/me         | Get my profile        | ✅            |

### Users
| Method | Endpoint                    | Description         | Auth Required |
|--------|-----------------------------|---------------------|---------------|
| GET    | /api/users/profile          | Get my profile      | ✅            |
| PUT    | /api/users/profile          | Update profile      | ✅            |
| POST   | /api/users/change-password  | Change password     | ✅            |
| GET    | /api/users/leaderboard      | Top operators       | ❌            |

### Live Feed
| Method | Endpoint         | Description            | Auth Required |
|--------|-----------------|------------------------|---------------|
| GET    | /api/feed/live  | Latest 20 feed events  | ❌            |
| GET    | /api/feed/stats | Platform statistics    | ❌            |

---

## 🗄️ Switch to PostgreSQL (Free — Supabase)

1. Go to https://supabase.com → Create free project
2. Copy the connection string
3. Update `.env`:
```
DATABASE_URL=postgresql+asyncpg://postgres:[PASSWORD]@db.[PROJECT].supabase.co:5432/postgres
```

---

## 🚀 Deploy for FREE (Render.com)

1. Push code to GitHub
2. Go to https://render.com → New Web Service
3. Connect your GitHub repo
4. Set:
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables from `.env`
6. Deploy! ✅

---

## 🧪 Test the API

```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"callsign":"GHOST_ZERO","email":"test@dualops.ai","password":"Test1234","team_role":"red"}'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@dualops.ai","password":"Test1234"}'

# Get profile (use token from login)
curl http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```
