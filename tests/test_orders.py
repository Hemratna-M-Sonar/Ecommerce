import pytest
from fastapi import status
from sqlalchemy.orm import Session

from app.modules.orders.service import OrderService
from app.modules.orders.repository import OrderRepository
from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.order import Order


class TestOrderRepository:
    """Tests for OrderRepository."""
    
    def test_get_or_create_cart_new(self, db: Session, test_user):
        """Test getting or creating cart when it doesn't exist."""
        repo = OrderRepository(db)
        cart = repo.get_or_create_cart(test_user.id)
        assert cart.id is not None
        assert cart.user_id == test_user.id
    
    def test_get_or_create_cart_existing(self, db: Session, test_cart):
        """Test getting existing cart."""
        repo = OrderRepository(db)
        cart = repo.get_or_create_cart(test_cart.user_id)
        assert cart.id == test_cart.id
    
    def test_get_product(self, db: Session, test_product):
        """Test getting a product."""
        repo = OrderRepository(db)
        product = repo.get_product(test_product.id)
        assert product.id == test_product.id
    
    def test_clear_cart(self, db: Session, test_cart, test_product):
        """Test clearing cart items."""
        repo = OrderRepository(db)
        # Add item to cart
        cart_item = CartItem(
            cart_id=test_cart.id,
            product_id=test_product.id,
            quantity=2
        )
        db.add(cart_item)
        db.commit()
        
        repo.clear_cart(test_cart)
        db.refresh(test_cart)
        assert len(test_cart.items) == 0
    
    def test_create_order(self, db: Session, test_user, test_product):
        """Test creating an order."""
        repo = OrderRepository(db)
        from app.models.order_item import OrderItem
        
        order = Order(
            user_id=test_user.id,
            total_amount=99.99,
            status="PLACED"
        )
        order.items.append(OrderItem(
            product_id=test_product.id,
            quantity=1,
            price=99.99
        ))
        
        created = repo.create_order(order)
        assert created.id is not None
        assert created.total_amount == 99.99
    
    def test_get_cart_item(self, db: Session, test_cart, test_product):
        """Test getting cart item."""
        repo = OrderRepository(db)
        cart_item = CartItem(
            cart_id=test_cart.id,
            product_id=test_product.id,
            quantity=1
        )
        db.add(cart_item)
        db.commit()
        
        item = repo.get_cart_item(cart_item.id, test_cart.user_id)
        assert item.id == cart_item.id
    
    def test_get_user_orders(self, db: Session, test_order):
        """Test getting user orders."""
        repo = OrderRepository(db)
        orders = repo.get_user_orders(test_order.user_id)
        assert len(orders) == 1
        assert orders[0].id == test_order.id
    
    def test_get_order(self, db: Session, test_order):
        """Test getting order by ID."""
        repo = OrderRepository(db)
        order = repo.get_order(test_order.id, test_order.user_id)
        assert order.id == test_order.id
    
    def test_get_all_orders(self, db: Session, test_order):
        """Test getting all orders."""
        repo = OrderRepository(db)
        orders = repo.get_all_orders(skip=0, limit=10)
        assert len(orders) == 1
    
    def test_update_order_status(self, db: Session, test_order):
        """Test updating order status."""
        repo = OrderRepository(db)
        updated = repo.update_order_status(test_order.id, "CONFIRMED")
        assert updated.status == "CONFIRMED"


