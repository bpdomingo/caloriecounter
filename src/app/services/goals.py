from sqlalchemy import update
from sqlalchemy.orm import Session

from src.app.db.models import GoalPlan
from src.app.schemas.models import GoalPlanIn


def get_active_goal(db: Session) -> GoalPlan | None:
    return db.query(GoalPlan).filter(GoalPlan.is_active.is_(True)).order_by(GoalPlan.created_at.desc()).first()


def set_active_goal(db: Session, goal_in: GoalPlanIn) -> GoalPlan:
    db.execute(update(GoalPlan).values(is_active=False))
    goal = GoalPlan(**goal_in.model_dump(), is_active=True)
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal
