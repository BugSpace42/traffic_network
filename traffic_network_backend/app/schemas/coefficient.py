from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from uuid import UUID
from app.models.coefficient import CoefficientType, PlacementType


class CoefficientBase(BaseModel):
    type: CoefficientType
    placement_type: PlacementType
    start_position: float = Field(..., ge=0)
    end_position: Optional[float] = Field(None, ge=0)
    affected_lanes: List[int] = Field(default_factory=list)
    parameters: Dict[str, Any] = Field(default_factory=dict)


class CoefficientCreate(CoefficientBase):
    edge_id: UUID
    lane_id: Optional[UUID] = None


class CoefficientUpdate(BaseModel):
    start_position: Optional[float] = Field(None, ge=0)
    end_position: Optional[float] = Field(None, ge=0)
    affected_lanes: Optional[List[int]] = None
    parameters: Optional[Dict[str, Any]] = None


class CoefficientResponse(CoefficientBase):
    id: UUID
    edge_id: UUID
    lane_id: Optional[UUID]

    class Config:
        from_attributes = True