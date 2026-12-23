"""Shared service dependencies for the Saves API."""

from typing import Self

from gamer_shared.core.settings import SharedSettings
from gamer_shared.runtime import ServiceRuntime
from pydantic import Field, model_validator


class Settings(SharedSettings):
    service_name: str = Field(default="saves-api", alias="SERVICE_NAME")
    save_min_versions: int = Field(default=3, ge=1, alias="SAVE_MIN_VERSIONS")
    save_max_versions: int = Field(default=100, ge=1, alias="SAVE_MAX_VERSIONS")
    save_max_storage_bytes: int = Field(
        default=1_000_000_000, ge=1, alias="SAVE_MAX_STORAGE_BYTES"
    )

    # How long a checkout keeps other clients from checking the slot out or changing it.
    save_lease_seconds: int = Field(default=21_600, ge=1, alias="SAVE_LEASE_SECONDS")

    @model_validator(mode="after")
    def check_version_limits(self) -> Self:
        """Reject a minimum history that exceeds the configured version limit."""
        if self.save_min_versions > self.save_max_versions:
            raise ValueError("SAVE_MIN_VERSIONS cannot exceed SAVE_MAX_VERSIONS")
        return self


settings = Settings()
runtime = ServiceRuntime(settings)
