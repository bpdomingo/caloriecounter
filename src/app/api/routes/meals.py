import json
import os
from datetime import date, datetime
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from src.app.core.config import settings
from src.app.db.session import get_db
from src.app.schemas.models import MealCreateIn, MealDetailOut, MealLabel, MealListItem, MealRevisionIn
from src.app.services.meals import (
    create_meal,
    create_revision,
    get_meal_detail,
    list_meals_for_date,
    retry_estimate,
    revert_to_estimate,
)


router = APIRouter()


def _parse_date(date_str: str | None) -> date:
    if not date_str:
        return date.today()
    return date.fromisoformat(date_str)


def _parse_timestamp(timestamp_str: str | None) -> datetime | None:
    if not timestamp_str:
        return None
    parsed = datetime.fromisoformat(timestamp_str)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=datetime.now().astimezone().tzinfo)
    return parsed


def _parse_components(components_json: str | None) -> list[dict[str, Any]] | None:
    if not components_json:
        return None
    return json.loads(components_json)


@router.get("/", response_model=list[MealListItem])
def list_meals(date: str | None = None, db: Session = Depends(get_db)):
    day = _parse_date(date)
    return list_meals_for_date(db, day)


@router.post("/", response_model=MealDetailOut)
def create_meal_entry(
    background_tasks: BackgroundTasks,
    image: UploadFile | None = File(default=None),
    text: str | None = Form(default=None),
    timestamp: str | None = Form(default=None),
    meal_label: str | None = Form(default=None),
    components: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    image_path = None
    if image:
        os.makedirs(settings.uploads_dir, exist_ok=True)
        extension = os.path.splitext(image.filename or "")[1]
        filename = f"{uuid4().hex}{extension}"
        file_path = os.path.join(settings.uploads_dir, filename)
        with open(file_path, "wb") as file_handle:
            file_handle.write(image.file.read())
        image_path = filename

    try:
        components_payload = _parse_components(components)
    except json.JSONDecodeError as error:
        raise HTTPException(status_code=400, detail=f"Invalid components JSON: {error}") from error
    meal_label_enum = MealLabel(meal_label) if meal_label else None
    meal_in = MealCreateIn(
        text=text,
        timestamp=_parse_timestamp(timestamp),
        meal_label=meal_label_enum,
        components=components_payload,
    )
    meal = create_meal(db, meal_in, image_path, background_tasks)
    detail = get_meal_detail(db, meal.id)
    if not detail:
        raise HTTPException(status_code=404, detail="Meal not found")
    return detail


@router.get("/{meal_id}", response_model=MealDetailOut)
def fetch_meal(meal_id: int, db: Session = Depends(get_db)):
    detail = get_meal_detail(db, meal_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Meal not found")
    return detail


@router.post("/{meal_id}/retry-estimate", response_model=MealDetailOut)
def retry_meal_estimate(meal_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    meal = retry_estimate(db, meal_id, background_tasks)
    if not meal:
        raise HTTPException(status_code=404, detail="Meal not found")
    detail = get_meal_detail(db, meal.id)
    if not detail:
        raise HTTPException(status_code=404, detail="Meal not found")
    return detail


@router.post("/{meal_id}/revisions", response_model=MealDetailOut)
def add_revision(meal_id: int, revision_in: MealRevisionIn, db: Session = Depends(get_db)):
    revision = create_revision(db, meal_id, revision_in)
    if not revision:
        raise HTTPException(status_code=404, detail="Meal not found")
    detail = get_meal_detail(db, meal_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Meal not found")
    return detail


@router.post("/{meal_id}/revert", response_model=MealDetailOut)
def revert_revision(meal_id: int, db: Session = Depends(get_db)):
    revision = revert_to_estimate(db, meal_id)
    if not revision:
        raise HTTPException(status_code=404, detail="Meal or estimate not found")
    detail = get_meal_detail(db, meal_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Meal not found")
    return detail
