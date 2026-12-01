"""FastAPI application package initialization."""
import os
from contextlib import asynccontextmanager

try:
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import FileResponse
    from fastapi.staticfiles import StaticFiles
    _HAS_FASTAPI = True
except ImportError:
    _HAS_FASTAPI = False
    class FastAPI:
        def __init__(self, *args, **kwargs):
            self.routers = []
        def add_middleware(self, *args, **kwargs):
            pass
        def include_router(self, router, *args, **kwargs):
            self.routers.append(router)
        def get(self, *args, **kwargs):
            return lambda fn: fn
        def mount(self, *args, **kwargs):
            pass
    class CORSMiddleware:
        pass
    FileResponse = None
    StaticFiles = None

from .routes import api_router
from .v1 import v1_router
from .auth import verify_startup_security_config


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan: initialize the database, seed defaults, start the
    worker pool and its run processor, then drain it on shutdown.
    """
    # Imported lazily so that importing the API module for pure unit tests does
    # not start worker threads or touch the database.
    from ..runtime import start_runtime, stop_runtime

    start_runtime()
    try:
        yield
    finally:
        stop_runtime()


def create_app() -> FastAPI:
    verify_startup_security_config()
    
    app = FastAPI(
        title="Allowance Platform",
        version="5.0.0",
        description="Autonomous Financial Authorization Engine for AI Agents",
        lifespan=lifespan,
    )
    
    raw_origins = os.environ.get(
        "CORS_ORIGINS",
        "http://localhost:8000,http://127.0.0.1:8000,http://localhost:5173",
    )
    allow_origins = [o.strip() for o in raw_origins.split(",") if o.strip()]
    allow_credentials = "*" not in allow_origins

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=allow_credentials,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "X-Admin-Token", "X-Demo-Session", "X-Api-Key", "Idempotency-Key"],
    )
    
    app.include_router(api_router)
    app.include_router(v1_router)

    @app.get("/health")
    def root_health():
        return {"status": "ok", "platform": "Allowance v5.0", "env": os.environ.get("APP_ENV", "development")}

    dist_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "frontend", "dist"))
    if _HAS_FASTAPI and os.path.isdir(dist_dir):
        assets_dir = os.path.join(dist_dir, "assets")
        if os.path.isdir(assets_dir):
            app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")
        index_html = os.path.join(dist_dir, "index.html")
        if os.path.isfile(index_html):
            @app.get("/{full_path:path}", include_in_schema=False)
            def serve_spa(full_path: str):
                return FileResponse(index_html)

    return app

app = create_app()
