import datetime

from sqlalchemy.orm import Session

from app import models
from app.enums import OrderStatus


def build_user_features(db: Session, user: models.User) -> dict:
    closed_orders = (
        db.query(models.Order)
        .filter(models.Order.user_id == user.id, models.Order.status == OrderStatus.CLOSE)
        .all()
    )

    num_orders = len(closed_orders)
    total_spent = round(sum(o.total_price for o in closed_orders), 2)
    avg_order_value = round(total_spent / num_orders, 2) if num_orders else 0.0

    if closed_orders:
        last_order_date = max(o.order_date for o in closed_orders)
        days_since_last_order = (datetime.datetime.utcnow() - last_order_date).days
    else:
        days_since_last_order = 365  # never purchased -> treat as fully inactive

    favorites_count = db.query(models.Favorite).filter(models.Favorite.user_id == user.id).count()

    return {
        "num_orders": num_orders,
        "total_spent": total_spent,
        "avg_order_value": avg_order_value,
        "days_since_last_order": days_since_last_order,
        "favorites_count": favorites_count,
    }
