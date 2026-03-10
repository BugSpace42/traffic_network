from sqlalchemy import Column, String, Float, ForeignKey, Enum, JSON
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base
import uuid
import enum


class CoefficientType(str, enum.Enum):
    SPEED_LIMIT = "speed_limit"
    ROAD_CONDITION = "road_condition"
    SLOPE = "slope"
    TURN_RADIUS = "turn_radius"
    CROSSWALK = "crosswalk"
    PARKING = "parking"
    BUS_STOP = "bus_stop"
    MANEUVER = "maneuver"
    LANE_WIDTH = "lane_width"


class PlacementType(str, enum.Enum):
    POINT = "point"
    SINGLE_LANE = "single_lane"
    MULTIPLE_LANES = "multiple_lanes"
    ENTIRE_EDGE = "entire_edge"


class ObstacleCoefficient(Base):
    __tablename__ = "obstacle_coefficients"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    type = Column(Enum(CoefficientType), nullable=False)
    placement_type = Column(Enum(PlacementType), nullable=False)

    # Placement references
    edge_id = Column(UUID(as_uuid=True), ForeignKey("edges.id", ondelete="CASCADE"))
    lane_id = Column(UUID(as_uuid=True), ForeignKey("lanes.id", ondelete="CASCADE"), nullable=True)

    # Position on edge (in meters from start)
    start_position = Column(Float, nullable=False)
    end_position = Column(Float, nullable=True)  # Null for point placements

    # Affected lanes (for multiple lanes placement)
    affected_lanes = Column(JSON, default=[])  # List of lane positions

    # Parameters specific to coefficient type
    parameters = Column(JSON, default={})

    def __repr__(self):
        return f"<Coefficient {self.type.value} on {self.edge_id}>"

    def to_dict(self):
        return {
            "id": str(self.id),
            "type": self.type.value if self.type else None,
            "placement_type": self.placement_type.value if self.placement_type else None,
            "edge_id": str(self.edge_id) if self.edge_id else None,
            "lane_id": str(self.lane_id) if self.lane_id else None,
            "start_position": self.start_position,
            "end_position": self.end_position,
            "affected_lanes": self.affected_lanes,
            "parameters": self.parameters
        }