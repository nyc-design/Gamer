"""Shared settings: what services read, derive, and fail fast on.

Pydantic's own parsing is not retested here. What matters is the contract this
package owns — the ZITADEL endpoints derived from an issuer, the defaults every
service inherits, and the ``require_*`` checks that turn a misconfigured
deployment into a boot failure instead of a 500 on the first request.
"""

from __future__ import annotations

import pytest
from gamer_shared.core.errors import ConfigurationError
from gamer_shared.core.settings import SharedSettings

from tests.helpers import CLIENT_ID, ISSUER, PROJECT_ID


def test_zitadel_endpoints_are_derived_from_the_issuer(
    settings: SharedSettings,
) -> None:
    # One variable configures the lot, so a service cannot half-point at a
    # different ZITADEL instance.
    assert settings.zitadel_issuer_url == ISSUER  # trailing slash normalized away
    assert settings.zitadel_token_url == f"{ISSUER}/oauth/v2/token"
    assert settings.zitadel_jwks_url == f"{ISSUER}/oauth/v2/keys"
    assert (
        settings.zitadel_discovery_url == f"{ISSUER}/.well-known/openid-configuration"
    )

    # ...unless one endpoint is pinned explicitly, e.g. a CDN-fronted JWKS.
    assert (
        SharedSettings(
            ZITADEL_ISSUER=ISSUER, ZITADEL_JWKS_URI="https://cdn.example/keys"
        ).zitadel_jwks_url
        == "https://cdn.example/keys"
    )

    with pytest.raises(ConfigurationError, match="ZITADEL_ISSUER"):
        _ = SharedSettings().zitadel_token_url


def test_zitadel_audience_derivations(settings: SharedSettings) -> None:
    # The scope that makes ZITADEL audience a token at our project, and the
    # audiences a locally verified token may then carry.
    assert (
        settings.zitadel_project_audience_scope
        == f"urn:zitadel:iam:org:project:id:{PROJECT_ID}:aud"
    )
    assert settings.zitadel_accepted_audiences == frozenset({PROJECT_ID, CLIENT_ID})


def test_require_checks_name_every_missing_variable() -> None:
    settings = SharedSettings(ZITADEL_ISSUER=ISSUER)

    assert settings.zitadel_configured is False

    with pytest.raises(ConfigurationError) as excinfo:
        settings.require_zitadel()

    # All of them at once: a boot failure that names one variable per redeploy
    # is three redeploys.
    message = str(excinfo.value)

    assert "ZITADEL_CLIENT_ID" in message
    assert "ZITADEL_CLIENT_SECRET" in message
    assert "ZITADEL_PROJECT_ID" in message
    assert "ZITADEL_ISSUER" not in message

    with pytest.raises(ConfigurationError, match="UPSTASH_REDIS_REST_URL"):
        settings.require_upstash()

    with pytest.raises(ConfigurationError, match="CACHE_ENCRYPTION_KEY"):
        settings.require_cache_encryption()


def test_services_read_the_environment_and_add_their_own_fields(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SERVICE_NAME", "library-api")
    monkeypatch.setenv("ZITADEL_ISSUER", ISSUER)
    monkeypatch.setenv("STORAGE_API_URL", "https://storage.internal/")

    class Settings(SharedSettings):
        pass

    settings = Settings()

    assert settings.service_name == "library-api"
    # Underscores or hyphens, trailing slash stripped, so callers can join a
    # path onto it without thinking about it.
    assert settings.internal_service_url("storage_api") == "https://storage.internal"

    with pytest.raises(ConfigurationError, match="library-api"):
        settings.internal_service_url("library-api")


def test_defaults_every_service_inherits(settings: SharedSettings) -> None:
    # The Upstash client's own default is a 3s retry interval, which would eat
    # most of the window a waiting instance is given by CACHE_LOCK_WAIT_SECONDS.
    assert (
        settings.upstash_rest_retry_interval_seconds < settings.cache_lock_wait_seconds
    )

    # A lock has to outlive a mint but not a request, and the poll has to fit
    # inside the wait several times over.
    assert (
        settings.cache_lock_poll_interval_seconds
        < settings.cache_lock_wait_seconds
        < settings.jwks_cache_seconds
    )
    assert settings.cache_lock_ttl_seconds > settings.cache_lock_wait_seconds
