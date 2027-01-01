"""Database models of the Client API, one class per MongoDB document.

Every class is a stub without fields. The Client API's database models task fills them in. Each class is one object label of the capability note and one collection of the LikeC4 model.
"""

from pydantic import BaseModel


class User(BaseModel):
    """A Gamer user, created at the first sign-in of a ZITADEL account."""


class UserSettings(BaseModel):
    """The settings of one user, such as the default hotkey profile for new sessions."""
