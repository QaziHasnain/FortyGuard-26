from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from Backend.api.routes import router


app = FastAPI(
    title="ThermooGuard API",
    description="Backend API for ThermooGuard safety and route intelligence.",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(router, prefix="/api")


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Return the current API health status."""
    return {
        "status": "ok",
        "service": "ThermooGuard API",
    }