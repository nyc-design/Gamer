# arcade_api/app/services/clients/credentials_client.py

"""Temporary: the Arcade API's calls to the Credentials API, which holds a user's Steam login and the user's Tailscale credential, so the user gives each of them once in the web app and no arcade asks again.

This file is a stand-in and will be deleted. Clients for Gamer's own APIs are generated into `gamer_shared/clients/<api>_client.py` from each API's OpenAPI schema (`services/backend/scripts/generate_clients.py`), with one method per route, named after the route function. The Credentials API has no routes or contracts yet, so nothing can be generated for it. Once it has them, callers use the generated `CredentialsClient`.

Nothing that these functions return is stored by the Arcade API or written to a log. A token or key is put into a command's secrets when the Arcade Agent claims the command, and nowhere else.
"""


# STUB: has_steam_login
async def has_steam_login(user_id: str) -> bool:
    """Asks the Credentials API whether a user has a Steam login that has not expired. Returns True when they have. No token is returned, so `start_session` can refuse a Steam game early without handling a secret.

    `user_id` is the user whose Steam login is looked for.
    """

    raise NotImplementedError


# STUB: get_steam_token
async def get_steam_token(user_id: str) -> str | None:
    """Asks the Credentials API for a user's Steam refresh token, with which Steam on an arcade signs in and downloads the user's games without a prompt. Returns None when the user has no Steam login or it has expired.

    `user_id` is the user whose token is read.
    """

    raise NotImplementedError


# STUB: get_tailscale_auth_key
async def get_tailscale_auth_key(user_id: str) -> str | None:
    """Asks the Credentials API for a key with which an arcade joins a user's tailnet without the user approving a link. Returns None when the user has stored no Tailscale credential, and the network command then falls back to the approval link.

    `user_id` is the user whose tailnet the arcade joins. The Credentials API decides how the key is made. A Tailscale auth key expires after at most 90 days, so the user's stored credential is expected to be an OAuth client, from which the Credentials API makes a new single-use key at each call.
    """

    raise NotImplementedError
