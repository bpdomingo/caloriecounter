from datetime import date as date_type

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.app.db.session import get_db
from src.app.schemas.models import DailyTotalsOut
from src.app.services.totals import get_daily_totals


router = APIRouter()


@router.get("/daily", response_model=DailyTotalsOut)
def fetch_daily_totals(date: str | None = None, db: Session = Depends(get_db)):
    day = date_type.fromisoformat(date) if date else date_type.today()
    return get_daily_totals(db, day)
