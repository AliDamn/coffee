"""Request/response models. Input is validated here before it reaches services."""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

Slug = Field(pattern=r"^[a-z0-9-]{1,60}$")


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---- auth / users ----
class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=100)

    @field_validator("full_name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Имя не может быть пустым")
        return v


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserOut(ORMModel):
    id: int
    email: str
    full_name: str
    stars: int


class TokenOut(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    user: UserOut


class NotificationOut(ORMModel):
    id: int
    order_id: int | None
    message: str
    is_read: bool
    created_at: datetime


# ---- catalog ----
class CategoryOut(ORMModel):
    slug: str
    name: str
    map_location: str | None


class ProductOut(BaseModel):
    slug: str
    name: str
    name_kz: str
    description: str
    kind: str
    price: int
    size_ml: int | None
    weight_g: int | None
    is_available: bool
    category: str

    @classmethod
    def from_product(cls, p) -> ProductOut:
        return cls(
            slug=p.slug, name=p.name, name_kz=p.name_kz, description=p.description,
            kind=p.kind, price=p.price, size_ml=p.size_ml, weight_g=p.weight_g,
            is_available=p.is_available, category=p.category.slug,
        )


class ProductCreateIn(BaseModel):
    kind: Literal["drink", "food", "beans", "gift"]
    category_slug: str = Slug
    slug: str = Slug
    name: str = Field(min_length=1, max_length=100)
    name_kz: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=1000)
    price: int = Field(gt=0, le=1_000_000)
    size_ml: int | None = Field(default=None, gt=0)
    weight_g: int | None = Field(default=None, gt=0)


class StoreOut(BaseModel):
    id: int
    city: str
    name: str
    address: str
    opens_at: str
    closes_at: str
    tags: list[str]

    @classmethod
    def from_store(cls, s) -> StoreOut:
        return cls(
            id=s.id, city=s.city, name=s.name, address=s.address,
            opens_at=s.opens_at, closes_at=s.closes_at,
            tags=[t for t in s.tags.split(",") if t],
        )


# ---- orders ----
class OrderLineIn(BaseModel):
    product_slug: str = Slug
    quantity: int = Field(ge=1, le=99)


class OrderCreateIn(BaseModel):
    items: list[OrderLineIn] = Field(min_length=1, max_length=50)
    payment_method: Literal["kaspi", "card"] = "kaspi"
    promo_code: str | None = Field(default=None, max_length=20, pattern=r"^[A-Za-z0-9]+$")


class OrderItemOut(BaseModel):
    product_slug: str
    name: str
    quantity: int
    unit_price: int


class OrderOut(BaseModel):
    id: int
    status: str
    subtotal: int
    discount: int
    total: int
    promo_code: str | None
    payment_method: str
    stars_earned: int
    created_at: datetime
    items: list[OrderItemOut]

    @classmethod
    def from_order(cls, o) -> OrderOut:
        return cls(
            id=o.id, status=o.status, subtotal=o.subtotal, discount=o.discount, total=o.total,
            promo_code=o.promo_code, payment_method=o.payment_method,
            stars_earned=o.stars_earned, created_at=o.created_at,
            items=[
                OrderItemOut(
                    product_slug=i.product.slug, name=i.product.name,
                    quantity=i.quantity, unit_price=i.unit_price,
                )
                for i in o.items
            ],
        )


# ---- misc ----
class SubscriptionIn(BaseModel):
    email: EmailStr


class MessageOut(BaseModel):
    status: str
