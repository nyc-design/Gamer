"""FastAPI entry point for the Saves API."""

from fastapi import FastAPI

from app.api import captures_route, saves_route

app = FastAPI(
    title="Gamer Saves API",
    version="0.1.0",
    generate_unique_id_function=lambda route: route.name,
)
app.include_router(saves_route.router)
app.include_router(captures_route.router)


@app.get("/healthz", include_in_schema=False)
async def healthz() -> dict[str, str]:
    return {"status": "ok"}
