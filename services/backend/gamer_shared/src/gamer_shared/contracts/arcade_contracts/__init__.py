"""What the Arcade API's routes take and return, for the routes that another Gamer API calls. One module per route.

This file re-exports every model, so `gamer_shared.contracts.arcade_contracts` names them all, which the client generator relies on.
"""

from gamer_shared.contracts.arcade_contracts.arcades_contracts import *
from gamer_shared.contracts.arcade_contracts.controller_mappings_contracts import *
from gamer_shared.contracts.arcade_contracts.emulators_contracts import *
from gamer_shared.contracts.arcade_contracts.firmware_contracts import *
from gamer_shared.contracts.arcade_contracts.hotkey_profiles_contracts import *
from gamer_shared.contracts.arcade_contracts.sessions_contracts import *
from gamer_shared.contracts.arcade_contracts.shaders_contracts import *
from gamer_shared.contracts.arcade_contracts.tools_contracts import *
