from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
import json

from app.core.database import get_db
from app.models.node import Node
from app.models.edge import Edge, RoadType, SurfaceType
from app.models.lane import Lane, LaneDirection
from app.schemas.edge import EdgeCreate, EdgeUpdate, EdgeResponse
from app.schemas.lane import LaneCreate
from app.services.graph_validator import GeoUtils

router = APIRouter()


@router.get("/", response_model=List[EdgeResponse])
def get_edges(
        project_id: str = None,
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db)
):
    """Get all edges, optionally filtered by project"""
    query = db.query(Edge)
    if project_id:
        query = query.filter(Edge.project_id == project_id)
    edges = query.offset(skip).limit(limit).all()
    return [edge.to_dict() for edge in edges]


def create_default_lanes(edge_id: str, db: Session):
    """Create default lanes for a new edge"""
    # Create 2 lanes in each direction by default
    for direction in [LaneDirection.FORWARD.value, LaneDirection.BACKWARD.value]:
        for position in [1, 2]:  # Two lanes per direction
            lane = Lane(
                edge_id=edge_id,
                direction=direction,
                position=position,
                width=3.5
            )
            db.add(lane)
    db.commit()
    print(f"✅ Created default lanes for edge {edge_id}")


@router.post("/", response_model=EdgeResponse, status_code=status.HTTP_201_CREATED)
def create_edge(
        edge: EdgeCreate,
        background_tasks: BackgroundTasks,
        db: Session = Depends(get_db)
):
    """Create a new edge between two nodes"""
    # Validate nodes exist
    start_node = db.query(Node).filter(Node.id == edge.start_node_id).first()
    end_node = db.query(Node).filter(Node.id == edge.end_node_id).first()

    if not start_node or not end_node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Start or end node not found"
        )

    # Validate geometry
    if not edge.geometry or edge.geometry.get("type") != "LineString":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid geometry: must be a LineString"
        )

    coords = edge.geometry.get("coordinates")
    if not coords or len(coords) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid LineString coordinates"
        )

    # Calculate length using GeoUtils
    length = GeoUtils.calculate_line_length(coords)

    # Create edge
    db_edge = Edge(
        project_id=edge.project_id,
        start_node_id=edge.start_node_id,
        end_node_id=edge.end_node_id,
        road_type=edge.road_type.value if edge.road_type else RoadType.TWO_WAY.value,
        surface_type=edge.surface_type.value if edge.surface_type else SurfaceType.ASPHALT.value,
        name=edge.name,
        length=length
    )

    # Set geometry as JSON
    db_edge.geometry = edge.geometry  # This uses the setter

    db.add(db_edge)
    db.commit()
    db.refresh(db_edge)

    # Create default lanes in background
    try:
        create_default_lanes(db_edge.id, db)
    except Exception as e:
        print(f"Warning: Could not create default lanes: {e}")

    return db_edge.to_dict()


@router.get("/{edge_id}", response_model=EdgeResponse)
def get_edge(
        edge_id: str,
        db: Session = Depends(get_db)
):
    """Get a specific edge by ID"""
    edge = db.query(Edge).filter(Edge.id == edge_id).first()
    if not edge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Edge not found"
        )

    return edge.to_dict()


@router.put("/{edge_id}", response_model=EdgeResponse)
def update_edge(
        edge_id: str,
        edge_update: EdgeUpdate,
        db: Session = Depends(get_db)
):
    """Update an edge"""
    edge = db.query(Edge).filter(Edge.id == edge_id).first()
    if not edge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Edge not found"
        )

    update_data = edge_update.dict(exclude_unset=True)

    # Handle geometry update
    if "geometry" in update_data:
        edge.geometry = update_data.pop("geometry")

        # Recalculate length
        if edge.geometry and edge.geometry.get("coordinates"):
            coords = edge.geometry["coordinates"]
            edge.length = GeoUtils.calculate_line_length(coords)

    # Handle enum fields
    if "road_type" in update_data and update_data["road_type"]:
        edge.road_type = update_data.pop("road_type").value

    if "surface_type" in update_data and update_data["surface_type"]:
        edge.surface_type = update_data.pop("surface_type").value

    # Update other fields
    for field, value in update_data.items():
        if value is not None:
            setattr(edge, field, value)

    db.commit()
    db.refresh(edge)

    return edge.to_dict()


@router.delete("/{edge_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_edge(
        edge_id: str,
        db: Session = Depends(get_db)
):
    """Delete an edge"""
    edge = db.query(Edge).filter(Edge.id == edge_id).first()
    if not edge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Edge not found"
        )

    # Delete associated lanes first
    db.query(Lane).filter(Lane.edge_id == edge_id).delete()

    db.delete(edge)
    db.commit()
    return None


@router.get("/{edge_id}/lanes")
def get_edge_lanes(
        edge_id: str,
        db: Session = Depends(get_db)
):
    """Get all lanes for an edge"""
    lanes = db.query(Lane).filter(Lane.edge_id == edge_id).all()
    return [lane.to_dict() for lane in lanes]