# arcade_api/app/main.py

"""The Arcade Route and the Session Route. `start_session` is implemented. Every other endpoint is a stub that answers 501, declared so its contract can be reviewed."""

from fastapi import FastAPI

from app.api import arcade_route, session_route

# operationId is the route function's name, which is what a generated client calls its method.
app = FastAPI(
    title="Gamer Arcade API",
    version="0.1.0",
    generate_unique_id_function=lambda route: route.name,
)
app.include_router(arcade_route.router)
app.include_router(session_route.router)


@app.get("/healthz", include_in_schema=False)
async def healthz():
    return {"status": "ok"}
