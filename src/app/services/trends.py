from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from sqlalchemy.orm import Session

from src.app.db.models import MealEntry
from src.app.schemas.models import NutritionTotals, WeeklyTrendsOut
from src.app.services.nutrition import macro_split_from_totals
from src.app.services.totals import get_daily_totals


def _day_bounds(day: date) -> tuple[datetime, datetime]:
    start = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    return start, end


def _calculate_streak(db: Session, today: date) -> int:
    streak = 0
    cursor = today
    while True:
        start, end = _day_bounds(cursor)
        daily_count = db.query(MealEntry).filter(MealEntry.timestamp >= start, MealEntry.timestamp < end).count()
        if daily_count == 0:
            break
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def get_weekly_trends(db: Session, week_start: date) -> WeeklyTrendsOut:
    daily: list[dict[str, object]] = []
    totals_sum = NutritionTotals(calories=0, protein=0, carbs=0, fat=0)
    for offset in range(7):
        day = week_start + timedelta(days=offset)
        daily_totals = get_daily_totals(db, day)
        totals = daily_totals.totals
        daily.append({"date": day.isoformat(), "totals": totals.model_dump()})
        totals_sum.calories += totals.calories
        totals_sum.protein += totals.protein
        totals_sum.carbs += totals.carbs
        totals_sum.fat += totals.fat
    averages = NutritionTotals(
        calories=totals_sum.calories / 7,
        protein=totals_sum.protein / 7,
        carbs=totals_sum.carbs / 7,
        fat=totals_sum.fat / 7,
    )
    macro_split = macro_split_from_totals(averages)
    streak = _calculate_streak(db, date.today())
    return WeeklyTrendsOut(
        week_start=week_start.isoformat(),
        daily=daily,
        averages=averages,
        macro_split=macro_split,
        streak=streak,
    )
