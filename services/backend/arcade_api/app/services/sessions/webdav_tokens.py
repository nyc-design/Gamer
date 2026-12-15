# arcade_api/app/services/sessions/webdav_tokens.py

"""The bearer token that lets a session's rclone read and write that session's WebDAV tree.

A token is valid for as long as its session is, and not for a fixed time, because rclone gets the token once, in the mount command, and cannot fetch a fresh one. The WebDAV Route checks the session's status on every request, so the token stops working when the session has ended or failed and its unmount command has finished.
"""


# STUB: issue_webdav_token
def issue_webdav_token(session_id: str) -> str:
    """Returns the bearer token for one session's WebDAV tree, which the claim endpoint sends as the mount command's secret `webdav_token`.

    `session_id` names the session the token is scoped to. The token is worked out from the session ID and a server key, so it is the same at every claim and is stored nowhere.
    """

    raise NotImplementedError


# STUB: read_webdav_token
def read_webdav_token(token: str) -> str | None:
    """Returns the ID of the session a WebDAV bearer token belongs to, or None when the token was not made by this service. The WebDAV Route then loads that session and refuses the request when the session is over.

    `token` is the bearer token from a WebDAV request.
    """

    raise NotImplementedError
