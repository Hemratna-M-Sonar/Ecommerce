import pytest
from fastapi import status
from sqlalchemy.orm import Session

from app.modules.auth.service import AuthService
from app.modules.auth.repository import UserRepository
from app.models.user import User
from app.core.security import verify_password, create_access_token
from jose import jwt
from app.core.config import settings


class TestAuthRepository:
    """Tests for AuthRepository."""
    
    def test_get_by_email_exists(self, db: Session, test_user):
        """Test getting user by email when user exists."""
        repo = UserRepository(db)
        user = repo.get_by_email(test_user.email)
        assert user is not None
        assert user.email == test_user.email
        assert user.id == test_user.id
    
    def test_get_by_email_not_exists(self, db: Session):
        """Test getting user by email when user doesn't exist."""
        repo = UserRepository(db)
        user = repo.get_by_email("nonexistent@example.com")
        assert user is None
    
    def test_create_user(self, db: Session):
        """Test creating a new user."""
        repo = UserRepository(db)
        user = User(
            email="newuser@example.com",
            password_hash="hashed_password",
            name="New User"
        )
        created_user = repo.create(user)
        assert created_user.id is not None
        assert created_user.email == "newuser@example.com"
        assert created_user.name == "New User"


class TestAuthService:
    """Tests for AuthService."""
    
    def test_register_user_success(self, db: Session):
        """Test successful user registration."""
        service = AuthService(db)
        user = service.register_user(
            email="newuser@example.com",
            password="password123",
            name="New User"
        )
        assert user.id is not None
        assert user.email == "newuser@example.com"
        assert user.name == "New User"
        assert verify_password("password123", user.password_hash)
    
    def test_register_user_duplicate_email(self, db: Session, test_user):
        """Test registration with duplicate email."""
        service = AuthService(db)
        with pytest.raises(Exception) as exc_info:
            service.register_user(
                email=test_user.email,
                password="password123",
                name="Another User"
            )
        assert "already registered" in str(exc_info.value).lower()
    
    def test_authenticate_user_success(self, db: Session, test_user):
        """Test successful user authentication."""
        service = AuthService(db)
        token = service.autheticate_user(
            email=test_user.email,
            password="testpassword123"
        )
        assert token is not None
        # Verify token is valid JWT
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        assert payload.get("sub") == str(test_user.id)
    
    def test_authenticate_user_invalid_email(self, db: Session):
        """Test authentication with invalid email."""
        service = AuthService(db)
        with pytest.raises(Exception) as exc_info:
            service.autheticate_user(
                email="nonexistent@example.com",
                password="password123"
            )
        assert "invalid credentials" in str(exc_info.value).lower()
    
    def test_authenticate_user_invalid_password(self, db: Session, test_user):
        """Test authentication with invalid password."""
        service = AuthService(db)
        with pytest.raises(Exception) as exc_info:
            service.autheticate_user(
                email=test_user.email,
                password="wrongpassword"
            )
        assert "invalid credentials" in str(exc_info.value).lower()


class TestAuthAPI:
    """Tests for Auth API endpoints."""
    
    def test_register_endpoint_success(self, client):
        """Test successful user registration via API."""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "password123",
                "name": "New User"
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["email"] == "newuser@example.com"
        assert data["name"] == "New User"
        assert "id" in data
        assert "password" not in data
    
    def test_register_endpoint_duplicate_email(self, client, test_user):
        """Test registration with duplicate email via API."""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": test_user.email,
                "password": "password123",
                "name": "Another User"
            }
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_register_endpoint_invalid_data(self, client):
        """Test registration with invalid data."""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "invalid-email",
                "password": "short",
                "name": ""
            }
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_login_endpoint_success(self, client, test_user):
        """Test successful login via API."""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": test_user.email,
                "password": "testpassword123"
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_login_endpoint_invalid_credentials(self, client, test_user):
        """Test login with invalid credentials."""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": test_user.email,
                "password": "wrongpassword"
            }
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_login_endpoint_nonexistent_user(self, client):
        """Test login with nonexistent user."""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "password123"
            }
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
