"""Service-to-service request and response models.

One package per service, named for the service that owns the endpoints
(``games_contracts`` is what games-api serves), with one module per route. The owning service uses
the models as its routes' request and response types; callers get the same
classes back from ``gamer_shared.clients``, so the two cannot drift.

Only wire shapes belong here: no database models, no logic, no settings.
"""
