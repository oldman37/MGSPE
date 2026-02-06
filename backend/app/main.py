"""
MGSPE FastAPI Application
Municipal Growth & Sustainability Projection Engine
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from app.config import settings
from app.routers import projections, import_data, database
from app.database import init_db, check_db_connection, mark_db_initialized

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    
    # Initialize database
    try:
        init_db()
        mark_db_initialized()
        if check_db_connection():
            logger.info("✓ Database connection verified")
        else:
            logger.error("✗ Database connection failed!")
    except Exception as e:
        logger.error(f"Database initialization error: {e}")
    
    # Security validation
    if settings.SECRET_KEY == "INSECURE_DEFAULT_CHANGE_IN_PRODUCTION":
        logger.warning("⚠️  WARNING: Using default SECRET_KEY! Change this in production!")
    
    yield
    
    # Shutdown
    logger.info("Shutting down MGSPE API")


# Initialize FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Municipal Growth & Sustainability Projection Engine API",
    docs_url=f"{settings.API_V1_PREFIX}/docs",
    redoc_url=f"{settings.API_V1_PREFIX}/redoc",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    lifespan=lifespan
)


# Security Middleware Configuration

# 1. CORS - Cross-Origin Resource Sharing
# Only allow requests from specified origins (no wildcard in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
    max_age=600,  # Cache preflight requests for 10 minutes
)

# 2. Trusted Host - Prevent Host Header attacks
if settings.ENVIRONMENT == "production":
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["*.azurewebsites.net", "yourdomain.com"]
    )


# Include routers
app.include_router(projections.router, prefix=settings.API_V1_PREFIX)
app.include_router(import_data.router, prefix=settings.API_V1_PREFIX)
app.include_router(database.router, prefix=settings.API_V1_PREFIX)
app.include_router(database.crud_router, prefix=settings.API_V1_PREFIX)  # CRUD endpoints


# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """Root endpoint - API information."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "docs": f"{settings.API_V1_PREFIX}/docs",
        "health": f"{settings.API_V1_PREFIX}/projections/health"
    }


# Health check endpoint
@app.get("/health", tags=["health"])
async def health():
    """Health check endpoint."""
    from app.database import check_db_connection
    
    is_connected = check_db_connection()
    
    return {
        "status": "healthy" if is_connected else "degraded",
        "database": "connected" if is_connected else "disconnected"
    }


# Global health check
@app.get("/health", tags=["health"])
async def health():
    """Global health check endpoint."""
    db_status = check_db_connection()
    return {
        "status": "healthy" if db_status else "degraded",
        "version": settings.APP_VERSION,
        "database": "connected" if db_status else "disconnected"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
