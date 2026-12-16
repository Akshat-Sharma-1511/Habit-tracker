from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db

app = FastAPI(title="Smart Habit Tracker API")


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    # Run a trivial SQL query to verify Postgres is reachable
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
