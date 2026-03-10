from pydantic import BaseModel, Field
from uuid import UUID
from app.models.lane import LaneDirection


class LaneBase(BaseModel):
    direction: LaneDirection
    position: int = Field(..., ge=1)
    width: float = Field(3.5, ge=1.0, le=5.0)


class LaneCreate(LaneBase):
    edge_id: UUID


class LaneResponse(LaneBase):
    id: UUID
    edge_id: UUID

    class Config:
        from_attributes = True