# Ecommerce Backend API

A comprehensive ecommerce backend built with FastAPI, SQLAlchemy, and MySQL following a modular monolith architecture.

## Features

### ✅ Authentication & Authorization
- User registration and login
- JWT-based authentication
- Role-based access control (Admin/Customer)
- Password hashing with bcrypt

### ✅ User Management
- User profile management
- Address management (CRUD operations)
- Set default address
- User roles (admin/customer)

### ✅ Product Management
- Product CRUD operations (Admin)
- Category management (Admin)
- Product search and filtering
- Pagination support
- Product images support
- Price range filtering
- Category filtering

### ✅ Shopping Cart
- Add items to cart
- View cart with totals
- Update item quantities
- Remove items from cart
- Clear cart

### ✅ Order Management
- Place orders from cart
- View order history
- Get order details
- Cancel orders
- Order status tracking
- Admin order management

### ✅ Reviews & Ratings
- Product reviews and ratings (1-5 stars)
- View product reviews
- Update/delete own reviews
- Product review statistics
- Average rating calculation

### ✅ Payment Processing
- Payment creation and tracking
- Multiple payment methods support
- Payment status management
- Transaction ID tracking
- Payment gateway integration ready

## API Endpoints

### Authentication (`/api/v1/auth`)
- `POST /register` - Register new user
- `POST /login` - User login (returns JWT token)

### Users (`/api/v1/users`)
- `GET /me` - Get current user profile
- `PUT /me` - Update user profile
- `GET /addresses` - List user addresses
- `POST /addresses` - Create new address
- `PUT /addresses/{address_id}` - Update address
- `PATCH /addresses/{address_id}/set-default` - Set default address
- `DELETE /addresses/{address_id}` - Delete address

### Products (`/api/v1/products`)
**Public:**
- `GET /` - List products (with pagination, search, filters)
- `GET /{product_id}` - Get product details
- `GET /categories` - List all categories

**Admin:**
- `POST /` - Create product
- `PUT /{product_id}` - Update product
- `DELETE /{product_id}` - Delete product (soft delete)
- `POST /categories` - Create category
- `PUT /categories/{category_id}` - Update category
- `DELETE /categories/{category_id}` - Delete category

**Query Parameters for GET /products:**
- `page` - Page number (default: 1)
- `page_size` - Items per page (default: 10, max: 100)
- `category_id` - Filter by category
- `search` - Search in name/description
- `min_price` - Minimum price filter
- `max_price` - Maximum price filter

### Orders (`/api/v1/orders`)
**Cart Operations:**
- `GET /cart` - Get user's cart
- `POST /cart` - Add item to cart
- `PUT /cart/{item_id}` - Update cart item quantity
- `DELETE /cart/{item_id}` - Remove item from cart
- `DELETE /cart` - Clear cart

**Order Operations:**
- `POST /place` - Place order from cart
- `GET /` - List user orders
- `GET /{order_id}` - Get order details
- `PATCH /{order_id}/cancel` - Cancel order

**Admin:**
- `GET /admin/all` - List all orders
- `PATCH /admin/{order_id}/status` - Update order status

### Reviews (`/api/v1/reviews`)
- `POST /` - Create product review
- `PUT /{review_id}` - Update own review
- `DELETE /{review_id}` - Delete own review
- `GET /product/{product_id}` - Get product reviews
- `GET /product/{product_id}/stats` - Get review statistics

**Query Parameters:**
- `limit` - Limit number of reviews returned (max: 100)

### Payments (`/api/v1/payments`)
- `POST /` - Create payment for order
- `POST /process/{order_id}` - Process payment
- `GET /order/{order_id}` - Get payment by order ID

**Admin:**
- `PATCH /{payment_id}` - Update payment status

## Database Models

### User
- id, email, password_hash, name, role, is_active, created_at, updated_at

### Address
- id, user_id, line1, line2, city, state, postal_code, country, is_default, created_at

### Category
- id, name

### Product
- id, name, description, price, stock, is_active, image_url, category_id, created_at

### Cart & CartItem
- Cart: id, user_id
- CartItem: id, cart_id, product_id, quantity

### Order & OrderItem
- Order: id, user_id, total_amount, status, created_at
- OrderItem: id, order_id, product_id, quantity, price

### Review
- id, user_id, product_id, rating (1-5), comment, created_at, updated_at

### Payment
- id, order_id, amount, payment_method, status, transaction_id, payment_gateway_response, created_at, updated_at, paid_at

## Setup Instructions

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file with the following variables:
```
APP_NAME=Ecommerce API
ENV=development
DEBUG=True
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_NAME=ecommerce_db
```

3. Run database migrations:
```bash
alembic upgrade head
```

4. Start the server:
```bash
uvicorn app.main:app --reload
```

## Architecture

The project follows a **modular monolith** architecture:

```
app/
├── core/           # Core configurations and utilities
│   ├── config.py   # Settings and configuration
│   ├── dependencies.py  # Dependency injection
│   ├── security.py # Security utilities (JWT, password hashing)
│   └── middleware.py # Custom middleware
├── db/             # Database configuration
│   ├── base.py     # Base model and imports
│   └── session.py  # Database session management
├── models/         # SQLAlchemy models
├── modules/        # Feature modules
│   ├── auth/       # Authentication module
│   ├── users/      # User management module
│   ├── products/   # Product management module
│   ├── orders/     # Order and cart module
│   ├── reviews/    # Reviews and ratings module
│   └── payments/   # Payment processing module
└── main.py         # FastAPI application entry point
```

Each module follows a consistent structure:
- `api.py` - API routes/endpoints
- `schemas.py` - Pydantic models for request/response validation
- `service.py` - Business logic
- `repository.py` - Data access layer

## Order Status Flow

1. **PLACED** - Order created
2. **CONFIRMED** - Payment completed
3. **PROCESSING** - Order being prepared
4. **SHIPPED** - Order shipped
5. **DELIVERED** - Order delivered
6. **CANCELLED** - Order cancelled

## Payment Methods

- CREDIT_CARD
- DEBIT_CARD
- PAYPAL
- BANK_TRANSFER
- CASH_ON_DELIVERY

## Payment Status

- PENDING - Payment initiated
- PROCESSING - Payment being processed
- COMPLETED - Payment successful
- FAILED - Payment failed
- REFUNDED - Payment refunded

## Security Features

- Password hashing with bcrypt
- JWT token-based authentication
- Role-based access control
- Input validation with Pydantic
- SQL injection protection via SQLAlchemy ORM

## Testing

The API can be tested using:
- FastAPI automatic docs at `/docs`
- Swagger UI at `/docs`
- ReDoc at `/redoc`

## Future Enhancements

- Email notifications
- Order tracking with shipping providers
- Inventory management alerts
- Discount codes and coupons
- Wishlist functionality
- Product recommendations
- Analytics and reporting
