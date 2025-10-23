"""Main FastAPI application for AI Language Tutor."""

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.adapters.supabase_client import get_supabase_adapter
from app.config import settings

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        (
            structlog.processors.JSONRenderer()
            if settings.log_format == "json"
            else structlog.dev.ConsoleRenderer()
        ),
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="AI-powered language tutor for Telegram",
    version="0.1.0",
    debug=settings.debug,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.debug else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/healthz")
async def health_check():
    """Health check endpoint."""
    # Check Supabase connection if configured
    supabase_status = {"status": "not_configured"}
    if settings.supabase_url and settings.supabase_key:
        try:
            supabase_adapter = get_supabase_adapter()
            supabase_status = await supabase_adapter.health_check()
        except Exception as e:
            supabase_status = {"status": "error", "error": str(e)}

    return {"status": "ok", "service": settings.app_name, "supabase": supabase_status}


@app.get("/")
async def root():
    """Root endpoint with basic info."""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": "0.1.0",
        "environment": settings.environment,
    }


if __name__ == "__main__":
    import uvicorn

    logger.info(
        "Starting AI Language Tutor",
        host=settings.api_host,
        port=settings.api_port,
        environment=settings.environment,
    )

    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
