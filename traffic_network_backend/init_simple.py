import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from app.core.database import init_db, engine, Base
from app.models.node import Node
from app.models.edge import Edge
from app.models.project import Project
from app.models.lane import Lane


def create_tables():
    print("Creating database tables...")

    # Удаляем все таблицы (если нужно начать с чистого листа)
    # Base.metadata.drop_all(bind=engine)

    # Создаем таблицы
    Base.metadata.create_all(bind=engine, checkfirst=True)

    print("✅ Database tables created successfully!")
    print(f"📁 Database location: {os.path.abspath('data/traffic_network.db')}")

    # Проверяем созданные таблицы
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"📊 Tables in database: {tables}")


if __name__ == "__main__":
    create_tables()