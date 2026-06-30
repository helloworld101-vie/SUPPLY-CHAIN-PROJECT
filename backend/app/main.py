from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

# Import all models to ensure they're registered with Base.metadata
from app.models import ingredient, supplier, user, inventory, purchase_order, stock_transaction, forecast

# Import routers
from app.api.endpoints import (
    ingredients, suppliers, categories, users,
    inventory as inventory_router, purchase_orders,
    stock_transactions, auth, dashboard
)

app = FastAPI(
    title="Restaurant Supply Chain Management API",
    description="API for managing restaurant supply chain: ingredients, suppliers, inventory, purchase orders.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

cors_origins = (
    settings.CORS_ORIGINS
    if isinstance(settings.CORS_ORIGINS, list)
    else [settings.CORS_ORIGINS]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check
@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok", "version": "1.0.0"}

@app.get("/", include_in_schema=False)
def read_root():
    return {"message": "Welcome to SCM API. Visit /docs for API documentation."}

# Register all API Routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Dashboard"])
app.include_router(ingredients.router, prefix="/api/v1/ingredients", tags=["Ingredients"])
app.include_router(suppliers.router, prefix="/api/v1/suppliers", tags=["Suppliers"])
app.include_router(categories.router, prefix="/api/v1/categories", tags=["Categories"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(inventory_router.router, prefix="/api/v1/inventory", tags=["Inventory"])
app.include_router(purchase_orders.router, prefix="/api/v1/purchase-orders", tags=["Purchase Orders"])
app.include_router(stock_transactions.router, prefix="/api/v1/stock-transactions", tags=["Stock Transactions"])
