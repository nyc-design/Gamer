# arcade_api/app/core/runtime.py

from functools import cached_property

from gamer_shared.database import MongoCollection
from gamer_shared.runtime import ServiceRuntime

from app.core.settings import settings
from app.models.database.configuration_models import (
    ConfigurationDefaults,
    StoredConfiguration,
)
from app.models.database.emulator_models import Emulator, FirmwareFile
from app.models.database.runner_models import Runner
from app.models.database.session_models import Arcade, Command, Session
from app.models.database.tool_models import Tool


class ArcadeRuntime(ServiceRuntime):
    """The shared runtime plus the collections of the Arcade Database that the implemented endpoints read and write. The clients of the Library API and the Saves API are added here once they are generated into `gamer_shared.clients`."""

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
    def configuration_defaults(self) -> MongoCollection[ConfigurationDefaults]:
        return self.database.collection("configuration_defaults", ConfigurationDefaults)

    @cached_property
    def firmware_files(self) -> MongoCollection[FirmwareFile]:
        return self.database.collection("firmware_files", FirmwareFile)


runtime = ArcadeRuntime(settings)
