from sqlalchemy import Column, String, Integer, Boolean, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base
import uuid


class TrafficLightConfig(Base):
    __tablename__ = "traffic_light_configs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    intersection_id = Column(UUID(as_uuid=True), ForeignKey("intersections.id", ondelete="CASCADE"))
    cycle_time = Column(Integer, default=60)  # Total cycle time in seconds
    is_active = Column(Boolean, default=True)
    settings = Column(JSON, default={})

    def __repr__(self):
        return f"<TrafficLightConfig for intersection {self.intersection_id}>"


class TrafficLightPhase(Base):
    __tablename__ = "traffic_light_phases"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    config_id = Column(UUID(as_uuid=True), ForeignKey("traffic_light_configs.id", ondelete="CASCADE"))
    name = Column(String, nullable=False)
    duration = Column(Integer, nullable=False)  # In seconds
    order = Column(Integer, nullable=False)  # Order in cycle
    is_active = Column(Boolean, default=True)

    # Allowed movements in this phase
    # {"north": {"left": true, "straight": false, "right": true}}
    allowed_movements = Column(JSON, default={})

    # Active crosswalks in this phase
    active_crosswalks = Column(JSON, default=[])

    def __repr__(self):
        return f"<Phase {self.name} ({self.duration}s)>"

    def to_dict(self):
        return {
            "id": str(self.id),
            "config_id": str(self.config_id) if self.config_id else None,
            "name": self.name,
            "duration": self.duration,
            "order": self.order,
            "is_active": self.is_active,
            "allowed_movements": self.allowed_movements,
            "active_crosswalks": self.active_crosswalks
        }