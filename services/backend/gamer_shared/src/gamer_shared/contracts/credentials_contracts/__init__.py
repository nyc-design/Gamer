"""What the Credentials API's routes take and return, for the routes that another Gamer API calls. One module per route.

This file re-exports every model, so `gamer_shared.contracts.credentials_contracts` names them all, which the client generator relies on.
"""

from gamer_shared.contracts.credentials_contracts.connections_contracts import *
from gamer_shared.contracts.credentials_contracts.credentials_contracts import *
