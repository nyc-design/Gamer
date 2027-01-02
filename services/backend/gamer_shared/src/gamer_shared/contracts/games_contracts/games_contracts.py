"""Request and response models of the Games API's Games Route, one pair per endpoint.

Every class is a stub without fields. The Games API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Games API's own agent or task edits this module.
"""

from pydantic import BaseModel

# GET /games


class ListGamesResponse(BaseModel):
    """What `list_games` returns."""


# GET /games/{game_id}


class GetGameResponse(BaseModel):
    """What `get_game` returns."""
