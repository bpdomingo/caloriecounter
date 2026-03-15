from fastapi import APIRouter

from src.app.api.routes.goals import router as goals_router
from src.app.api.routes.health import router as health_router
from src.app.api.routes.meals import router as meals_router
from src.app.api.routes.profile import router as profile_router
from src.app.api.routes.totals import router as totals_router
from src.app.api.routes.trends import router as trends_router
from src.app.api.routes.workouts import router as workouts_router


api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(profile_router, prefix="/profile", tags=["profile"])
api_router.include_router(goals_router, prefix="/goals", tags=["goals"])
api_router.include_router(meals_router, prefix="/meals", tags=["meals"])
api_router.include_router(workouts_router, prefix="/workouts", tags=["workouts"])
api_router.include_router(totals_router, prefix="/totals", tags=["totals"])
api_router.include_router(trends_router, prefix="/trends", tags=["trends"])
