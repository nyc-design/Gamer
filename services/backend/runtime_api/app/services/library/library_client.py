# runtime_api/app/services/library/library_client.py

"""The Runtime API's calls to the Library API, which owns the games in a user's library.

The Library API has no contracts yet. `LibraryGame` is a provisional type that holds only what the Runtime API reads. It moves to `gamer_shared/contracts/library_contracts.py` when the Library Route is designed.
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
