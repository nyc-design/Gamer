# runtime_api/app/main.py

"""Stub: the Runtime Route and the Session Route are declared so their contracts can be reviewed; none is implemented yet."""

from fastapi import FastAPI

from app.api import runtime_route, session_route

# operationId is the route function's name, which is what a generated client calls its method.
app = FastAPI(
    title="Gamer Runtime API",
    version="0.1.0",
    generate_unique_id_function=lambda route: route.name,
)
app.include_router(runtime_route.router)
app.include_router(session_route.router)


@app.get("/healthz", include_in_schema=False)
async def healthz():
    return {"status": "ok"}
