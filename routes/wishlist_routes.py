from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schema import wishlistschema as schemas
from app.crud import wishlistcrud as crud
from app.core.database import get_db
from app.core.auth import get_current_active_user
from app.models.usermodel import User

router = APIRouter(prefix="/wishlist", tags=["Wishlist"])

# ✅ Add product to wishlist
@router.post("/add/{product_id}", response_model=schemas.WishlistResponse)
def add_to_wishlist(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    wishlist_item, message = crud.add_to_wishlist(db, current_user.id, product_id)
    if wishlist_item is None:
        raise HTTPException(status_code=404, detail=message)
    return wishlist_item

# ✅ Get all wishlist items for current user
@router.get("/", response_model=list[schemas.WishlistResponse])
def get_wishlist(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    wishlist = crud.get_user_wishlist(db, current_user.id)
    return wishlist

# ✅ Remove item from wishlist
@router.delete("/remove/{product_id}")
def remove_from_wishlist(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    item = crud.remove_from_wishlist(db, current_user.id, product_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found in wishlist")
    return {"message": "Removed from wishlist"}
