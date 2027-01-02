"""Database models of the Games API, one class per MongoDB document.

Every class is a stub without fields. The Games API's database models task fills them in. Each class is one object label of the capability note and one collection of the LikeC4 model.
"""

from pydantic import BaseModel


class Asset(BaseModel):
    """One piece of artwork of a game, a platform or a manufacturer."""


class Game(BaseModel):
    """A game is one title on one platform, filled from the metadata providers."""


class GameDlc(BaseModel):
    """One DLC of a game in a library, kept apart from the releases."""


class GameFile(BaseModel):
    """One file, stored once and referenced by any number of releases and DLC."""


class GameRelease(BaseModel):
    """One release of a game in a library: a list of files matched by hash. An update makes a new release and keeps the old one."""


class LibraryItem(BaseModel):
    """One game in a user's library, with its preferred release."""


class Source(BaseModel):
    """A place games come from: a feed, a catalog file, a link or a torrent."""


class SourceEntry(BaseModel):
    """One thing a source offers, matched to a game. Indexing reads only names, sizes and listed paths, so the identity of an entry is a guess until the file has been acquired."""
