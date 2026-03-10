from app.core.database import engine, Base
from app.models import *  # Import all models
import os


def init_db():
    print("Creating database directory...")
    os.makedirs("data", exist_ok=True)

    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")
    print(f"📁 Database location: {os.path.abspath('data/traffic_network.db')}")


if __name__ == "__main__":
    init_db()