"""Request and response models of the Client API's Source Entry Search Modal Route, one pair per endpoint.

Every class is a stub without fields. The Client API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# GET /source-entries


class ListSourceEntriesResponse(BaseModel):
    """What `list_source_entries` returns."""


# GET /source-entries/game-options


class ListSourceEntryGameOptionsResponse(BaseModel):
    """What `list_source_entry_game_options` returns."""


# PUT /source-entries/{entry_id}/match


class SetSourceEntryMatchRequest(BaseModel):
    """What `set_source_entry_match` takes as its body."""


class SetSourceEntryMatchResponse(BaseModel):
    """What `set_source_entry_match` returns."""
