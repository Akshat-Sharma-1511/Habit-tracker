from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.check_in import CheckIn
from app.models.habit import Habit
from app.models.user import User
from app.schemas.habit import HabitCreate, HabitRead, HabitStats, HabitUpdate
from app.services.auth import get_current_user
from app.services.streaks import calculate_streaks
from app.services.time_utils import get_user_today

router = APIRouter(prefix="/habits", tags=["habits"])


def get_owned_habit(habit_id: int, current_user: User, db: Session) -> Habit:
    """Fetch a habit and verify it belongs to the logged-in user."""
    habit = db.get(Habit, habit_id)
    if habit is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habit not found",
        )
    if habit.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this habit",
        )
    return habit


@router.post("", response_model=HabitRead, status_code=status.HTTP_201_CREATED)
def create_habit(
    habit_in: HabitCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    habit = Habit(
        user_id=current_user.id,
        name=habit_in.name,
        category=habit_in.category,
        target_hour=habit_in.target_hour,
    )
    db.add(habit)
    db.commit()
    db.refresh(habit)
    return habit


@router.get("", response_model=list[HabitRead])
def list_habits(
    include_archived: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = select(Habit).where(Habit.user_id == current_user.id)
    if not include_archived:
        query = query.where(Habit.archived.is_(False))
    query = query.order_by(Habit.id)
    return db.scalars(query).all()


@router.get("/{habit_id}", response_model=HabitRead)
def get_habit(
    habit_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_owned_habit(habit_id, current_user, db)


@router.patch("/{habit_id}", response_model=HabitRead)
def update_habit(
    habit_id: int,
    habit_in: HabitUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    habit = get_owned_habit(habit_id, current_user, db)
    updates = habit_in.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(habit, field, value)
    db.commit()
    db.refresh(habit)
    return habit


@router.delete("/{habit_id}", response_model=HabitRead)
def archive_habit(
    habit_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Soft-delete a habit by marking archived=True so check-in history stays intact."""
    habit = get_owned_habit(habit_id, current_user, db)
    habit.archived = True
    db.commit()
    db.refresh(habit)
    return habit


@router.get("/{habit_id}/stats", response_model=HabitStats)
def get_habit_stats(
    habit_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_owned_habit(habit_id, current_user, db)

    rows = db.execute(
        select(CheckIn.date, CheckIn.status).where(CheckIn.habit_id == habit_id)
    ).all()
    entries = [(row.date, row.status) for row in rows]
    today = get_user_today(current_user.timezone)
    stats = calculate_streaks(entries, today)

    return HabitStats(
        habit_id=habit_id,
        current_streak=stats.current_streak,
        longest_streak=stats.longest_streak,
        completion_rate=stats.completion_rate,
    )
