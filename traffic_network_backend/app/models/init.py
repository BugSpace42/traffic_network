from app.models.project import Project
from app.models.node import Node
from app.models.edge import Edge
from app.models.lane import Lane
from app.models.coefficient import ObstacleCoefficient
from app.models.intersection import Intersection
from app.models.traffic_light import TrafficLightPhase, TrafficLightConfig

# This ensures all models are imported when creating tables
__all__ = [
    "Project",
    "Node",
    "Edge",
    "Lane",
    "ObstacleCoefficient",
    "Intersection",
    "TrafficLightPhase",
    "TrafficLightConfig",
]