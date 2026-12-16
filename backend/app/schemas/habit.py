from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class HabitCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    target_hour: int | None = Field(default=None, ge=0, le=23)


class HabitUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    category: str | None = Field(default=None, min_length=1, max_length=50)
    target_hour: int | None = Field(default=None, ge=0, le=23)
    archived: bool | None = None


class HabitRead(BaseModel):
    id: int
    user_id: int
    name: str
    category: str
    target_hour: int | None
    created_at: datetime
    archived: bool

    model_config = ConfigDict(from_attributes=True)


class HabitStats(BaseModel):
    habit_id: int
    current_streak: int
    longest_streak: int
    completion_rate: float
