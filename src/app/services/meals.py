from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from fastapi import BackgroundTasks
from sqlalchemy.orm import Session, joinedload

from src.app.db.models import MealEntry, MealEstimate, MealRevision
from src.app.estimation.estimator import estimate_from_components, estimate_from_text
from src.app.estimation.worker import enqueue_estimation
from src.app.schemas.models import (
    MealCreateIn,
    MealDetailOut,
    MealEstimatePayload,
    MealLabel,
    MealListItem,
    MealRevisionIn,
    MealRevisionPayload,
    MealStatus,
    NutritionTotals,
)
from src.app.services.nutrition import sum_totals


def _day_bounds(day: date) -> tuple[datetime, datetime]:
    start = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    return start, end


def _title_for_meal(meal: MealEntry, estimate: MealEstimate | None) -> str:
    if meal.text:
        return meal.text[:60]
    if estimate and estimate.payload.get("components"):
        return estimate.payload["components"][0].get("food_name", "Meal")
    return "Meal"


def _effective_payload(meal: MealEntry) -> MealEstimatePayload | None:
    if meal.revisions:
        revision_payload = meal.revisions[0].payload
        totals = NutritionTotals(**revision_payload["totals"])
        return MealEstimatePayload(
            confidence=meal.estimate.confidence if meal.estimate else None,
            explanation="Edited by user.",
            components=revision_payload["components"],
            totals=totals,
        )
    if meal.estimate:
        return MealEstimatePayload(**meal.estimate.payload)
    return None


def create_meal(
    db: Session,
    meal_in: MealCreateIn,
    image_path: str | None,
    background_tasks: BackgroundTasks | None,
) -> MealEntry:
    meal = MealEntry(
        timestamp=meal_in.timestamp or datetime.now(timezone.utc),
        meal_label=meal_in.meal_label.value if meal_in.meal_label else None,
        text=meal_in.text,
        image_path=image_path,
        status=MealStatus.needs_estimate.value,
    )
    db.add(meal)
    db.commit()
    db.refresh(meal)

    if meal_in.components:
        try:
            payload = estimate_from_components(meal_in.components)
            _upsert_estimate(db, meal, payload)
        except Exception:
            meal.status = MealStatus.needs_estimate.value
            db.commit()
        return meal

    if meal_in.text and not image_path:
        try:
            payload = estimate_from_text(meal_in.text)
            _upsert_estimate(db, meal, payload)
        except Exception:
            meal.status = MealStatus.needs_estimate.value
            db.commit()
        return meal

    if image_path:
        meal.status = MealStatus.estimating.value
        db.commit()
        if background_tasks:
            background_tasks.add_task(enqueue_estimation, meal.id)
        else:
            enqueue_estimation(meal.id)
    return meal


def list_meals_for_date(db: Session, day: date) -> list[MealListItem]:
    start, end = _day_bounds(day)
    meals = (
        db.query(MealEntry)
        .options(joinedload(MealEntry.estimate), joinedload(MealEntry.revisions))
        .filter(MealEntry.timestamp >= start, MealEntry.timestamp < end)
        .order_by(MealEntry.timestamp.desc())
        .all()
    )
    items: list[MealListItem] = []
    for meal in meals:
        effective = _effective_payload(meal)
        items.append(
            MealListItem(
                id=meal.id,
                timestamp=meal.timestamp,
                status=MealStatus(meal.status),
                title=_title_for_meal(meal, meal.estimate),
                thumb_url=f"/uploads/{meal.image_path}" if meal.image_path else None,
                effective_totals=effective.totals if effective else None,
                confidence_tier=meal.estimate.confidence if meal.estimate else None,
            )
        )
    return items


def get_meal_detail(db: Session, meal_id: int) -> MealDetailOut | None:
    meal = (
        db.query(MealEntry)
        .options(joinedload(MealEntry.estimate), joinedload(MealEntry.revisions))
        .filter(MealEntry.id == meal_id)
        .first()
    )
    if not meal:
        return None
    estimate_payload = MealEstimatePayload(**meal.estimate.payload) if meal.estimate else None
    effective_payload = _effective_payload(meal)
    revisions = [
        {"id": revision.id, "created_at": revision.created_at, "payload": revision.payload}
        for revision in meal.revisions
    ]
    return MealDetailOut(
        id=meal.id,
        timestamp=meal.timestamp,
        status=MealStatus(meal.status),
        text=meal.text,
        meal_label=MealLabel(meal.meal_label) if meal.meal_label else None,
        image_url=f"/uploads/{meal.image_path}" if meal.image_path else None,
        estimate=estimate_payload,
        effective=effective_payload,
        revisions=revisions,
    )


def retry_estimate(db: Session, meal_id: int, background_tasks: BackgroundTasks | None) -> MealEntry | None:
    meal = db.get(MealEntry, meal_id)
    if not meal:
        return None
    meal.status = MealStatus.estimating.value
    db.commit()
    if background_tasks:
        background_tasks.add_task(enqueue_estimation, meal_id)
    else:
        enqueue_estimation(meal_id)
    return meal


def create_revision(db: Session, meal_id: int, revision_in: MealRevisionIn) -> MealRevision | None:
    meal = db.get(MealEntry, meal_id)
    if not meal:
        return None
    estimate_payload = estimate_from_components(revision_in.components)
    revision_payload = MealRevisionPayload(
        components=estimate_payload.components,
        totals=sum_totals(estimate_payload.components),
    )
    revision = MealRevision(meal_id=meal_id, payload=revision_payload.model_dump())
    db.add(revision)
    meal.status = MealStatus.edited.value
    db.commit()
    db.refresh(revision)
    return revision


def revert_to_estimate(db: Session, meal_id: int) -> MealRevision | None:
    meal = db.get(MealEntry, meal_id)
    if not meal or not meal.estimate:
        return None
    payload = meal.estimate.payload
    revision_payload = MealRevisionPayload(components=payload["components"], totals=payload["totals"])
    revision = MealRevision(meal_id=meal_id, payload=revision_payload.model_dump())
    db.add(revision)
    meal.status = MealStatus.edited.value
    db.commit()
    db.refresh(revision)
    return revision


def _upsert_estimate(db: Session, meal: MealEntry, payload: MealEstimatePayload) -> None:
    existing = db.query(MealEstimate).filter(MealEstimate.meal_id == meal.id).first()
    if existing:
        existing.payload = payload.model_dump()
        existing.confidence = payload.confidence
        existing.explanation = payload.explanation
    else:
        db.add(
            MealEstimate(
                meal_id=meal.id,
                payload=payload.model_dump(),
                confidence=payload.confidence,
                explanation=payload.explanation,
            )
        )
    meal.status = MealStatus.estimated.value
    db.commit()
