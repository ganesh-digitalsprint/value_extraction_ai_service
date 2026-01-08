# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.routes.extract_routes import router as extraction_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Data Extraction Engine",
        description="AI-powered CSV data extraction system",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"], 
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # API Routes
    app.include_router(
        extraction_router,
        prefix="/api/v1",
        tags=["Extraction"]
    )

    # Root
    @app.get("/", tags=["System"])
    async def root():
        return {
            "service": "Data Extraction Engine API",
            "status": "active"
        }

    # Health
    @app.get("/health", tags=["System"])
    async def health_check():
        return {"status": "healthy"}

    return app


app = create_app()
