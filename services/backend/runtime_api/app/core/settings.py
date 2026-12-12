# runtime_api/app/core/settings.py

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(populate_by_name=True, extra="ignore")

    service_name: str = Field(default="runtime-api", alias="SERVICE_NAME")

    mongodb_uri: str | None = Field(default=None, alias="MONGODB_URI")
    # Carries only the nudge that tells a Runtime Agent to ask for work.
    redis_url: str | None = Field(default=None, alias="REDIS_URL")

    # The Ed25519 private key that signs every command, base64. The Runtime Agent has the public key built in.
    command_signing_key: str | None = Field(default=None, alias="COMMAND_SIGNING_KEY")
    # How long after a claim the agent may still start a command's script.
    command_expiry_seconds: int = Field(default=300, alias="COMMAND_EXPIRY_SECONDS")

    library_api_url: str | None = Field(default=None, alias="LIBRARY_API_URL")
    saves_api_url: str | None = Field(default=None, alias="SAVES_API_URL")


settings = Settings()
