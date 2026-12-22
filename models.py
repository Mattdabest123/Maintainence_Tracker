"""SQLAlchemy data layer for the maintenance tracker.

Both tracker.py (the CLI) and app.py (the website) import from here,
so they always read and write the same SQLite database.
"""

from sqlalchemy import Boolean, Column, Integer, String, create_engine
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


def get_session():
    """Open a fresh session pointed at whatever DB_FILE currently is.

    The engine is built fresh on every call (instead of once, at
    import time) so tests can swap DB_FILE to a throwaway database
    and get a fully isolated session.
    """
    engine = create_engine(f"sqlite:///{DB_FILE}")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()
