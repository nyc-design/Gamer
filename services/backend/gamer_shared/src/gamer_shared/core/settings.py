# gamer_shared/core/settings.py

"""Base settings shared by every Gamer backend service.

Each service subclasses :class:`SharedSettings` and adds only its own
service-specific fields. The environment-variable *names*, and the way they are
interpreted (ZITADEL endpoint construction, project audience scope, ...), are
owned by this package; only the *values* differ per deployed service.

    # storage_api/settings.py
    from pydantic import AnyHttpUrl
    from gamer_shared.core.settings import SharedSettings

    class Settings(SharedSettings):
        library_api_url: AnyHttpUrl

    settings = Settings()
"""

from __future__ import annotations

import json
from functools import cached_property
from typing import Literal

from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from gamer_shared.core.errors import ConfigurationError
from gamer_shared.core.services import Service

Environment = Literal["local", "dev", "staging", "prod"]


class SharedSettings(BaseSettings):
    model_config = SettingsConfigDict(
        case_sensitive=False,
        extra="ignore",
        env_file=None,
        populate_by_name=True,
    )

    service_name: str = Field(default="gamer-service", alias="SERVICE_NAME")
    environment: Environment = Field(default="local", alias="ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # OpenTelemetry is configured directly from the process environment by the
    # OpenTelemetry SDK, so these are reference comments rather than model fields:
    # OTEL_SERVICE_NAME=<service-name>
    # OTEL_RESOURCE_ATTRIBUTES=deployment.environment=<local|dev|staging|prod>
    # OTEL_EXPORTER_OTLP_ENDPOINT=https://<collector-endpoint>
    # OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
    # OTEL_LOGS_EXPORTER=none

    # Zitadel
    zitadel_issuer: str | None = Field(default=None, alias="ZITADEL_ISSUER")
    zitadel_client_id: str | None = Field(default=None, alias="ZITADEL_CLIENT_ID")
    zitadel_client_secret: str | None = Field(
        default=None, alias="ZITADEL_CLIENT_SECRET"
    )
    zitadel_project_id: str | None = Field(default=None, alias="ZITADEL_PROJECT_ID")

    # Optional endpoint overrides — derived from the issuer when unset.
    zitadel_jwks_uri: str | None = Field(default=None, alias="ZITADEL_JWKS_URI")
    zitadel_token_uri: str | None = Field(default=None, alias="ZITADEL_TOKEN_URI")

    # Token handling — same defaults everywhere unless a service overrides them.
    token_leeway_seconds: int = Field(default=60, alias="TOKEN_LEEWAY_SECONDS")
    jwks_cache_seconds: int = Field(default=3600, alias="JWKS_CACHE_SECONDS")
    jwks_min_refresh_seconds: int = Field(default=60, alias="JWKS_MIN_REFRESH_SECONDS")
    service_token_refresh_margin_seconds: int = Field(
        default=300, alias="SERVICE_TOKEN_REFRESH_MARGIN_SECONDS"
    )
    auth_http_timeout_seconds: float = Field(
        default=10.0, alias="AUTH_HTTP_TIMEOUT_SECONDS"
    )

    # Immutable ZITADEL service subject -> logical Gamer service. The JSON
    # values must be members of authorization.permissions.Service, for example:
    # {"248163...": "client-api", "839201...": "runtime-api"}
    zitadel_service_identities_raw: str | None = Field(
        default=None, alias="ZITADEL_SERVICE_IDENTITIES"
    )

    # MongoDB — each service has its own database; the name may instead be the
    # path of the URI.
    mongodb_uri: str | None = Field(default=None, alias="MONGODB_URI")
    mongodb_database: str | None = Field(default=None, alias="MONGODB_DATABASE")

    # Upstash
    upstash_redis_rest_url: str | None = Field(
        default=None, alias="UPSTASH_REDIS_REST_URL"
    )
    upstash_redis_rest_token: str | None = Field(
        default=None, alias="UPSTASH_REDIS_REST_TOKEN"
    )

    @property
    def rate_limit_key_prefix(self) -> str:
        return (
            f"{self.cache_namespace}:{self.environment}:{self.service_name}:ratelimit"
        )

    cache_namespace: str = Field(default="gamer", alias="CACHE_NAMESPACE")

    # The Upstash client defaults to one retry with a three second interval,
    # which is far too long to sit inside an auth hot path bounded by
    # CACHE_LOCK_WAIT_SECONDS. A cache miss is cheap; a stalled request is not.
    upstash_rest_retries: int = Field(default=1, alias="UPSTASH_REST_RETRIES")
    upstash_rest_retry_interval_seconds: float = Field(
        default=0.1, alias="UPSTASH_REST_RETRY_INTERVAL_SECONDS"
    )

    # Cache encryption — comma-separated Fernet keys shared by every service,
    # sourced from GCP Secret Manager. The first encrypts, any of them decrypt,
    # so rotation is "prepend the new key". Without it, sensitive values are
    # never written to Redis (see cache/encryption.py).
    cache_encryption_key: str | None = Field(default=None, alias="CACHE_ENCRYPTION_KEY")

    # Single-flight — caps how many instances mint the same artifact at once
    # when a cold key is missed by a whole scale-out burst simultaneously.
    cache_lock_ttl_seconds: int = Field(default=10, alias="CACHE_LOCK_TTL_SECONDS")
    cache_lock_wait_seconds: float = Field(default=5.0, alias="CACHE_LOCK_WAIT_SECONDS")
    cache_lock_poll_interval_seconds: float = Field(
        default=0.1, alias="CACHE_LOCK_POLL_INTERVAL_SECONDS"
    )

    # Idempotency — how long a replayable response is kept for an Idempotency-Key.
    idempotency_ttl_seconds: int = Field(
        default=86_400, gt=0, alias="IDEMPOTENCY_TTL_SECONDS"
    )

    # Internal service URLs
    client_api_url: AnyHttpUrl | None = Field(default=None, alias="CLIENT_API_URL")
    credentials_api_url: AnyHttpUrl | None = Field(
        default=None, alias="CREDENTIALS_API_URL"
    )
    games_api_url: AnyHttpUrl | None = Field(default=None, alias="GAMES_API_URL")
    library_api_url: AnyHttpUrl | None = Field(default=None, alias="LIBRARY_API_URL")
    romm_api_url: AnyHttpUrl | None = Field(default=None, alias="ROMM_API_URL")
    runtime_api_url: AnyHttpUrl | None = Field(default=None, alias="RUNTIME_API_URL")
    saves_api_url: AnyHttpUrl | None = Field(default=None, alias="SAVES_API_URL")
    storage_api_url: AnyHttpUrl | None = Field(default=None, alias="STORAGE_API_URL")
    internal_http_timeout_seconds: float = Field(
        default=30.0, gt=0, alias="INTERNAL_HTTP_TIMEOUT_SECONDS"
    )
    external_http_timeout_seconds: float = Field(
        default=30.0, gt=0, alias="EXTERNAL_HTTP_TIMEOUT_SECONDS"
    )

    # Telemetry is not read here: `opentelemetry-instrument` reads the whole
    # OTEL_* namespace itself. Mirroring those names into settings would give
    # them a second, non-authoritative home.

    # ---------------------------------------------------------------- Zitadel

    @property
    def zitadel_issuer_url(self) -> str:
        """Issuer without a trailing slash. Raises when ZITADEL is unconfigured."""

        if not self.zitadel_issuer:
            raise ConfigurationError("ZITADEL_ISSUER is not configured")

        return self.zitadel_issuer.rstrip("/")

    @property
    def zitadel_discovery_url(self) -> str:
        return f"{self.zitadel_issuer_url}/.well-known/openid-configuration"

    @property
    def zitadel_token_url(self) -> str:
        return self.zitadel_token_uri or f"{self.zitadel_issuer_url}/oauth/v2/token"

    @property
    def zitadel_jwks_url(self) -> str:
        return self.zitadel_jwks_uri or f"{self.zitadel_issuer_url}/oauth/v2/keys"

    @property
    def zitadel_project_audience_scope(self) -> str:
        """Scope that makes ZITADEL audience the issued token at our project."""

        if not self.zitadel_project_id:
            raise ConfigurationError("ZITADEL_PROJECT_ID is not configured")

        return f"urn:zitadel:iam:org:project:id:{self.zitadel_project_id}:aud"

    @property
    def zitadel_service_token_scopes(self) -> frozenset[str]:
        """Protocol scopes sent to ZITADEL for machine-to-machine tokens."""

        return frozenset({"openid", self.zitadel_project_audience_scope})

    @cached_property
    def zitadel_service_identities(self) -> dict[str, Service]:
        """Map immutable ZITADEL service subjects to code-owned identities."""

        if not self.zitadel_service_identities_raw:
            return {}

        try:
            configured = json.loads(self.zitadel_service_identities_raw)

        except json.JSONDecodeError as exc:
            raise ConfigurationError(
                "ZITADEL_SERVICE_IDENTITIES must be a JSON object"
            ) from exc

        if not isinstance(configured, dict) or not all(
            isinstance(subject, str) and isinstance(service, str)
            for subject, service in configured.items()
        ):
            raise ConfigurationError(
                "ZITADEL_SERVICE_IDENTITIES must map subject strings to service names"
            )

        try:
            return {
                subject: Service(service) for subject, service in configured.items()
            }

        except ValueError as exc:
            raise ConfigurationError(
                f"ZITADEL_SERVICE_IDENTITIES contains an unknown service: {exc}"
            ) from exc

    @property
    def zitadel_accepted_audiences(self) -> frozenset[str]:
        """Audiences a locally verified token may carry."""

        return frozenset(
            value
            for value in (self.zitadel_project_id, self.zitadel_client_id)
            if value
        )

    @property
    def zitadel_configured(self) -> bool:
        return bool(
            self.zitadel_issuer
            and self.zitadel_client_id
            and self.zitadel_client_secret
            and self.zitadel_project_id
        )

    def require_zitadel(self) -> None:
        """Fail fast at boot when ZITADEL settings are incomplete."""

        missing = [
            name
            for name, value in (
                ("ZITADEL_ISSUER", self.zitadel_issuer),
                ("ZITADEL_CLIENT_ID", self.zitadel_client_id),
                ("ZITADEL_CLIENT_SECRET", self.zitadel_client_secret),
                ("ZITADEL_PROJECT_ID", self.zitadel_project_id),
            )
            if not value
        ]

        if missing:
            raise ConfigurationError(f"Missing ZITADEL settings: {', '.join(missing)}")

    # --------------------------------------------------------------- Upstash

    @property
    def upstash_configured(self) -> bool:
        return bool(self.upstash_redis_rest_url and self.upstash_redis_rest_token)

    def require_upstash(self) -> None:
        """Fail fast at boot when a service depends on the shared cache."""

        missing = [
            name
            for name, value in (
                ("UPSTASH_REDIS_REST_URL", self.upstash_redis_rest_url),
                ("UPSTASH_REDIS_REST_TOKEN", self.upstash_redis_rest_token),
            )
            if not value
        ]

        if missing:
            raise ConfigurationError(f"Missing Upstash settings: {', '.join(missing)}")

    @property
    def cache_encryption_configured(self) -> bool:
        return bool(self.cache_encryption_key)

    def require_cache_encryption(self) -> None:
        """Fail fast at boot when a service expects to share cached credentials."""

        if not self.cache_encryption_key:
            raise ConfigurationError("Missing cache settings: CACHE_ENCRYPTION_KEY")

    # --------------------------------------------------------------- Internal

    def internal_service_url(self, service_name: str) -> str:
        normalized = service_name.replace("_", "-").lower()

        urls = {
            "client-api": self.client_api_url,
            "credentials-api": self.credentials_api_url,
            "games-api": self.games_api_url,
            "library-api": self.library_api_url,
            "romm-api": self.romm_api_url,
            "runtime-api": self.runtime_api_url,
            "saves-api": self.saves_api_url,
            "storage-api": self.storage_api_url,
        }

        url = urls.get(normalized)
        if not url:
            raise ConfigurationError(
                f"No internal URL configured for service: {service_name}"
            )

        return str(url).rstrip("/")
