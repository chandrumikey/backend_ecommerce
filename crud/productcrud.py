from sqlalchemy.orm import Session
from app.models import productmodel as models
from app.schema import productschema as schemas
from fastapi import HTTPException, status

def create_product(db: Session, product: schemas.ProductCreate, user_id: int):
    data = product.dict()
    data["image_url"] = str(data["image_url"]) if data.get("image_url") else None
    db_product = models.Product(**data, owner_id=user_id)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product(db: Session, product_id: int, product: schemas.ProductUpdate, current_user):
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    # ✅ Vendor can update only own product, admin can update all
    if current_user.role == "vendor" and db_product.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    for field, value in product.dict(exclude_unset=True).items():
        setattr(db_product, field, value)

    db.commit()
    db.refresh(db_product)
    return db_product

def delete_product(db: Session, product_id: int, current_user):
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    if current_user.role == "vendor" and db_product.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    db.delete(db_product)
    db.commit()
    return {"message": "Product deleted successfully"}

def get_all_products(db: Session):
    return db.query(models.Product).filter(models.Product.is_available == True).all()

def buy_product(db: Session, product_id: int, current_user):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product or not product.is_available:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not available")

    if product.stock <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Out of stock")

    # reduce stock
    product.stock -= 1
    if product.stock == 0:
        product.is_available = False

    db.commit()
    db.refresh(product)
    return {"message": f"You purchased {product.name} successfully!"}
