from sqlalchemy import Column, String, DateTime, Float
import uuid
from datetime import datetime
from app.core.database import Base
import enum


class NodeType(str, enum.Enum):
    REGULAR = "regular"
    INTERSECTION = "intersection"
    ROUNDABOUT = "roundabout"


class Node(Base):
    __tablename__ = "nodes"
    __table_args__ = {'extend_existing': True}  # Добавьте эту строку

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), nullable=True)

    # Координаты
    longitude = Column(Float, nullable=True)
    latitude = Column(Float, nullable=True)

    type = Column(String, default=NodeType.REGULAR.value)
    name = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def coordinates(self):
        """Получить координаты как GeoJSON"""
        if self.longitude is not None and self.latitude is not None:
            return {
                "type": "Point",
                "coordinates": [self.longitude, self.latitude]
            }
        return None

    @coordinates.setter
    def coordinates(self, value):
        """Установить координаты из GeoJSON"""
        if value and value.get("coordinates"):
            coords = value["coordinates"]
            if len(coords) >= 2:
                self.longitude = coords[0]
                self.latitude = coords[1]

    def __repr__(self):
        return f"<Node {self.id}>"

    def to_dict(self):
        return {
            "id": self.id,
            "project_id": self.project_id,
            "type": self.type,
            "name": self.name,
            "coordinates": self.coordinates,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }