from fastapi import FastAPI

from app.academic_api import router as academic_router

app = FastAPI()
app.include_router(academic_router)


@app.get("/health")
def health() -> dict[str, str]:
    """Report that the service process is available."""
    return {"status": "ok"}
