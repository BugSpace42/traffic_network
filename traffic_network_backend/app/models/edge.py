from sqlalchemy import Column, String, DateTime, Float
import uuid
from datetime import datetime
from app.core.database import Base
import json
import enum


class RoadType(str, enum.Enum):
    ONE_WAY = "one_way"
    TWO_WAY = "two_way"


class SurfaceType(str, enum.Enum):
    ASPHALT = "asphalt"
    CONCRETE = "concrete"
    GRAVEL = "gravel"
    GROUND = "ground"


class Edge(Base):
    __tablename__ = "edges"
    __table_args__ = {'extend_existing': True}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), nullable=True)
    start_node_id = Column(String(36), nullable=True)
    end_node_id = Column(String(36), nullable=True)

    # Храним геометрию как JSON строку
    geometry_json = Column(String, nullable=True)

    road_type = Column(String, default=RoadType.TWO_WAY.value)
    surface_type = Column(String, default=SurfaceType.ASPHALT.value)
    length = Column(Float, nullable=True)
    name = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def geometry(self):
        """Получить геометрию как GeoJSON"""
        if self.geometry_json:
            return json.loads(self.geometry_json)
        return None

    @geometry.setter
    def geometry(self, value):
        """Установить геометрию из GeoJSON"""
        if value:
            self.geometry_json = json.dumps(value)
        else:
            self.geometry_json = None

    def __repr__(self):
        return f"<Edge {self.id}>"

    def to_dict(self):
        return {
            "id": self.id,
            "project_id": self.project_id,
            "start_node_id": self.start_node_id,
            "end_node_id": self.end_node_id,
            "geometry": self.geometry,
            "road_type": self.road_type,
            "surface_type": self.surface_type,
            "length": self.length,
            "name": self.name,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }