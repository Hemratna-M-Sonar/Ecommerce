from sqlalchemy.orm import Session

from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.order import Order 
from app.models.order_item import OrderItem
from app.models.product import Product

class OrderRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_or_create_cart(self, user_id: int):
        cart = self.db.query(Cart).filter(Cart.user_id == user_id).first()
        if not cart:
            cart = Cart(user_id = user_id)
            self.db.add(cart)
            self.db.commit()
            self.db.refresh(cart)
        return cart 
    
    def get_product(self, product_id: int):
        return self.db.query(Product).filter(Product.id == product_id).first()
    
    def clear_cart(self, cart: Cart):
        cart.items.clear()
        self.db.commit()

    def create_order(self, order: Order):
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        return order
    
    def get_cart_item(self, item_id: int, user_id: int):
        return (
            self.db.query(CartItem)
            .join(Cart)
            .filter(CartItem.id == item_id, Cart.user_id == user_id)
            .first()
        )
    
    def get_user_orders(self, user_id: int):
        return self.db.query(Order).filter(Order.user_id == user_id).order_by(Order.created_at.desc()).all()
    
    def get_order(self, order_id: int, user_id: int | None = None):
        query = self.db.query(Order).filter(Order.id == order_id)
        if user_id:
            query = query.filter(Order.user_id == user_id)
        return query.first()
    
    def get_all_orders(self, skip: int = 0, limit: int = 100):
        return self.db.query(Order).offset(skip).limit(limit).order_by(Order.created_at.desc()).all()
    
    def update_order_status(self, order_id: int, status: str):
        order = self.db.query(Order).filter(Order.id == order_id).first()
        if order:
            order.status = status
            self.db.commit()
            self.db.refresh(order)
        return order 
    
    
    