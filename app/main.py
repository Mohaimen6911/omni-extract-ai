from fastapi import FastAPI
from app.api.routes_extract import router as extract_router

app = FastAPI(title="Omni Extract AI", version="0.1.0")

app.include_router(extract_router, prefix="/api")

@app.get("/health")
def health_check():
    return {"status": "ok"}