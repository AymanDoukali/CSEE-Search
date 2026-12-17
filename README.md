# CSEE Search

[🇫🇷 Version française](README_fr.md)

A self-training and knowledge-capitalization platform for the *Compagnie des Signaux*. It lets staff search and maintain a glossary of technical definitions (with their IN / PT / Principes references and image folders), and train themselves through learning modules with assignments and progress tracking.

## Features

- **Definitions**: search by term or keyword, detailed view (keywords, IN / PT / Principes references, images), create / update / delete for authorized users.
- **Learning modules**: modules with files (protected download and in-browser viewing), prerequisites, and targeting by job (*métier*).
- **Assignments & progress**: users submit assignments per module; their progress is tracked per module.
- **Authentication**: login with an HttpOnly JWT cookie, email verification, password reset by email.
- **Roles**: `utilisateur`, `contributeur`, `admin`.
- **Admin area**: user and role management, jobs (*métiers*), module management, validation of submitted learning work.

## Tech stack

| Part     | Technologies |
|----------|--------------|
| Backend  | Python, FastAPI, SQLAlchemy, PostgreSQL, JWT (python-jose), bcrypt / passlib |
| Frontend | React 19, TypeScript, Vite, React Router 7, Tailwind CSS 4 + DaisyUI, Axios, Framer Motion |
| Emails   | Gmail SMTP or Brevo API |

## Project structure

```
CSEE-Search/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI entry point (use this one)
│   │   ├── api/             # routers (auth, definitions, images, modules, progress, assignments, metiers, users) + auth dependencies
│   │   ├── crud/            # database logic
│   │   └── db/              # engine, tables (models.py), Pydantic schemas
│   ├── src/                 # data served by the API (git-ignored): Images, Learning, IN, PT, Principes
│   ├── utils/               # emails, tokens, helpers
│   └── requirements.txt
├── frontend/                # React app (pages in src/features, shared state in src/context)
└── db_backup.sql            # PostgreSQL dump (schema + data)
```

> `backend/app/app.py` is an older, single-file version of the API. The application is started from `app/main.py`.

## Getting started

### Prerequisites

- Python 3.11+
- Node.js 20+ and npm
- PostgreSQL 17 (the dump was made with 17.5)

### 1. Database

```bash
createdb csee_db
psql -d csee_db -f db_backup.sql
```

### 2. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows  (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
```

Create `backend/.env` (git-ignored):

```env
DATABASE_URL=postgresql://user:password@localhost/csee_db
IMAGE_ROOT=src/Images
LEARNING_MODULES_ROOT=src/Learning

JWT_SECRET=change-me
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

FRONTEND_URL=http://localhost:5173
APP_NAME=CSEE Search

# Emails: Gmail SMTP and/or Brevo
EMAIL=you@example.com
EMAIL_PASSWORD=app-password
BREVO_API_KEY=
```

Run it from the `backend/` folder:

```bash
uvicorn app.main:app --reload
```

The API is available at http://localhost:8000 and the interactive docs at http://localhost:8000/docs.

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

The app is available at http://localhost:5173. The API URL is hard-coded in [frontend/src/services/apiClient.tsx](frontend/src/services/apiClient.tsx) (`http://localhost:8000`); change it there for another environment.

Other scripts: `npm run build`, `npm run lint`, `npm run preview`.

## Run with Docker (alternative)

`compose.yml` starts PostgreSQL, the API and the frontend. It needs a root `.env` (`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `DATABASE_URL`, `ALLOWED_ORIGINS`) and `backend/.env`.

```bash
docker compose --profile dev up --build    # frontend :5173, API :8000 (/docs, /healthz)
docker compose --profile prod up --build -d # nginx serves the built SPA on :80
```

## API overview

| Prefix | Purpose |
|--------|---------|
| `/auth` | `login`, `me`, `logout` |
| `/users` | registration, email verification, password reset, role / job updates (admin), progress |
| `/definitions` | CRUD on definitions and their references, images |
| `/modules` | CRUD on modules, prerequisites, jobs, files |
| `/modules/{id}/assignments` | assignment submission and review |
| `/metiers` | list / create / delete jobs |

The full, up-to-date list is in the Swagger UI (`/docs`).

## Notes

- `backend/src/`, `.env` and `*.sql` files are git-ignored: share the data folders and `.env` values separately.
- The auth cookie is set with `secure=False` and CORS allows all origins: tighten both before deploying to production.
