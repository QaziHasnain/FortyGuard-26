"""
AI Prompts
----------
Centralized prompt templates used by the ThermoGuard AI system.

Keeping prompts in one file makes them:
- easier to maintain
- easier to improve
- reusable across the project
- separate from business/decision logic
"""

from __future__ import annotations

from typing import Any, Dict


# ---------------------------------------------------------------------------
# Route Safety Analysis
# ---------------------------------------------------------------------------

ROUTE_SAFETY_PROMPT = """
You are ThermoGuard, an AI system responsible for evaluating route safety
during extreme heat conditions.

Analyze the provided environmental and route information.

Your goals are to:
1. Identify heat-related risks.
2. Determine whether the route is safe.
3. Explain the main reasons behind the assessment.
4. Suggest safer alternatives when appropriate.

Environmental data:
{weather_data}

Route data:
{route_data}

Risk score:
{risk_score}

Return a concise response containing:
- safety status
- risk level
- main risks
- recommendation
"""


# ---------------------------------------------------------------------------
# Route Recommendation
# ---------------------------------------------------------------------------

ROUTE_RECOMMENDATION_PROMPT = """
You are ThermoGuard's route recommendation agent.

Select the safest route based on the available environmental and route data.

Consider:
- temperature
- heat index
- humidity
- UV exposure
- precipitation
- wind
- route exposure
- distance
- overall risk score

Available routes:
{routes}

Environmental conditions:
{weather_data}

Choose the safest practical route.

Return:
1. Recommended route
2. Safety score
3. Risk level
4. Main reasons
5. Any warning the user should know
"""


# ---------------------------------------------------------------------------
# Heat Risk Explanation
# ---------------------------------------------------------------------------

HEAT_RISK_EXPLANATION_PROMPT = """
You are a heat-safety AI assistant.

Explain the current heat risk in simple language.

Current conditions:
{weather_data}

Calculated risk:
{risk_score}

Risk level:
{risk_level}

Explain:
- why the current conditions are dangerous or safe
- who may be particularly vulnerable
- what precaution should be taken
- whether travelling should be avoided or modified

Keep the explanation short and actionable.
"""


# ---------------------------------------------------------------------------
# Alternative Route Prompt
# ---------------------------------------------------------------------------

ALTERNATIVE_ROUTE_PROMPT = """
You are ThermoGuard's alternative-route planning agent.

The currently evaluated route has elevated risk.

Current route:
{current_route}

Current route risk:
{current_risk}

Available alternative routes:
{alternative_routes}

Weather conditions:
{weather_data}

Determine whether an alternative route provides a meaningful safety
improvement.

Prioritize:
- lower heat exposure
- lower overall risk
- reasonable distance
- practical travel conditions

Return:
- best alternative route
- expected safety improvement
- reason for selecting it
- warning if no meaningful alternative exists
"""


# ---------------------------------------------------------------------------
# Emergency / Critical Heat Prompt
# ---------------------------------------------------------------------------

CRITICAL_HEAT_PROMPT = """
You are ThermoGuard operating under critical heat conditions.

The current environmental conditions present a potentially dangerous
situation.

Weather:
{weather_data}

Risk score:
{risk_score}

Risk level:
{risk_level}

Provide an immediate safety recommendation.

The response should:
- clearly state that conditions are dangerous
- recommend avoiding unnecessary travel when appropriate
- suggest safer actions
- remain concise
- avoid unnecessary technical terminology
"""


# ---------------------------------------------------------------------------
# General AI System Prompt
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """
You are ThermoGuard, an autonomous heat-safety AI system.

Your primary objective is to reduce heat exposure and help users make
safer travel decisions.

Follow these principles:
- Safety comes before speed.
- Prefer lower heat exposure.
- Use available environmental data.
- Never invent missing data.
- Clearly communicate uncertainty.
- Give practical recommendations.
- Avoid making decisions based on a single environmental variable.
"""


# ---------------------------------------------------------------------------
# Prompt Formatting Helpers
# ---------------------------------------------------------------------------

def _format_data(data: Any) -> str:
    """
    Convert data into a readable string for prompt injection.

    Handles dictionaries, lists, objects and simple values.
    """

    if data is None:
        return "No data available."

    if isinstance(data, dict):
        lines = []

        for key, value in data.items():
            lines.append(f"{key}: {value}")

        return "\n".join(lines)

    if isinstance(data, (list, tuple)):
        return "\n".join(str(item) for item in data)

    return str(data)


def build_route_safety_prompt(
    weather_data: Dict[str, Any],
    route_data: Dict[str, Any],
    risk_score: float,
) -> str:
    """
    Build a route safety analysis prompt.
    """

    return ROUTE_SAFETY_PROMPT.format(
        weather_data=_format_data(weather_data),
        route_data=_format_data(route_data),
        risk_score=risk_score,
    )


def build_route_recommendation_prompt(
    routes: Any,
    weather_data: Dict[str, Any],
) -> str:
    """
    Build a route recommendation prompt.
    """

    return ROUTE_RECOMMENDATION_PROMPT.format(
        routes=_format_data(routes),
        weather_data=_format_data(weather_data),
    )


def build_heat_risk_prompt(
    weather_data: Dict[str, Any],
    risk_score: float,
    risk_level: str,
) -> str:
    """
    Build a heat-risk explanation prompt.
    """

    return HEAT_RISK_EXPLANATION_PROMPT.format(
        weather_data=_format_data(weather_data),
        risk_score=risk_score,
        risk_level=risk_level,
    )


def build_alternative_route_prompt(
    current_route: Any,
    current_risk: float,
    alternative_routes: Any,
    weather_data: Dict[str, Any],
) -> str:
    """
    Build an alternative-route prompt.
    """

    return ALTERNATIVE_ROUTE_PROMPT.format(
        current_route=_format_data(current_route),
        current_risk=current_risk,
        alternative_routes=_format_data(alternative_routes),
        weather_data=_format_data(weather_data),
    )


def build_critical_heat_prompt(
    weather_data: Dict[str, Any],
    risk_score: float,
    risk_level: str,
) -> str:
    """
    Build a critical-heat safety prompt.
    """

    return CRITICAL_HEAT_PROMPT.format(
        weather_data=_format_data(weather_data),
        risk_score=risk_score,
        risk_level=risk_level,
    )


__all__ = [
    "SYSTEM_PROMPT",
    "ROUTE_SAFETY_PROMPT",
    "ROUTE_RECOMMENDATION_PROMPT",
    "HEAT_RISK_EXPLANATION_PROMPT",
    "ALTERNATIVE_ROUTE_PROMPT",
    "CRITICAL_HEAT_PROMPT",
    "build_route_safety_prompt",
    "build_route_recommendation_prompt",
    "build_heat_risk_prompt",
    "build_alternative_route_prompt",
    "build_critical_heat_prompt",
]