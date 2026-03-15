from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MealStatus(str, Enum):
    needs_estimate = "needs_estimate"
    estimating = "estimating"
    estimated = "estimated"
    edited = "edited"


class MealLabel(str, Enum):
    breakfast = "breakfast"
    lunch = "lunch"
    dinner = "dinner"
    snack = "snack"


class NutritionTotals(BaseModel):
    calories: float
    protein: float
    carbs: float
    fat: float


class MealComponent(BaseModel):
    component_id: str | None = None
    food_name: str
    quantity: float
    unit: str
    confidence: float | None = None
    group_label: str | None = None
    possible_matches: list[str] | None = None
    visual_qualifiers: list[str] | None = None
    estimated_grams: float | None = None
    calories: float | None = None
    protein: float | None = None
    carbs: float | None = None
    fat: float | None = None
    usda_fdc_id: str | None = None


class MealEstimatePayload(BaseModel):
    confidence: str | None = None
    explanation: str | None = None
    components: list[MealComponent]
    totals: NutritionTotals


class MealRevisionPayload(BaseModel):
    components: list[MealComponent]
    totals: NutritionTotals


class ProfileIn(BaseModel):
    name: str | None = None
    age: int | None = None
    activity_level: str | None = None


class ProfileOut(ORMModel, ProfileIn):
    id: int
    created_at: datetime
    updated_at: datetime


class GoalPlanIn(BaseModel):
    calories_target: float
    protein_target_g: float
    carbs_target_g: float
    fat_target_g: float


class GoalPlanOut(ORMModel, GoalPlanIn):
    id: int
    is_active: bool
    created_at: datetime


class MealCreateIn(BaseModel):
    text: str | None = None
    timestamp: datetime | None = None
    meal_label: MealLabel | None = None
    components: list[MealComponent] | None = None


class MealListItem(ORMModel):
    id: int
    timestamp: datetime
    status: MealStatus
    title: str
    thumb_url: str | None = None
    effective_totals: NutritionTotals | None = None
    confidence_tier: str | None = None


class MealDetailOut(ORMModel):
    id: int
    timestamp: datetime
    status: MealStatus
    text: str | None = None
    meal_label: MealLabel | None = None
    image_url: str | None = None
    estimate: MealEstimatePayload | None = None
    effective: MealEstimatePayload | None = None
    revisions: list[dict[str, Any]] = Field(default_factory=list)


class MealRevisionIn(BaseModel):
    components: list[MealComponent]


class DailyTotalsOut(BaseModel):
    date: str
    totals: NutritionTotals
    targets: NutritionTotals | None = None
    remaining: NutritionTotals | None = None


class WeeklyTrendsOut(BaseModel):
    week_start: str
    daily: list[dict[str, Any]]
    averages: NutritionTotals
    macro_split: dict[str, float]
    streak: int
