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
    
    def get_cart(self, user):
        cart = self.order_repo.get_or_create_cart(user.id)
        total = sum(item.product.price * item.quantity for item in cart.items)
        return {"id": cart.id, "items": cart.items, "total": total}
    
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
                self.db.refresh(cart)
                total = sum(i.product.price * i.quantity for i in cart.items)
                return {"id": cart.id, "items": cart.items, "total": total}
        
        cart_item = CartItem(cart_id = cart.id, product_id = product_id, quantity = quantity)

        self.db.add(cart_item)
        self.db.commit()
        self.db.refresh(cart)
        total = sum(item.product.price * item.quantity for item in cart.items)
        return {"id": cart.id, "items": cart.items, "total": total}

    def update_cart_item(self, user, item_id: int, quantity: int):
        if quantity <= 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quantity must be greater than 0")
        
        cart_item = self.order_repo.get_cart_item(item_id, user.id)
        if not cart_item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found")
        
        product = cart_item.product
        if product.stock < quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient stock")
        
        cart_item.quantity = quantity
        self.db.commit()
        self.db.refresh(cart_item.cart)
        
        cart = cart_item.cart
        total = sum(item.product.price * item.quantity for item in cart.items)
        return {"id": cart.id, "items": cart.items, "total": total}
    
    def remove_from_cart(self, user, item_id: int):
        cart_item = self.order_repo.get_cart_item(item_id, user.id)
        if not cart_item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found")
        
        cart = cart_item.cart
        self.db.delete(cart_item)
        self.db.commit()
        self.db.refresh(cart)
        
        total = sum(item.product.price * item.quantity for item in cart.items)
        return {"id": cart.id, "items": cart.items, "total": total}
    
    def clear_cart(self, user):
        cart = self.order_repo.get_or_create_cart(user.id)
        self.order_repo.clear_cart(cart)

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
        self.db.refresh(order)

        return order
    
    def list_user_orders(self, user):
        return self.order_repo.get_user_orders(user.id)
    
    def get_order(self, user, order_id: int):
        order = self.order_repo.get_order(order_id, user.id)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        return order
    
    def cancel_order(self, user, order_id: int):
        order = self.order_repo.get_order(order_id, user.id)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        
        if order.status in ["CANCELLED", "DELIVERED"]:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Cannot cancel order with status {order.status}")
        
        # Restore stock
        for item in order.items:
            product = item.product
            product.stock += item.quantity
        
        order.status = "CANCELLED"
        self.db.commit()
    
    def list_all_orders(self, skip: int, limit: int):
        return self.order_repo.get_all_orders(skip, limit)
    
    def update_order_status(self, order_id: int, status: str):
        valid_statuses = ["PLACED", "CONFIRMED", "PROCESSING", "SHIPPED", "DELIVERED", "CANCELLED"]
        if status not in valid_statuses:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid status. Must be one of: {valid_statuses}")
        
        order = self.order_repo.get_order(order_id, None)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        
        return self.order_repo.update_order_status(order_id, status) 
    
    