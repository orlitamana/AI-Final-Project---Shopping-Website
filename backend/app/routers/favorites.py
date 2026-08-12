from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.dependencies import get_current_user

router = APIRouter(prefix="/favorites", tags=["Favorites"])


@router.get("", response_model=schemas.ItemListResponse)
def list_favorites(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    favorites = (
        db.query(models.Item)
        .join(models.Favorite, models.Favorite.item_id == models.Item.id)
        .filter(models.Favorite.user_id == current_user.id)
        .order_by(models.Item.id)
        .all()
    )
    return schemas.ItemListResponse(
        count=len(favorites),
        items=[schemas.ItemOut.model_validate(i) for i in favorites],
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def add_favorite(
    payload: schemas.FavoriteAdd,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.query(models.Item).filter(models.Item.id == payload.item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found.")

    existing = db.query(models.Favorite).filter(
        models.Favorite.user_id == current_user.id,
        models.Favorite.item_id == payload.item_id,
    ).first()
    if existing:
        return {"detail": "Item is already in your favorites list."}

    db.add(models.Favorite(user_id=current_user.id, item_id=payload.item_id))
    db.commit()
    return {"detail": "Item added to favorites successfully."}


@router.delete("/{item_id}")
def remove_favorite(
    item_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    favorite = db.query(models.Favorite).filter(
        models.Favorite.user_id == current_user.id,
        models.Favorite.item_id == item_id,
    ).first()
    if not favorite:
        raise HTTPException(status_code=404, detail="Item not found in your favorites list.")

    db.delete(favorite)
    db.commit()
    return {"detail": "Item removed from favorites successfully."}
