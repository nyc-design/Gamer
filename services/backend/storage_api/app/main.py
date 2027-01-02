"""FastAPI entry point for the Storage API. Every router is included, and every endpoint is a stub."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import (
    files_route,
    torrents_route,
)
from app.core.runtime import runtime


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Warm the verifier for `app` and release the runtime on shutdown."""
    try:
        await runtime.startup()
        yield
    finally:
        await runtime.aclose()


# operationId is the route function's name, which is what a generated client calls its method.
app = FastAPI(
    title="Gamer Storage API",
    lifespan=lifespan,
    version="0.1.0",
    generate_unique_id_function=lambda route: route.name,
)

# Routers in the order they are included, which is the order a request is matched in.
ROUTERS = [
    files_route.router,
    torrents_route.router,
]
for router in ROUTERS:
    app.include_router(router)


@app.get("/healthz", include_in_schema=False)
async def healthz() -> dict[str, str]:
    return {"status": "ok"}
