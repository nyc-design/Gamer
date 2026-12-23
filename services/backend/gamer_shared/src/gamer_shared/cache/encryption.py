# gamer_shared/cache/encryption.py

"""Encryption for sensitive values stored in the shared cache.

Upstash is a network-reachable store shared by every service, so anything
written there is readable by anyone holding the Upstash REST token. Service
access tokens are live bearer credentials, so they are encrypted before they
leave the process.

The primitive is :class:`cryptography.fernet.MultiFernet` — the standard
library answer for symmetric at-rest encryption with key rotation, and the same
construction Airflow, OpenStack Keystone and Netflix Lemur use for stored
secrets. There is nothing bespoke here: ``CACHE_ENCRYPTION_KEY`` is a
comma-separated list of Fernet keys, the **first** encrypts and **any** of them
decrypts, so a rotation is "prepend the new key, redeploy, drop the old one
once the TTLs have turned over".

Fernet tokens carry their own version byte, timestamp and HMAC, so a plaintext
value planted in an encrypted slot fails to decrypt exactly like a tampered one
does. Callers treat any decryption failure as a cache miss.

This module is deliberately generic — anything sensitive we later want to cache
(provider access tokens, WebDAV token metadata) goes through the same path.
"""

from __future__ import annotations

from cryptography.fernet import Fernet, MultiFernet

from gamer_shared.core.errors import ConfigurationError
from gamer_shared.core.logging import get_logger
from gamer_shared.core.settings import SharedSettings

logger = get_logger(__name__)


def generate_cache_encryption_key() -> str:
    """Mint a new Fernet key for ``CACHE_ENCRYPTION_KEY``."""

    return Fernet.generate_key().decode("ascii")


def create_cache_encryptor(settings: SharedSettings) -> MultiFernet | None:
    """Build the encryptor from settings, or ``None`` when no key is configured.

    ``CACHE_ENCRYPTION_KEY`` is a comma-separated Fernet key list: the first
    key encrypts, any of them decrypts.

    Without a key the cache refuses to write sensitive values to Redis at all
    (see :class:`~gamer_shared.cache.redis_cache.RedisCache`), so an
    unconfigured deployment degrades to in-process-only credential caching
    rather than writing plaintext tokens to a shared store. A key that is set
    but unusable is a different thing entirely and fails the boot.
    """

    if not settings.cache_encryption_key:
        logger.info(
            "CACHE_ENCRYPTION_KEY is not set; sensitive values will not be cached in Redis"
        )

        return None

    try:
        fernets = [
            Fernet(key.strip())
            for key in settings.cache_encryption_key.split(",")
            if key.strip()
        ]

    except (ValueError, TypeError) as exc:
        raise ConfigurationError(
            f"CACHE_ENCRYPTION_KEY is not a valid Fernet key list: {exc}"
        ) from exc

    if not fernets:
        raise ConfigurationError("CACHE_ENCRYPTION_KEY is empty")

    return MultiFernet(fernets)
