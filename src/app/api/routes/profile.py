from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.app.db.session import get_db
from src.app.schemas.models import ProfileIn, ProfileOut
from src.app.services.profile import get_profile, upsert_profile


router = APIRouter()


@router.get("/", response_model=ProfileOut | None)
def fetch_profile(db: Session = Depends(get_db)):
    return get_profile(db)


@router.put("/", response_model=ProfileOut)
def update_profile(profile_in: ProfileIn, db: Session = Depends(get_db)):
    return upsert_profile(db, profile_in)
