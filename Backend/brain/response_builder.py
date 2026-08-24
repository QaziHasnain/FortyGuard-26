"""
brain/response_builder.py

Builds the final structured response from the route decision
and generated recommendations.
"""

from typing import Any, Dict, List


class ResponseBuilder:
    """Build the final route safety response."""

    def build(
        self,
        decision: str,
        risk_score: float,
        recommendations: List[str],
        route_data: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        """
        Build a standardized response.

        Args:
            decision: Final route decision.
            risk_score: Route risk score from 0 to 100.
            recommendations: Actionable recommendations.
            route_data: Optional route information.

        Returns:
            A structured dictionary containing the final result.
        """

        decision = decision.upper().strip()
        risk_score = max(0.0, min(100.0, float(risk_score)))

        return {
            "route_status": decision,
            "risk_score": round(risk_score, 2),
            "recommendations": recommendations,
            "route": self._build_route_summary(route_data),
        }

    @staticmethod
    def _build_route_summary(
        route_data: Dict[str, Any] | None,
    ) -> Dict[str, Any]:
        """Extract relevant route information."""

        if not route_data:
            return {}

        return {
            "route_id": route_data.get("route_id"),
            "origin": route_data.get("origin"),
            "destination": route_data.get("destination"),
            "distance": route_data.get("distance"),
            "duration": route_data.get("duration"),
        }


# Reusable default instance.
response_builder = ResponseBuilder()


def build_response(
    decision: str,
    risk_score: float,
    recommendations: List[str],
    route_data: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Convenience function for building the final response."""

    return response_builder.build(
        decision=decision,
        risk_score=risk_score,
        recommendations=recommendations,
        route_data=route_data,
    )