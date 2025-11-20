from sqlalchemy.orm import Session
from app.models import wishlistmodel as models, productmodel as product_model

def add_to_wishlist(db: Session, user_id: int, product_id: int):
    # Check if product exists
    product = db.query(product_model.Product).filter(product_model.Product.id == product_id).first()
    if not product:
        return None, "Product not found"

    # Check if already in wishlist
    existing = db.query(models.Wishlist).filter_by(user_id=user_id, product_id=product_id).first()
    if existing:
        return existing, "Already in wishlist"

    wishlist_item = models.Wishlist(user_id=user_id, product_id=product_id)
    db.add(wishlist_item)
    db.commit()
    db.refresh(wishlist_item)
    return wishlist_item, "Added to wishlist"


def get_user_wishlist(db: Session, user_id: int):
    return db.query(models.Wishlist).filter(models.Wishlist.user_id == user_id).all()


def remove_from_wishlist(db: Session, user_id: int, product_id: int):
    item = db.query(models.Wishlist).filter_by(user_id=user_id, product_id=product_id).first()
    if not item:
        return None
    db.delete(item)
    db.commit()
    return item
