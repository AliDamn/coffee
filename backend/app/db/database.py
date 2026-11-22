"""Database connection management — Singleton pattern.

One ``Database`` object per process owns the SQLAlchemy ``Engine`` (and therefore
its connection pool) and the ``sessionmaker``. Creating several engines would mean
several pools fighting over the same connections, so the class guarantees a single
shared instance (double-checked locking for thread safety).
"""
from __future__ import annotations

import threading
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool


def _enable_sqlite_foreign_keys(dbapi_connection, _record) -> None:  # pragma: no cover - driver hook
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


class Database:
    _instance: Database | None = None
    _lock = threading.Lock()

    engine: Engine
    session_factory: sessionmaker[Session]
    url: str

    def __new__(cls, url: str | None = None, echo: bool = False) -> Database:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._setup(url or cls._default_url(), echo)
                    cls._instance = instance
        return cls._instance

    @staticmethod
    def _default_url() -> str:
        from app.core.config import get_settings

        return get_settings().database_url

    def _setup(self, url: str, echo: bool) -> None:
        self.url = url
        kwargs: dict = {"echo": echo}
        if url.startswith("sqlite"):
            kwargs["connect_args"] = {"check_same_thread": False}
            if url in ("sqlite://", "sqlite:///:memory:"):
                kwargs["poolclass"] = StaticPool  # keep one in-memory DB alive
        else:
            kwargs.update(pool_size=10, max_overflow=20, pool_pre_ping=True, pool_recycle=1800)
        self.engine = create_engine(url, **kwargs)
        if url.startswith("sqlite"):
            event.listen(self.engine, "connect", _enable_sqlite_foreign_keys)
        self.session_factory = sessionmaker(
            bind=self.engine, autoflush=False, expire_on_commit=False
        )

    @classmethod
    def instance(cls) -> Database:
        return cls()

    @contextmanager
    def session_scope(self) -> Iterator[Session]:
        """Transactional scope: commit on success, rollback on any error."""
        session = self.session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @classmethod
    def reset(cls) -> None:
        """Dispose the pool and forget the instance (used by tests and shutdown)."""
        with cls._lock:
            if cls._instance is not None:
                cls._instance.engine.dispose()
            cls._instance = None
