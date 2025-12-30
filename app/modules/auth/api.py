from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.auth.schemas import UserCreate, UserLogin, Token
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register")
def register_user(payload: UserCreate, db: Session = Depends(get_db)):
    
    service = AuthService(db)
    user = service.register_user(
        email=payload.email,
        password=payload.password,
        name=payload.name
    )

    return {
        "id": user.id,
        "email": user.email,
        "name": user.name
    }

@router.post("/login", response_model=Token)
def login_user(payload: UserLogin, db: Session = Depends(get_db)):
    
    service = AuthService(db)
    token = service.autheticate_user(email=payload.email, password=payload.password)

    return {"access_token": token}


