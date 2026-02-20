from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, require_admin
from app.db.session import get_db
from app.modules.orders.schemas import (
    CartItemCreate, 
    CartItemUpdate,
    CartResponse, 
    OrderResponse
)
from app.modules.orders.service import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])

# Cart endpoints
@router.get("/cart", response_model=CartResponse)
def get_cart(user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = OrderService(db)
    return service.get_cart(user)

@router.post("/cart", response_model=CartResponse)
def add_to_cart(payload: CartItemCreate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = OrderService(db)
    return service.add_to_cart(user, payload.product_id, payload.quantity)

@router.put("/cart/{item_id}", response_model=CartResponse)
def update_cart_item(item_id: int, payload: CartItemUpdate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = OrderService(db)
    return service.update_cart_item(user, item_id, payload.quantity)

@router.delete("/cart/{item_id}", response_model=CartResponse)
def remove_from_cart(item_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = OrderService(db)
    return service.remove_from_cart(user, item_id)

@router.delete("/cart", response_model=dict)
def clear_cart(user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = OrderService(db)
    service.clear_cart(user)
    return {"message": "Cart cleared"}

# Order endpoints
@router.post("/place", response_model=OrderResponse)
def place_order(user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = OrderService(db)
    return service.place_order(user)

@router.get("/", response_model=list[OrderResponse])
def list_orders(user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = OrderService(db)
    return service.list_user_orders(user)

@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = OrderService(db)
    return service.get_order(user, order_id)

@router.patch("/{order_id}/cancel")
def cancel_order(order_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = OrderService(db)
    service.cancel_order(user, order_id)
    return {"message": "Order cancelled"}

# Admin routes
@router.get("/admin/all", response_model=list[OrderResponse])
def list_all_orders(
    skip: int = 0,
    limit: int = 100,
    admin=Depends(require_admin),
    db: Session = Depends(get_db)
):
    service = OrderService(db)
    return service.list_all_orders(skip, limit)

@router.patch("/admin/{order_id}/status")
def update_order_status(
    order_id: int,
    status: str,
    admin=Depends(require_admin),
    db: Session = Depends(get_db)
):
    service = OrderService(db)
    return service.update_order_status(order_id, status)


    