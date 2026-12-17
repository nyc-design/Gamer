"""FastAPI entry point for the Saves API."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import captures_route, saves_route
from app.core.runtime import runtime


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Warm the verifier for `app` and release the runtime on shutdown."""
    try:
        await runtime.startup()
        yield
    finally:
        await runtime.aclose()


app = FastAPI(
    title="Gamer Saves API",
    lifespan=lifespan,
    version="0.1.0",
    generate_unique_id_function=lambda route: route.name,
)
app.include_router(saves_route.router)
app.include_router(captures_route.router)


@app.get("/healthz", include_in_schema=False)
async def healthz() -> dict[str, str]:
    return {"status": "ok"}
