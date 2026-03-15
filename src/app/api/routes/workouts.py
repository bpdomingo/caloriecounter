from datetime import date as date_type, datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from src.app.db.models import WorkoutEntry
from src.app.db.session import get_db


class WorkoutIn(BaseModel):
    timestamp: datetime | None = None
    workout_type: str | None = None
    duration_minutes: int | None = None
    notes: str | None = None


class WorkoutOut(WorkoutIn):
    id: int
    model_config = ConfigDict(from_attributes=True)


router = APIRouter()


@router.get("/", response_model=list[WorkoutOut])
def list_workouts(date: str | None = None, db: Session = Depends(get_db)):
    day = date_type.fromisoformat(date) if date else date_type.today()
    start = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    return db.query(WorkoutEntry).filter(WorkoutEntry.timestamp >= start, WorkoutEntry.timestamp < end).all()


@router.post("/", response_model=WorkoutOut)
def create_workout(workout_in: WorkoutIn, db: Session = Depends(get_db)):
    workout = WorkoutEntry(**workout_in.model_dump())
    db.add(workout)
    db.commit()
    db.refresh(workout)
    return workout
