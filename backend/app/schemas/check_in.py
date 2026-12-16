import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class CheckInCreate(BaseModel):
    date: datetime.date
    status: Literal["done", "missed", "skipped"]


class CheckInRead(BaseModel):
    id: int
    habit_id: int
    date: datetime.date
    status: str
    completed_at: datetime.datetime | None

    model_config = ConfigDict(from_attributes=True)
