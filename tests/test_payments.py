import pytest
from fastapi import status
from sqlalchemy.orm import Session

from app.modules.payments.service import PaymentService
from app.modules.payments.repository import PaymentRepository
from app.models.payment import Payment, PaymentStatus, PaymentMethod


class TestPaymentRepository:
    """Tests for PaymentRepository."""
    
    def test_create_payment(self, db: Session, test_order):
        """Test creating a payment."""
        repo = PaymentRepository(db)
        payment = Payment(
            order_id=test_order.id,
            amount=test_order.total_amount,
            payment_method=PaymentMethod.CREDIT_CARD,
            transaction_id="TXN123456",
            status=PaymentStatus.PENDING
        )
        created = repo.create(payment)
        assert created.id is not None
        assert created.order_id == test_order.id
        assert created.transaction_id == "TXN123456"
    
    def test_get_by_id(self, db: Session, test_order):
        """Test getting payment by ID."""
        repo = PaymentRepository(db)
        payment = Payment(
            order_id=test_order.id,
            amount=test_order.total_amount,
            payment_method=PaymentMethod.CREDIT_CARD,
            transaction_id="TXN123456",
            status=PaymentStatus.PENDING
        )
        db.add(payment)
        db.commit()
        
        found = repo.get_by_id(payment.id)
        assert found.id == payment.id
    
    def test_get_by_order_id(self, db: Session, test_order):
        """Test getting payment by order ID."""
        repo = PaymentRepository(db)
        payment = Payment(
            order_id=test_order.id,
            amount=test_order.total_amount,
            payment_method=PaymentMethod.DEBIT_CARD,
            transaction_id="TXN789012",
            status=PaymentStatus.PENDING
        )
        db.add(payment)
        db.commit()
        
        found = repo.get_by_order_id(test_order.id)
        assert found.id == payment.id
    
    def test_get_by_transaction_id(self, db: Session, test_order):
        """Test getting payment by transaction ID."""
        repo = PaymentRepository(db)
        payment = Payment(
            order_id=test_order.id,
            amount=test_order.total_amount,
            payment_method=PaymentMethod.PAYPAL,
            transaction_id="TXN_UNIQUE_123",
            status=PaymentStatus.PENDING
        )
        db.add(payment)
        db.commit()
        
        found = repo.get_by_transaction_id("TXN_UNIQUE_123")
        assert found.id == payment.id
    
    def test_update_payment(self, db: Session, test_order):
        """Test updating a payment."""
        repo = PaymentRepository(db)
        payment = Payment(
            order_id=test_order.id,
            amount=test_order.total_amount,
            payment_method=PaymentMethod.CREDIT_CARD,
            transaction_id="TXN123",
            status=PaymentStatus.PENDING
        )
        db.add(payment)
        db.commit()
        
        payment.status = PaymentStatus.COMPLETED
        updated = repo.update(payment)
        assert updated.status == PaymentStatus.COMPLETED


