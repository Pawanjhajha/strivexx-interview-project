# User Authentication System

A full stack login system I built for the take-home test. Users can register, log in, stay logged in with refresh tokens, and log out. There are protected pages, a profile page, and an admin-only user list.

**Stack:** Next.js 15 (TypeScript, Zustand) · FastAPI · PostgreSQL

## What's inside

- Register and login (passwords hashed with Argon2)
- Access token (15 min) and refresh token (7 days), the refresh token is saved in the database so logout really works
- Tokens are kept in httpOnly cookies, not localStorage
- Protected pages: Dashboard, Profile, Users (admin only)
- Extras: forgot/reset password, email verification, admin/user roles, login rate limiting

Emails are mocked. The verification and reset links are printed in the backend console.

## Folder layout

```
backend/    FastAPI app, migrations, tests
frontend/   Next.js app
db/         schema.sql (plain SQL version of the database)
```

## Run with Docker

```bash
cp .env.example .env
# open .env and set POSTGRES_PASSWORD and JWT_SECRET_KEY
# you can make a secret with: openssl rand -hex 32
docker compose up --build
```

- App: http://localhost:3000
- API docs (Swagger): http://localhost:8000/docs

Migrations run on their own when the backend starts. To see the verification / reset links:

```bash
docker compose logs -f backend
```

## Run without Docker

You need Python 3.10+, Node.js 20+ and PostgreSQL.

**1. Create the database**

```bash
createdb auth_app
```

**2. Backend**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
```

Open `backend/.env` and set `DATABASE_URL` (your Postgres user/password) and `JWT_SECRET_KEY` (`openssl rand -hex 32`). Then:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

The API runs on http://localhost:8000 and the docs are at http://localhost:8000/docs.

**3. Frontend** (new terminal)

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open http://localhost:3000.

## Create an admin user

Everyone who registers is a normal user. To make an admin:

```bash
cd backend
python -m app.cli create-admin --name "Admin" --email admin@example.com
```

With Docker: `docker compose exec backend python -m app.cli create-admin --name "Admin" --email admin@example.com`

It will ask for a password.

## Try it out

1. Register on `/register`.
2. Look in the backend console for the verification link and open it. Until you do, the dashboard stays locked.
3. Log in and check the Dashboard and Profile pages.
4. Log in as the admin to see the Users page.
5. Enter a wrong password 5 times to see the rate limit kick in.

