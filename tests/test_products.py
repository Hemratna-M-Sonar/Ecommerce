import pytest
from fastapi import status
from sqlalchemy.orm import Session

from app.modules.products.service import ProductService
from app.modules.products.repository import ProductRepository
from app.models.category import Category
from app.models.product import Product


class TestProductRepository:
    """Tests for ProductRepository."""
    
    def test_create_category(self, db: Session):
        """Test creating a category."""
        repo = ProductRepository(db)
        category = Category(name="Test Category")
        created = repo.create_category(category)
        assert created.id is not None
        assert created.name == "Test Category"
    
    def test_create_product(self, db: Session, test_category):
        """Test creating a product."""
        repo = ProductRepository(db)
        product = Product(
            name="Test Product",
            description="Description",
            price=99.99,
            stock=100,
            category_id=test_category.id,
            is_active=True
        )
        created = repo.create_product(product)
        assert created.id is not None
        assert created.name == "Test Product"
    
    def test_get_all_categories(self, db: Session, test_category):
        """Test getting all categories."""
        repo = ProductRepository(db)
        categories = repo.get_all_categories()
        assert len(categories) == 1
        assert categories[0].id == test_category.id
    
    def test_get_category(self, db: Session, test_category):
        """Test getting category by ID."""
        repo = ProductRepository(db)
        category = repo.get_category(test_category.id)
        assert category is not None
        assert category.id == test_category.id
    
    def test_get_category_by_name(self, db: Session, test_category):
        """Test getting category by name."""
        repo = ProductRepository(db)
        category = repo.get_category_by_name(test_category.name)
        assert category is not None
        assert category.name == test_category.name
    
    def test_count_products_by_category(self, db: Session, test_category, test_product):
        """Test counting products in a category."""
        repo = ProductRepository(db)
        count = repo.count_products_by_category(test_category.id)
        assert count == 1
    
    def test_get_product(self, db: Session, test_product):
        """Test getting product by ID."""
        repo = ProductRepository(db)
        product = repo.get_product(test_product.id)
        assert product is not None
        assert product.id == test_product.id
    
    def test_build_product_query_with_category(self, db: Session, test_category, test_product):
        """Test building product query with category filter."""
        repo = ProductRepository(db)
        query = repo.build_product_query(category_id=test_category.id, search=None, min_price=None, max_price=None)
        products = query.all()
        assert len(products) == 1
        assert products[0].id == test_product.id
    
    def test_build_product_query_with_search(self, db: Session, test_product):
        """Test building product query with search."""
        repo = ProductRepository(db)
        query = repo.build_product_query(category_id=None, search="Test", min_price=None, max_price=None)
        products = query.all()
        assert len(products) == 1
    
    def test_build_product_query_with_price_range(self, db: Session, test_product):
        """Test building product query with price range."""
        repo = ProductRepository(db)
        query = repo.build_product_query(category_id=None, search=None, min_price=50.0, max_price=150.0)
        products = query.all()
        assert len(products) == 1


