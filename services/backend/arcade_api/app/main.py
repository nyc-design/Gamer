"""FastAPI entry point for the Arcade API. Every router is included, and every endpoint is a stub."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import (
    agent_route,
    arcades_route,
    controller_mappings_route,
    emulators_route,
    firmware_route,
    hotkey_profiles_route,
    sessions_route,
    shaders_route,
    tools_route,
    webdav_route,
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
    title="Gamer Arcade API",
    lifespan=lifespan,
    version="0.1.0",
    generate_unique_id_function=lambda route: route.name,
)

# Routers in the order they are included, which is the order a request is matched in.
ROUTERS = [
    arcades_route.router,
    agent_route.router,
    sessions_route.router,
    emulators_route.router,
    firmware_route.router,
    tools_route.router,
    controller_mappings_route.router,
    hotkey_profiles_route.router,
    shaders_route.router,
    webdav_route.router,
]
for router in ROUTERS:
    app.include_router(router)


@app.get("/healthz", include_in_schema=False)
async def healthz() -> dict[str, str]:
    return {"status": "ok"}
