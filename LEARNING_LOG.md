# Learning Log

A simple record of what I learned at each step of building **Smart Habit Tracker with Predictive Streaks**.

## Phase 0: Foundations

- **Step 3 — Git and GitHub basics:** Learned the difference between Git (local version history) and GitHub (cloud backup), how `.gitignore` keeps secrets and heavy folders out of Git, and the core workflow: `git status`, `git add`, `git commit`, `git push`.
- **Step 4 — Project structure:** Organized the project into separate folders for the backend API, frontend UI, machine learning code, and automated workflows, and learned that Git only tracks folders when they contain at least one file (like `.gitkeep`).
- **Step 5 — Python virtual environment:** Learned that a virtual environment (`venv`) is an isolated Python workspace for a single project so its packages don't clash with other projects, and how `requirements.txt` lists those packages.
- **Step 6 — Hello World API:** Built a minimal FastAPI server with a `GET /health` endpoint returning JSON (`{"status": "ok"}`), ran it with `uvicorn`, and explored the auto-generated interactive `/docs` page.
- **Step 7 — Run Postgres and connect to it:** Started a PostgreSQL database inside a Docker container, created the `habit_tracker` database, ran a test SQL query with `psql`, and saved the database connection string in an untracked `.env` file.
- **Step 8 — SQL warm-up:** Practiced the 5 core SQL building blocks (`SELECT`, `WHERE`, `ORDER BY`, `GROUP BY`, and `JOIN`) using sample `habits` and `check_ins` tables in Postgres.
- **Step 9 — Phase 0 wrap-up:** Verified the full foundation works end-to-end (Git + GitHub, virtual environment, FastAPI `/health` endpoint, Dockerized Postgres, and `.env` protection).

## Phase 1: Backend Core

- **Step 1 — Backend structure:** Organized `backend/app/` into clear layers (`config`, `database`, `models`, `schemas`, `routers`, `services`) plus `backend/tests/`, and learned how `__init__.py` turns a folder into an importable Python package.
- **Step 2 — Database connection:** Learned what an ORM (SQLAlchemy) and a database session are, loaded `DATABASE_URL` safely from `.env` via `pydantic-settings`, and built the `get_db` dependency to open/close sessions per request and verify Postgres connectivity.
- **Step 3 — Models:** Learned the difference between a SQLAlchemy model (Python blueprint) and a Postgres table (actual stored data), and defined `User`, `Habit`, and `CheckIn` with relationships, indexes, foreign keys, and a unique `(habit_id, date)` constraint.
- **Step 4 — Alembic migrations:** Set up Alembic to track database schema changes as versioned Python scripts, generated our first migration (`upgrade` creates `users`, `habits`, `check_ins`; `downgrade` reverses them), and applied it to Postgres.
- **Step 5 — Schemas (Pydantic):** Learned the difference between database models (how data is stored) and Pydantic schemas (how API JSON is validated on input/output), and created create/update/read schemas that exclude `password_hash` from responses.
- **Step 6 — Registration:** Implemented `POST /auth/register` using `pwdlib[argon2]` for one-way salted password hashing, returned `409 Conflict` for duplicate emails, and tested registration in `/docs`.
- **Step 7 — Login and JWT:** Added `POST /auth/login` to issue signed, expiring JWTs (`pyjwt`) using a `SECRET_KEY` in `.env`, built the `get_current_user` dependency for stateless authentication, and protected `GET /auth/me`.
- **Step 8 — Habits CRUD:** Built Create, Read, Update, and Archive (soft delete) endpoints for `/habits`, keeping check-in history intact for ML and enforcing ownership checks (authorization vs. authentication).
- **Step 9 — Check-ins:** Added `POST` (upsert) and `GET` (date-range filter) endpoints for `/habits/{id}/check-ins`, computing "today" in the user's timezone, rejecting future dates and other users' habits, and updating duplicate dates cleanly.
- **Step 10 — Streak logic:** Built `calculate_streaks` in `services/streaks.py` as a pure, database-free function handling `done`, `missed`, `skipped`, past gaps, and pending today, and exposed `GET /habits/{id}/stats`.
- **Step 11 — Tests with pytest:** Learned the difference between unit tests (fast, isolated pure-function tests in `test_streaks.py`) and integration tests (full API + test-database tests in `test_api.py`), and ran `pytest` with a coverage report.
- **Step 12 — Phase 1 wrap-up:** Completed the Backend Core (auth + JWT, habits CRUD with soft-delete, timezone-aware check-ins, pure streak logic, Alembic migrations, and 11 passing tests with 96% coverage).
