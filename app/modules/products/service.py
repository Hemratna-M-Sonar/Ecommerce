from fastapi import HTTPException, status 
from sqlalchemy.orm import Session
from math import ceil

from app.models.product import Product
from app.models.category import Category
from app.modules.products.repository import ProductRepository

class ProductService:

    def __init__(self, db: Session):
        self.db = db 
        self.product_repo = ProductRepository(db)

    def create_category(self, name: str):
        existing = self.product_repo.get_category_by_name(name)
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category already exists")
        category = Category(name=name)
        return self.product_repo.create_category(category)
    
    def update_category(self, category_id: int, name: str):
        category = self.product_repo.get_category(category_id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        
        existing = self.product_repo.get_category_by_name(name)
        if existing and existing.id != category_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category name already exists")
        
        category.name = name
        self.db.commit()
        self.db.refresh(category)
        return category
    
    def delete_category(self, category_id: int):
        category = self.product_repo.get_category(category_id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        
        # Check if category has products
        products_count = self.product_repo.count_products_by_category(category_id)
        if products_count > 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail=f"Cannot delete category with {products_count} products"
            )
        
        self.db.delete(category)
        self.db.commit()
    
    def list_categories(self):
        return self.product_repo.get_all_categories()
    
    def create_product(self, data):
        category = self.product_repo.get_category(data.category_id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        
        product = Product(
            name = data.name,
            description = data.description, 
            price = data.price,
            stock = data.stock,
            category_id = data.category_id,
            image_url = data.image_url
        )

        return self.product_repo.create_product(product)
    
    def update_product(self, product_id: int, data):
        product = self.product_repo.get_product(product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        
        if data.category_id:
            category = self.product_repo.get_category(data.category_id)
            if not category:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
            product.category_id = data.category_id
        
        if data.name is not None:
            product.name = data.name
        if data.description is not None:
            product.description = data.description
        if data.price is not None:
            product.price = data.price
        if data.stock is not None:
            product.stock = data.stock
        if data.is_active is not None:
            product.is_active = data.is_active
        if data.image_url is not None:
            product.image_url = data.image_url
        
        self.db.commit()
        self.db.refresh(product)
        return product
    
    def delete_product(self, product_id: int):
        product = self.product_repo.get_product(product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        
        # Soft delete by setting is_active to False
        product.is_active = False
        self.db.commit()
    
    def get_product(self, product_id: int):
        product = self.product_repo.get_product(product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        return product
    
    def list_products(self, page: int, page_size: int, category_id: int | None, search: str | None, min_price: float | None, max_price: float | None):
        query = self.product_repo.build_product_query(category_id, search, min_price, max_price)
        
        total = query.count()
        products = query.offset((page - 1) * page_size).limit(page_size).all()
        
        total_pages = ceil(total / page_size) if total > 0 else 0
        
        return {
            "items": products,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }

