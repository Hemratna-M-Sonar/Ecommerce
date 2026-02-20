import pytest
from fastapi import status
from sqlalchemy.orm import Session

from app.modules.users.service import UserService
from app.modules.users.repository import AddressRepository
from app.models.address import Address


class TestAddressRepository:
    """Tests for AddressRepository."""
    
    def test_get_user_addresses(self, db: Session, test_user, test_address):
        """Test getting all addresses for a user."""
        repo = AddressRepository(db)
        addresses = repo.get_user_addresses(test_user.id)
        assert len(addresses) == 1
        assert addresses[0].id == test_address.id
    
    def test_get_by_id_with_user_id(self, db: Session, test_user, test_address):
        """Test getting address by ID with user ID filter."""
        repo = AddressRepository(db)
        address = repo.get_by_id(test_address.id, test_user.id)
        assert address is not None
        assert address.id == test_address.id
    
    def test_get_by_id_wrong_user(self, db: Session, test_user, test_address):
        """Test getting address with wrong user ID returns None."""
        repo = AddressRepository(db)
        # Create another user
        from app.models.user import User
        other_user = User(
            email="other@example.com",
            password_hash="hash",
            name="Other User"
        )
        db.add(other_user)
        db.commit()
        
        address = repo.get_by_id(test_address.id, other_user.id)
        assert address is None
    
    def test_unset_default(self, db: Session, test_user):
        """Test unsetting default address."""
        repo = AddressRepository(db)
        # Create multiple addresses
        addr1 = Address(
            user_id=test_user.id,
            line1="Address 1",
            city="City",
            state="State",
            postal_code="12345",
            country="Country",
            is_default=True
        )
        addr2 = Address(
            user_id=test_user.id,
            line1="Address 2",
            city="City",
            state="State",
            postal_code="12345",
            country="Country",
            is_default=False
        )
        db.add(addr1)
        db.add(addr2)
        db.commit()
        
        repo.unset_default(test_user.id)
        db.refresh(addr1)
        db.refresh(addr2)
        assert addr1.is_default is False
        assert addr2.is_default is False
    
    def test_create_address(self, db: Session, test_user):
        """Test creating a new address."""
        repo = AddressRepository(db)
        address = Address(
            user_id=test_user.id,
            line1="New Address",
            city="City",
            state="State",
            postal_code="12345",
            country="Country",
            is_default=False
        )
        created = repo.create(address)
        assert created.id is not None
        assert created.line1 == "New Address"
    
    def test_delete_address(self, db: Session, test_address):
        """Test deleting an address."""
        repo = AddressRepository(db)
        address_id = test_address.id
        repo.delete(test_address)
        
        # Verify deleted
        address = db.query(Address).filter(Address.id == address_id).first()
        assert address is None


