from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user, admin_or_vendor_required
from app.models.usermodel import User
from app.models.ordermodel import Order
from app.models.productmodel import Product
from sqlalchemy import func

router = APIRouter(prefix="/admin/dashboard", tags=["Dashboard"])

@router.get("/stats/")
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_vendor_required)
):
    try:
        # Total products count
        if current_user.role == 'admin':
            total_products = db.query(Product).count()
        else:  # vendor
            total_products = db.query(Product).filter(Product.owner_id == current_user.id).count()

        # Total orders count
        total_orders = db.query(Order).count()

        # Pending orders count
        pending_orders = db.query(Order).filter(Order.status == 'pending').count()

        # Total revenue (only from delivered orders)
        revenue_result = db.query(func.sum(Order.total_amount)).filter(Order.status == 'delivered').first()
        total_revenue = revenue_result[0] or 0

        return {
            "total_products": total_products,
            "total_orders": total_orders,
            "pending_orders": pending_orders,
            "total_revenue": float(total_revenue)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching dashboard stats: {str(e)}")