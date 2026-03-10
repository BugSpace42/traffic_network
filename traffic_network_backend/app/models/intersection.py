from sqlalchemy import Column, String, ForeignKey, Enum, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base
import uuid
import enum


class IntersectionType(str, enum.Enum):
    CROSSROAD = "crossroad"
    ROUNDABOUT = "roundabout"


class Intersection(Base):
    __tablename__ = "intersections"

    id = Column(UUID(as_uuid=True), ForeignKey("nodes.id", ondelete="CASCADE"), primary_key=True)
    intersection_type = Column(Enum(IntersectionType), nullable=False)
    roundabout_lanes = Column(Integer, nullable=True)  # For roundabouts (1-3)

    # Allowed movements: {"north": {"left": true, "right": true, "straight": false}}
    allowed_movements = Column(JSON, default={})

    # Crosswalks: {"north": true, "south": false, "east": true, "west": false}
    crosswalks = Column(JSON, default={})

    # Priorities: {"main_road": "north-south"}
    priorities = Column(JSON, default={})

    def __repr__(self):
        return f"<Intersection {self.id} ({self.intersection_type.value})>"

    def to_dict(self):
        return {
            "id": str(self.id),
            "intersection_type": self.intersection_type.value if self.intersection_type else None,
            "roundabout_lanes": self.roundabout_lanes,
            "allowed_movements": self.allowed_movements,
            "crosswalks": self.crosswalks,
            "priorities": self.priorities
        }