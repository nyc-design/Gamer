# runtime_api/app/services/clients/library_client.py

"""Temporary: the Runtime API's calls to the Library API, which owns the games in a user's library.

This file is a stand-in and will be deleted. Clients for Gamer's own APIs are generated into `gamer_shared/clients/<api>_client.py` from each API's OpenAPI schema (`services/backend/scripts/generate_clients.py`), with one method per route, named after the route function. The Library API has no routes or contracts yet, so nothing can be generated for it. Once it has them, callers use the generated `LibraryClient`, and `LibraryGame` is replaced by the model in `gamer_shared/contracts/library_contracts.py`.

`LibraryGame` is a provisional type that holds only what the Runtime API reads.
"""

from pydantic import BaseModel


class LibraryGame(BaseModel):
    """Provisional: what the Runtime API reads of one game in a user's library."""

    game_id: str
    # A universal platform slug shared with the Runtime, Games and Saves APIs, e.g. "nds".
    platform: str


# STUB: get_games
async def get_games(user_id: str, game_ids: list[str]) -> list[LibraryGame]:
    """Asks the Library API for some of a user's games. Returns one `LibraryGame` for each requested game that the user has, so a requested ID that is missing from the result is a game the user does not have.

    `user_id` is the user whose library is read. `game_ids` are the Library API game IDs to look up, for example the discs of a multi-disc game.
    """

    raise NotImplementedError
