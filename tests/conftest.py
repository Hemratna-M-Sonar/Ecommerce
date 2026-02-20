import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.user import User
from app.models.category import Category
from app.models.product import Product
from app.models.address import Address
from app.models.cart import Cart
from app.models.order import Order
from app.models.review import Review
from app.models.payment import Payment, PaymentMethod, PaymentStatus
from app.core.security import hash_password, create_access_token


# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Create a test client with database override."""
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db):
    """Create a test user."""
    user = User(
        email="test@example.com",
        password_hash=hash_password("testpassword123"),
        name="Test User",
        role="customer",
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def test_admin(db):
    """Create a test admin user."""
    admin = User(
        email="admin@example.com",
        password_hash=hash_password("adminpassword123"),
        name="Admin User",
        role="admin",
        is_active=True
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


@pytest.fixture
def auth_headers(client, test_user):
    """Get authentication headers for test user."""
    token = create_access_token({"sub": str(test_user.id)})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client, test_admin):
    """Get authentication headers for admin user."""
    token = create_access_token({"sub": str(test_admin.id)})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_category(db):
    """Create a test category."""
    category = Category(name="Electronics")
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@pytest.fixture
def test_product(db, test_category):
    """Create a test product."""
    product = Product(
        name="Test Product",
        description="Test Description",
        price=99.99,
        stock=100,
        category_id=test_category.id,
        is_active=True,
        image_url="https://example.com/image.jpg"
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@pytest.fixture
def test_address(db, test_user):
    """Create a test address."""
    address = Address(
        user_id=test_user.id,
        line1="123 Main St",
        line2="Apt 4",
        city="New York",
        state="NY",
        postal_code="10001",
        country="USA",
        is_default=True
    )
    db.add(address)
    db.commit()
    db.refresh(address)
    return address


@pytest.fixture
def test_cart(db, test_user):
    """Create a test cart."""
    cart = Cart(user_id=test_user.id)
    db.add(cart)
    db.commit()
    db.refresh(cart)
    return cart


@pytest.fixture
def test_order(db, test_user, test_product):
    """Create a test order."""
    from app.models.order_item import OrderItem
    
    order = Order(
        user_id=test_user.id,
        total_amount=99.99,
        status="PLACED"
    )
    db.add(order)
    db.flush()
    
    order_item = OrderItem(
        order_id=order.id,
        product_id=test_product.id,
        quantity=1,
        price=99.99
    )
    db.add(order_item)
    db.commit()
    db.refresh(order)
    return order
