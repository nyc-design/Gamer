"""Shared service dependencies for the Library API."""

from gamer_shared.core.settings import SharedSettings
from gamer_shared.runtime import ServiceRuntime
from pydantic import Field


class Settings(SharedSettings):
    service_name: str = Field(default="library-api", alias="SERVICE_NAME")


settings = Settings()
runtime = ServiceRuntime(settings)
