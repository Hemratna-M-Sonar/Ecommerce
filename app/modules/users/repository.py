from sqlalchemy.orm import Session

from app.models.address import Address

class AddressRepository:

    def __init__(self, db: Session):
        self.db = db 

    def get_user_addresses(self, user_id: int):
        return self.db.query(Address).filter(Address.user_id == user_id).all()
    
    def get_by_id(self, address_id: int, user_id: int = None):
        query = self.db.query(Address).filter(Address.id == address_id)
        if user_id:
            query = query.filter(Address.user_id == user_id)
        return query.first()
    
    def unset_default(self, user_id: int):
        self.db.query(Address).filter(Address.user_id == user_id, Address.is_default == True).update({"is_default": False})
    
    def create(self, address: Address):
        self.db.add(address)
        self.db.commit()
        self.db.refresh(address)
        return address
    
    def delete(self, address: Address):
        self.db.delete(address)
        self.db.commit()
    
    

    
