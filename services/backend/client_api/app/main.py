"""FastAPI entry point for the Client API. Every router is included, and every endpoint is a stub."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import (
    configurations_page_route,
    emulator_pages_route,
    game_details_page_route,
    game_library_page_route,
    game_search_page_route,
    login_page_route,
    play_page_route,
    save_slot_modal_route,
    session_builder_page_route,
    session_management_page_route,
    settings_page_route,
    source_entry_search_modal_route,
    sources_page_route,
    tools_pages_route,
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
    title="Gamer Client API",
    lifespan=lifespan,
    version="0.1.0",
    generate_unique_id_function=lambda route: route.name,
)

# Routers in the order they are included, which is the order a request is matched in.
ROUTERS = [
    login_page_route.router,
    game_library_page_route.router,
    game_search_page_route.router,
    sources_page_route.router,
    source_entry_search_modal_route.router,
    game_details_page_route.router,
    save_slot_modal_route.router,
    configurations_page_route.router,
    play_page_route.router,
    session_builder_page_route.router,
    session_management_page_route.router,
    emulator_pages_route.router,
    tools_pages_route.router,
    settings_page_route.router,
]
for router in ROUTERS:
    app.include_router(router)


@app.get("/healthz", include_in_schema=False)
async def healthz() -> dict[str, str]:
    return {"status": "ok"}