class TestOrderService:
    """Tests for OrderService."""
    
    def test_get_cart(self, db: Session, test_user, test_cart, test_product):
        """Test getting cart."""
        service = OrderService(db)
        # Add item to cart
        cart_item = CartItem(
            cart_id=test_cart.id,
            product_id=test_product.id,
            quantity=2
        )
        db.add(cart_item)
        db.commit()
        
        cart = service.get_cart(test_user)
        assert cart["id"] == test_cart.id
        assert len(cart["items"]) == 1
        assert cart["total"] == test_product.price * 2
    
    def test_add_to_cart(self, db: Session, test_user, test_product):
        """Test adding item to cart."""
        service = OrderService(db)
        cart = service.add_to_cart(test_user, test_product.id, 2)
        assert cart["id"] is not None
        assert len(cart["items"]) == 1
        assert cart["items"][0].quantity == 2
    
    def test_add_to_cart_existing_item(self, db: Session, test_user, test_cart, test_product):
        """Test adding to cart when item already exists."""
        service = OrderService(db)
        # Add initial item
        cart_item = CartItem(
            cart_id=test_cart.id,
            product_id=test_product.id,
            quantity=1
        )
        db.add(cart_item)
        db.commit()
        
        # Add more of same product
        cart = service.add_to_cart(test_user, test_product.id, 2)
        assert cart["items"][0].quantity == 3
    
    def test_add_to_cart_insufficient_stock(self, db: Session, test_user, test_product):
        """Test adding to cart with insufficient stock."""
        service = OrderService(db)
        test_product.stock = 5
        db.commit()
        
        with pytest.raises(Exception) as exc_info:
            service.add_to_cart(test_user, test_product.id, 10)
        assert "insufficient stock" in str(exc_info.value).lower()
    
    def test_add_to_cart_inactive_product(self, db: Session, test_user, test_product):
        """Test adding inactive product to cart."""
        service = OrderService(db)
        test_product.is_active = False
        db.commit()
        
        with pytest.raises(Exception) as exc_info:
            service.add_to_cart(test_user, test_product.id, 1)
        assert "not available" in str(exc_info.value).lower()
    
    def test_update_cart_item(self, db: Session, test_user, test_cart, test_product):
        """Test updating cart item."""
        service = OrderService(db)
        cart_item = CartItem(
            cart_id=test_cart.id,
            product_id=test_product.id,
            quantity=1
        )
        db.add(cart_item)
        db.commit()
        
        cart = service.update_cart_item(test_user, cart_item.id, 3)
        assert cart["items"][0].quantity == 3
    
    def test_update_cart_item_invalid_quantity(self, db: Session, test_user, test_cart, test_product):
        """Test updating cart item with invalid quantity."""
        service = OrderService(db)
        cart_item = CartItem(
            cart_id=test_cart.id,
            product_id=test_product.id,
            quantity=1
        )
        db.add(cart_item)
        db.commit()
        
        with pytest.raises(Exception) as exc_info:
            service.update_cart_item(test_user, cart_item.id, 0)
        assert "greater than 0" in str(exc_info.value).lower()
    
    def test_remove_from_cart(self, db: Session, test_user, test_cart, test_product):
        """Test removing item from cart."""
        service = OrderService(db)
        cart_item = CartItem(
            cart_id=test_cart.id,
            product_id=test_product.id,
            quantity=1
        )
        db.add(cart_item)
        db.commit()
        
        cart = service.remove_from_cart(test_user, cart_item.id)
        assert len(cart["items"]) == 0
    
    def test_clear_cart(self, db: Session, test_user, test_cart, test_product):
        """Test clearing cart."""
        service = OrderService(db)
        cart_item = CartItem(
            cart_id=test_cart.id,
            product_id=test_product.id,
            quantity=1
        )
        db.add(cart_item)
        db.commit()
        
        service.clear_cart(test_user)
        db.refresh(test_cart)
        assert len(test_cart.items) == 0
    
    def test_place_order(self, db: Session, test_user, test_cart, test_product):
        """Test placing an order."""
        service = OrderService(db)
        # Add item to cart
        cart_item = CartItem(
            cart_id=test_cart.id,
            product_id=test_product.id,
            quantity=2
        )
        db.add(cart_item)
        db.commit()
        
        initial_stock = test_product.stock
        order = service.place_order(test_user)
        
        assert order.id is not None
        assert order.total_amount == test_product.price * 2
        assert order.status == "PLACED"
        assert len(order.items) == 1
        
        # Verify stock decreased
        db.refresh(test_product)
        assert test_product.stock == initial_stock - 2
        
        # Verify cart cleared
        db.refresh(test_cart)
        assert len(test_cart.items) == 0
    
    def test_place_order_empty_cart(self, db: Session, test_user):
        """Test placing order with empty cart."""
        service = OrderService(db)
        with pytest.raises(Exception) as exc_info:
            service.place_order(test_user)
        assert "empty" in str(exc_info.value).lower()
    
    def test_cancel_order(self, db: Session, test_order, test_product):
        """Test cancelling an order."""
        service = OrderService(db)
        initial_stock = test_product.stock
        
        # Get user
        from app.models.user import User
        user = db.query(User).filter(User.id == test_order.user_id).first()
        
        service.cancel_order(user, test_order.id)
        
        db.refresh(test_order)
        assert test_order.status == "CANCELLED"
        
        # Verify stock restored
        db.refresh(test_product)
        assert test_product.stock == initial_stock + test_order.items[0].quantity
    
    def test_cancel_order_already_cancelled(self, db: Session, test_order):
        """Test cancelling already cancelled order."""
        service = OrderService(db)
        test_order.status = "CANCELLED"
        db.commit()
        
        from app.models.user import User
        user = db.query(User).filter(User.id == test_order.user_id).first()
        
        with pytest.raises(Exception) as exc_info:
            service.cancel_order(user, test_order.id)
        assert "cannot cancel" in str(exc_info.value).lower()
    
    def test_list_user_orders(self, db: Session, test_order):
        """Test listing user orders."""
        service = OrderService(db)
        from app.models.user import User
        user = db.query(User).filter(User.id == test_order.user_id).first()
        
        orders = service.list_user_orders(user)
        assert len(orders) == 1
        assert orders[0].id == test_order.id
    
    def test_get_order(self, db: Session, test_order):
        """Test getting an order."""
        service = OrderService(db)
        from app.models.user import User
        user = db.query(User).filter(User.id == test_order.user_id).first()
        
        order = service.get_order(user, test_order.id)
        assert order.id == test_order.id
    
    def test_update_order_status(self, db: Session, test_order):
        """Test updating order status."""
        service = OrderService(db)
        updated = service.update_order_status(test_order.id, "CONFIRMED")
        assert updated.status == "CONFIRMED"
    
    def test_update_order_status_invalid(self, db: Session, test_order):
        """Test updating order status with invalid status."""
        service = OrderService(db)
        with pytest.raises(Exception) as exc_info:
            service.update_order_status(test_order.id, "INVALID_STATUS")
        assert "invalid status" in str(exc_info.value).lower()


