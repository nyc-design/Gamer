# gamer_shared/clients/arcade_client.py

"""Calls to arcade-api, one method per endpoint, named after its route function.

Generated from arcade-api's OpenAPI schema by
services/backend/scripts/generate_clients.py. Do not edit: change the route or
its contract in ``arcade_contracts``, then regenerate.
"""

from __future__ import annotations

from gamer_shared.contracts.arcade_contracts import ArcadeSummary, ChangeSessionConfigurationsRequest, EnrollmentCode, SessionAction, SessionDetails, StartActionRequest, StartSessionRequest
from gamer_shared.core.services import Service
from gamer_shared.http.internal_transport import InternalTransport
from pydantic import TypeAdapter


class ArcadeClient:
    def __init__(self, transport: InternalTransport) -> None:
        self.transport = transport


    async def list_arcades(self, *, on_behalf_of: str | None = None) -> list[ArcadeSummary]:
        """``GET /api/sessions/arcades``: Returns the user's arcades for Arcade Selection, ordered by name, each with whether its agent is online, which is the confirmation the Session Builder needs before it starts a session there.

`user_id` is the acting user, whose arcades are listed.
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/sessions/arcades", on_behalf_of=on_behalf_of)

        return TypeAdapter(list[ArcadeSummary]).validate_python(response.json())


    async def create_enrollment_code(self, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> EnrollmentCode:
        """``POST /api/sessions/arcades/enrollment-codes``: Makes a one-time code that turns a machine into one of the user's arcades. The user types the code into a newly installed Arcade Agent, which sends it to the Arcade Route's enroll endpoint. Returns the code and when it stops working.

`user_id` is the acting user, who will own the arcade.
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/sessions/arcades/enrollment-codes", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return EnrollmentCode.model_validate(response.json())


    async def remove_arcade(self, arcade_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/sessions/arcades/{arcade_id}``: Removes one of the user's arcades, which revokes its agent: the agent's next call answers 401 and the agent stops asking. Returns nothing.

`arcade_id` names the arcade. `user_id` is the acting user, who must own it.
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/sessions/arcades/{arcade_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def list_sessions(self, *, active_only: bool = True, on_behalf_of: str | None = None) -> list[SessionDetails]:
        """``GET /api/sessions``: Returns the user's sessions, newest first, so the frontend can offer to reconnect to one that is still running.

`user_id` is the acting user. `active_only` leaves out sessions whose status is "ended" or "failed"; pass False for the session history.
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/sessions", params={"active_only": active_only}, on_behalf_of=on_behalf_of)

        return TypeAdapter(list[SessionDetails]).validate_python(response.json())


    async def start_session(self, body: StartSessionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SessionDetails:
        """``POST /api/sessions``: Starts a session on one of the user's arcades: checks the choices, checks out the save slots, queues the start commands and nudges the Arcade Agent. Returns the new session with the status "starting". The arcade then carries out the commands, and the session becomes "running" later, when the launch command reports that the emulator or the PC game is up.

`body.launch_game_id` names the game the session starts with. When that game is a PC game, the server chooses the runner from the game's source, and `body.emulator_id` is ignored. A launch game that is not a PC game runs in the emulator that `body.emulator_id` names.

`body` holds what the Session Builder collected. `user_id` is the acting user, who must own the arcade and the save slots.
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/sessions", json=TypeAdapter(StartSessionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SessionDetails.model_validate(response.json())


    async def get_session(self, session_id: str, *, on_behalf_of: str | None = None) -> SessionDetails:
        """``GET /api/sessions/{session_id}``: Returns one session with the status and latest progress of each of its commands, which the frontend polls to show the loading stages.

`session_id` names the session. `user_id` is the acting user, who must own it.
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/sessions/{session_id}", on_behalf_of=on_behalf_of)

        return SessionDetails.model_validate(response.json())


    async def stop_session(self, session_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SessionDetails:
        """``POST /api/sessions/{session_id}/stop``: Begins ending a session: queues the end commands so the emulator closes, the save uploads and the mount is removed. Returns the session with the status "stopping"; the save is finalized later, when the flush command's result arrives.

`session_id` names the session. `user_id` is the acting user, who must own it.
        """

        response = await self.transport.post(Service.ARCADE_API, f"/api/sessions/{session_id}/stop", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SessionDetails.model_validate(response.json())


    async def change_session_configurations(self, session_id: str, body: ChangeSessionConfigurationsRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SessionDetails:
        """``PATCH /api/sessions/{session_id}/configurations``: Changes the hotkeys, controller or appearance configuration of a session while it plays, without restarting the emulator. The change is applied on the arcade, so it holds for every client that plays the stream. Returns the session with its new configurations.

`session_id` names the session. `body` holds the kinds to change; a kind left out stays as it is, and a kind sent as null is turned off. `user_id` is the acting user, who must own the session.
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/sessions/{session_id}/configurations", json=TypeAdapter(ChangeSessionConfigurationsRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SessionDetails.model_validate(response.json())


    async def list_actions(self, session_id: str, *, on_behalf_of: str | None = None) -> list[SessionAction]:
        """``GET /api/sessions/{session_id}/actions``: Returns the session's actions, newest first, each with its status, latest progress and result, which the web app polls after starting one.

`session_id` names the session. `user_id` is the acting user, who must own it.
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/sessions/{session_id}/actions", on_behalf_of=on_behalf_of)

        return TypeAdapter(list[SessionAction]).validate_python(response.json())


    async def start_action(self, session_id: str, body: StartActionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SessionAction:
        """``POST /api/sessions/{session_id}/actions``: Asks one of the session's tools, or the emulator, to do something now, such as save the last 30 seconds as a clip or save a state. The action is carried out on the arcade. Returns the new action with the status "released"; its progress and result arrive later and are read with `list_actions`.

`session_id` names the session. `body` names the tool, or no tool for an emulator action, the action and its parameters. `user_id` is the acting user, who must own the session.
        """

        response = await self.transport.post(Service.ARCADE_API, f"/api/sessions/{session_id}/actions", json=TypeAdapter(StartActionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SessionAction.model_validate(response.json())
