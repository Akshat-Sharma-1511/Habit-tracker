# Smart Habit Tracker with Predictive Streaks

A full-stack habit tracking application that helps users build consistent routines and uses machine learning to predict streak-break risks before they happen. Built with FastAPI, PostgreSQL, React, and scikit-learn / LightGBM.

## Running the Backend & Tests (Phase 1)

1. **Start PostgreSQL (Docker):**
   ```powershell
   docker start habit-postgres
   ```
   *(First-time setup: `docker run --name habit-postgres -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=habit_tracker -p 5432:5432 -d postgres:16`)*

2. **Activate the Python virtual environment and install dependencies:**
   ```powershell
   cd backend
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Configure `backend/.env`:**
   ```env
   DATABASE_URL=postgresql://postgres:postgres@localhost:5432/habit_tracker
   SECRET_KEY=your-secret-key-here
   ```

4. **Apply database migrations:**
   ```powershell
   alembic upgrade head
   ```

5. **Run the API server:**
   ```powershell
   uvicorn app.main:app --reload
   ```
   Open `http://127.0.0.1:8000/docs` for interactive API docs and `http://127.0.0.1:8000/health` for the database health check.

6. **Run the test suite:**
   ```powershell
   pytest --cov=app --cov-report=term-missing
   ```
