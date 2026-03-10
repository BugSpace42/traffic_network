from pydantic import BaseModel
from typing import Optional, Dict, Any
from uuid import UUID
from app.models.intersection import IntersectionType


class IntersectionBase(BaseModel):
    intersection_type: IntersectionType
    roundabout_lanes: Optional[int] = None
    allowed_movements: Dict[str, Any] = {}
    crosswalks: Dict[str, Any] = {}
    priorities: Dict[str, Any] = {}


class IntersectionCreate(IntersectionBase):
    id: UUID  # This should match the node ID


class IntersectionUpdate(BaseModel):
    intersection_type: Optional[IntersectionType] = None
    roundabout_lanes: Optional[int] = None
    allowed_movements: Optional[Dict[str, Any]] = None
    crosswalks: Optional[Dict[str, Any]] = None
    priorities: Optional[Dict[str, Any]] = None


class IntersectionResponse(IntersectionBase):
    id: UUID

    class Config:
        from_attributes = True