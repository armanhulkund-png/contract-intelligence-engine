
from fastapi import FastAPI

from app.core.config import settings
from app.api.upload import router as upload_router
from app.api.analysis import router as analysis_router

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)


@app.get("/")
def home():
    return {
        "message": "Contract Intelligence Engine API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


app.include_router(upload_router)
app.include_router(analysis_router)