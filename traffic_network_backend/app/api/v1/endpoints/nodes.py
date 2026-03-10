from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.node import Node, NodeType
from app.models.edge import Edge
from app.schemas.node import NodeCreate, NodeUpdate, NodeResponse

# СОЗДАЕМ РОУТЕР (этой строки не хватало)
router = APIRouter()


@router.get("/", response_model=List[NodeResponse])
def get_nodes(
        project_id: str = None,
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db)
):
    """Get all nodes, optionally filtered by project"""
    query = db.query(Node)
    if project_id:
        query = query.filter(Node.project_id == project_id)
    nodes = query.offset(skip).limit(limit).all()
    return [node.to_dict() for node in nodes]


@router.post("/", response_model=NodeResponse, status_code=status.HTTP_201_CREATED)
def create_node(
        node: NodeCreate,
        db: Session = Depends(get_db)
):
    """Create a new node"""
    db_node = Node(
        project_id=node.project_id,
        type=node.type.value if node.type else NodeType.REGULAR.value,
        name=node.name
    )

    # Set coordinates
    if node.coordinates:
        coords = node.coordinates.get("coordinates")
        if coords and len(coords) >= 2:
            db_node.longitude = coords[0]
            db_node.latitude = coords[1]

    db.add(db_node)
    db.commit()
    db.refresh(db_node)

    return db_node.to_dict()


@router.get("/{node_id}", response_model=NodeResponse)
def get_node(
        node_id: str,
        db: Session = Depends(get_db)
):
    """Get a specific node by ID"""
    node = db.query(Node).filter(Node.id == node_id).first()
    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    return node.to_dict()


@router.put("/{node_id}", response_model=NodeResponse)
def update_node(
        node_id: str,
        node_update: NodeUpdate,
        db: Session = Depends(get_db)
):
    """Update a node"""
    node = db.query(Node).filter(Node.id == node_id).first()
    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    update_data = node_update.dict(exclude_unset=True)

    # Handle coordinates update
    if "coordinates" in update_data:
        coords = update_data.pop("coordinates").get("coordinates")
        if coords and len(coords) >= 2:
            node.longitude = coords[0]
            node.latitude = coords[1]

    # Update other fields
    for field, value in update_data.items():
        if value is not None:
            if field == "type" and hasattr(value, "value"):
                setattr(node, field, value.value)
            else:
                setattr(node, field, value)

    db.commit()
    db.refresh(node)

    return node.to_dict()


@router.delete("/{node_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_node(
        node_id: str,
        db: Session = Depends(get_db)
):
    """Delete a node (checks for dependencies)"""
    # Check if node exists
    node = db.query(Node).filter(Node.id == node_id).first()
    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    # Check for dependent edges
    dependent_edges = db.query(Edge).filter(
        (Edge.start_node_id == node_id) | (Edge.end_node_id == node_id)
    ).count()

    if dependent_edges > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete node: it has {dependent_edges} connected edge(s)"
        )

    db.delete(node)
    db.commit()
    return None