class TestPaymentService:
    """Tests for PaymentService."""
    
    def test_create_payment_success(self, db: Session, test_order):
        """Test successful payment creation."""
        service = PaymentService(db)
        payment = service.create_payment(
            test_order.id,
            PaymentMethod.CREDIT_CARD,
            "TXN123456"
        )
        assert payment.id is not None
        assert payment.order_id == test_order.id
        assert payment.payment_method == PaymentMethod.CREDIT_CARD
        assert payment.transaction_id == "TXN123456"
        assert payment.status == PaymentStatus.PENDING
    
    def test_create_payment_auto_transaction_id(self, db: Session, test_order):
        """Test payment creation with auto-generated transaction ID."""
        service = PaymentService(db)
        payment = service.create_payment(
            test_order.id,
            PaymentMethod.DEBIT_CARD,
            None  # No transaction ID provided
        )
        assert payment.transaction_id is not None
        assert payment.transaction_id.startswith("TXN_")
    
    def test_create_payment_order_not_found(self, db: Session):
        """Test creating payment for non-existent order."""
        service = PaymentService(db)
        with pytest.raises(Exception) as exc_info:
            service.create_payment(
                99999,
                PaymentMethod.CREDIT_CARD,
                "TXN123"
            )
        assert "not found" in str(exc_info.value).lower()
    
    def test_create_payment_duplicate(self, db: Session, test_order):
        """Test creating duplicate payment for order."""
        service = PaymentService(db)
        # Create first payment
        service.create_payment(
            test_order.id,
            PaymentMethod.CREDIT_CARD,
            "TXN123"
        )
        
        # Try to create another payment for same order
        with pytest.raises(Exception) as exc_info:
            service.create_payment(
                test_order.id,
                PaymentMethod.DEBIT_CARD,
                "TXN456"
            )
        assert "already exists" in str(exc_info.value).lower()
    
    def test_create_payment_with_user_id_check(self, db: Session, test_order):
        """Test creating payment with user ID ownership check."""
        service = PaymentService(db)
        # Should succeed with correct user_id
        payment = service.create_payment(
            test_order.id,
            PaymentMethod.CREDIT_CARD,
            "TXN123",
            test_order.user_id
        )
        assert payment.id is not None
        
        # Should fail with wrong user_id
        with pytest.raises(Exception) as exc_info:
            service.create_payment(
                test_order.id,
                PaymentMethod.CREDIT_CARD,
                "TXN456",
                99999  # Wrong user ID
            )
        assert "not found" in str(exc_info.value).lower()
    
    def test_update_payment_status(self, db: Session, test_order):
        """Test updating payment status."""
        service = PaymentService(db)
        payment = service.create_payment(
            test_order.id,
            PaymentMethod.CREDIT_CARD,
            "TXN123"
        )
        
        updated = service.update_payment_status(
            payment.id,
            PaymentStatus.COMPLETED,
            "Gateway response OK"
        )
        assert updated.status == PaymentStatus.COMPLETED
        assert updated.payment_gateway_response == "Gateway response OK"
        assert updated.paid_at is not None
    
    def test_update_payment_status_updates_order(self, db: Session, test_order):
        """Test that updating payment to completed updates order status."""
        service = PaymentService(db)
        payment = service.create_payment(
            test_order.id,
            PaymentMethod.CREDIT_CARD,
            "TXN123"
        )
        
        assert test_order.status == "PLACED"
        
        service.update_payment_status(
            payment.id,
            PaymentStatus.COMPLETED,
            None
        )
        
        db.refresh(test_order)
        assert test_order.status == "CONFIRMED"
    
    def test_update_payment_status_not_found(self, db: Session):
        """Test updating non-existent payment."""
        service = PaymentService(db)
        with pytest.raises(Exception) as exc_info:
            service.update_payment_status(
                99999,
                PaymentStatus.COMPLETED,
                None
            )
        assert "not found" in str(exc_info.value).lower()
    
    def test_get_payment_by_order(self, db: Session, test_order):
        """Test getting payment by order ID."""
        service = PaymentService(db)
        payment = service.create_payment(
            test_order.id,
            PaymentMethod.PAYPAL,
            "TXN123"
        )
        
        found = service.get_payment_by_order(test_order.id)
        assert found.id == payment.id
    
    def test_get_payment_by_order_not_found(self, db: Session, test_order):
        """Test getting payment for order without payment."""
        service = PaymentService(db)
        with pytest.raises(Exception) as exc_info:
            service.get_payment_by_order(test_order.id)
        assert "not found" in str(exc_info.value).lower()
    
    def test_process_payment(self, db: Session, test_order):
        """Test processing a payment."""
        service = PaymentService(db)
        payment = service.process_payment(
            test_order.id,
            PaymentMethod.CREDIT_CARD
        )
        assert payment.status == PaymentStatus.PROCESSING
    
    def test_process_payment_creates_if_not_exists(self, db: Session, test_order):
        """Test that process_payment creates payment if it doesn't exist."""
        service = PaymentService(db)
        # No payment exists yet
        payment = service.process_payment(
            test_order.id,
            PaymentMethod.BANK_TRANSFER
        )
        assert payment.id is not None
        assert payment.status == PaymentStatus.PROCESSING


class TestPaymentsAPI:
    """Tests for Payments API endpoints."""
    
    def test_create_payment(self, client, auth_headers, test_order):
        """Test creating a payment via API."""
        response = client.post(
            "/api/v1/payments/",
            headers=auth_headers,
            json={
                "order_id": test_order.id,
                "payment_method": "CREDIT_CARD",
                "transaction_id": "TXN123456"
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["order_id"] == test_order.id
        assert data["payment_method"] == "CREDIT_CARD"
        assert data["status"] == "PENDING"
    
    def test_create_payment_invalid_method(self, client, auth_headers, test_order):
        """Test creating payment with invalid payment method."""
        response = client.post(
            "/api/v1/payments/",
            headers=auth_headers,
            json={
                "order_id": test_order.id,
                "payment_method": "INVALID_METHOD",
                "transaction_id": "TXN123"
            }
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_process_payment(self, client, auth_headers, test_order):
        """Test processing a payment via API."""
        response = client.post(
            f"/api/v1/payments/process/{test_order.id}",
            headers=auth_headers,
            params={"payment_method": "CREDIT_CARD"}
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["order_id"] == test_order.id
        assert data["status"] == "PROCESSING"
    
    def test_get_payment_by_order(self, client, auth_headers, db, test_order):
        """Test getting payment by order ID."""
        # Create payment first
        from app.modules.payments.service import PaymentService
        service = PaymentService(db)
        service.create_payment(
            test_order.id,
            PaymentMethod.CREDIT_CARD,
            "TXN123"
        )
        
        response = client.get(
            f"/api/v1/payments/order/{test_order.id}",
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["order_id"] == test_order.id
    
    def test_update_payment_status_as_admin(self, client, admin_headers, db, test_order):
        """Test updating payment status as admin."""
        # Create payment first
        from app.modules.payments.service import PaymentService
        service = PaymentService(db)
        payment = service.create_payment(
            test_order.id,
            PaymentMethod.CREDIT_CARD,
            "TXN123"
        )
        
        response = client.patch(
            f"/api/v1/payments/{payment.id}",
            headers=admin_headers,
            json={
                "status": "COMPLETED",
                "payment_gateway_response": "Success"
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "COMPLETED"
    
    def test_update_payment_status_as_customer(self, client, auth_headers, db, test_order):
        """Test updating payment status as customer (should fail)."""
        # Create payment first
        from app.modules.payments.service import PaymentService
        service = PaymentService(db)
        payment = service.create_payment(
            test_order.id,
            PaymentMethod.CREDIT_CARD,
            "TXN123"
        )
        
        response = client.patch(
            f"/api/v1/payments/{payment.id}",
            headers=auth_headers,
            json={
                "status": "COMPLETED"
            }
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
