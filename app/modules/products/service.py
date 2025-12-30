from fastapi import HTTPException, status 
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.category import Category
from app.modules.products.repository import ProductRepository

class ProductService:

    def __init__(self, db: Session):
        self.db = db 
        self.product_repo = ProductRepository(db)

    def create_category(self, name: str):
        category = Category(name=name)
        return self.product_repo.create_category(category)
    
    def create_product(self, data):
        category = self.product_repo.get_category(data.category_id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        
        product = Product(
            name = data.name,
            description = data.description, 
            price = data.price,
            stock = data.stock,
            category_id = data.category_id
        )

        return self.product_repo.create_product(product)
    
    def list_products(self):
        return self.product_repo.get_all_active_products()

