# Gamer Shared

Code shared by every backend API: contracts between APIs, database and cache clients, HTTP and middleware helpers. It is a library, not a service, so it has no LikeC4 element.

Only the contracts exist so far. `src/gamer_shared/contracts/runtime_contracts.py` holds what the Runtime API's Runtime Route and Session Route take and return. Each contracts module starts with a list of every method and path and its result.
