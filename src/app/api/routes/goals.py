from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.app.db.session import get_db
from src.app.schemas.models import GoalPlanIn, GoalPlanOut
from src.app.services.goals import get_active_goal, set_active_goal


router = APIRouter()


@router.get("/active", response_model=GoalPlanOut | None)
def fetch_active_goal(db: Session = Depends(get_db)):
    return get_active_goal(db)


@router.put("/active", response_model=GoalPlanOut)
def update_active_goal(goal_in: GoalPlanIn, db: Session = Depends(get_db)):
    return set_active_goal(db, goal_in)
