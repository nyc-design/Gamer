"""Shared MongoDB access for every service's own database."""

from gamer_shared.database.mongo import MongoCollection, MongoDatabase

__all__ = [
    "MongoCollection",
    "MongoDatabase",
]
