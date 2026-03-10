from fastapi import APIRouter

from app.api.v1.endpoints import projects, nodes, edges, intersections, traffic_lights

api_router = APIRouter()

api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(nodes.router, prefix="/nodes", tags=["nodes"])
api_router.include_router(edges.router, prefix="/edges", tags=["edges"])
api_router.include_router(intersections.router, prefix="/intersections", tags=["intersections"])
api_router.include_router(traffic_lights.router, prefix="/traffic-lights", tags=["traffic-lights"])