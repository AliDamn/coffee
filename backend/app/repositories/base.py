"""Repository pattern: the only layer that talks to the ORM/SQL.

Every query is built with SQLAlchemy expressions, so values are always sent as bound
parameters (no string-concatenated SQL anywhere in the code base).
"""
from __future__ import annotations

from collections.abc import Sequence
from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Base

ModelT = TypeVar("ModelT", bound=Base)


class SQLAlchemyRepository(Generic[ModelT]):
    model: type[ModelT]

    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, entity_id: int) -> ModelT | None:
        return self.session.get(self.model, entity_id)

    def add(self, entity: ModelT) -> ModelT:
        self.session.add(entity)
        self.session.flush()  # assigns the primary key inside the current transaction
        return entity

    def list(self, limit: int = 100, offset: int = 0) -> Sequence[ModelT]:
        stmt = select(self.model).order_by(self.model.id).limit(limit).offset(offset)  # type: ignore[attr-defined]
        return self.session.scalars(stmt).all()

    def delete(self, entity: ModelT) -> None:
        self.session.delete(entity)
        self.session.flush()
