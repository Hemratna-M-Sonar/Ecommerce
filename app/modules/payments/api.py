from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, require_admin
from app.db.session import get_db
from app.models.user import User
from app.modules.payments.schemas import PaymentCreate, PaymentUpdate, PaymentResponse
from app.modules.payments.service import PaymentService
from app.models.payment import PaymentStatus

router = APIRouter(prefix="/payments", tags=["Payments"])

@router.post("/", response_model=PaymentResponse)
def create_payment(
    payload: PaymentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = PaymentService(db)
    # Users can only create payments for their own orders
    return service.create_payment(
        payload.order_id,
        payload.payment_method,
        payload.transaction_id,
        current_user.id
    )

@router.post("/process/{order_id}", response_model=PaymentResponse)
def process_payment(
    order_id: int,
    payment_method: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = PaymentService(db)
    from app.models.payment import PaymentMethod
    try:
        method = PaymentMethod(payment_method)
    except ValueError:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid payment method")
    
    return service.process_payment(order_id, method)

@router.get("/order/{order_id}", response_model=PaymentResponse)
def get_payment_by_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = PaymentService(db)
    # Verify order ownership
    order = service.order_repo.get_order(order_id, current_user.id)
    if not order:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return service.get_payment_by_order(order_id)

@router.patch("/{payment_id}", response_model=PaymentResponse)
def update_payment_status(
    payment_id: int,
    payload: PaymentUpdate,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    service = PaymentService(db)
    return service.update_payment_status(
        payment_id,
        payload.status,
        payload.payment_gateway_response
    )
