from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.db.session import get_db
from app.modules.products.schemas import CategoryCreate, ProductCreate, CategoryResponse, ProductResponse
from app.modules.products.service import ProductService


router = APIRouter(prefix="/products", tags=["Products"])

# Admin routes

@router.post("/categories", response_model=CategoryResponse)
def create_category(payload: CategoryCreate, admin = Depends(require_admin), db: Session = Depends(get_db)):
    service = ProductService(db)
    return service.create_category(payload.name)

@router.post("/", response_model=ProductResponse)
def create_product(payload: ProductCreate, admin = Depends(require_admin), db: Session = Depends(get_db)):
    service = ProductService(db)
    return service.create_product(payload)

# public routes

@router.get("/", response_model=list[ProductResponse])
def list_products(db: Session = Depends(get_db)):
    service = ProductService(db)
    return service.list_products()

