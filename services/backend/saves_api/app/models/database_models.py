"""Database models of the Saves API, one class per MongoDB document.

Every class is a stub without fields. The Saves API's database models task fills them in. Each class is one object label of the capability note and one collection of the LikeC4 model.
"""

from pydantic import BaseModel


class Capture(BaseModel):
    """A screenshot or a video clip of play, which belongs to a save slot."""


class SaveLease(BaseModel):
    """The lease a session holds on a checked-out slot. Each save upload renews it."""


class SaveSlot(BaseModel):
    """One playthrough of a game, pinned to the branch that future sessions continue."""


class SaveVersion(BaseModel):
    """One immutable save of a slot, with its parent version and its branch identifier."""
