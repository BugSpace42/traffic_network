from sqlalchemy import Column, Integer, Float, String
import uuid
from app.core.database import Base
import enum


class LaneDirection(str, enum.Enum):
    FORWARD = "forward"
    BACKWARD = "backward"


class Lane(Base):
    __tablename__ = "lanes"
    __table_args__ = {'extend_existing': True}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    edge_id = Column(String(36), nullable=True)
    direction = Column(String, default=LaneDirection.FORWARD.value)
    position = Column(Integer, nullable=False)  # 1, 2, 3...
    width = Column(Float, default=3.5)

    def __repr__(self):
        return f"<Lane {self.id} on edge {self.edge_id}>"

    def to_dict(self):
        return {
            "id": self.id,
            "edge_id": self.edge_id,
            "direction": self.direction,
            "position": self.position,
            "width": self.width
        }