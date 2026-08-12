import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app import models, schemas
from app.database import get_db
from app.enums import FilterOperator
from app.redis_client import redis_client

router = APIRouter(prefix="/items", tags=["Items"])

ITEMS_CACHE_KEY = "items:all"
ITEMS_CACHE_TTL = 300  # 5 minutes


def invalidate_items_cache() -> None:
    redis_client.delete(ITEMS_CACHE_KEY)


def _apply_numeric_filter(query, column, op: Optional[FilterOperator], value: Optional[float]):
    if op is None or value is None:
        return query
    if op == FilterOperator.GT:
        return query.filter(column > value)
    if op == FilterOperator.LT:
        return query.filter(column < value)
    if op == FilterOperator.EQ:
        return query.filter(column == value)
    return query


@router.get("", response_model=schemas.ItemListResponse)
def list_items(
    names: Optional[List[str]] = Query(default=None, description="Search words to match in item name"),
    stock_op: Optional[FilterOperator] = Query(default=None),
    stock_value: Optional[int] = Query(default=None),
    price_op: Optional[FilterOperator] = Query(default=None),
    price_value: Optional[float] = Query(default=None),
    db: Session = Depends(get_db),
):
    is_unfiltered = not names and stock_op is None and price_op is None

    if is_unfiltered:
        cached = redis_client.get(ITEMS_CACHE_KEY)
        if cached:
            data = json.loads(cached)
            return schemas.ItemListResponse(**data)

    query = db.query(models.Item)

    if names:
        conditions = [models.Item.name.ilike(f"%{word}%") for word in names]
        query = query.filter(or_(*conditions))

    query = _apply_numeric_filter(query, models.Item.stock, stock_op, stock_value)
    query = _apply_numeric_filter(query, models.Item.price, price_op, price_value)

    items = query.order_by(models.Item.id).all()
    # Note: an empty result is returned as a normal 200 response (count=0) rather
    # than a 404, so the frontend can display a friendly "no items found" notice
    # inline next to the search bar instead of an error state.

    response = schemas.ItemListResponse(
        count=len(items),
        items=[schemas.ItemOut.model_validate(i) for i in items],
    )

    if is_unfiltered:
        redis_client.setex(ITEMS_CACHE_KEY, ITEMS_CACHE_TTL, response.model_dump_json())

    return response


@router.get("/{item_id}", response_model=schemas.ItemOut)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found.")
    return item
