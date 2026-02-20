from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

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
    
    def get_all_categories(self):
        return self.db.query(Category).all()
    
    def get_category(self, category_id: int):
        return self.db.query(Category).filter(Category.id == category_id).first()
    
    def get_category_by_name(self, name: str):
        return self.db.query(Category).filter(Category.name == name).first()
    
    def count_products_by_category(self, category_id: int):
        return self.db.query(Product).filter(Product.category_id == category_id).count()
    
    def get_product(self, product_id: int):
        return self.db.query(Product).filter(Product.id == product_id).first()
    
    def build_product_query(self, category_id: int | None, search: str | None, min_price: float | None, max_price: float | None):
        query = self.db.query(Product).filter(Product.is_active == True)
        
        if category_id:
            query = query.filter(Product.category_id == category_id)
        
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Product.name.ilike(search_term),
                    Product.description.ilike(search_term)
                )
            )
        
        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        
        if max_price is not None:
            query = query.filter(Product.price <= max_price)
        
        return query.order_by(Product.created_at.desc())
    
