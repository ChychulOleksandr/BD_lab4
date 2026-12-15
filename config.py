import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# За замовчуванням працюємо з PostgreSQL; для переходу на MySQL змінюємо DB_URL
DEFAULT_DB_URL = "postgresql+psycopg2://postgres:postgres@127.0.0.1:5433/weather_db"
DB_URL = os.getenv("DB_URL", DEFAULT_DB_URL)

engine = create_engine(DB_URL, echo=False)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)