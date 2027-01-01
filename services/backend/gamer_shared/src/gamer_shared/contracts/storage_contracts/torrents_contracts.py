"""Request and response models of the Storage API's Torrents Route, one pair per endpoint.

Every class is a stub without fields. The Storage API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Storage API's own agent or task edits this module.
"""

from pydantic import BaseModel

# GET /torrents/{info_hash}


class GetTorrentResponse(BaseModel):
    """What `get_torrent` returns."""
