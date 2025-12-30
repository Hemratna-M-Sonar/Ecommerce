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
    
    
    