import pytest
from fastapi import status
from jose import jwt
from fastapi.testclient import TestClient

from app.core.security import hash_password, verify_password, create_access_token
from app.core.dependencies import get_current_user, require_admin
from app.core.config import settings
from app.models.user import User


class TestSecurity:
    """Tests for security utilities."""
    
    def test_hash_password(self):
        """Test password hashing."""
        password = "testpassword123"
        hashed = hash_password(password)
        assert hashed != password
        assert len(hashed) > 0
    
    def test_verify_password_correct(self):
        """Test password verification with correct password."""
        password = "testpassword123"
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self):
        """Test password verification with incorrect password."""
        password = "testpassword123"
        hashed = hash_password(password)
        assert verify_password("wrongpassword", hashed) is False
    
    def test_create_access_token(self):
        """Test JWT token creation."""
        data = {"sub": "123"}
        token = create_access_token(data)
        assert token is not None
        
        # Verify token can be decoded
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        assert payload.get("sub") == "123"
        assert "exp" in payload
    
    def test_create_access_token_with_expiry(self):
        """Test that token includes expiration."""
        data = {"sub": "123"}
        token = create_access_token(data)
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        assert payload.get("exp") is not None


class TestDependencies:
    """Tests for FastAPI dependencies."""
    
    def test_get_current_user_valid_token(self, client, test_user):
        """Test getting current user with valid token."""
        token = create_access_token({"sub": str(test_user.id)})
        headers = {"Authorization": f"Bearer {token}"}
        
        # Use a protected endpoint to test
        response = client.get("/api/v1/users/me", headers=headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == test_user.id
    
    def test_get_current_user_invalid_token(self, client):
        """Test getting current user with invalid token."""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/api/v1/users/me", headers=headers)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_get_current_user_no_token(self, client):
        """Test getting current user without token."""
        response = client.get("/api/v1/users/me")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_get_current_user_expired_token(self, client, test_user):
        """Test getting current user with expired token."""
        from datetime import datetime, timedelta, timezone
        import jwt as jwt_lib
        
        # Create expired token
        expire = datetime.now(timezone.utc) - timedelta(minutes=1)
        payload = {"sub": str(test_user.id), "exp": expire}
        token = jwt_lib.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/api/v1/users/me", headers=headers)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_get_current_user_inactive(self, client, db):
        """Test getting current user when user is inactive."""
        # Create inactive user
        user = User(
            email="inactive@example.com",
            password_hash=hash_password("password"),
            name="Inactive User",
            is_active=False
        )
        db.add(user)
        db.commit()
        
        token = create_access_token({"sub": str(user.id)})
        headers = {"Authorization": f"Bearer {token}"}
        
        response = client.get("/api/v1/users/me", headers=headers)
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_require_admin_with_admin(self, client, admin_headers):
        """Test require_admin dependency with admin user."""
        # Use an admin-only endpoint
        response = client.post(
            "/api/v1/products/categories",
            headers=admin_headers,
            json={"name": "Test Category"}
        )
        assert response.status_code == status.HTTP_200_OK
    
    def test_require_admin_with_customer(self, client, auth_headers):
        """Test require_admin dependency with customer user."""
        # Use an admin-only endpoint
        response = client.post(
            "/api/v1/products/categories",
            headers=auth_headers,
            json={"name": "Test Category"}
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
