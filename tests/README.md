# Test Suite for E-commerce Backend

This directory contains comprehensive unit tests for all features of the FastAPI e-commerce backend.

## Test Structure

The test suite is organized by module:

- `test_auth.py` - Authentication and authorization tests (registration, login, JWT)
- `test_users.py` - User profile and address management tests
- `test_products.py` - Product and category CRUD operations, search/filter tests
- `test_orders.py` - Cart management, order placement, and order management tests
- `test_reviews.py` - Product review creation, update, deletion, and statistics tests
- `test_payments.py` - Payment processing and status management tests
- `test_core.py` - Core utilities tests (security, dependencies)
- `conftest.py` - Shared pytest fixtures and test configuration

## Running Tests

### Install Dependencies

First, make sure you have all dependencies installed:

```bash
pip install -r requirements.txt
```

### Run All Tests

```bash
pytest
```

### Run Tests with Verbose Output

```bash
pytest -v
```

### Run Specific Test File

```bash
pytest tests/test_auth.py
```

### Run Specific Test Class

```bash
pytest tests/test_auth.py::TestAuthService
```

### Run Specific Test Function

```bash
pytest tests/test_auth.py::TestAuthService::test_register_user_success
```

### Run Tests with Coverage

```bash
pytest --cov=app --cov-report=html
```

This will generate an HTML coverage report in `htmlcov/index.html`.

## Test Configuration

- **Database**: Tests use an in-memory SQLite database (configured in `conftest.py`)
- **Fixtures**: Common test fixtures are defined in `conftest.py`:
  - `db` - Database session
  - `client` - FastAPI test client
  - `test_user` - Sample user fixture
  - `test_admin` - Admin user fixture
  - `test_category` - Sample category fixture
  - `test_product` - Sample product fixture
  - `test_address` - Sample address fixture
  - `test_cart` - Sample cart fixture
  - `test_order` - Sample order fixture
  - `auth_headers` - Authentication headers for test user
  - `admin_headers` - Authentication headers for admin user

## Test Coverage

The test suite covers:

1. **Repository Layer**: Database operations and queries
2. **Service Layer**: Business logic and validation
3. **API Layer**: HTTP endpoints and request/response handling
4. **Security**: Password hashing, JWT token generation, authentication/authorization
5. **Edge Cases**: Error handling, validation, unauthorized access

## Notes

- Each test runs in isolation with a fresh database
- Tests use fixtures to set up test data
- The test database is created and destroyed for each test function
- All tests are designed to be independent and can run in any order
