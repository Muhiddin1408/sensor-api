import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Baza ulanish manzili environment o'zgaruvchidan olinadi.
# Standart: PostgreSQL (Docker Compose ichida "db" xizmati).
# Agar DATABASE_URL berilmasa, lokalda test uchun SQLite ishlatiladi.
SQLALCHEMY_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./sensors.db",
)

# SQLite uchun maxsus connect_args kerak, PostgreSQL uchun kerak emas.
if SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
    )
else:
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        pool_pre_ping=True,  # uzilgan ulanishlarni avtomatik tiklaydi
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Har bir so'rov uchun DB sessiya beradi va oxirida yopadi."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