class TestUserService:
    """Tests for UserService."""
    
    def test_update_profile(self, db: Session, test_user):
        """Test updating user profile."""
        service = UserService(db)
        updated_user = service.update_profile(test_user, "Updated Name")
        assert updated_user.name == "Updated Name"
        assert updated_user.email == test_user.email
    
    def test_add_address(self, db: Session, test_user):
        """Test adding a new address."""
        service = UserService(db)
        from app.modules.users.schemas import AddressCreate
        
        address_data = AddressCreate(
            line1="New Street",
            line2="Apt 5",
            city="Boston",
            state="MA",
            postal_code="02101",
            country="USA",
            is_default=True
        )
        address = service.add_address(test_user, address_data)
        assert address.line1 == "New Street"
        assert address.city == "Boston"
        assert address.is_default is True
    
    def test_add_address_sets_default(self, db: Session, test_user, test_address):
        """Test that adding default address unsets other defaults."""
        service = UserService(db)
        from app.modules.users.schemas import AddressCreate
        
        # test_address is already default
        assert test_address.is_default is True
        
        address_data = AddressCreate(
            line1="New Default",
            city="City",
            state="State",
            postal_code="12345",
            country="Country",
            is_default=True
        )
        new_address = service.add_address(test_user, address_data)
        
        db.refresh(test_address)
        assert test_address.is_default is False
        assert new_address.is_default is True
    
    def test_list_address(self, db: Session, test_user, test_address):
        """Test listing user addresses."""
        service = UserService(db)
        addresses = service.list_address(test_user)
        assert len(addresses) == 1
        assert addresses[0].id == test_address.id
    
    def test_update_address(self, db: Session, test_user, test_address):
        """Test updating an address."""
        service = UserService(db)
        from app.modules.users.schemas import AddressCreate
        
        address_data = AddressCreate(
            line1="Updated Street",
            city="Updated City",
            state="Updated State",
            postal_code="99999",
            country="Updated Country",
            is_default=False
        )
        updated = service.update_address(test_user, test_address.id, address_data)
        assert updated.line1 == "Updated Street"
        assert updated.city == "Updated City"
    
    def test_update_address_not_found(self, db: Session, test_user):
        """Test updating non-existent address."""
        service = UserService(db)
        from app.modules.users.schemas import AddressCreate
        
        address_data = AddressCreate(
            line1="Street",
            city="City",
            state="State",
            postal_code="12345",
            country="Country"
        )
        with pytest.raises(Exception) as exc_info:
            service.update_address(test_user, 99999, address_data)
        assert "not found" in str(exc_info.value).lower()
    
    def test_set_default_address(self, db: Session, test_user):
        """Test setting default address."""
        service = UserService(db)
        # Create two addresses
        addr1 = Address(
            user_id=test_user.id,
            line1="Address 1",
            city="City",
            state="State",
            postal_code="12345",
            country="Country",
            is_default=True
        )
        addr2 = Address(
            user_id=test_user.id,
            line1="Address 2",
            city="City",
            state="State",
            postal_code="12345",
            country="Country",
            is_default=False
        )
        db.add(addr1)
        db.add(addr2)
        db.commit()
        
        service.set_default_address(test_user, addr2.id)
        db.refresh(addr1)
        db.refresh(addr2)
        assert addr1.is_default is False
        assert addr2.is_default is True
    
    def test_delete_address(self, db: Session, test_user, test_address):
        """Test deleting an address."""
        service = UserService(db)
        address_id = test_address.id
        service.delete_address(test_user, address_id)
        
        # Verify deleted
        address = db.query(Address).filter(Address.id == address_id).first()
        assert address is None
    
    def test_delete_address_not_found(self, db: Session, test_user):
        """Test deleting non-existent address."""
        service = UserService(db)
        with pytest.raises(Exception) as exc_info:
            service.delete_address(test_user, 99999)
        assert "not found" in str(exc_info.value).lower()


class TestUsersAPI:
    """Tests for Users API endpoints."""
    
    def test_get_my_profile(self, client, auth_headers):
        """Test getting current user profile."""
        response = client.get("/api/v1/users/me", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "id" in data
        assert "email" in data
        assert "name" in data
        assert "created_at" in data
    
    def test_get_my_profile_unauthorized(self, client):
        """Test getting profile without authentication."""
        response = client.get("/api/v1/users/me")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_update_profile(self, client, auth_headers):
        """Test updating user profile."""
        response = client.put(
            "/api/v1/users/me",
            headers=auth_headers,
            json={"name": "Updated Name"}
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "Updated Name"
    
    def test_list_addresses(self, client, auth_headers, test_address):
        """Test listing user addresses."""
        response = client.get("/api/v1/users/addresses", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 1
    
    def test_create_address(self, client, auth_headers):
        """Test creating a new address."""
        response = client.post(
            "/api/v1/users/addresses",
            headers=auth_headers,
            json={
                "line1": "123 New St",
                "line2": "Apt 1",
                "city": "Boston",
                "state": "MA",
                "postal_code": "02101",
                "country": "USA",
                "is_default": False
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["line1"] == "123 New St"
        assert data["city"] == "Boston"
    
    def test_update_address(self, client, auth_headers, test_address):
        """Test updating an address."""
        response = client.put(
            f"/api/v1/users/addresses/{test_address.id}",
            headers=auth_headers,
            json={
                "line1": "Updated Street",
                "city": "Updated City",
                "state": "NY",
                "postal_code": "10001",
                "country": "USA",
                "is_default": True
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["line1"] == "Updated Street"
    
    def test_set_default_address(self, client, auth_headers, test_address):
        """Test setting default address."""
        response = client.patch(
            f"/api/v1/users/addresses/{test_address.id}/set-default",
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_200_OK
        assert "message" in response.json()
    
    def test_delete_address(self, client, auth_headers, test_address):
        """Test deleting an address."""
        address_id = test_address.id
        response = client.delete(
            f"/api/v1/users/addresses/{address_id}",
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_200_OK
        
        # Verify deleted
        response = client.get("/api/v1/users/addresses", headers=auth_headers)
        assert len(response.json()) == 0
