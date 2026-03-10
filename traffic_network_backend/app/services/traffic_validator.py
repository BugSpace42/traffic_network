from typing import List, Dict, Any, Tuple
from uuid import UUID


class Conflict:
    """Represents a conflict between two phases"""

    def __init__(self, phase1_id: UUID, phase2_id: UUID, reason: str):
        self.phase1_id = phase1_id
        self.phase2_id = phase2_id
        self.reason = reason

    def to_dict(self):
        return {
            "phase1_id": str(self.phase1_id),
            "phase2_id": str(self.phase2_id),
            "reason": self.reason
        }


class TrafficLightValidator:
    """Service for validating traffic light configurations"""

    # Direction conflicts matrix
    # Which movements conflict with each other
    CONFLICT_MATRIX = {
        ("north", "straight"): [("south", "straight"), ("east", "left"), ("west", "right")],
        ("north", "left"): [("south", "straight"), ("south", "left"), ("east", "straight"), ("west", "straight")],
        ("north", "right"): [("east", "straight"), ("south", "left")],

        ("south", "straight"): [("north", "straight"), ("east", "right"), ("west", "left")],
        ("south", "left"): [("north", "straight"), ("north", "left"), ("east", "straight"), ("west", "straight")],
        ("south", "right"): [("west", "straight"), ("north", "left")],

        ("east", "straight"): [("west", "straight"), ("north", "left"), ("south", "right")],
        ("east", "left"): [("west", "straight"), ("west", "left"), ("north", "straight"), ("south", "straight")],
        ("east", "right"): [("south", "straight"), ("west", "left")],

        ("west", "straight"): [("east", "straight"), ("north", "right"), ("south", "left")],
        ("west", "left"): [("east", "straight"), ("east", "left"), ("north", "straight"), ("south", "straight")],
        ("west", "right"): [("north", "straight"), ("east", "left")],
    }

    @classmethod
    def check_phase_conflicts(cls, phases: List[Dict]) -> List[Conflict]:
        """
        Check conflicts between all phases
        Returns list of conflicts
        """
        conflicts = []

        for i, phase1 in enumerate(phases):
            for j, phase2 in enumerate(phases[i + 1:], i + 1):
                if not phase1.get("is_active", True) or not phase2.get("is_active", True):
                    continue

                conflict_reason = cls._phases_conflict(phase1, phase2)
                if conflict_reason:
                    conflicts.append(Conflict(
                        phase1["id"],
                        phase2["id"],
                        conflict_reason
                    ))

        return conflicts

    @classmethod
    def _phases_conflict(cls, phase1: Dict, phase2: Dict) -> str:
        """
        Check if two phases conflict
        Returns empty string if no conflict, otherwise reason
        """
        movements1 = phase1.get("allowed_movements", {})
        movements2 = phase2.get("allowed_movements", {})

        # Get all active movements in each phase
        active1 = cls._get_active_movements(movements1)
        active2 = cls._get_active_movements(movements2)

        # Check each movement in phase1 against each in phase2
        for movement1 in active1:
            for movement2 in active2:
                if cls._movements_conflict(movement1, movement2):
                    return f"Conflict between {movement1} and {movement2}"

        return ""

    @staticmethod
    def _get_active_movements(movements: Dict) -> List[str]:
        """
        Convert movements dict to list of active movement strings
        Format: "direction:maneuver" e.g., "north:straight"
        """
        active = []
        for direction, maneuvers in movements.items():
            for maneuver, is_allowed in maneuvers.items():
                if is_allowed:
                    active.append(f"{direction}:{maneuver}")
        return active

    @classmethod
    def _movements_conflict(cls, movement1: str, movement2: str) -> bool:
        """
        Check if two specific movements conflict
        """
        if movement1 == movement2:
            return True  # Same movement can't be in two phases simultaneously

        # Parse movements
        dir1, man1 = movement1.split(":")
        dir2, man2 = movement2.split(":")

        # Check conflict matrix
        key = (dir1, man1)
        if key in cls.CONFLICT_MATRIX:
            for conflict in cls.CONFLICT_MATRIX[key]:
                if conflict == (dir2, man2):
                    return True

        return False

    @staticmethod
    def validate_cycle(phases: List[Dict], total_cycle_time: int) -> Dict[str, Any]:
        """
        Validate traffic light cycle
        Returns validation result with warnings/errors
        """
        warnings = []
        errors = []

        if not phases:
            errors.append("No phases defined")
            return {"valid": False, "errors": errors, "warnings": warnings}

        # Check if all directions are covered
        all_directions = {"north", "south", "east", "west"}
        covered_directions = set()

        for phase in phases:
            if not phase.get("is_active", True):
                continue
            movements = phase.get("allowed_movements", {})
            covered_directions.update(movements.keys())

        missing_directions = all_directions - covered_directions
        if missing_directions:
            warnings.append(f"Missing directions: {missing_directions}")

        # Check cycle time sum
        actual_cycle = sum(p["duration"] for p in phases if p.get("is_active", True))
        if abs(actual_cycle - total_cycle_time) > 1:  # Allow 1 second tolerance
            warnings.append(f"Phase durations sum to {actual_cycle}s, but cycle time is {total_cycle_time}s")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }