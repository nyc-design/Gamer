"""Emulators, their configurations and the firmware files they need.

Gamer ships a definition for each emulator and each runner, which is loaded from the service's own files when the service starts and is not stored. A definition holds what no user changes: the name, the kind (emulator or runner), the platforms with their cores, the shipped actions, the settings a configuration can set, the controls a mapping can bind, and the launch command and action triggers for each range of versions. The database holds what a user adds to a definition.

Collections:
    emulators                Emulator
    emulator_configurations  EmulatorConfiguration
    firmware_files           FirmwareFile
"""

from pydantic import Field

from app.models.database.shared_models import (
    Action,
    KeyPress,
    MongoDocument,
    Release,
    Value,
)


class EmulatorRelease(Release):
    """A release of an emulator or a runner."""

    # Written by: create_emulator_release
    # Read by: claim_agent_commands, create_emulator_action, update_emulator_action
    action_triggers: dict[str, KeyPress] = Field(
        default_factory=dict,
        description="The key press that carries out each shipped action in this release, by the action's name, such as \"save_state\". It is copied from the part of the definition that covers the release's version, and Gamer writes the same keys into the emulator's config files.",
    )


class Emulator(MongoDocument):
    """What one user added to one shipped emulator or runner: its releases with their packages, the user's own actions and the user's defaults.

    `id` is the definition's identifier, such as "melonds" or "proton", so every user's document of one emulator has the same `id`. A user who has added nothing to an emulator has no document for it, and the emulator is then listed from its definition alone.

    Unique: (user_id, id). Index: releases.id, releases.packages.id, actions.id.
    """

    # Written by: create_emulator_release, create_emulator_action, update_emulator, set_emulator_platform_default
    # Read by: every function of the Emulators Route, create_session, claim_agent_commands
    user_id: str = Field(description="The user whose additions these are.")
    # Written by: create_emulator_release, delete_emulator_release, create_emulator_package, delete_emulator_package
    # Read by: list_emulators, get_emulator, get_emulator_release, create_session, get_session, claim_agent_commands, list_webdav_path, read_webdav_file
    releases: list[EmulatorRelease] = Field(
        default_factory=list, description="The releases the user added."
    )
    # Written by: update_emulator, create_emulator_release, delete_emulator_release
    # Read by: get_emulator, create_session
    default_release_id: str | None = Field(
        default=None,
        description="The release a new session gets unless the user picks another. The first release becomes the default, and deleting the default release clears it.",
    )
    # Written by: create_emulator_action, update_emulator_action, delete_emulator_action
    # Read by: get_emulator, get_session, list_hotkey_profile_actions, create_session, create_session_action, claim_agent_commands
    actions: list[Action] = Field(
        default_factory=list,
        description="The actions the user added next to the shipped ones. None of them is a common action.",
    )
    # Written by: set_emulator_platform_default
    # Read by: get_emulator, create_session, update_session
    default_for_platforms: list[str] = Field(
        default_factory=list,
        description="The platforms the user made this emulator the default for. A platform is in the list of at most one of the user's emulators. A platform in no list has the default its definitions name.",
    )


class EmulatorConfiguration(MongoDocument):
    """A named set of values for the settings that one emulator's definition offers. `id` is generated.

    Index: (user_id, emulator_id).
    """

    # Written by: create_emulator_configuration
    # Read by: list_emulator_configurations, get_emulator_configuration, update_emulator_configuration, delete_emulator_configuration, create_session
    user_id: str = Field(description="The user who owns the configuration.")
    # Written by: create_emulator_configuration
    # Read by: list_emulator_configurations, get_emulator_configuration, create_session, claim_agent_commands
    emulator_id: str = Field(description="The emulator the configuration is for.")
    # Written by: create_emulator_configuration, update_emulator_configuration
    # Read by: list_emulator_configurations, get_emulator_configuration, get_session
    name: str = Field(description="The name the user sees.")
    # Written by: create_emulator_configuration, update_emulator_configuration
    # Read by: get_emulator_configuration, claim_agent_commands
    values: dict[str, Value] = Field(
        default_factory=dict,
        description="The value of each setting the user changed, by the setting's name in the definition. A setting that is not here keeps the emulator's default.",
    )


class FirmwareFile(MongoDocument):
    """A BIOS, firmware or key file that a user added for a platform. `id` is generated. The file is recognised with the RetroBIOS data once, when it is added.

    Unique: (user_id, platform, file_name).
    """

    # Written by: create_firmware
    # Read by: list_firmware, delete_firmware, create_session
    user_id: str = Field(description="The user who added the file.")
    # Written by: create_firmware
    # Read by: list_firmware, create_session, list_webdav_path
    platform: str = Field(description="The platform the file belongs to.")
    # Written by: create_firmware
    # Read by: list_firmware, create_session, list_webdav_path
    file_name: str = Field(
        description='The name emulators look for, such as "bios7.bin".'
    )
    # Written by: create_firmware
    # Read by: read_webdav_file, delete_firmware
    storage_file_id: str = Field(
        description="The Storage API file that holds the content."
    )
    # Written by: create_firmware
    # Read by: list_firmware, list_webdav_path, stat_webdav_file
    size_bytes: int = Field(description="The size of the file.")
    # Written by: create_firmware
    # Read by: claim_agent_commands
    sha256: str = Field(
        description="The SHA-256 of the file, hex, which names the file in the arcade's package store."
    )
    # Written by: create_firmware
    # Read by: list_firmware, create_session
    known_as: list[str] = Field(
        description="The names of the RetroBIOS entries whose hashes the file matches. A file that matches none is rejected, so the list is never empty."
    )
    # Written by: create_firmware
    # Read by: none
    retrobios_version: str = Field(
        description="The release of the RetroBIOS data the file was recognised with."
    )
