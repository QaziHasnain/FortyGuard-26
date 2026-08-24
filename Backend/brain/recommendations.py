"""
brain/recommendations.py

Generates actionable recommendations based on route safety decisions.

Responsibilities:
- Convert route evaluation results into human-readable recommendations.
- Provide recommendations for safe, caution, and unsafe routes.
- Keep recommendation logic separate from route evaluation and decision-making.
"""


from typing import Any, Dict, List


class RecommendationEngine:
    """Generate recommendations from route safety results."""

    def generate(
        self,
        decision: str,
        risk_score: float,
        route_data: Dict[str, Any] | None = None,
    ) -> List[str]:
        """
        Generate recommendations based on the route decision.

        Args:
            decision: Final route decision such as SAFE, CAUTION, or UNSAFE.
            risk_score: Numeric risk score between 0 and 100.
            route_data: Optional route/environment data.

        Returns:
            A list of actionable recommendations.
        """

        decision = decision.upper().strip()
        risk_score = max(0.0, min(100.0, float(risk_score)))

        if decision == "SAFE":
            return self._safe_recommendations(route_data)

        if decision == "CAUTION":
            return self._caution_recommendations(route_data)

        if decision == "UNSAFE":
            return self._unsafe_recommendations(route_data)

        return [
            "Route status could not be determined reliably.",
            "Re-evaluate the route using the latest available data.",
        ]

    def _safe_recommendations(
        self,
        route_data: Dict[str, Any] | None,
    ) -> List[str]:
        """Recommendations for a safe route."""

        recommendations = [
            "Route is currently considered safe.",
            "Continue monitoring conditions during the journey.",
        ]

        if self._has_high_temperature(route_data):
            recommendations.append(
                "Stay hydrated and avoid unnecessary exposure to heat."
            )

        return recommendations

    def _caution_recommendations(
        self,
        route_data: Dict[str, Any] | None,
    ) -> List[str]:
        """Recommendations for a route requiring caution."""

        recommendations = [
            "Proceed with caution.",
            "Prefer shaded or cooler sections of the route where possible.",
            "Carry sufficient water and take regular breaks.",
            "Monitor environmental conditions for changes.",
        ]

        if self._has_high_temperature(route_data):
            recommendations.append(
                "Consider travelling during a cooler time of day."
            )

        return recommendations

    def _unsafe_recommendations(
        self,
        route_data: Dict[str, Any] | None,
    ) -> List[str]:
        """Recommendations for an unsafe route."""

        return [
            "Avoid this route under the current conditions.",
            "Look for a safer alternative route.",
            "Delay travel if a safer alternative is not available.",
            "Re-evaluate the route when updated environmental data is available.",
        ]

    @staticmethod
    def _has_high_temperature(
        route_data: Dict[str, Any] | None,
    ) -> bool:
        """Check whether route data indicates high temperature."""

        if not route_data:
            return False

        temperature = route_data.get("temperature")

        if temperature is None:
            return False

        try:
            return float(temperature) >= 35.0
        except (TypeError, ValueError):
            return False


# Default instance for easy reuse across the project.
recommendation_engine = RecommendationEngine()


def generate_recommendations(
    decision: str,
    risk_score: float,
    route_data: Dict[str, Any] | None = None,
) -> List[str]:
    """
    Convenience function for generating route recommendations.
    """

    return recommendation_engine.generate(
        decision=decision,
        risk_score=risk_score,
        route_data=route_data,
    )