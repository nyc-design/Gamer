"""What the Storage API's routes take and return, for the routes that another Gamer API calls. One module per route.

This file re-exports every model, so `gamer_shared.contracts.storage_contracts` names them all, which the client generator relies on.
"""

from gamer_shared.contracts.storage_contracts.files_contracts import *
from gamer_shared.contracts.storage_contracts.torrents_contracts import *
