from sqlalchemy.orm import Session

from src.app.db.models import UserProfile
from src.app.schemas.models import ProfileIn


def get_profile(db: Session) -> UserProfile | None:
    return db.query(UserProfile).first()


def upsert_profile(db: Session, profile_in: ProfileIn) -> UserProfile:
    existing = db.query(UserProfile).first()
    if existing:
        for field, value in profile_in.model_dump().items():
            setattr(existing, field, value)
        db.commit()
        db.refresh(existing)
        return existing
    profile = UserProfile(**profile_in.model_dump())
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile
