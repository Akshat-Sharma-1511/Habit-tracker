import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.check_in import CheckIn
from app.models.user import User
from app.routers.habits import get_owned_habit
from app.schemas.check_in import CheckInCreate, CheckInRead
from app.services.auth import get_current_user
from app.services.time_utils import get_user_today

router = APIRouter(prefix="/habits/{habit_id}/check-ins", tags=["check-ins"])


@router.post("", response_model=CheckInRead)
def upsert_check_in(
    habit_id: int,
    check_in_in: CheckInCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Reject if habit doesn't exist (404) or belongs to another user (403)
    get_owned_habit(habit_id, current_user, db)

    # Reject future dates using the user's own timezone
    user_today = get_user_today(current_user.timezone)
    if check_in_in.date > user_today:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot check in for a future date",
        )

    completed_at = (
        datetime.datetime.now(datetime.timezone.utc)
        if check_in_in.status == "done"
        else None
    )

    existing = db.scalar(
        select(CheckIn).where(
            CheckIn.habit_id == habit_id,
            CheckIn.date == check_in_in.date,
        )
    )
    if existing is not None:
        existing.status = check_in_in.status
        existing.completed_at = completed_at
        db.commit()
        db.refresh(existing)
        return existing

    check_in = CheckIn(
        habit_id=habit_id,
        date=check_in_in.date,
        status=check_in_in.status,
        completed_at=completed_at,
    )
    db.add(check_in)
    db.commit()
    db.refresh(check_in)
    return check_in


@router.get("", response_model=list[CheckInRead])
def list_check_ins(
    habit_id: int,
    start_date: datetime.date | None = None,
    end_date: datetime.date | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_owned_habit(habit_id, current_user, db)

    query = select(CheckIn).where(CheckIn.habit_id == habit_id)
    if start_date is not None:
        query = query.where(CheckIn.date >= start_date)
    if end_date is not None:
        query = query.where(CheckIn.date <= end_date)
    query = query.order_by(CheckIn.date.asc())

    return db.scalars(query).all()
