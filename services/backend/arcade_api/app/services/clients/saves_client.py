# arcade_api/app/services/clients/saves_client.py

"""Temporary: the Arcade API's calls to the Saves API, which owns save slots and the checkout that locks a slot while a session plays it.

This file is a stand-in and will be deleted. Clients for Gamer's own APIs are generated into `gamer_shared/clients/<api>_client.py` from each API's OpenAPI schema (`services/backend/scripts/generate_clients.py`), with one method per route, named after the route function. The Saves API has no routes or contracts yet, so nothing can be generated for it. Once it has them, callers use the generated `SavesClient`, and `SaveSlotSummary` is replaced by the model in `gamer_shared/contracts/saves_contracts.py`.

`SaveSlotSummary` and `SaveCheckout` are provisional types that hold only what the Arcade API reads.
"""

from typing import Literal

from pydantic import BaseModel


class SaveSlotSummary(BaseModel):
    """Provisional: what the Arcade API reads of one save slot."""

    slot_id: str
    # "save": the slot holds the game's own saves. "state": the slot holds an emulator save state. Mirrors the Saves API's `SaveKind`.
    kind: Literal["save", "state"]
    # The Library API game the slot belongs to. None for a memory card that every game of an emulator shares.
    game_id: str | None = None


class SaveCheckout(BaseModel):
    """Provisional: what the Saves API answers when a session has checked out a slot."""

    # The slot's current version and the hash of that version's save. The caller sends both back when it finalizes the checkout. None when the slot has no version yet.
    base_version_id: str | None = None
    base_hash: str | None = None
    # Where the emulator or the PC game expects each file of the save. The Saves API gets these from Sigil, which knows each emulator's save layout, and for a PC game from the Ludusavi Manifest.
    native_paths: list[str] = []


# STUB: get_save_slot
async def get_save_slot(user_id: str, save_slot_id: str) -> SaveSlotSummary | None:
    """Asks the Saves API for one of a user's save slots. Returns the slot, or None when the user has no slot with that ID.

    `user_id` is the user who must own the slot. `save_slot_id` names the slot.
    """

    raise NotImplementedError


# STUB: check_out_save_slot
async def check_out_save_slot(
    user_id: str,
    save_slot_id: str,
    session_id: str,
    arcade_id: str,
    sigil_emulator: str | None,
) -> SaveCheckout | None:
    """Asks the Saves API to check out a save slot for a session, which locks the slot so nothing else can write to it until the session's save is finalized or the checkout is released. Returns the checkout when the session now holds the slot, and None when another session already holds it.

    `user_id` is the user who must own the slot. `save_slot_id` names the slot. `session_id` is the ID of the session that will hold the checkout, which the caller has chosen but not stored yet. `arcade_id` is the arcade the session plays on, which the Saves API records on the checkout. `sigil_emulator` is the emulator's name in Sigil, for which the native paths are worked out. With None the session plays a PC game or an emulator that Sigil does not know. For a PC game the Saves API works the native paths out from the Ludusavi Manifest, and otherwise the checkout has no native paths.
    """

    raise NotImplementedError


# STUB: release_save_checkout
async def release_save_checkout(save_slot_id: str, session_id: str) -> None:
    """Asks the Saves API to give up a session's checkout of a save slot without making a save version, which unlocks the slot. Returns nothing.

    `save_slot_id` names the slot. `session_id` is the session that holds the checkout. The Saves API changes nothing when that session does not hold the slot.
    """

    raise NotImplementedError
