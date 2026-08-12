import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field

from app.enums import OrderStatus


# ---------- Auth / User ----------
class UserCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    country: str
    city: str
    username: str
    password: str = Field(min_length=6)


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    country: str
    city: str
    username: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Items ----------
class ItemOut(BaseModel):
    id: int
    name: str
    price: float
    stock: int
    description: Optional[str] = None

    class Config:
        from_attributes = True


class ItemListResponse(BaseModel):
    count: int
    items: List[ItemOut]


# ---------- Favorites ----------
class FavoriteAdd(BaseModel):
    item_id: int


# ---------- Orders ----------
class OrderItemIn(BaseModel):
    item_id: int
    quantity: int = Field(gt=0)


class OrderItemOut(BaseModel):
    item_id: int
    item_name: str
    quantity: int
    price_at_order: float

    class Config:
        from_attributes = True


class OrderOut(BaseModel):
    id: int
    user_id: int
    order_date: datetime.datetime
    shipping_address: str
    status: OrderStatus
    total_price: float
    items: List[OrderItemOut]

    class Config:
        from_attributes = True


# ---------- Chat ----------
class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    prompts_used: int
    prompts_remaining: int


# ---------- ML ----------
class ChurnPrediction(BaseModel):
    user_id: int
    churn_probability: float
    will_churn: bool
    predicted_total_spend: float
