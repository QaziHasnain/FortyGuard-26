"""
brain/pipeline.py

Main orchestration layer for the FortyGuard Brain.

The pipeline connects:
    Environmental input
        ↓
    Decision Engine
        ↓
    Final safety decision

This module does NOT:
    - Fetch external APIs.
    - Handle HTTP requests.
    - Access databases.
    - Control the UI.

Those responsibilities belong to other layers.
"""

from dataclasses import dataclass
from typing import Optional

from .Decision_engine import (
    DecisionEngine,
    EnvironmentalData,
    SafetyDecision,
)


@dataclass(frozen=True)
class RouteData:
    """
    Environmental data associated with a route.

    Attributes:
        route_id: Unique identifier for the route.
        temperature_c: Current temperature in Celsius.
        feels_like_c: Apparent temperature in Celsius.
        humidity: Relative humidity percentage.
        wind_speed_kmh: Wind speed in km/h.
    """

    route_id: str
    temperature_c: float
    feels_like_c: float
    humidity: float
    wind_speed_kmh: float = 0.0


@dataclass(frozen=True)
class PipelineResult:
    """
    Final result returned by the Brain pipeline.

    Attributes:
        route_id: Identifier of the evaluated route.
        decision: Safety decision produced by the DecisionEngine.
    """

    route_id: str
    decision: SafetyDecision


class BrainPipeline:
    """
    Orchestrates the FortyGuard Brain decision process.

    The pipeline is intentionally lightweight. Its responsibility
    is to pass validated environmental information to the correct
    decision-making component and return a structured result.
    """

    def __init__(self, decision_engine: Optional[DecisionEngine] = None):
        """
        Initialize the Brain pipeline.

        Args:
            decision_engine: Optional DecisionEngine instance.
                If omitted, a default instance is created.
        """

        self.decision_engine = decision_engine or DecisionEngine()

    def evaluate(self, route: RouteData) -> PipelineResult:
        """
        Evaluate the safety of a route.

        Args:
            route: Route environmental information.

        Returns:
            PipelineResult containing the route ID and safety decision.

        Raises:
            TypeError: If route is not a RouteData instance.
            ValueError: If route_id is empty.
        """

        self._validate_route(route)

        environmental_data = EnvironmentalData(
            temperature_c=route.temperature_c,
            feels_like_c=route.feels_like_c,
            humidity=route.humidity,
            wind_speed_kmh=route.wind_speed_kmh,
        )

        decision = self.decision_engine.evaluate(
            environmental_data
        )

        return PipelineResult(
            route_id=route.route_id,
            decision=decision,
        )

    @staticmethod
    def _validate_route(route: RouteData) -> None:
        """Validate route input before evaluation."""

        if not isinstance(route, RouteData):
            raise TypeError(
                "route must be an instance of RouteData"
            )

        if not route.route_id or not route.route_id.strip():
            raise ValueError(
                "route_id cannot be empty"
            )


def evaluate_route(
    route_id: str,
    temperature_c: float,
    feels_like_c: float,
    humidity: float,
    wind_speed_kmh: float = 0.0,
) -> PipelineResult:
    """
    Convenience function for evaluating a route.

    Useful when the caller does not need to explicitly create
    a RouteData object.
    """

    route = RouteData(
        route_id=route_id,
        temperature_c=temperature_c,
        feels_like_c=feels_like_c,
        humidity=humidity,
        wind_speed_kmh=wind_speed_kmh,
    )

    return BrainPipeline().evaluate(route)


if __name__ == "__main__":
    result = evaluate_route(
        route_id="demo-route",
        temperature_c=39.0,
        feels_like_c=44.0,
        humidity=72.0,
        wind_speed_kmh=8.0,
    )

    print(f"Route: {result.route_id}")
    print(f"Risk: {result.decision.risk_level.value}")
    print(f"Score: {result.decision.score}/100")
    print(f"Reason: {result.decision.reason}")
    print(f"Recommendation: {result.decision.recommendation}")