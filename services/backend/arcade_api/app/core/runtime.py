# arcade_api/app/core/runtime.py

from functools import cached_property

from gamer_shared.clients.saves_client import SavesClient
from gamer_shared.database import MongoCollection
from gamer_shared.runtime import ServiceRuntime

from app.core.settings import settings
from app.models.database.configuration_models import (
    StoredConfiguration,
)
from app.models.database.emulator_models import Emulator, FirmwareFile
from app.models.database.runner_models import Runner
from app.models.database.session_models import Arcade, Command, Session
from app.models.database.tool_models import Tool


class ArcadeRuntime(ServiceRuntime):
    """The shared runtime plus the collections of the Arcade Database that the implemented endpoints read and write. The generated clients of other Gamer APIs are here as well. The client of the Library API is added once it is generated into `gamer_shared.clients`."""

    @cached_property
    def arcades(self) -> MongoCollection[Arcade]:
        return self.database.collection("arcades", Arcade)

    @cached_property
    def sessions(self) -> MongoCollection[Session]:
        return self.database.collection("sessions", Session)

    @cached_property
    def commands(self) -> MongoCollection[Command]:
        return self.database.collection("commands", Command)

    @cached_property
    def emulators(self) -> MongoCollection[Emulator]:
        return self.database.collection("emulators", Emulator)

    @cached_property
    def runners(self) -> MongoCollection[Runner]:
        return self.database.collection("runners", Runner)

    @cached_property
    def tools(self) -> MongoCollection[Tool]:
        return self.database.collection("tools", Tool)

    @cached_property
    def configurations(self) -> MongoCollection[StoredConfiguration]:
        return self.database.collection("configurations", StoredConfiguration)

    @cached_property
    def firmware_files(self) -> MongoCollection[FirmwareFile]:
        return self.database.collection("firmware_files", FirmwareFile)

    @cached_property
    def saves_client(self) -> SavesClient:
        # Placeholder: `SavesClient` is copied from the Saves API's open pull request, and is regenerated when that pull request merges.
        return SavesClient(self.internal_transport)


runtime = ArcadeRuntime(settings)
