# arcade_api/app/core/settings.py

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(populate_by_name=True, extra="ignore")

    service_name: str = Field(default="arcade-api", alias="SERVICE_NAME")

    mongodb_uri: str | None = Field(default=None, alias="MONGODB_URI")
    # Carries the nudge that tells an Arcade Agent to ask for work. The agent's subscription to its channel is also how the server knows the arcade is online.
    redis_url: str | None = Field(default=None, alias="REDIS_URL")
    # The Redis URL that enrolment hands to an agent, for its subscription. Which credentials an agent's URL carries has not been designed.
    agent_redis_url: str | None = Field(default=None, alias="AGENT_REDIS_URL")

    # The Ed25519 private key that signs every command, base64. The Arcade Agent has the public key built in.
    command_signing_key: str | None = Field(default=None, alias="COMMAND_SIGNING_KEY")
    # The name the agent knows that key's public half by, sent with every command as `key_id`.
    command_signing_key_id: str | None = Field(
        default=None, alias="COMMAND_SIGNING_KEY_ID"
    )
    # How long after a claim the agent may still start a command's script.
    command_expiry_seconds: int = Field(default=300, alias="COMMAND_EXPIRY_SECONDS")
    # How long a released command waits to be claimed before it becomes "expired". 30 is a proposed default, not a measured one.
    command_claim_timeout_seconds: int = Field(
        default=30, alias="COMMAND_CLAIM_TIMEOUT_SECONDS"
    )

    library_api_url: str | None = Field(default=None, alias="LIBRARY_API_URL")
    saves_api_url: str | None = Field(default=None, alias="SAVES_API_URL")


settings = Settings()
