from sqlalchemy.orm import Session

from app.models.payment import Payment

class PaymentRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, payment: Payment):
        self.db.add(payment)
        self.db.commit()
        self.db.refresh(payment)
        return payment
    
    def get_by_id(self, payment_id: int):
        return self.db.query(Payment).filter(Payment.id == payment_id).first()
    
    def get_by_order_id(self, order_id: int):
        return self.db.query(Payment).filter(Payment.order_id == order_id).first()
    
    def get_by_transaction_id(self, transaction_id: str):
        return self.db.query(Payment).filter(Payment.transaction_id == transaction_id).first()
    
    def update(self, payment: Payment):
        self.db.commit()
        self.db.refresh(payment)
        return payment
