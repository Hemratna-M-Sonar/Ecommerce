from fastapi import HTTPException, status
from sqlalchemy.orm import Session 

from app.models.cart_item import CartItem
from app.models.order import Order 
from app.models.order_item import OrderItem
from app.modules.orders.repository import OrderRepository


class OrderService:
    def __init__(self, db: Session):
        self.db = db
        self.order_repo = OrderRepository(db)
    
    def add_to_cart(self, user, product_id: int, quantity: int):
        product = self.order_repo.get_product(product_id)
        if not product or not product.is_active:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not available")
        
        if product.stock < quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient stock")
    
        cart = self.order_repo.get_or_create_cart(user.id)

        for item in cart.items:
            if item.product_id == product_id:
                item.quantity += quantity
                self.db.commit()
                return cart 
        
        cart_item = CartItem(cart_id = cart.id, product_id = product_id, quantity = quantity)

        self.db.add(cart_item)
        self.db.commit()
        return cart

    def place_order(self, user):
        cart = self.order_repo.get_or_create_cart(user.id)    

        if not cart.items:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cart is empty")
        
        total = 0
        order_items = []

        for item in cart.items:
            product = item.product

            if product.stock < item.quantity:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Insufficient stock for {product.name}")

            product.stock -= item.quantity
            total += product.price * item.quantity

            order_items.append(OrderItem(product_id = product.id, quantity = item.quantity, price = product.price))
        
        order = Order(user_id = user.id, total_amount = total, items = order_items)

        self.order_repo.create_order(order)
        self.order_repo.clear_cart(cart)

        return order 
    
    