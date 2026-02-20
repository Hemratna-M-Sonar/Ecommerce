from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.middleware import logging_middleware

# Routes
from app.modules.auth.api import router as auth_router
from app.modules.users.api import router as users_router
from app.modules.products.api import router as product_router
from app.modules.orders.api import router as orders_router
from app.modules.reviews.api import router as reviews_router
from app.modules.payments.api import router as payments_router

app = FastAPI(
    title = settings.APP_NAME,
    debug = settings.DEBUG,
)

app.middleware("http")(logging_middleware)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# adding routers
app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(product_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")
app.include_router(reviews_router, prefix="/api/v1")
app.include_router(payments_router, prefix="/api/v1")

@app.get("/health")
def health_check():
    return {"status": "ok"}

