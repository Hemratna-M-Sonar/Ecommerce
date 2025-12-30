from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.category import Category


class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_category(self, category: Category):
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category
    
    def create_product(self, product: Product):
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product
    
    def get_all_active_products(self):
        return self.db.query(Product).filter(Product.is_active == True).all()
    
    def get_category(self, category_id: int):
        return self.db.query(Category).filter(Category.id == category_id).first()
    