class TestOrdersAPI:
    """Tests for Orders API endpoints."""
    
    def test_get_cart(self, client, auth_headers, db, test_cart, test_product):
        """Test getting cart."""
        # Add item to cart
        from app.models.cart_item import CartItem
        cart_item = CartItem(
            cart_id=test_cart.id,
            product_id=test_product.id,
            quantity=1
        )
        db.add(cart_item)
        db.commit()
        
        response = client.get("/api/v1/orders/cart", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "id" in data
        assert "items" in data
        assert "total" in data
    
    def test_add_to_cart(self, client, auth_headers, test_product):
        """Test adding to cart."""
        response = client.post(
            "/api/v1/orders/cart",
            headers=auth_headers,
            json={
                "product_id": test_product.id,
                "quantity": 2
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["items"]) == 1
    
    def test_place_order(self, client, auth_headers, db, test_cart, test_product):
        """Test placing an order."""
        # Add item to cart first
        from app.models.cart_item import CartItem
        cart_item = CartItem(
            cart_id=test_cart.id,
            product_id=test_product.id,
            quantity=1
        )
        db.add(cart_item)
        db.commit()
        
        response = client.post("/api/v1/orders/place", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "id" in data
        assert "total_amount" in data
        assert data["status"] == "PLACED"
    
    def test_list_orders(self, client, auth_headers, test_order):
        """Test listing user orders."""
        response = client.get("/api/v1/orders/", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_order(self, client, auth_headers, test_order):
        """Test getting a single order."""
        response = client.get(f"/api/v1/orders/{test_order.id}", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == test_order.id
    
    def test_cancel_order(self, client, auth_headers, test_order):
        """Test cancelling an order."""
        response = client.patch(
            f"/api/v1/orders/{test_order.id}/cancel",
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_200_OK
    
    def test_list_all_orders_as_admin(self, client, admin_headers, test_order):
        """Test listing all orders as admin."""
        response = client.get(
            "/api/v1/orders/admin/all",
            headers=admin_headers,
            params={"skip": 0, "limit": 10}
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
