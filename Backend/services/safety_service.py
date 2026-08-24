"""
backend/services/safety_service.py

Service layer for ThermooGuard safety evaluation.

This module connects the API layer to the Brain pipeline.

Responsibilities:
    - Convert API input into Brain pipeline input.
    - Execute the Brain pipeline.
    - Convert the pipeline result into an API-friendly response.

This module does NOT:
    - Handle HTTP requests.
    - Fetch external APIs.
    - Control the UI.
"""

from Backend.api.schemas import RouteRequest, RouteResponse
from Backend.brain.pipeline import BrainPipeline, RouteData


class SafetyService:
    """Application service for route safety evaluation."""

    def __init__(self, pipeline: BrainPipeline | None = None):
        """
        Initialize the safety service.

        Args:
            pipeline: Optional BrainPipeline instance.
                A default pipeline is created when omitted.
        """
        self.pipeline = pipeline or BrainPipeline()

    def evaluate_route(self, request: RouteRequest) -> RouteResponse:
        """
        Evaluate route safety using the Brain pipeline.

        Args:
            request: Validated API request.

        Returns:
            RouteResponse containing the final safety decision.
        """

        route = RouteData(
            route_id=request.route_id,
            temperature_c=request.environmental_data.temperature_c,
            feels_like_c=request.environmental_data.feels_like_c,
            humidity=request.environmental_data.humidity,
            wind_speed_kmh=request.environmental_data.wind_speed_kmh,
        )

        result = self.pipeline.evaluate(route)

        return RouteResponse(
            route_id=result.route_id,
            risk_level=result.decision.risk_level.value,
            score=result.decision.score,
            reason=result.decision.reason,
            recommendation=result.decision.recommendation,
        )