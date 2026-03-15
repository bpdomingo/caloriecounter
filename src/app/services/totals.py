from datetime import date

from sqlalchemy.orm import Session

from src.app.schemas.models import DailyTotalsOut, NutritionTotals
from src.app.services.goals import get_active_goal
from src.app.services.meals import list_meals_for_date


def get_daily_totals(db: Session, day: date) -> DailyTotalsOut:
    meals = list_meals_for_date(db, day)
    totals = NutritionTotals(calories=0, protein=0, carbs=0, fat=0)
    for meal in meals:
        if not meal.effective_totals:
            continue
        totals.calories += meal.effective_totals.calories
        totals.protein += meal.effective_totals.protein
        totals.carbs += meal.effective_totals.carbs
        totals.fat += meal.effective_totals.fat
    active_goal = get_active_goal(db)
    targets = None
    remaining = None
    if active_goal:
        targets = NutritionTotals(
            calories=active_goal.calories_target,
            protein=active_goal.protein_target_g,
            carbs=active_goal.carbs_target_g,
            fat=active_goal.fat_target_g,
        )
        remaining = NutritionTotals(
            calories=targets.calories - totals.calories,
            protein=targets.protein - totals.protein,
            carbs=targets.carbs - totals.carbs,
            fat=targets.fat - totals.fat,
        )
    return DailyTotalsOut(date=day.isoformat(), totals=totals, targets=targets, remaining=remaining)
