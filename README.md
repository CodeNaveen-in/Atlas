# ATLAS — Navigate Your Growth

Atlas is a personal development workspace for turning one meaningful goal into a structured 30-day plan. The app uses a Next.js/TypeScript frontend, a Flask REST API, and a persistent SQLite database.

## Requirements

- Python 3.10+
- Node.js 20+
- npm

## Run locally

Open two terminals from the repository root.

### 1. Flask API

```powershell
cd backend
py -m venv .venv
\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item ..\.env.example ..\.env
python run.py
```

Flask creates `backend/data/atlas.db` and its tables on first launch. Existing records are preserved on later starts. Do not delete that file if you want to keep your data.

### 2. Next.js app

```powershell
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). The frontend calls `http://localhost:5000/api` by default. Set `NEXT_PUBLIC_API_URL` in the frontend environment if the API runs elsewhere.

## Production configuration

Set `SECRET_KEY` to a unique, randomly generated secret; set `APP_ENV=production` and `FLASK_DEBUG=0`, configure `CORS_ORIGINS` to the exact frontend origin, and set `SESSION_COOKIE_SECURE=1` when serving over HTTPS. Keep `.env` private. In development, Atlas exports and allows the localhost aliases and private LAN addresses used by Next.js on ports 3000–3010; configure extra development origins in `CORS_ORIGINS`. SQLite lives locally under `backend/data/` and should be backed up with the app stopped or using SQLite's online backup mechanism.

## API summary

All responses use `{ "success": boolean, "data"?: object, "message"?: string }`. Authenticated endpoints use a persistent HTTP-only session cookie.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Create an account and sign in |
| POST | `/api/auth/login` | Sign in |
| POST | `/api/auth/logout` | End the session |
| GET | `/api/auth/me` | Get current user |
| GET, POST | `/api/projects` | List or create projects |
| GET, PATCH, DELETE | `/api/projects/:id` | Read, update status, or delete a project |
| POST | `/api/projects/:id/generate-roadmap` | Generate and save 30 day plans with tasks |
| GET | `/api/projects/:id/roadmap` | Read the roadmap and task completion |
| GET | `/api/projects/:id/roadmap/:day` | Read one day |
| PATCH | `/api/tasks/:id/completion` | Set task completion (`is_completed: true/false`) |
| GET | `/api/projects/:id/analytics` | Read completion, daily, weekly, and streak analytics |
| GET | `/api/projects/:id/review` | Generate a data-based project review |
| GET | `/api/dashboard/summary` | Read project, today, category, and overview data |

Project, roadmap, task, analytics, and review requests verify ownership server-side. The roadmap uses configurable offline category templates; task completion analytics measure follow-through, not real-world skill improvement.

## Checks

From `frontend`, run `npm run build` for a production compile. The Flask API can be exercised against a local SQLite database with the account, project, roadmap, task, analytics, and ownership scenarios described in [instruction.md](instruction.md).
