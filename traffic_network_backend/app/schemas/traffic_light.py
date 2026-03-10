from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from uuid import UUID


class PhaseBase(BaseModel):
    name: str
    duration: int = Field(..., ge=5, le=120)
    order: int = Field(..., ge=1)
    is_active: bool = True
    allowed_movements: Dict[str, Any] = {}
    active_crosswalks: List[str] = []


class PhaseCreate(PhaseBase):
    config_id: UUID


class PhaseUpdate(BaseModel):
    name: Optional[str] = None
    duration: Optional[int] = Field(None, ge=5, le=120)
    order: Optional[int] = Field(None, ge=1)
    is_active: Optional[bool] = None
    allowed_movements: Optional[Dict[str, Any]] = None
    active_crosswalks: Optional[List[str]] = None


class PhaseResponse(PhaseBase):
    id: UUID
    config_id: UUID

    class Config:
        from_attributes = True


class ConfigBase(BaseModel):
    cycle_time: int = Field(60, ge=10, le=180)
    is_active: bool = True
    settings: Dict[str, Any] = {}


class ConfigCreate(ConfigBase):
    intersection_id: UUID


class ConfigUpdate(BaseModel):
    cycle_time: Optional[int] = Field(None, ge=10, le=180)
    is_active: Optional[bool] = None
    settings: Optional[Dict[str, Any]] = None


class ConfigResponse(ConfigBase):
    id: UUID
    intersection_id: UUID
    phases: List[PhaseResponse] = []

    class Config:
        from_attributes = True