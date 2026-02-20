from pydantic import BaseModel
from app.modules.products.schemas import ProductResponse

class CartItemCreate(BaseModel):
    product_id: int
    quantity: int 

class CartItemUpdate(BaseModel):
    quantity: int

class CartItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    product: ProductResponse

    class Config:
        from_attributes = True

class CartResponse(BaseModel):
    id: int
    items: list[CartItemResponse]
    total: float

    class Config:
        from_attributes = True

class OrderItemResponse(BaseModel):
    id: int
    product_id: int 
    quantity: int 
    price: float
    product: ProductResponse | None = None

    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    id: int
    user_id: int
    total_amount: float 
    status: str 
    items: list[OrderItemResponse]
    created_at: str | None = None

    class Config:
        from_attributes = True
