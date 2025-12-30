from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.address import Address
from app.models.user import User
from app.modules.users.repository import AddressRepository

class UserService:

    def __init__(self, db: Session):
        self.db = db
        self.address_repo = AddressRepository(db)

    def update_profile(self, user: User, name: str) -> User:
        user.name = name
        self.db.commit()
        self.db.refresh(user)
        return User 
    
    def add_address(self, user: User, data) -> Address:
        if data.is_default:
            self.address_repo.unset_default(user.id)
        
        address = Address(
            user_id = user.id,
            line1 = data.line1,
            line2 = data.line2,
            city = data.city,
            state = data.state,
            postal_code=data.postal_code,
            country=data.country,
            is_default=data.is_default
        )

        return self.address_repo.create(address)
    
    def list_address(self, user: User):
        return self.address_repo.get_user_addresses(user.id)
    
    def delete_address(self, user: User, address_id: int):
        address = self.address_repo.get_by_id(address_id)
        if not address:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")
        
        self.address_repo.delete(address)








