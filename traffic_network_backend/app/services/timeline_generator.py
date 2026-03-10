from typing import List, Dict, Any


class TimelineGenerator:
    """Service for generating traffic light timelines"""

    @staticmethod
    def generate_timeline(phases: List[Dict]) -> Dict[str, Any]:
        """
        Generate timeline visualization data for all directions
        """
        if not phases:
            return {
                "total_cycle_time": 0,
                "directions": {},
                "phases": []
            }

        # Sort phases by order
        sorted_phases = sorted(phases, key=lambda p: p.get("order", 0))

        # Calculate total cycle time (only active phases)
        active_phases = [p for p in sorted_phases if p.get("is_active", True)]
        total_cycle = sum(p["duration"] for p in active_phases)

        # Initialize direction timelines
        directions = ["north", "south", "east", "west"]
        timeline = {
            direction: [] for direction in directions
        }

        phase_timeline = []
        current_time = 0

        for phase in active_phases:
            phase_data = {
                "id": str(phase["id"]),
                "name": phase["name"],
                "duration": phase["duration"],
                "start": current_time,
                "end": current_time + phase["duration"],
                "allowed_movements": phase.get("allowed_movements", {})
            }
            phase_timeline.append(phase_data)

            # For each direction, determine signal state
            for direction in directions:
                state = "red"  # Default

                # Check if this direction has any green movement in this phase
                movements = phase.get("allowed_movements", {}).get(direction, {})
                if any(movements.values()):  # If any movement is allowed
                    state = "green"

                timeline[direction].append({
                    "phase_id": str(phase["id"]),
                    "start": current_time,
                    "end": current_time + phase["duration"],
                    "state": state,
                    "movements": movements
                })

            current_time += phase["duration"]

        return {
            "total_cycle_time": total_cycle,
            "directions": timeline,
            "phases": phase_timeline
        }

    @staticmethod
    def get_signal_state_at_time(phases: List[Dict], time_seconds: float) -> Dict[str, Any]:
        """
        Get signal states at a specific time in the cycle
        """
        if not phases:
            return {}

        # Sort phases by order
        sorted_phases = sorted(phases, key=lambda p: p.get("order", 0))
        active_phases = [p for p in sorted_phases if p.get("is_active", True)]

        # Calculate cycle position
        total_cycle = sum(p["duration"] for p in active_phases)
        cycle_time = time_seconds % total_cycle

        # Find current phase
        current_time = 0
        current_phase = None

        for phase in active_phases:
            if current_time <= cycle_time < current_time + phase["duration"]:
                current_phase = phase
                phase_progress = cycle_time - current_time
                break
            current_time += phase["duration"]

        if not current_phase:
            return {}

        # Get states for all directions
        states = {}
        directions = ["north", "south", "east", "west"]

        for direction in directions:
            movements = current_phase.get("allowed_movements", {}).get(direction, {})
            states[direction] = {
                "state": "green" if any(movements.values()) else "red",
                "movements": movements
            }

        return {
            "phase": {
                "id": str(current_phase["id"]),
                "name": current_phase["name"],
                "duration": current_phase["duration"],
                "progress": phase_progress,
                "remaining": current_phase["duration"] - phase_progress
            },
            "states": states,
            "cycle_time": cycle_time,
            "total_cycle": total_cycle
        }