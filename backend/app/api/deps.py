"""FastAPI dependencies: DB session per request, current user, services."""
from __future__ import annotations

import hmac
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Header, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import AuthError, Forbidden
from app.core.security import LoginAttemptLimiter, decode_access_token
from app.db.database import Database
from app.db.models import User
from app.repositories.repositories import Repositories
from app.services.order_service import OrderService

_bearer = HTTPBearer(auto_error=False)


def get_settings_dep(request: Request) -> Settings:
    return request.app.state.settings


def get_db() -> Iterator[Session]:
    session = Database.instance().session_factory()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()  # uncommitted work is discarded here


DbSession = Annotated[Session, Depends(get_db)]
AppSettings = Annotated[Settings, Depends(get_settings_dep)]


def get_repos(db: DbSession) -> Repositories:
    return Repositories(db)


Repos = Annotated[Repositories, Depends(get_repos)]


def get_optional_user(
    db: DbSession,
    settings: AppSettings,
    creds: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> User | None:
    if creds is None:
        return None
    subject = decode_access_token(creds.credentials, settings)
    if subject is None or not subject.isdigit():
        raise AuthError("Сессия истекла, войдите снова")
    user = db.get(User, int(subject))
    if user is None:
        raise AuthError("Пользователь не найден")
    return user


def get_current_user(user: Annotated[User | None, Depends(get_optional_user)]) -> User:
    if user is None:
        raise AuthError("Нужно войти в аккаунт")
    return user


OptionalUser = Annotated[User | None, Depends(get_optional_user)]
CurrentUser = Annotated[User, Depends(get_current_user)]


def get_login_limiter(request: Request) -> LoginAttemptLimiter:
    return request.app.state.login_limiter


def get_order_service(db: DbSession, request: Request) -> OrderService:
    return OrderService(db, request.app.state.event_bus)


def require_admin(
    settings: AppSettings, x_admin_key: Annotated[str | None, Header()] = None
) -> None:
    if not x_admin_key or not hmac.compare_digest(x_admin_key, settings.admin_api_key):
        raise Forbidden("Нужен ключ администратора")
