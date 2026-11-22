from sqlalchemy import inspect

from app.core.config import get_settings
from app.core.security import (
    LoginAttemptLimiter,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.db.models import Base


def test_password_hash_roundtrip():
    stored = hash_password("steppe-wind-42", 1000)
    assert stored.startswith("pbkdf2_sha256$1000$")
    assert verify_password("steppe-wind-42", stored)
    assert not verify_password("wrong", stored)
    assert hash_password("same", 1000) != hash_password("same", 1000)  # random salt


def test_verify_rejects_garbage():
    assert not verify_password("x", "not-a-hash")
    assert not verify_password("x", "md5$1$a$b")


def test_token_roundtrip_and_tamper():
    settings = get_settings()
    token = create_access_token("42", settings)
    assert decode_access_token(token, settings) == "42"
    assert decode_access_token(token[:-2] + "xx", settings) is None
    assert decode_access_token("garbage", settings) is None


def test_limiter_locks_then_expires():
    now = [0.0]
    limiter = LoginAttemptLimiter(max_attempts=3, lock_seconds=900, clock=lambda: now[0])
    for _ in range(3):
        assert limiter.seconds_locked("a") == 0
        limiter.register_failure("a")
    assert limiter.seconds_locked("a") == 901
    assert limiter.seconds_locked("b") == 0
    now[0] = 901
    assert limiter.seconds_locked("a") == 0
    limiter.register_failure("a")
    limiter.reset("a")
    limiter.register_failure("a")
    limiter.register_failure("a")
    assert limiter.seconds_locked("a") == 0


def test_schema_sql_matches_orm_models(database):
    """sql/schema.sql and app/db/models.py describe the same tables and columns."""
    inspector = inspect(database.engine)
    assert set(inspector.get_table_names()) == set(Base.metadata.tables)
    for name, table in Base.metadata.tables.items():
        sql_columns = {c["name"]: c for c in inspector.get_columns(name)}
        assert set(sql_columns) == set(table.columns.keys()), name
        for column in table.columns:
            assert sql_columns[column.name]["nullable"] == column.nullable or column.primary_key, (
                f"{name}.{column.name} nullability differs"
            )
        sql_fks = {(fk["referred_table"], tuple(fk["constrained_columns"])) for fk in inspector.get_foreign_keys(name)}
        orm_fks = {(fk.column.table.name, (fk.parent.name,)) for fk in table.foreign_keys}
        assert sql_fks == orm_fks, name
