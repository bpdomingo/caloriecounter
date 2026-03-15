from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.app.db.session import get_db
from src.app.schemas.models import WeeklyTrendsOut
from src.app.services.trends import get_weekly_trends


router = APIRouter()


@router.get("/weekly", response_model=WeeklyTrendsOut)
def fetch_weekly_trends(weekStart: str | None = None, db: Session = Depends(get_db)):
    week_start = date.fromisoformat(weekStart) if weekStart else date.today()
    return get_weekly_trends(db, week_start)
