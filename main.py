from fastapi import FastAPI, Depends
from app.routes import user_routes 
from app.routes import wishlist_routes
from app.routes import product_routes
from app.routes import dashboard_routes
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine,Base
from app.routes import order_routes

Base.metadata.create_all(bind=engine)


app = FastAPI(title="Product")

# Enhanced CORS configuration
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",  # Vite default port
    "http://127.0.0.1:5173",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:5174",  # Alternative Vite port
    "http://127.0.0.1:5174",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
    expose_headers=["*"]   # Expose all headers
)
app.include_router(user_routes.router)
app.include_router(order_routes.router)
app.include_router(product_routes.router)
app.include_router(wishlist_routes.router)
app.include_router(dashboard_routes.router) 

