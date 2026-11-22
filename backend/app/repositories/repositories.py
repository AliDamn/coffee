"""Concrete repositories for every aggregate."""
from __future__ import annotations

from collections.abc import Iterable, Sequence

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session, selectinload

from app.db.models import (
    Category,
    Notification,
    Order,
    OrderItem,
    Product,
    Store,
    Subscription,
    User,
)
from app.repositories.base import SQLAlchemyRepository


def _escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class UserRepository(SQLAlchemyRepository[User]):
    model = User

    def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(func.lower(User.email) == email.lower())
        return self.session.scalars(stmt).first()

    def add_stars(self, user: User, stars: int) -> None:
        """Atomic increment executed in SQL (no lost updates under concurrency)."""
        user.stars = User.stars + stars  # type: ignore[assignment]
        self.session.flush()
        self.session.refresh(user, ["stars"])

    def remove_stars(self, user: User, stars: int) -> None:
        user.stars = case((User.stars - stars < 0, 0), else_=User.stars - stars)  # type: ignore[assignment]
        self.session.flush()
        self.session.refresh(user, ["stars"])


class CategoryRepository(SQLAlchemyRepository[Category]):
    model = Category

    def get_by_slug(self, slug: str) -> Category | None:
        return self.session.scalars(select(Category).where(Category.slug == slug)).first()

    def list_all(self) -> Sequence[Category]:
        return self.session.scalars(select(Category).order_by(Category.id)).all()


class ProductRepository(SQLAlchemyRepository[Product]):
    model = Product

    def get_by_slug(self, slug: str) -> Product | None:
        stmt = select(Product).options(selectinload(Product.category)).where(Product.slug == slug)
        return self.session.scalars(stmt).first()

    def get_many_by_slugs(self, slugs: Iterable[str]) -> dict[str, Product]:
        stmt = select(Product).where(Product.slug.in_(list(slugs)))
        return {p.slug: p for p in self.session.scalars(stmt)}

    def search(
        self,
        *,
        category_slug: str | None = None,
        query: str | None = None,
        min_price: int | None = None,
        max_price: int | None = None,
        only_available: bool = True,
        limit: int = 100,
        offset: int = 0,
    ) -> Sequence[Product]:
        stmt = select(Product).join(Product.category).options(selectinload(Product.category))
        if category_slug:
            stmt = stmt.where(Category.slug == category_slug)
        if query:
            pattern = f"%{_escape_like(query)}%"
            stmt = stmt.where(
                Product.name.ilike(pattern, escape="\\") | Product.name_kz.ilike(pattern, escape="\\")
            )
        if min_price is not None:
            stmt = stmt.where(Product.price >= min_price)
        if max_price is not None:
            stmt = stmt.where(Product.price <= max_price)
        if only_available:
            stmt = stmt.where(Product.is_available.is_(True))
        stmt = stmt.order_by(Category.id, Product.id).limit(limit).offset(offset)
        return self.session.scalars(stmt).all()


class StoreRepository(SQLAlchemyRepository[Store]):
    model = Store

    def list_by_city(self, city: str | None = None) -> Sequence[Store]:
        stmt = select(Store).order_by(Store.city, Store.id)
        if city:
            stmt = stmt.where(Store.city == city)
        return self.session.scalars(stmt).all()


class OrderRepository(SQLAlchemyRepository[Order]):
    model = Order

    def _with_items(self):
        return select(Order).options(
            selectinload(Order.items).selectinload(OrderItem.product),
            selectinload(Order.payments),
        )

    def get_with_items(self, order_id: int) -> Order | None:
        return self.session.scalars(self._with_items().where(Order.id == order_id)).first()

    def get_for_user(self, order_id: int, user_id: int) -> Order | None:
        stmt = self._with_items().where(Order.id == order_id, Order.user_id == user_id)
        return self.session.scalars(stmt).first()

    def list_for_user(self, user_id: int, limit: int = 50) -> Sequence[Order]:
        stmt = self._with_items().where(Order.user_id == user_id).order_by(Order.id.desc()).limit(limit)
        return self.session.scalars(stmt).all()


class NotificationRepository(SQLAlchemyRepository[Notification]):
    model = Notification

    def list_for_user(self, user_id: int, limit: int = 50) -> Sequence[Notification]:
        stmt = (
            select(Notification)
            .where(Notification.user_id == user_id)
            .order_by(Notification.id.desc())
            .limit(limit)
        )
        return self.session.scalars(stmt).all()


class SubscriptionRepository(SQLAlchemyRepository[Subscription]):
    model = Subscription

    def get_by_email(self, email: str) -> Subscription | None:
        stmt = select(Subscription).where(func.lower(Subscription.email) == email.lower())
        return self.session.scalars(stmt).first()


class Repositories:
    """Convenience bundle so services receive all repositories over one session."""

    def __init__(self, session: Session) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.categories = CategoryRepository(session)
        self.products = ProductRepository(session)
        self.stores = StoreRepository(session)
        self.orders = OrderRepository(session)
        self.notifications = NotificationRepository(session)
        self.subscriptions = SubscriptionRepository(session)
