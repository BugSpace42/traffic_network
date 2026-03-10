from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.database import get_db
from app.models.traffic_light import TrafficLightConfig, TrafficLightPhase
from app.models.intersection import Intersection
from app.schemas.traffic_light import (
    PhaseCreate, PhaseUpdate, PhaseResponse,
    ConfigCreate, ConfigUpdate, ConfigResponse
)
from app.services.traffic_validator import TrafficLightValidator
from app.services.timeline_generator import TimelineGenerator

router = APIRouter()


# Configuration endpoints
@router.post("/config", response_model=ConfigResponse)
def create_config(
        config: ConfigCreate,
        db: Session = Depends(get_db)
):
    """Create traffic light configuration for an intersection"""
    # Check if intersection exists
    intersection = db.query(Intersection).filter(Intersection.id == config.intersection_id).first()
    if not intersection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Intersection not found"
        )

    # Check if config already exists
    existing = db.query(TrafficLightConfig).filter(
        TrafficLightConfig.intersection_id == config.intersection_id
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Traffic light config already exists for this intersection"
        )

    db_config = TrafficLightConfig(
        intersection_id=config.intersection_id,
        cycle_time=config.cycle_time,
        is_active=config.is_active,
        settings=config.settings
    )

    db.add(db_config)
    db.commit()
    db.refresh(db_config)

    return db_config


@router.get("/config/{intersection_id}", response_model=ConfigResponse)
def get_config(
        intersection_id: UUID,
        db: Session = Depends(get_db)
):
    """Get traffic light configuration for an intersection"""
    config = db.query(TrafficLightConfig).filter(
        TrafficLightConfig.intersection_id == intersection_id
    ).first()

    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Traffic light configuration not found"
        )

    # Get phases
    phases = db.query(TrafficLightPhase).filter(
        TrafficLightPhase.config_id == config.id
    ).order_by(TrafficLightPhase.order).all()

    response = ConfigResponse.from_orm(config)
    response.phases = [PhaseResponse.from_orm(p) for p in phases]

    return response


@router.put("/config/{intersection_id}", response_model=ConfigResponse)
def update_config(
        intersection_id: UUID,
        config_update: ConfigUpdate,
        db: Session = Depends(get_db)
):
    """Update traffic light configuration"""
    config = db.query(TrafficLightConfig).filter(
        TrafficLightConfig.intersection_id == intersection_id
    ).first()

    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Traffic light configuration not found"
        )

    update_data = config_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(config, field, value)

    db.commit()
    db.refresh(config)

    return config


# Phase endpoints
@router.post("/phases", response_model=PhaseResponse)
def create_phase(
        phase: PhaseCreate,
        db: Session = Depends(get_db)
):
    """Create a new traffic light phase"""
    # Check if config exists
    config = db.query(TrafficLightConfig).filter(
        TrafficLightConfig.id == phase.config_id
    ).first()

    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Traffic light configuration not found"
        )

    db_phase = TrafficLightPhase(
        config_id=phase.config_id,
        name=phase.name,
        duration=phase.duration,
        order=phase.order,
        is_active=phase.is_active,
        allowed_movements=phase.allowed_movements,
        active_crosswalks=phase.active_crosswalks
    )

    db.add(db_phase)
    db.commit()
    db.refresh(db_phase)

    return db_phase


@router.get("/phases/{phase_id}", response_model=PhaseResponse)
def get_phase(
        phase_id: UUID,
        db: Session = Depends(get_db)
):
    """Get a specific phase"""
    phase = db.query(TrafficLightPhase).filter(TrafficLightPhase.id == phase_id).first()
    if not phase:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Phase not found"
        )

    return phase


@router.put("/phases/{phase_id}", response_model=PhaseResponse)
def update_phase(
        phase_id: UUID,
        phase_update: PhaseUpdate,
        db: Session = Depends(get_db)
):
    """Update a phase"""
    phase = db.query(TrafficLightPhase).filter(TrafficLightPhase.id == phase_id).first()
    if not phase:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Phase not found"
        )

    update_data = phase_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(phase, field, value)

    db.commit()
    db.refresh(phase)

    return phase


@router.delete("/phases/{phase_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_phase(
        phase_id: UUID,
        db: Session = Depends(get_db)
):
    """Delete a phase"""
    phase = db.query(TrafficLightPhase).filter(TrafficLightPhase.id == phase_id).first()
    if not phase:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Phase not found"
        )

    # Check if this is the last phase
    phases_count = db.query(TrafficLightPhase).filter(
        TrafficLightPhase.config_id == phase.config_id
    ).count()

    if phases_count <= 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete the last phase. Intersection must have at least one phase."
        )

    db.delete(phase)
    db.commit()
    return None


@router.post("/phases/{phase_id}/duplicate", response_model=PhaseResponse)
def duplicate_phase(
        phase_id: UUID,
        db: Session = Depends(get_db)
):
    """Duplicate a phase"""
    original = db.query(TrafficLightPhase).filter(TrafficLightPhase.id == phase_id).first()
    if not original:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Phase not found"
        )

    # Get max order
    max_order = db.query(TrafficLightPhase).filter(
        TrafficLightPhase.config_id == original.config_id
    ).order_by(TrafficLightPhase.order.desc()).first()

    new_order = (max_order.order + 1) if max_order else 1

    # Create duplicate
    duplicate = TrafficLightPhase(
        config_id=original.config_id,
        name=f"{original.name} (Copy)",
        duration=original.duration,
        order=new_order,
        is_active=original.is_active,
        allowed_movements=original.allowed_movements,
        active_crosswalks=original.active_crosswalks
    )

    db.add(duplicate)
    db.commit()
    db.refresh(duplicate)

    return duplicate


# Validation and analysis endpoints
@router.get("/validate/{intersection_id}")
def validate_traffic_lights(
        intersection_id: UUID,
        db: Session = Depends(get_db)
):
    """Validate traffic light configuration"""
    config = db.query(TrafficLightConfig).filter(
        TrafficLightConfig.intersection_id == intersection_id
    ).first()

    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Traffic light configuration not found"
        )

    phases = db.query(TrafficLightPhase).filter(
        TrafficLightPhase.config_id == config.id
    ).all()

    # Check conflicts
    conflicts = TrafficLightValidator.check_phase_conflicts([p.to_dict() for p in phases])

    # Validate cycle
    validation = TrafficLightValidator.validate_cycle(
        [p.to_dict() for p in phases if p.is_active],
        config.cycle_time
    )

    return {
        "has_conflicts": len(conflicts) > 0,
        "conflicts": [c.to_dict() for c in conflicts],
        "validation": validation,
        "total_phases": len(phases),
        "active_phases": sum(1 for p in phases if p.is_active)
    }


@router.get("/timeline/{intersection_id}")
def get_timeline(
        intersection_id: UUID,
        db: Session = Depends(get_db)
):
    """Get timeline visualization data"""
    config = db.query(TrafficLightConfig).filter(
        TrafficLightConfig.intersection_id == intersection_id
    ).first()

    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Traffic light configuration not found"
        )

    phases = db.query(TrafficLightPhase).filter(
        TrafficLightPhase.config_id == config.id
    ).order_by(TrafficLightPhase.order).all()

    timeline = TimelineGenerator.generate_timeline([p.to_dict() for p in phases])

    return timeline