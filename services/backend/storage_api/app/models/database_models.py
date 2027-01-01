"""Database models of the Storage API, one class per MongoDB document.

Every class is a stub without fields. The Storage API's database models task fills them in. Each class is one object label of the capability note and one collection of the LikeC4 model.
"""

from pydantic import BaseModel


class StorageFile(BaseModel):
    """One stored file: where it is, on which provider, and the state of an upload or a copy."""
