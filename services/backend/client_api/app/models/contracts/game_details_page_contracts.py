"""Request and response models of the Client API's Game Details Page Route, one pair per endpoint.

Every class is a stub without fields. The Client API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# GET /games/{game_id}


class GetGameResponse(BaseModel):
    """What `get_game` returns."""


# GET /games/{game_id}/additions


class GetGameAdditionsResponse(BaseModel):
    """What `get_game_additions` returns."""


# PUT /games/{game_id}/preferred-release


class SetGamePreferredReleaseRequest(BaseModel):
    """What `set_game_preferred_release` takes as its body."""


class SetGamePreferredReleaseResponse(BaseModel):
    """What `set_game_preferred_release` returns."""


# POST /games/releases


class CreateGameReleaseRequest(BaseModel):
    """What `create_game_release` takes as its body."""


class CreateGameReleaseResponse(BaseModel):
    """What `create_game_release` returns."""


# PUT /games/releases/{release_id}/identification


class SetGameReleaseIdentificationRequest(BaseModel):
    """What `set_game_release_identification` takes as its body."""


class SetGameReleaseIdentificationResponse(BaseModel):
    """What `set_game_release_identification` returns."""


# PUT /games/releases/{release_id}/executable-path


class SetGameReleaseExecutablePathRequest(BaseModel):
    """What `set_game_release_executable_path` takes as its body."""


class SetGameReleaseExecutablePathResponse(BaseModel):
    """What `set_game_release_executable_path` returns."""


# POST /games/releases/{release_id}/move


class MoveGameReleaseRequest(BaseModel):
    """What `move_game_release` takes as its body."""


class MoveGameReleaseResponse(BaseModel):
    """What `move_game_release` returns."""


# POST /games/releases/{release_id}/dismiss-warnings


class DismissGameReleaseWarningsResponse(BaseModel):
    """What `dismiss_game_release_warnings` returns."""


# POST /games/dlc


class CreateGameDlcRequest(BaseModel):
    """What `create_game_dlc` takes as its body."""


class CreateGameDlcResponse(BaseModel):
    """What `create_game_dlc` returns."""


# PUT /games/dlc/{dlc_id}/identification


class SetGameDlcIdentificationRequest(BaseModel):
    """What `set_game_dlc_identification` takes as its body."""


class SetGameDlcIdentificationResponse(BaseModel):
    """What `set_game_dlc_identification` returns."""


# POST /games/dlc/{dlc_id}/move


class MoveGameDlcRequest(BaseModel):
    """What `move_game_dlc` takes as its body."""


class MoveGameDlcResponse(BaseModel):
    """What `move_game_dlc` returns."""


# POST /games/dlc/{dlc_id}/dismiss-warnings


class DismissGameDlcWarningsResponse(BaseModel):
    """What `dismiss_game_dlc_warnings` returns."""


# POST /games/assets


class CreateGameAssetRequest(BaseModel):
    """What `create_game_asset` takes as its body."""


class CreateGameAssetResponse(BaseModel):
    """What `create_game_asset` returns."""


# GET /games/files/{file_id}/resolve


class ResolveGameFileResponse(BaseModel):
    """What `resolve_game_file` returns."""


# GET /games/captures/{capture_id}/resolve


class ResolveGameCaptureResponse(BaseModel):
    """What `resolve_game_capture` returns."""


# PATCH /games/captures/{capture_id}


class UpdateGameCaptureRequest(BaseModel):
    """What `update_game_capture` takes as its body."""


class UpdateGameCaptureResponse(BaseModel):
    """What `update_game_capture` returns."""


# POST /games/save-slots


class CreateGameSaveSlotRequest(BaseModel):
    """What `create_game_save_slot` takes as its body."""


class CreateGameSaveSlotResponse(BaseModel):
    """What `create_game_save_slot` returns."""
