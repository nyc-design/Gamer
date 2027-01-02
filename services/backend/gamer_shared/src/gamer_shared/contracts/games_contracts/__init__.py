"""What the Games API's routes take and return, for the routes that another Gamer API calls. One module per route.

This file re-exports every model, so `gamer_shared.contracts.games_contracts` names them all, which the client generator relies on.
"""

from gamer_shared.contracts.games_contracts.assets_contracts import *
from gamer_shared.contracts.games_contracts.games_contracts import *
from gamer_shared.contracts.games_contracts.library_contracts import *
from gamer_shared.contracts.games_contracts.sources_contracts import *
