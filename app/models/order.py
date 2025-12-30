from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.sql import func 
from sqlalchemy.orm import relationship

from app.db.base import Base

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    total_amount = Column(Float, nullable=False)
    status = Column(String(50), default="PLACED")

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    items = relationship("OrderItem", cascade="all, delete-orphan", back_populates="order")



