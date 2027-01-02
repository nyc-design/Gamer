"""Database models of the Credentials API, one class per MongoDB document.

Every class is a stub without fields. The Credentials API's database models task fills them in. Each class is one object label of the capability note and one collection of the LikeC4 model.
"""

from pydantic import BaseModel


class Connection(BaseModel):
    """A user's connection to one provider, with the credentials it holds."""
