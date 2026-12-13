# gamer_shared/core/services.py

"""Logical service identities shared by settings and authorization policy."""

from enum import StrEnum


class Service(StrEnum):
    CLIENT_API = "client-api"
    CREDENTIALS_API = "credentials-api"
    GAMES_API = "games-api"
    LIBRARY_API = "library-api"
    ROMM_API = "romm-api"
    RUNTIME_API = "runtime-api"
    SAVES_API = "saves-api"
    STORAGE_API = "storage-api"
