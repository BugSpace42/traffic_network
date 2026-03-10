from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.node import NodeType


class NodeBase(BaseModel):
    type: NodeType = NodeType.REGULAR
    name: Optional[str] = None


class NodeCreate(NodeBase):
    project_id: UUID
    coordinates: dict  # GeoJSON point format: {"type": "Point", "coordinates": [lon, lat]}


class NodeUpdate(BaseModel):
    type: Optional[NodeType] = None
    name: Optional[str] = None
    coordinates: Optional[dict] = None


class NodeResponse(NodeBase):
    id: UUID
    project_id: UUID
    coordinates: dict
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True