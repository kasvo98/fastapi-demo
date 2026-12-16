from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.passwords import pwd_context
from app.schemas.auth import LoginRequest, TokenResponse
from app.settings import Settings, get_settings
from app.tokens import create_access_token


router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db), settings: Settings = Depends(get_settings)):
    user = db.scalars(select(User).where(User.email == str(data.email))).first()
    if user is None or not pwd_context.verify(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password",
                            headers={"WWW-Authenticate": "Bearer"})
    return {"access_token": create_access_token(user.token_subject, settings.secret_key), "token_type": "bearer"}