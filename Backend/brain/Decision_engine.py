"""
brain/decision_engine.py

Core decision-making logic for FortyGuard.

This module:
    1. Receives environmental/heat data.
    2. Evaluates safety thresholds.
    3. Produces a clear risk decision.
    4. Provides a human-readable explanation.

The decision engine should NOT:
    - Fetch API data.
    - Handle HTTP requests.
    - Access databases.
    - Control the UI.

Those responsibilities belong to other layers.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class RiskLevel(str, Enum):
    """Possible safety levels for a route or location."""

    SAFE = "safe"
    CAUTION = "caution"
    DANGER = "danger"


@dataclass(frozen=True)
class EnvironmentalData:
    """
    Environmental conditions used by the decision engine.

    Attributes:
        temperature_c: Current temperature in Celsius.
        feels_like_c: Apparent/feels-like temperature in Celsius.
        humidity: Relative humidity percentage.
        wind_speed_kmh: Wind speed in km/h.
    """

    temperature_c: float
    feels_like_c: float
    humidity: float
    wind_speed_kmh: float = 0.0


@dataclass(frozen=True)
class SafetyDecision:
    """
    Result returned by the decision engine.

    Attributes:
        risk_level: Overall safety classification.
        score: Numerical risk score from 0 to 100.
        reason: Human-readable explanation.
        recommendation: Suggested action.
    """

    risk_level: RiskLevel
    score: int
    reason: str
    recommendation: str


class DecisionEngine:
    """
    Evaluates environmental conditions and determines safety.

    The engine uses a simple rule-based scoring system.
    This makes the logic easy to test, explain, and improve later
    with an ML model if required.
    """

    # Thresholds in Celsius.
    CAUTION_FEELS_LIKE = 32.0
    DANGER_FEELS_LIKE = 40.0

    CAUTION_TEMPERATURE = 35.0
    DANGER_TEMPERATURE = 42.0

    HIGH_HUMIDITY = 70.0

    def evaluate(self, data: EnvironmentalData) -> SafetyDecision:
        """
        Evaluate environmental conditions.

        Args:
            data: Environmental conditions for the location/route.

        Returns:
            SafetyDecision containing risk level, score, reason,
            and recommendation.
        """

        self._validate_data(data)

        score = self._calculate_risk_score(data)
        risk_level = self._classify_risk(score)

        reason = self._generate_reason(data, risk_level)
        recommendation = self._generate_recommendation(risk_level)

        return SafetyDecision(
            risk_level=risk_level,
            score=score,
            reason=reason,
            recommendation=recommendation,
        )

    def _calculate_risk_score(self, data: EnvironmentalData) -> int:
        """
        Calculate a risk score between 0 and 100.

        Higher score = higher heat risk.
        """

        score = 0

        # Apparent temperature is generally more useful than
        # temperature alone when evaluating heat stress.
        if data.feels_like_c >= self.DANGER_FEELS_LIKE:
            score += 60
        elif data.feels_like_c >= self.CAUTION_FEELS_LIKE:
            score += 35
        elif data.feels_like_c >= 28:
            score += 15

        # Actual temperature.
        if data.temperature_c >= self.DANGER_TEMPERATURE:
            score += 25
        elif data.temperature_c >= self.CAUTION_TEMPERATURE:
            score += 15

        # High humidity makes heat harder to tolerate.
        if data.humidity >= self.HIGH_HUMIDITY:
            score += 15
        elif data.humidity >= 60:
            score += 8

        return min(score, 100)

    def _classify_risk(self, score: int) -> RiskLevel:
        """Convert a numerical score into a risk category."""

        if score >= 70:
            return RiskLevel.DANGER

        if score >= 35:
            return RiskLevel.CAUTION

        return RiskLevel.SAFE

    def _generate_reason(
        self,
        data: EnvironmentalData,
        risk_level: RiskLevel,
    ) -> str:
        """Generate an explanation for the decision."""

        if risk_level == RiskLevel.DANGER:
            return (
                f"High heat risk detected. "
                f"Feels-like temperature is {data.feels_like_c:.1f}°C."
            )

        if risk_level == RiskLevel.CAUTION:
            return (
                f"Moderate heat risk detected. "
                f"Feels-like temperature is {data.feels_like_c:.1f}°C."
            )

        return (
            f"Current conditions are within the safe range. "
            f"Feels-like temperature is {data.feels_like_c:.1f}°C."
        )

    def _generate_recommendation(self, risk_level: RiskLevel) -> str:
        """Generate an action recommendation."""

        recommendations = {
            RiskLevel.SAFE: "Route can be used normally.",
            RiskLevel.CAUTION: (
                "Use caution. Prefer shaded routes and stay hydrated."
            ),
            RiskLevel.DANGER: (
                "Avoid unnecessary exposure. Prefer a safer route "
                "or delay travel if possible."
            ),
        }

        return recommendations[risk_level]

    @staticmethod
    def _validate_data(data: EnvironmentalData) -> None:
        """Validate incoming environmental data."""

        if not isinstance(data, EnvironmentalData):
            raise TypeError(
                "data must be an instance of EnvironmentalData"
            )

        if not -50 <= data.temperature_c <= 70:
            raise ValueError("temperature_c must be between -50 and 70.")

        if not -50 <= data.feels_like_c <= 80:
            raise ValueError("feels_like_c must be between -50 and 80.")

        if not 0 <= data.humidity <= 100:
            raise ValueError("humidity must be between 0 and 100.")

        if data.wind_speed_kmh < 0:
            raise ValueError("wind_speed_kmh cannot be negative.")


def evaluate_conditions(
    temperature_c: float,
    feels_like_c: float,
    humidity: float,
    wind_speed_kmh: float = 0.0,
) -> SafetyDecision:
    """
    Convenience function for evaluating conditions.

    Useful when another part of the application doesn't need to
    explicitly create an EnvironmentalData object.
    """

    data = EnvironmentalData(
        temperature_c=temperature_c,
        feels_like_c=feels_like_c,
        humidity=humidity,
        wind_speed_kmh=wind_speed_kmh,
    )

    return DecisionEngine().evaluate(data)


if __name__ == "__main__":
    # Simple local test.
    decision = evaluate_conditions(
        temperature_c=39.0,
        feels_like_c=44.0,
        humidity=72.0,
        wind_speed_kmh=8.0,
    )

    print(f"Risk: {decision.risk_level.value}")
    print(f"Score: {decision.score}/100")
    print(f"Reason: {decision.reason}")
    print(f"Recommendation: {decision.recommendation}")