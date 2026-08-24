from pydantic import BaseModel, Field


class EnvironmentalDataSchema(BaseModel):
    """Environmental conditions received by the API."""

    temperature_c: float = Field(
        ...,
        description="Current temperature in Celsius.",
    )

    feels_like_c: float = Field(
        ...,
        description="Apparent/feels-like temperature in Celsius.",
    )

    humidity: float = Field(
        ...,
        ge=0,
        le=100,
        description="Relative humidity percentage.",
    )

    wind_speed_kmh: float = Field(
        default=0.0,
        ge=0,
        description="Wind speed in km/h.",
    )


class RouteRequest(BaseModel):
    """Request received from the frontend."""

    route_id: str = Field(
        ...,
        min_length=1,
        description="Unique identifier for the route.",
    )

    environmental_data: EnvironmentalDataSchema


class RouteResponse(BaseModel):
    """Safety evaluation returned to the frontend."""

    route_id: str
    risk_level: str
    score: int
    reason: str
    recommendation: str