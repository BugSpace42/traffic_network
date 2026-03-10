from typing import List, Tuple, Dict, Any
import networkx as nx
import math


class GraphValidator:
    """Service for validating road network graph"""

    @staticmethod
    def check_connectivity(nodes: List[Dict], edges: List[Dict]) -> Dict[str, Any]:
        """
        Check if the graph is connected
        Returns: {"is_connected": bool, "components": int, "isolated_nodes": List}
        """
        G = nx.Graph()

        # Add nodes
        for node in nodes:
            G.add_node(str(node["id"]))

        # Add edges
        for edge in edges:
            G.add_edge(str(edge["start_node_id"]), str(edge["end_node_id"]))

        # Check connectivity
        components = list(nx.connected_components(G))
        num_components = len(components)

        # Find isolated nodes (nodes with degree 0)
        isolated = [node for node in G.nodes if G.degree(node) == 0]

        return {
            "is_connected": num_components == 1,
            "components": num_components,
            "isolated_nodes": isolated,
            "total_nodes": len(nodes),
            "total_edges": len(edges)
        }

    @staticmethod
    def validate_edge_geometry(geometry: Dict) -> Tuple[bool, str]:
        """
        Validate edge geometry (LineString)
        Returns: (is_valid, error_message)
        """
        try:
            if geometry.get("type") != "LineString":
                return False, "Geometry must be a LineString"

            coordinates = geometry.get("coordinates", [])
            if len(coordinates) < 2:
                return False, "LineString must have at least 2 points"

            # Check if all points are distinct
            points = [tuple(coord) for coord in coordinates]
            if len(points) != len(set(points)):
                return False, "LineString contains duplicate points"

            return True, "Valid geometry"
        except Exception as e:
            return False, f"Invalid geometry: {str(e)}"

    @staticmethod
    def find_disconnected_components(nodes: List[Dict], edges: List[Dict]) -> List[List[str]]:
        """
        Find disconnected components in the graph
        Returns list of component node lists
        """
        G = nx.Graph()

        for node in nodes:
            G.add_node(str(node["id"]))

        for edge in edges:
            G.add_edge(str(edge["start_node_id"]), str(edge["end_node_id"]))

        components = []
        for component in nx.connected_components(G):
            components.append(list(component))

        return components


class GeoUtils:
    """Helper utilities for geographic calculations (without Shapely)"""

    @staticmethod
    def calculate_distance(coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
        """
        Calculate distance between two coordinates (haversine formula)
        Returns distance in meters
        """
        R = 6371000  # Earth's radius in meters

        lat1, lon1 = math.radians(coord1[1]), math.radians(coord1[0])
        lat2, lon2 = math.radians(coord2[1]), math.radians(coord2[0])

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        return R * c

    @staticmethod
    def calculate_line_length(coordinates: List[List[float]]) -> float:
        """
        Calculate total length of a LineString
        Returns length in meters
        """
        if len(coordinates) < 2:
            return 0

        total_length = 0
        for i in range(len(coordinates) - 1):
            total_length += GeoUtils.calculate_distance(
                (coordinates[i][0], coordinates[i][1]),
                (coordinates[i + 1][0], coordinates[i + 1][1])
            )

        return total_length