from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.passwords import pwd_context
from app.schemas.users import UserCreate, UserPublic


router = APIRouter()


@router.post("", response_model=UserPublic, status_code=201)
def register_user(data: UserCreate, db: Session = Depends(get_db)):
    existing = db.scalars(select(User).where(User.email == str(data.email))).first()
    if existing is not None:
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(email=str(data.email), hashed_password=pwd_context.hash(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")
    db.refresh(user)
    return user