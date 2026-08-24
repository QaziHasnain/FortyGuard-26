from fastapi import APIRouter

from Backend.api.schemas import RouteRequest, RouteResponse
from Backend.services.safety_service import SafetyService


router = APIRouter()

safety_service = SafetyService()


@router.get("/health", tags=["Health"])
def api_health_check() -> dict[str, str]:
    """Check that the API router is available."""
    return {
        "status": "ok",
        "service": "ThermooGuard API",
    }


@router.post(
    "/evaluate",
    response_model=RouteResponse,
    tags=["Safety"],
)
def evaluate_route(request: RouteRequest) -> RouteResponse:
    """Evaluate route safety using the Brain pipeline."""
    return safety_service.evaluate_route(request)