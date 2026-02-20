from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.db.session import get_db
from app.modules.products.schemas import (
    CategoryCreate, 
    CategoryUpdate,
    CategoryResponse, 
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse
)
from app.modules.products.service import ProductService


router = APIRouter(prefix="/products", tags=["Products"])

# Admin routes

@router.post("/categories", response_model=CategoryResponse)
def create_category(payload: CategoryCreate, admin = Depends(require_admin), db: Session = Depends(get_db)):
    service = ProductService(db)
    return service.create_category(payload.name)

@router.put("/categories/{category_id}", response_model=CategoryResponse)
def update_category(category_id: int, payload: CategoryUpdate, admin = Depends(require_admin), db: Session = Depends(get_db)):
    service = ProductService(db)
    return service.update_category(category_id, payload.name)

@router.delete("/categories/{category_id}")
def delete_category(category_id: int, admin = Depends(require_admin), db: Session = Depends(get_db)):
    service = ProductService(db)
    service.delete_category(category_id)
    return {"message": "Category deleted"}

@router.post("/", response_model=ProductResponse)
def create_product(payload: ProductCreate, admin = Depends(require_admin), db: Session = Depends(get_db)):
    service = ProductService(db)
    return service.create_product(payload)

@router.put("/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, payload: ProductUpdate, admin = Depends(require_admin), db: Session = Depends(get_db)):
    service = ProductService(db)
    return service.update_product(product_id, payload)

@router.delete("/{product_id}")
def delete_product(product_id: int, admin = Depends(require_admin), db: Session = Depends(get_db)):
    service = ProductService(db)
    service.delete_product(product_id)
    return {"message": "Product deleted"}

# Public routes

@router.get("/categories", response_model=list[CategoryResponse])
def list_categories(db: Session = Depends(get_db)):
    service = ProductService(db)
    return service.list_categories()

@router.get("/", response_model=ProductListResponse)
def list_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    category_id: int | None = Query(None),
    search: str | None = Query(None),
    min_price: float | None = Query(None),
    max_price: float | None = Query(None),
    db: Session = Depends(get_db)
):
    service = ProductService(db)
    return service.list_products(page, page_size, category_id, search, min_price, max_price)

@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    service = ProductService(db)
    return service.get_product(product_id)

