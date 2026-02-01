import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: load model on startup."""
    logger.info("Starting HairFastGAN API...")
    try:
        from app.hair_swap_service import warmup_model
        warmup_model()
        logger.info("Model warmup complete")
    except Exception as e:
        logger.warning(f"Model warmup failed (will load on first request): {e}")
    yield
    logger.info("Shutting down HairFastGAN API")


app = FastAPI(
    title="HairFastGAN API",
    description=(
        "API for realistic hair style transfer using HairFastGAN. "
        "Upload a face image, a hair shape reference, and a hair color reference "
        "to get a realistic hair swap result."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware for external site integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "name": "HairFastGAN API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health",
    }