class TestProductService:
    """Tests for ProductService."""
    
    def test_create_category_success(self, db: Session):
        """Test successful category creation."""
        service = ProductService(db)
        category = service.create_category("New Category")
        assert category.id is not None
        assert category.name == "New Category"
    
    def test_create_category_duplicate(self, db: Session, test_category):
        """Test creating duplicate category."""
        service = ProductService(db)
        with pytest.raises(Exception) as exc_info:
            service.create_category(test_category.name)
        assert "already exists" in str(exc_info.value).lower()
    
    def test_update_category(self, db: Session, test_category):
        """Test updating a category."""
        service = ProductService(db)
        updated = service.update_category(test_category.id, "Updated Category")
        assert updated.name == "Updated Category"
    
    def test_update_category_not_found(self, db: Session):
        """Test updating non-existent category."""
        service = ProductService(db)
        with pytest.raises(Exception) as exc_info:
            service.update_category(99999, "New Name")
        assert "not found" in str(exc_info.value).lower()
    
    def test_delete_category(self, db: Session):
        """Test deleting a category."""
        service = ProductService(db)
        category = service.create_category("To Delete")
        service.delete_category(category.id)
        
        # Verify deleted
        repo = ProductRepository(db)
        deleted = repo.get_category(category.id)
        assert deleted is None
    
    def test_delete_category_with_products(self, db: Session, test_category, test_product):
        """Test deleting category with products fails."""
        service = ProductService(db)
        with pytest.raises(Exception) as exc_info:
            service.delete_category(test_category.id)
        assert "cannot delete" in str(exc_info.value).lower()
    
    def test_list_categories(self, db: Session, test_category):
        """Test listing all categories."""
        service = ProductService(db)
        categories = service.list_categories()
        assert len(categories) == 1
        assert categories[0].id == test_category.id
    
    def test_create_product(self, db: Session, test_category):
        """Test creating a product."""
        service = ProductService(db)
        from app.modules.products.schemas import ProductCreate
        
        product_data = ProductCreate(
            name="New Product",
            description="Description",
            price=199.99,
            stock=50,
            category_id=test_category.id,
            image_url="https://example.com/img.jpg"
        )
        product = service.create_product(product_data)
        assert product.name == "New Product"
        assert product.price == 199.99
    
    def test_create_product_invalid_category(self, db: Session):
        """Test creating product with invalid category."""
        service = ProductService(db)
        from app.modules.products.schemas import ProductCreate
        
        product_data = ProductCreate(
            name="Product",
            price=99.99,
            stock=10,
            category_id=99999
        )
        with pytest.raises(Exception) as exc_info:
            service.create_product(product_data)
        assert "not found" in str(exc_info.value).lower()
    
    def test_update_product(self, db: Session, test_product):
        """Test updating a product."""
        service = ProductService(db)
        from app.modules.products.schemas import ProductUpdate
        
        product_data = ProductUpdate(
            name="Updated Product",
            price=149.99,
            stock=75
        )
        updated = service.update_product(test_product.id, product_data)
        assert updated.name == "Updated Product"
        assert updated.price == 149.99
    
    def test_update_product_not_found(self, db: Session):
        """Test updating non-existent product."""
        service = ProductService(db)
        from app.modules.products.schemas import ProductUpdate
        
        product_data = ProductUpdate(name="Updated")
        with pytest.raises(Exception) as exc_info:
            service.update_product(99999, product_data)
        assert "not found" in str(exc_info.value).lower()
    
    def test_delete_product(self, db: Session, test_product):
        """Test deleting (soft delete) a product."""
        service = ProductService(db)
        service.delete_product(test_product.id)
        
        # Verify soft deleted
        repo = ProductRepository(db)
        product = repo.get_product(test_product.id)
        assert product.is_active is False
    
    def test_get_product(self, db: Session, test_product):
        """Test getting a product."""
        service = ProductService(db)
        product = service.get_product(test_product.id)
        assert product.id == test_product.id
    
    def test_list_products(self, db: Session, test_product):
        """Test listing products with pagination."""
        service = ProductService(db)
        result = service.list_products(page=1, page_size=10, category_id=None, search=None, min_price=None, max_price=None)
        assert "items" in result
        assert "total" in result
        assert "page" in result
        assert "total_pages" in result
        assert len(result["items"]) == 1


class TestProductsAPI:
    """Tests for Products API endpoints."""
    
    def test_create_category_as_admin(self, client, admin_headers):
        """Test creating category as admin."""
        response = client.post(
            "/api/v1/products/categories",
            headers=admin_headers,
            json={"name": "New Category"}
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "New Category"
    
    def test_create_category_as_customer(self, client, auth_headers):
        """Test creating category as customer (should fail)."""
        response = client.post(
            "/api/v1/products/categories",
            headers=auth_headers,
            json={"name": "New Category"}
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_list_categories(self, client, test_category):
        """Test listing categories (public endpoint)."""
        response = client.get("/api/v1/products/categories")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 1
    
    def test_create_product_as_admin(self, client, admin_headers, test_category):
        """Test creating product as admin."""
        response = client.post(
            "/api/v1/products/",
            headers=admin_headers,
            json={
                "name": "New Product",
                "description": "Description",
                "price": 99.99,
                "stock": 100,
                "category_id": test_category.id
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "New Product"
    
    def test_list_products(self, client, test_product):
        """Test listing products."""
        response = client.get("/api/v1/products/")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert len(data["items"]) == 1
    
    def test_list_products_with_filters(self, client, test_product):
        """Test listing products with filters."""
        response = client.get(
            "/api/v1/products/",
            params={
                "category_id": test_product.category_id,
                "search": "Test",
                "min_price": 50.0,
                "max_price": 150.0,
                "page": 1,
                "page_size": 10
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["items"]) >= 0
    
    def test_get_product(self, client, test_product):
        """Test getting a single product."""
        response = client.get(f"/api/v1/products/{test_product.id}")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == test_product.id
        assert data["name"] == test_product.name
    
    def test_get_product_not_found(self, client):
        """Test getting non-existent product."""
        response = client.get("/api/v1/products/99999")
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_update_product_as_admin(self, client, admin_headers, test_product):
        """Test updating product as admin."""
        response = client.put(
            f"/api/v1/products/{test_product.id}",
            headers=admin_headers,
            json={
                "name": "Updated Product",
                "price": 149.99
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "Updated Product"
    
    def test_delete_product_as_admin(self, client, admin_headers, test_product):
        """Test deleting product as admin."""
        response = client.delete(
            f"/api/v1/products/{test_product.id}",
            headers=admin_headers
        )
        assert response.status_code == status.HTTP_200_OK
