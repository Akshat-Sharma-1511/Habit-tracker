# Learning Log

A simple record of what I learned at each step of building **Smart Habit Tracker with Predictive Streaks**.

## Phase 0: Foundations

- **Step 3 — Git and GitHub basics:** Learned the difference between Git (local version history) and GitHub (cloud backup), how `.gitignore` keeps secrets and heavy folders out of Git, and the core workflow: `git status`, `git add`, `git commit`, `git push`.
- **Step 4 — Project structure:** Organized the project into separate folders for the backend API, frontend UI, machine learning code, and automated workflows, and learned that Git only tracks folders when they contain at least one file (like `.gitkeep`).
- **Step 5 — Python virtual environment:** Learned that a virtual environment (`venv`) is an isolated Python workspace for a single project so its packages don't clash with other projects, and how `requirements.txt` lists those packages.
- **Step 6 — Hello World API:** Built a minimal FastAPI server with a `GET /health` endpoint returning JSON (`{"status": "ok"}`), ran it with `uvicorn`, and explored the auto-generated interactive `/docs` page.
