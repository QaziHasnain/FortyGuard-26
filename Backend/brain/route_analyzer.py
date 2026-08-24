"""
Route Evaluator
---------------
Evaluates route safety using environmental and route-related data.

This module is intentionally kept separate from the decision engine:
- route_evaluator.py -> calculates safety/risk metrics
- decision_engine.py -> makes the final route decision
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, Optional


@dataclass(frozen=True)
class RouteEvaluation:
    """Result of evaluating a route."""

    route_id: str
    safety_score: float
    risk_level: str
    safe: bool
    reasons: tuple[str, ...]


class RouteEvaluator:
    """
    Evaluates the safety of a route.

    The evaluator converts environmental conditions into a normalized
    safety score between 0 and 100.

    Score interpretation:
        80-100 -> LOW risk
        60-79  -> MODERATE risk
        40-59  -> HIGH risk
        0-39   -> CRITICAL risk
    """

    # Default thresholds. These can be adjusted as the project evolves.
    EXTREME_TEMPERATURE = 40.0
    HIGH_TEMPERATURE = 35.0
    MODERATE_TEMPERATURE = 30.0

    HIGH_HUMIDITY = 80.0
    MODERATE_HUMIDITY = 65.0

    CRITICAL_SCORE = 40.0
    HIGH_RISK_SCORE = 60.0
    MODERATE_RISK_SCORE = 80.0

    def __init__(
        self,
        extreme_temperature: float = EXTREME_TEMPERATURE,
        high_temperature: float = HIGH_TEMPERATURE,
        moderate_temperature: float = MODERATE_TEMPERATURE,
    ) -> None:
        self.extreme_temperature = extreme_temperature
        self.high_temperature = high_temperature
        self.moderate_temperature = moderate_temperature

    def evaluate(
        self,
        route_id: str,
        weather_data: Dict[str, Any],
        route_data: Optional[Dict[str, Any]] = None,
    ) -> RouteEvaluation:
        """
        Evaluate a route based on weather and route conditions.

        Parameters
        ----------
        route_id:
            Unique identifier for the route.

        weather_data:
            Weather/environmental information.

            Expected fields may include:
                temperature
                humidity
                heat_index
                uv_index
                wind_speed
                precipitation

        route_data:
            Optional route-specific information.

            Expected fields may include:
                distance
                exposure
                shade
                traffic
                elevation

        Returns
        -------
        RouteEvaluation
            Normalized safety evaluation.
        """

        route_data = route_data or {}

        score = 100.0
        reasons: list[str] = []

        # ---------------------------------------------------------
        # 1. Temperature
        # ---------------------------------------------------------
        temperature = self._get_number(
            weather_data,
            "temperature",
            "temp",
        )

        if temperature is not None:
            penalty, reason = self._temperature_penalty(temperature)
            score -= penalty

            if reason:
                reasons.append(reason)

        # ---------------------------------------------------------
        # 2. Heat index
        # ---------------------------------------------------------
        heat_index = self._get_number(
            weather_data,
            "heat_index",
            "heatIndex",
        )

        if heat_index is not None:
            penalty, reason = self._heat_index_penalty(heat_index)
            score -= penalty

            if reason:
                reasons.append(reason)

        # ---------------------------------------------------------
        # 3. Humidity
        # ---------------------------------------------------------
        humidity = self._get_number(
            weather_data,
            "humidity",
            "relative_humidity",
        )

        if humidity is not None:
            penalty, reason = self._humidity_penalty(humidity)
            score -= penalty

            if reason:
                reasons.append(reason)

        # ---------------------------------------------------------
        # 4. UV Index
        # ---------------------------------------------------------
        uv_index = self._get_number(
            weather_data,
            "uv_index",
            "uvIndex",
        )

        if uv_index is not None:
            penalty, reason = self._uv_penalty(uv_index)
            score -= penalty

            if reason:
                reasons.append(reason)

        # ---------------------------------------------------------
        # 5. Wind
        # ---------------------------------------------------------
        wind_speed = self._get_number(
            weather_data,
            "wind_speed",
            "windSpeed",
        )

        if wind_speed is not None:
            penalty, reason = self._wind_penalty(wind_speed)
            score -= penalty

            if reason:
                reasons.append(reason)

        # ---------------------------------------------------------
        # 6. Precipitation
        # ---------------------------------------------------------
        precipitation = self._get_number(
            weather_data,
            "precipitation",
            "precip",
            "rain",
        )

        if precipitation is not None:
            penalty, reason = self._precipitation_penalty(precipitation)
            score -= penalty

            if reason:
                reasons.append(reason)

        # ---------------------------------------------------------
        # 7. Route-specific exposure
        # ---------------------------------------------------------
        exposure = self._get_number(
            route_data,
            "exposure",
            "heat_exposure",
        )

        if exposure is not None:
            penalty, reason = self._exposure_penalty(exposure)
            score -= penalty

            if reason:
                reasons.append(reason)

        # Keep score inside [0, 100].
        score = max(0.0, min(100.0, score))

        risk_level = self._get_risk_level(score)

        safe = score >= self.MODERATE_RISK_SCORE

        if not reasons:
            reasons.append("No significant environmental risk detected.")

        return RouteEvaluation(
            route_id=route_id,
            safety_score=round(score, 2),
            risk_level=risk_level,
            safe=safe,
            reasons=tuple(reasons),
        )

    # =============================================================
    # Risk calculations
    # =============================================================

    def _temperature_penalty(
        self,
        temperature: float,
    ) -> tuple[float, Optional[str]]:
        """Calculate risk caused by temperature."""

        if temperature >= self.extreme_temperature:
            return 40.0, (
                f"Extreme temperature detected: {temperature:.1f}°C."
            )

        if temperature >= self.high_temperature:
            return 25.0, (
                f"High temperature detected: {temperature:.1f}°C."
            )

        if temperature >= self.moderate_temperature:
            return 10.0, (
                f"Elevated temperature detected: {temperature:.1f}°C."
            )

        return 0.0, None

    def _heat_index_penalty(
        self,
        heat_index: float,
    ) -> tuple[float, Optional[str]]:
        """Calculate risk caused by apparent/heat index temperature."""

        if heat_index >= 45:
            return 35.0, (
                f"Extremely high heat index: {heat_index:.1f}°C."
            )

        if heat_index >= 40:
            return 25.0, (
                f"Very high heat index: {heat_index:.1f}°C."
            )

        if heat_index >= 35:
            return 15.0, (
                f"High heat index: {heat_index:.1f}°C."
            )

        return 0.0, None

    def _humidity_penalty(
        self,
        humidity: float,
    ) -> tuple[float, Optional[str]]:
        """Calculate risk caused by humidity."""

        if humidity >= self.HIGH_HUMIDITY:
            return 15.0, (
                f"Very high humidity detected: {humidity:.1f}%."
            )

        if humidity >= self.MODERATE_HUMIDITY:
            return 8.0, (
                f"High humidity detected: {humidity:.1f}%."
            )

        return 0.0, None

    def _uv_penalty(
        self,
        uv_index: float,
    ) -> tuple[float, Optional[str]]:
        """Calculate risk caused by UV exposure."""

        if uv_index >= 11:
            return 15.0, (
                f"Extreme UV index detected: {uv_index:.1f}."
            )

        if uv_index >= 8:
            return 10.0, (
                f"Very high UV index detected: {uv_index:.1f}."
            )

        if uv_index >= 6:
            return 5.0, (
                f"High UV index detected: {uv_index:.1f}."
            )

        return 0.0, None

    def _wind_penalty(
        self,
        wind_speed: float,
    ) -> tuple[float, Optional[str]]:
        """Calculate risk caused by strong winds."""

        if wind_speed >= 60:
            return 15.0, (
                f"Very strong wind detected: {wind_speed:.1f} km/h."
            )

        if wind_speed >= 40:
            return 8.0, (
                f"Strong wind detected: {wind_speed:.1f} km/h."
            )

        return 0.0, None

    def _precipitation_penalty(
        self,
        precipitation: float,
    ) -> tuple[float, Optional[str]]:
        """Calculate risk caused by precipitation."""

        if precipitation >= 20:
            return 15.0, (
                f"Heavy precipitation detected: {precipitation:.1f} mm."
            )

        if precipitation >= 5:
            return 7.0, (
                f"Moderate precipitation detected: {precipitation:.1f} mm."
            )

        return 0.0, None

    def _exposure_penalty(
        self,
        exposure: float,
    ) -> tuple[float, Optional[str]]:
        """
        Calculate penalty for route exposure.

        Expected exposure value:
            0   = fully protected
            100 = completely exposed
        """

        exposure = max(0.0, min(100.0, exposure))

        if exposure >= 80:
            return 15.0, "Route has very high heat exposure."

        if exposure >= 50:
            return 8.0, "Route has significant heat exposure."

        return 0.0, None

    # =============================================================
    # Helpers
    # =============================================================

    @staticmethod
    def _get_risk_level(score: float) -> str:
        """Convert safety score into a human-readable risk level."""

        if score < RouteEvaluator.CRITICAL_SCORE:
            return "CRITICAL"

        if score < RouteEvaluator.HIGH_RISK_SCORE:
            return "HIGH"

        if score < RouteEvaluator.MODERATE_RISK_SCORE:
            return "MODERATE"

        return "LOW"

    @staticmethod
    def _get_number(
        data: Dict[str, Any],
        *keys: str,
    ) -> Optional[float]:
        """Safely extract a numeric value from a dictionary."""

        for key in keys:
            value = data.get(key)

            if value is None:
                continue

            try:
                return float(value)
            except (TypeError, ValueError):
                continue

        return None


def evaluate_route(
    route_id: str,
    weather_data: Dict[str, Any],
    route_data: Optional[Dict[str, Any]] = None,
) -> RouteEvaluation:
    """
    Convenience function for evaluating a route.

    This keeps calling code simple:

        result = evaluate_route(
            "route_1",
            weather_data,
            route_data,
        )
    """

    evaluator = RouteEvaluator()

    return evaluator.evaluate(
        route_id=route_id,
        weather_data=weather_data,
        route_data=route_data,
    )


__all__ = [
    "RouteEvaluation",
    "RouteEvaluator",
    "evaluate_route",
]