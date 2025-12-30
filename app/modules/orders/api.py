from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.modules.orders.schemas import CartItemCreate, OrderResponse
from app.modules.orders.service import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/cart")
def add_to_cart(payload: CartItemCreate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = OrderService(db)
    service.add_to_cart(user, payload.product_id, payload.quantity)
    return {"message": "Item added to cart"}

@router.post("/place", response_model=OrderResponse)
def place_order(user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = OrderService(db)
    return service.place_order(user)


    