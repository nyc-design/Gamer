"""What the Saves API's routes take and return, for the routes that another Gamer API calls. One module per route.

This file re-exports every model, so `gamer_shared.contracts.saves_contracts` names them all, which the client generator relies on.
"""

from gamer_shared.contracts.saves_contracts.captures_contracts import *
from gamer_shared.contracts.saves_contracts.saves_contracts import *
