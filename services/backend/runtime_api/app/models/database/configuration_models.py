"""The four kinds of configuration a session selects, and each user's defaults.

A session names one configuration of each kind (SessionConfigurations in the Runtime contracts). The kinds are independent, so one hotkeys configuration serves every emulator and one appearance serves every emulator of a platform.

Only the emulator configuration becomes emulator config files, which the Configurations Route generates and the session WebDAV serves under /configs. The other three are applied by the web app's player, which is built on Punktfunk's browser library (@punktfunk/stream). The controller mapping and the hotkeys are applied to input before the player sends it, and the emulator underneath always sees the same virtual controller with the same controls, which Gamer writes into its config and the user cannot change. The appearance is a shader pass that the player runs over every decoded video frame. Punktfunk's host has no stage for either, so nothing of these three runs on the runtime host. So the three work the same in every emulator, including one with no shader support, and a change during play needs no command.

All four kinds live in one collection and are told apart by `kind`, so a configuration ID is unique across kinds.

Moving overlays, such as an FPS counter or an on-screen controller, are not configurations. They are tools (tool_models.py), because they are drawn by their own process and not by the shader pipeline.

Collections:
    configurations          EmulatorConfiguration, HotkeysConfiguration, ControllerConfiguration, AppearanceConfiguration
    configuration_defaults  ConfigurationDefaults
"""

from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import BaseModel, Field

from app.models.database.shared_models import MongoDocument

ConfigurationKind = Literal["emulator", "hotkeys", "controller", "appearance"]


class Configuration(MongoDocument):
    """What every kind of configuration has. `id` is a slug, e.g. "mgba-performance".

    Index: (user_id, kind).
    """

    # None for a configuration that Gamer offers to every user, e.g. the hotkeys configuration "gamer-default". A user cannot change one of those, only copy it.
    user_id: str | None = None
    name: str


# --- emulator ---


class ConfigFileSettings(BaseModel):
    """The settings a configuration changes in one of an emulator's config files."""

    # Relative to the emulator's config folder, e.g. "Config/GFX.ini" for Dolphin.
    path: str
    # Only the settings that differ from the emulator's own defaults, laid out as the file is. For an ini file that is section, then key, e.g. {"Settings": {"InternalResolution": 3}}.
    values: dict[str, Any]


class EmulatorConfiguration(Configuration):
    """An emulator's own settings, such as resolution and performance options, e.g. "mgba-performance".

    It cannot set the emulator's controls or hotkeys. Gamer writes those the same way for every session, and the Configurations Route drops any such setting found here.
    """

    kind: Literal["emulator"] = "emulator"
    emulator_id: str
    # None: the settings apply on every platform the emulator runs. Set for an emulator such as RetroArch, whose settings differ per platform.
    platform: str | None = None
    files: list[ConfigFileSettings] = []


# --- hotkeys ---


class HotkeyBinding(BaseModel):
    """What the user presses for one action. Either part may be left out.

    The player catches the press before it reaches the stream. For an emulator action it sends the action's fixed key instead. For a tool action it starts the action through the Session Route. A binding to an action that the session's emulator or tools do not have does nothing.
    """

    # An action's name, shared across emulators, e.g. "save_state" (Action in shared_models.py).
    action: str
    # The tool whose action this is, e.g. "recorder" for "save_replay". None means an action of the session's emulator.
    tool_id: str | None = None
    # A key name, e.g. "F5".
    keyboard: str | None = None
    # Controller inputs held together, by their SDL game controller names, e.g. ["back", "rightshoulder"]. Empty means no controller shortcut.
    controller: list[str] = []


class HotkeysConfiguration(Configuration):
    """Shortcuts such as save state, fast forward and exit, the same for every emulator. The web app's player applies them; the emulator never sees the user's own shortcut."""

    kind: Literal["hotkeys"] = "hotkeys"
    bindings: list[HotkeyBinding] = []


# --- controller ---


class ControllerConfiguration(Configuration):
    """A controller mapping: which input on the user's controller presses each control of one platform's own controller, e.g. "xbox-gba". The web app's player applies it to the controller's input before sending it, because Punktfunk's host cannot remap buttons."""

    kind: Literal["controller"] = "controller"
    platform: str
    # The platform's control, then the input on the user's controller by its SDL game controller name. For the GBA, {"a": "b", "b": "a", "l": "leftshoulder", "dpad_up": "dpup"}.
    bindings: dict[str, str] = {}


# --- appearance ---


class ShaderPackage(BaseModel):
    """An archive of a shader preset and everything it loads, held by the Storage API."""

    storage_file_id: str
    size_bytes: int
    sha256: str
    # The preset to load, relative to the archive root, e.g. "presets/gba-authentic.slangp".
    preset_path: str
    # The preset compiled to WGSL for librashader's WebGPU runtime, which is what the player loads. librashader runs on the web only with presets compiled in advance, and only a subset of presets compile. None until the Configurations Route has compiled it.
    compiled_storage_file_id: str | None = None


class AppearanceConfiguration(Configuration):
    """How the picture looks: shader effects such as LCD grids and CRT scanlines, bezels and artwork, and still overlays, e.g. "gba-authentic".

    These are one thing because a RetroArch Slang preset (.slangp) runs several passes and loads textures, so a single preset can hold the screen effect, the bezel and the artwork, as Mega Bezel does. The web app's player runs the preset over every decoded video frame, at the size the user sees, and not inside the emulator. So the configuration names no emulator and works with every one, including an emulator that has no shader support. The player needs WebGPU; in a browser without it the stream shows without the shader.
    """

    kind: Literal["appearance"] = "appearance"
    # Empty means every platform.
    platforms: list[str] = []
    # None: no shader, which only makes sense for a configuration that exists to turn the user's default off.
    package: ShaderPackage | None = None
    # Values for the preset's own parameters, by the name the preset gives them, e.g. {"SCANLINE_STRENGTH": 0.4}.
    parameters: dict[str, float] = {}


# What the configurations collection holds. `kind` says which model a document is.
AnyConfiguration = Annotated[
    EmulatorConfiguration
    | HotkeysConfiguration
    | ControllerConfiguration
    | AppearanceConfiguration,
    Field(discriminator="kind"),
]


# --- defaults ---


class ConfigurationDefaults(MongoDocument):
    """The configuration of each kind that a user's session gets when its request names none. `id` is the user's ID.

    The defaults are kept apart from the configurations, because a user's default can be one that Gamer offers to everyone, which the user cannot mark. A kind with no default here means the emulator's own defaults apply.
    """

    hotkeys_configuration_id: str | None = None
    # By emulator ID, e.g. {"mgba": "mgba-performance"}.
    emulator_configuration_ids: dict[str, str] = {}
    # By platform, e.g. {"gba": "xbox-gba"}.
    controller_configuration_ids: dict[str, str] = {}
    # By platform, e.g. {"gba": "gba-authentic"}.
    appearance_configuration_ids: dict[str, str] = {}
