from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
import uuid

from app.models.payment import Payment, PaymentStatus, PaymentMethod
from app.modules.payments.repository import PaymentRepository
from app.modules.orders.repository import OrderRepository

class PaymentService:
    def __init__(self, db: Session):
        self.db = db
        self.payment_repo = PaymentRepository(db)
        self.order_repo = OrderRepository(db)
    
    def create_payment(self, order_id: int, payment_method: PaymentMethod, transaction_id: str | None = None, user_id: int | None = None):
        # Check if order exists
        order = self.order_repo.get_order(order_id, user_id)  # Check ownership if user_id provided
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        
        # Check if payment already exists
        existing_payment = self.payment_repo.get_by_order_id(order_id)
        if existing_payment:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Payment already exists for this order")
        
        # Generate transaction ID if not provided
        if not transaction_id:
            transaction_id = f"TXN_{uuid.uuid4().hex[:16].upper()}"
        
        payment = Payment(
            order_id=order_id,
            amount=order.total_amount,
            payment_method=payment_method,
            transaction_id=transaction_id,
            status=PaymentStatus.PENDING
        )
        
        return self.payment_repo.create(payment)
    
    def update_payment_status(self, payment_id: int, new_status: PaymentStatus, gateway_response: str | None = None):
        payment = self.payment_repo.get_by_id(payment_id)
        if not payment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
        
        payment.status = new_status
        if gateway_response:
            payment.payment_gateway_response = gateway_response
        
        if new_status == PaymentStatus.COMPLETED and not payment.paid_at:
            payment.paid_at = datetime.utcnow()
            # Update order status to confirmed
            order = self.order_repo.get_order(payment.order_id, None)
            if order:
                order.status = "CONFIRMED"
        
        return self.payment_repo.update(payment)
    
    def get_payment_by_order(self, order_id: int):
        payment = self.payment_repo.get_by_order_id(order_id)
        if not payment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
        return payment
    
    def process_payment(self, order_id: int, payment_method: PaymentMethod):
        """
        Simulate payment processing. In production, this would integrate with payment gateways.
        """
        # Check if payment exists, create if not
        payment = self.payment_repo.get_by_order_id(order_id)
        if not payment:
            payment = self.create_payment(order_id, payment_method)
        
        # Simulate payment processing
        # In production, this would call payment gateway API
        payment.status = PaymentStatus.PROCESSING
        self.db.commit()
        self.db.refresh(payment)
        
        # Simulate success (in production, this would be based on gateway response)
        # For demo purposes, we'll auto-complete after processing
        # In real scenario, you'd use webhooks or polling
        
        return payment
