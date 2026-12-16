from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers import auth, check_ins, habits

app = FastAPI(title="Smart Habit Tracker API")

app.include_router(auth.router)
app.include_router(habits.router)
app.include_router(check_ins.router)


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    # Run a trivial SQL query to verify Postgres is reachable
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
