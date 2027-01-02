"""Supply local settings before the route modules build their auth dependencies."""

import os
from unittest.mock import AsyncMock

import pytest

# The `sample_database` and `mongodb` fixtures.
pytest_plugins = ["gamer_shared.database.testing"]

os.environ.update(
    ZITADEL_ISSUER="https://issuer.invalid",
    ZITADEL_PROJECT_ID="test-project",
    ZITADEL_CLIENT_ID="test-client",
    ZITADEL_CLIENT_SECRET="unused",
    ZITADEL_SERVICE_IDENTITIES='{"test-service":"client-api"}',
)


@pytest.fixture(autouse=True)
def verifier(monkeypatch):
    """Replace only remote key loading and token verification through `monkeypatch`."""
    from app.core.runtime import runtime

    verify = AsyncMock(return_value={"sub": "test-service"})
    monkeypatch.setattr(runtime.verifier, "warm_up", AsyncMock())
    monkeypatch.setattr(runtime.verifier, "verify", verify)
    return verify
