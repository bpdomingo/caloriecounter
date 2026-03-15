from datetime import datetime
import logging

from sqlalchemy.orm import Session

from src.app.db.models import MealEntry, MealEstimate
from src.app.db.session import SessionLocal
from src.app.estimation.estimator import estimate_from_image, estimate_from_text

logger = logging.getLogger(__name__)


def enqueue_estimation(meal_id: int) -> None:
    run_estimation(meal_id)


def run_estimation(meal_id: int) -> None:
    logger.info("Meal estimation starting for meal_id=%s", meal_id)
    db: Session = SessionLocal()
    try:
        meal = db.get(MealEntry, meal_id)
        if not meal:
            return
        if meal.image_path:
            payload = estimate_from_image(meal.image_path, meal.text)
        elif meal.text:
            payload = estimate_from_text(meal.text)
        else:
            meal.status = "needs_estimate"
            db.commit()
            return
        existing = db.query(MealEstimate).filter(MealEstimate.meal_id == meal_id).first()
        if existing:
            existing.payload = payload.model_dump()
            existing.confidence = payload.confidence
            existing.explanation = payload.explanation
            existing.updated_at = datetime.utcnow()
        else:
            db.add(
                MealEstimate(
                    meal_id=meal_id,
                    payload=payload.model_dump(),
                    confidence=payload.confidence,
                    explanation=payload.explanation,
                )
            )
        meal.status = "estimated"
        db.commit()
        logger.info("Meal estimation completed for meal_id=%s | components=%d", meal_id, len(payload.components))
    except Exception as exc:
        logger.exception("Meal estimation failed for meal_id=%s", meal_id, exc_info=exc)
        db.rollback()
        meal = db.get(MealEntry, meal_id)
        if meal:
            meal.status = "needs_estimate"
            db.commit()
    finally:
        db.close()
