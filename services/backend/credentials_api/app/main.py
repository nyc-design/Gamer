"""FastAPI entry point for the Credentials API. No route is declared yet."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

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
    title="Gamer Credentials API",
    lifespan=lifespan,
    version="0.1.0",
    generate_unique_id_function=lambda route: route.name,
)


@app.get("/healthz", include_in_schema=False)
async def healthz() -> dict[str, str]:
    return {"status": "ok"}
