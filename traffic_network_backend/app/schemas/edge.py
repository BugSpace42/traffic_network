from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.edge import RoadType, SurfaceType


class EdgeBase(BaseModel):
    road_type: RoadType = RoadType.TWO_WAY
    surface_type: SurfaceType = SurfaceType.ASPHALT
    name: Optional[str] = None


class EdgeCreate(EdgeBase):
    project_id: UUID
    start_node_id: UUID
    end_node_id: UUID
    geometry: dict  # GeoJSON linestring format


class EdgeUpdate(BaseModel):
    road_type: Optional[RoadType] = None
    surface_type: Optional[SurfaceType] = None
    geometry: Optional[dict] = None
    name: Optional[str] = None


class EdgeResponse(EdgeBase):
    id: UUID
    project_id: UUID
    start_node_id: UUID
    end_node_id: UUID
    length: Optional[float]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True