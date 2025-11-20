from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schema import productschema as schemas
from app.crud import productcrud as crud
from app.core.auth import get_current_user, admin_or_vendor_required, user_only
from app.core.database import get_db

router = APIRouter(prefix="/products", tags=["Products"])

# 🛒 1. Everyone can view products
@router.get("/", response_model=list[schemas.ProductResponse])
def get_products(db: Session = Depends(get_db)):
    return crud.get_all_products(db)


# 👨‍💼 2. Only Admin or Vendor can create products
@router.post("/", response_model=schemas.ProductResponse)
def create_product(
    product: schemas.ProductCreate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_or_vendor_required)
):
    return crud.create_product(db, product, current_user.id)


# 🧰 3. Only Admin or Vendor can update products
@router.put("/{product_id}", response_model=schemas.ProductResponse)
def update_product(
    product_id: int,
    product: schemas.ProductUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_or_vendor_required)
):
    return crud.update_product(db, product_id, product, current_user)


# 🗑️ 4. Only Admin or Vendor can delete products
@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(admin_or_vendor_required)
):
    return crud.delete_product(db, product_id, current_user)


# 💵 5. User can buy a product
@router.post("/{product_id}/buy")
def buy_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(user_only)
):
    return crud.buy_product(db, product_id, current_user)
