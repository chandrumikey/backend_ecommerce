from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app import models
from app.schema import order_schema as schemas
from app.core.database import get_db
from app.core.auth import get_current_user, admin_or_vendor_required, user_only
from app.models.ordermodel  import Order
from app.core.auth import admin_or_vendor_required
from app.utils.email_utils import send_email

router = APIRouter(prefix="/orders", tags=["Orders"])

# ✅ Create a new order (only logged-in user)
@router.post("/", response_model=schemas.OrderResponse)
def create_order(
    order: schemas.OrderCreate,
    db: Session = Depends(get_db),
    current_user=Depends(user_only)  # ✅ injects the logged-in user
):
    """Create a new order for the current user"""
    db_order = Order(
        user_id=current_user.id,  # ✅ now you get the user’s ID correctly
        total_amount=order.total_amount,
        status=order.status
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order


# ✅ Get all orders (admin or vendor only)
@router.get("/", response_model=List[schemas.OrderResponse])
def get_orders(
    db: Session = Depends(get_db),
    current_user=Depends(admin_or_vendor_required)
):
    return db.query(Order).all()


# ✅ Get a specific order by ID
@router.get("/{order_id}", response_model=schemas.OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(admin_or_vendor_required)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


# ✅ Update an order (admin/vendor only)
@router.put("/{order_id}", response_model=schemas.OrderResponse)
def update_order(
    order_id: int,
    updated: schemas.OrderCreate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_or_vendor_required)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    order.total_amount = updated.total_amount
    order.status = updated.status
    db.commit()
    db.refresh(order)
    return order


# ✅ Delete an order (admin/vendor only)
@router.delete("/{order_id}")
def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(admin_or_vendor_required)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    db.delete(order)
    db.commit()
    return {"message": "Order deleted successfully"}


@router.put("/deliver/{order_id}", response_model=schemas.OrderResponse)
def mark_order_delivered(order_id: int, db: Session = Depends(get_db), current_user=Depends(admin_or_vendor_required)):
    """Mark an order as delivered and notify the user by email."""
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    order.status = models.OrderStatus.delivered
    db.commit()
    db.refresh(order)

    # Get user info
    user = db.query(models.User).filter(models.User.id == order.user_id).first()
    if user and user.email:
        subject = f"Your Order #{order.id} Has Been Delivered!"
        body = f"""
        <h3>Hello {user.name},</h3>
        <p>We’re happy to let you know that your order <strong>#{order.id}</strong> has been successfully delivered!</p>
        <p>Thank you for shopping with us ❤️</p>
        <p>– Team Sarbajira Software</p>
        """
        send_email(user.email, subject, body)

    return order