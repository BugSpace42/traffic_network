from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Создаем папку для данных
os.makedirs("data", exist_ok=True)

# Используем SQLite
SQLALCHEMY_DATABASE_URL = "sqlite:///./data/traffic_network.db?check_same_thread=False"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Создаем метаданные с extend_existing=True
metadata = MetaData()
Base = declarative_base(metadata=metadata)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Создает все таблицы, если их нет"""
    Base.metadata.create_all(bind=engine, checkfirst=True)
    print("✅ Database initialized successfully!")