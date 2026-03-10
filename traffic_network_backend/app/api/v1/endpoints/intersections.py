from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.database import get_db
from app.models.node import Node
from app.models.intersection import Intersection
from app.models.edge import Edge
from app.schemas.intersection import IntersectionCreate, IntersectionUpdate, IntersectionResponse

router = APIRouter()


@router.get("/{node_id}", response_model=IntersectionResponse)
def get_intersection(
        node_id: UUID,
        db: Session = Depends(get_db)
):
    """Get intersection configuration for a node"""
    # Check if node exists
    node = db.query(Node).filter(Node.id == node_id).first()
    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    # Get intersection config
    intersection = db.query(Intersection).filter(Intersection.id == node_id).first()
    if not intersection:
        # Return default config if none exists
        return {
            "id": node_id,
            "intersection_type": "crossroad",
            "roundabout_lanes": None,
            "allowed_movements": {},
            "crosswalks": {},
            "priorities": {}
        }

    return intersection


@router.post("/{node_id}", response_model=IntersectionResponse)
def create_intersection(
        node_id: UUID,
        intersection: IntersectionCreate,
        db: Session = Depends(get_db)
):
    """Create or update intersection configuration"""
    # Check if node exists
    node = db.query(Node).filter(Node.id == node_id).first()
    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    # Check if intersection already exists
    existing = db.query(Intersection).filter(Intersection.id == node_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Intersection already exists for this node"
        )

    # Create intersection
    db_intersection = Intersection(
        id=node_id,
        intersection_type=intersection.intersection_type,
        roundabout_lanes=intersection.roundabout_lanes,
        allowed_movements=intersection.allowed_movements,
        crosswalks=intersection.crosswalks,
        priorities=intersection.priorities
    )

    # Update node type
    node.type = "intersection" if intersection.intersection_type == "crossroad" else "roundabout"

    db.add(db_intersection)
    db.commit()
    db.refresh(db_intersection)

    return db_intersection


@router.put("/{node_id}", response_model=IntersectionResponse)
def update_intersection(
        node_id: UUID,
        intersection_update: IntersectionUpdate,
        db: Session = Depends(get_db)
):
    """Update intersection configuration"""
    intersection = db.query(Intersection).filter(Intersection.id == node_id).first()
    if not intersection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Intersection not found"
        )

    update_data = intersection_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(intersection, field, value)

    db.commit()
    db.refresh(intersection)
    return intersection


@router.get("/{node_id}/connected-edges")
def get_connected_edges(
        node_id: UUID,
        db: Session = Depends(get_db)
):
    """Get all edges connected to this intersection"""
    edges = db.query(Edge).filter(
        (Edge.start_node_id == node_id) | (Edge.end_node_id == node_id)
    ).all()

    result = []
    for edge in edges:
        # Determine direction relative to intersection
        if edge.start_node_id == node_id:
            direction = "outgoing"
            other_node_id = edge.end_node_id
        else:
            direction = "incoming"
            other_node_id = edge.start_node_id

        # Get other node info
        other_node = db.query(Node).filter(Node.id == other_node_id).first()

        result.append({
            "edge_id": str(edge.id),
            "direction": direction,
            "other_node_id": str(other_node_id),
            "other_node_name": other_node.name if other_node else None,
            "road_type": edge.road_type.value if edge.road_type else None,
            "lanes_count": 2  # You can implement lane count logic here
        })

    return result