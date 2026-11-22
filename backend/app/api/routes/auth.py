from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import AppSettings, CurrentUser, Repos, get_login_limiter
from app.api.schemas import LoginIn, NotificationOut, RegisterIn, TokenOut, UserOut
from app.core.errors import AuthError, Conflict, TooManyAttempts
from app.core.security import (
    LoginAttemptLimiter,
    create_access_token,
    hash_password,
    verify_password,
)
from app.db.models import User

router = APIRouter(prefix="/api", tags=["auth & users"])


@router.post("/auth/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def register(body: RegisterIn, repos: Repos, settings: AppSettings) -> TokenOut:
    if repos.users.get_by_email(body.email):
        raise Conflict("Аккаунт с таким e-mail уже есть")
    user = repos.users.add(
        User(
            email=body.email.lower(),
            full_name=body.full_name,
            password_hash=hash_password(body.password, settings.password_iterations),
            stars=0,
        )
    )
    repos.session.commit()
    return TokenOut(access_token=create_access_token(str(user.id), settings), user=UserOut.model_validate(user))


@router.post("/auth/login", response_model=TokenOut)
def login(
    body: LoginIn,
    repos: Repos,
    settings: AppSettings,
    limiter: Annotated[LoginAttemptLimiter, Depends(get_login_limiter)],
) -> TokenOut:
    key = body.email.lower()
    locked = limiter.seconds_locked(key)
    if locked:
        raise TooManyAttempts("Слишком много попыток. Попробуйте позже", retry_after=locked)
    user = repos.users.get_by_email(key)
    if user is None or not verify_password(body.password, user.password_hash):
        limiter.register_failure(key)
        raise AuthError("Неверный e-mail или пароль")  # same message: no account enumeration
    limiter.reset(key)
    return TokenOut(access_token=create_access_token(str(user.id), settings), user=UserOut.model_validate(user))


@router.get("/users/me", response_model=UserOut)
def me(user: CurrentUser) -> User:
    return user


@router.get("/users/me/notifications", response_model=list[NotificationOut])
def my_notifications(user: CurrentUser, repos: Repos):
    return repos.notifications.list_for_user(user.id)
