"""Database engine, session dependency and declarative base. No models yet."""

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import MetaData, create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session
from sqlalchemy.pool import NullPool

from app.config import get_settings

# Set before any table exists so constraint names are stable from the first
# migration. Do not remove or change it once tables exist.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


@lru_cache
def get_engine() -> Engine:
    # NullPool: the deployed database is behind a pooled endpoint (spec §9.2).
    return create_engine(get_settings().database_url, poolclass=NullPool)


def get_session() -> Iterator[Session]:
    with Session(get_engine()) as session:
        yield session
