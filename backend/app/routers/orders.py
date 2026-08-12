import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.dependencies import get_current_user
from app.enums import OrderStatus
from app.routers.items import invalidate_items_cache

router = APIRouter(prefix="/orders", tags=["Orders"])


class ShippingAddressUpdate(BaseModel):
    shipping_address: str


def _get_temp_order(db: Session, user_id: int) -> models.Order:
    return db.query(models.Order).filter(
        models.Order.user_id == user_id, models.Order.status == OrderStatus.TEMP
    ).first()


def _order_to_out(order: models.Order) -> schemas.OrderOut:
    return schemas.OrderOut(
        id=order.id,
        user_id=order.user_id,
        order_date=order.order_date,
        shipping_address=order.shipping_address,
        status=order.status,
        total_price=order.total_price,
        items=[
            schemas.OrderItemOut(
                item_id=oi.item_id,
                item_name=oi.item.name,
                quantity=oi.quantity,
                price_at_order=oi.price_at_order,
            )
            for oi in order.items
        ],
    )


@router.get("", response_model=List[schemas.OrderOut])
def list_orders(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    orders = (
        db.query(models.Order)
        .filter(models.Order.user_id == current_user.id)
        .order_by(models.Order.status.asc(), models.Order.order_date.desc())
        .all()
    )
    # TEMP sorts before CLOSE alphabetically is wrong ("CLOSE" < "TEMP"), so sort manually.
    orders.sort(key=lambda o: (o.status != OrderStatus.TEMP, o.order_date), reverse=False)
    return [_order_to_out(o) for o in orders]


@router.get("/{order_id}", response_model=schemas.OrderOut)
def get_order(
    order_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = db.query(models.Order).filter(
        models.Order.id == order_id, models.Order.user_id == current_user.id
    ).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    return _order_to_out(order)


@router.post("/temp/items", response_model=schemas.OrderOut)
def add_item_to_temp_order(
    payload: schemas.OrderItemIn,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.query(models.Item).filter(models.Item.id == payload.item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found.")

    if item.stock <= 0:
        raise HTTPException(
            status_code=400,
            detail=f"'{item.name}' is out of stock and cannot be added to your order.",
        )

    if payload.quantity > item.stock:
        raise HTTPException(
            status_code=400,
            detail=f"Only {item.stock} unit(s) of '{item.name}' are available in stock.",
        )

    order = _get_temp_order(db, current_user.id)
    if not order:
        order = models.Order(
            user_id=current_user.id,
            shipping_address=current_user.address,
            status=OrderStatus.TEMP,
        )
        db.add(order)
        db.flush()  # get order.id

    order_item = db.query(models.OrderItem).filter(
        models.OrderItem.order_id == order.id, models.OrderItem.item_id == item.id
    ).first()

    if order_item:
        order_item.quantity = payload.quantity
        order_item.price_at_order = item.price
    else:
        order_item = models.OrderItem(
            order_id=order.id,
            item_id=item.id,
            quantity=payload.quantity,
            price_at_order=item.price,
        )
        db.add(order_item)

    db.commit()
    db.refresh(order)
    return _order_to_out(order)


@router.delete("/temp/items/{item_id}", response_model=schemas.OrderOut)
def remove_item_from_temp_order(
    item_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = _get_temp_order(db, current_user.id)
    if not order:
        raise HTTPException(status_code=404, detail="You don't have a pending order.")

    order_item = db.query(models.OrderItem).filter(
        models.OrderItem.order_id == order.id, models.OrderItem.item_id == item_id
    ).first()
    if not order_item:
        raise HTTPException(status_code=404, detail="Item not found in your pending order.")

    db.delete(order_item)
    db.flush()

    remaining = db.query(models.OrderItem).filter(models.OrderItem.order_id == order.id).count()
    if remaining == 0:
        db.delete(order)
        db.commit()
        return schemas.OrderOut(
            id=0, user_id=current_user.id, order_date=datetime.datetime.utcnow(),
            shipping_address=current_user.address, status=OrderStatus.TEMP,
            total_price=0.0, items=[],
        )

    db.commit()
    db.refresh(order)
    return _order_to_out(order)


@router.delete("/temp")
def delete_temp_order(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = _get_temp_order(db, current_user.id)
    if not order:
        raise HTTPException(status_code=404, detail="You don't have a pending order.")
    db.delete(order)
    db.commit()
    return {"detail": "Pending order deleted successfully."}


@router.patch("/temp/address", response_model=schemas.OrderOut)
def update_temp_order_address(
    payload: ShippingAddressUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = _get_temp_order(db, current_user.id)
    if not order:
        raise HTTPException(status_code=404, detail="You don't have a pending order.")
    order.shipping_address = payload.shipping_address
    db.commit()
    db.refresh(order)
    return _order_to_out(order)


@router.post("/temp/purchase", response_model=schemas.OrderOut)
def purchase_temp_order(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = _get_temp_order(db, current_user.id)
    if not order or not order.items:
        raise HTTPException(status_code=400, detail="You don't have any items in your pending order.")

    # Re-validate stock right before purchase (stock may have changed).
    for oi in order.items:
        item = db.query(models.Item).filter(models.Item.id == oi.item_id).first()
        if not item or item.stock < oi.quantity:
            available = item.stock if item else 0
            raise HTTPException(
                status_code=400,
                detail=f"Not enough stock for '{item.name if item else oi.item_id}'. "
                       f"Available: {available}, requested: {oi.quantity}.",
            )

    for oi in order.items:
        item = db.query(models.Item).filter(models.Item.id == oi.item_id).first()
        item.stock -= oi.quantity

    order.status = OrderStatus.CLOSE
    order.order_date = datetime.datetime.utcnow()
    db.commit()
    db.refresh(order)

    invalidate_items_cache()

    return _order_to_out(order)
