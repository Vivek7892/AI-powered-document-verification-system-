from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from config import settings
from core.database import connect_to_mongo, close_mongo_connection
from api import documents, upload, ocr, forgery, fraud
from datetime import datetime

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health Check Endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "timestamp": datetime.utcnow().isoformat()
    }

# Root Endpoint
@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "AI-Powered Document Verification System",
        "version": settings.APP_VERSION,
        "docs": "/docs"
    }

# Include Routers
app.include_router(documents.router, prefix=settings.API_PREFIX)
app.include_router(upload.router)
app.include_router(ocr.router, prefix=settings.API_PREFIX)
app.include_router(forgery.router, prefix=settings.API_PREFIX)
app.include_router(fraud.router, prefix=settings.API_PREFIX)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=settings.DEBUG)
