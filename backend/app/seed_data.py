from sqlalchemy.orm import Session

from app import models

DEMO_ITEMS = [
    {"name": "Sunglasses - Aviator", "price": 49.99, "stock": 25,
     "description": "UV-protected classic aviator sunglasses."},
    {"name": "Sunscreen SPF 50", "price": 14.50, "stock": 60,
     "description": "Broad spectrum sunscreen lotion, 200ml."},
    {"name": "Wooden Dining Table", "price": 349.00, "stock": 5,
     "description": "6-seat solid oak dining table."},
    {"name": "Foldable Table", "price": 89.90, "stock": 0,
     "description": "Compact foldable table for outdoor use. Currently out of stock."},
    {"name": "Basketball - Official Size", "price": 29.99, "stock": 40,
     "description": "Official size 7 basketball, circumference ~75cm, diameter ~24cm."},
    {"name": "Running Shoes", "price": 79.99, "stock": 33,
     "description": "Lightweight breathable running shoes."},
    {"name": "Wireless Headphones", "price": 129.00, "stock": 18,
     "description": "Over-ear wireless headphones with noise cancellation."},
    {"name": "Coffee Maker", "price": 59.90, "stock": 22,
     "description": "12-cup drip coffee maker."},
    {"name": "Yoga Mat", "price": 24.99, "stock": 50,
     "description": "Non-slip yoga mat, 6mm thick."},
    {"name": "Backpack - 30L", "price": 45.00, "stock": 17,
     "description": "Durable 30L travel backpack."},
    {"name": "Smart Watch", "price": 199.99, "stock": 12,
     "description": "Fitness tracking smart watch with heart-rate monitor."},
    {"name": "Sun Hat", "price": 19.99, "stock": 0,
     "description": "Wide-brim sun hat. Currently out of stock."},
]


def seed_items_if_empty(db: Session) -> None:
    if db.query(models.Item).count() > 0:
        return
    for item in DEMO_ITEMS:
        db.add(models.Item(**item))
    db.commit()
