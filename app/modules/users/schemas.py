from pydantic import BaseModel

class UserUpdate(BaseModel):
    name: str 

class AddressCreate(BaseModel):
    line1: str 
    line2: str | None = None
    city: str 
    state: str 
    postal_code: str 
    country: str 
    is_default: bool = False 

class AddressResponse(BaseModel):
    id: int
    line1: str
    line2: str | None
    city: str
    state: str
    postal_code: str
    country: str
    is_default: bool

    class Config:
        from_attributes = True