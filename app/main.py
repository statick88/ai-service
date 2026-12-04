from fastapi import FastAPI

from app.recommendations import RecommendationRequest, RecommendationResponse

app = FastAPI()


@app.get("/health")
def health() -> dict[str, str]:
    """Report that the service process is available."""
    return {"status": "ok"}


@app.post("/recommendations", response_model=RecommendationResponse)
def recommendations(_: RecommendationRequest) -> RecommendationResponse:
    """Expose the validated recommendation boundary before inference exists."""
    return RecommendationResponse(recommendations=[])
