from src.app.schemas.models import MealComponent, NutritionTotals


def sum_totals(components: list[MealComponent]) -> NutritionTotals:
    calories = sum(component.calories or 0 for component in components)
    protein = sum(component.protein or 0 for component in components)
    carbs = sum(component.carbs or 0 for component in components)
    fat = sum(component.fat or 0 for component in components)
    return NutritionTotals(calories=calories, protein=protein, carbs=carbs, fat=fat)


def macro_split_from_totals(totals: NutritionTotals) -> dict[str, float]:
    protein_cal = totals.protein * 4
    carbs_cal = totals.carbs * 4
    fat_cal = totals.fat * 9
    total_cal = protein_cal + carbs_cal + fat_cal
    if total_cal == 0:
        return {"protein": 0.0, "carbs": 0.0, "fat": 0.0}
    return {
        "protein": protein_cal / total_cal,
        "carbs": carbs_cal / total_cal,
        "fat": fat_cal / total_cal,
    }
