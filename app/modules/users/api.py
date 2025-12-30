from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.modules.users.schemas import UserUpdate, AddressCreate, AddressResponse
from app.modules.users.service import UserService

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/me")
def get_my_profile(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "name": current_user.name, 
        "created_at": current_user.created_at
    }

@router.put("/me")
def update_profile(payload: UserUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = UserService(db)
    user = service.update_profile(current_user, payload.name)
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
    }


@router.post("/addresses", response_model= list[AddressResponse])
def list_addresses(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = UserService(db)
    return service.list_address(current_user)

@router.delete("/addresses/{address_id}")
def delete_address(address_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = UserService(db)
    service.delete_address(current_user, address_id)
    return {"message": "Address deleted"}



