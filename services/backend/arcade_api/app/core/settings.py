# arcade_api/app/core/settings.py

from gamer_shared.core.settings import SharedSettings
from pydantic import Field


class Settings(SharedSettings):
    service_name: str = Field(default="arcade-api", alias="SERVICE_NAME")

    # The nudge that tells an Arcade Agent to ask for work is published through the shared Upstash settings (UPSTASH_REDIS_REST_URL and UPSTASH_REDIS_REST_TOKEN). The agent's subscription to its channel is also how the server knows the arcade is online.
    # The Redis URL that enrollment hands to an agent, for its subscription. It is the TCP address of the same Upstash database, because a subscription needs a connection that stays open. Its Redis user may only subscribe to channels named "arcade:*", so an agent can neither publish nor read keys.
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

    # The release manifest that names the Gamer image and VM runtime every arcade runs, and its SHA-256 (Gamer-Arcade, docs/release-manifest.md). They go into every boot command.
    arcade_manifest_url: str | None = Field(default=None, alias="ARCADE_MANIFEST_URL")
    arcade_manifest_sha256: str | None = Field(
        default=None, alias="ARCADE_MANIFEST_SHA256"
    )
    # How long a one-time enrollment code can be used.
    enrollment_code_ttl_seconds: int = Field(
        default=600, alias="ENROLLMENT_CODE_TTL_SECONDS"
    )
    # How many seconds of play every session's replay buffer holds, for the "save_replay" action. 0 turns the buffer off.
    replay_buffer_seconds: int = Field(default=30, alias="REPLAY_BUFFER_SECONDS")


settings = Settings()
