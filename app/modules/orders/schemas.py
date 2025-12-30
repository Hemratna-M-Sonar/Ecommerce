from pydantic import BaseModel

class CartItemCreate(BaseModel):
    product_id: int
    quantity: int 

class OrderItemResponse(BaseModel):
    product_id: int 
    quantity: int 
    price: float

    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    id: int
    total_amount: float 
    status: str 
    items: list[OrderItemResponse]

    class Config:
        from_attributes = True 
    
