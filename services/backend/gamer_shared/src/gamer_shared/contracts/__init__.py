"""Service-to-service request and response models.

One module per service, named for the service that owns the endpoints
(``library_contracts`` is what library-api serves). The owning service uses
the models as its routes' request and response types; callers get the same
classes back from ``gamer_shared.clients``, so the two cannot drift.

Only wire shapes belong here: no database models, no logic, no settings.
"""
