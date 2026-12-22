"""SQLAlchemy data layer for the maintenance tracker.

Both tracker.py (the CLI) and app.py (the website) import from here,
so they always read and write the same SQLite database.
"""

from sqlalchemy import Boolean, Column, Integer, String, create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

DB_FILE = "maintenance.db"

Base = declarative_base()


class RequestRow(Base):
    __tablename__ = "requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    unit = Column(String, nullable=False)
    description = Column(String, nullable=False)
    priority = Column(String, nullable=False)
    done = Column(Boolean, nullable=False, default=False)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, nullable=False, unique=True)
    password_hash = Column(String, nullable=False)
    theme = Column(String, nullable=False, default="light")


def _add_missing_columns(engine):
    """Add any model columns that are missing from tables already on disk.

    Base.metadata.create_all() only creates tables that don't exist at
    all — it never adds a new column to a table that's already there.
    Since this project evolves its schema over time without a full
    migration tool, this closes that one gap: it checks the "users"
    table for the "theme" column and adds it (defaulting existing
    accounts to "light") if an older database doesn't have it yet.
    """
    inspector = inspect(engine)
    if "users" not in inspector.get_table_names():
        return
    existing_columns = {col["name"] for col in inspector.get_columns("users")}
    if "theme" not in existing_columns:
        with engine.begin() as connection:
            connection.execute(
                text("ALTER TABLE users ADD COLUMN theme VARCHAR NOT NULL DEFAULT 'light'")
            )


def get_session():
    """Open a fresh session pointed at whatever DB_FILE currently is.

    The engine is built fresh on every call (instead of once, at
    import time) so tests can swap DB_FILE to a throwaway database
    and get a fully isolated session.
    """
    engine = create_engine(f"sqlite:///{DB_FILE}")
    Base.metadata.create_all(engine)
    _add_missing_columns(engine)
    return sessionmaker(bind=engine)()
