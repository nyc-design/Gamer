"""Database models of the Arcade API, one class per MongoDB document.

Every class is a stub without fields. The Arcade API's database models task fills them in. Each class is one object label of the capability note and one collection of the LikeC4 model.
"""

from pydantic import BaseModel


class Arcade(BaseModel):
    """A machine that plays games, enrolled by one user."""


class Command(BaseModel):
    """One procedure run on an arcade, with its parameters, dependencies, status and result. This collection is the command queue and the source of truth; Redis nudges are only hints."""


class ControllerMapping(BaseModel):
    """A controller mapping for one emulator and platform."""


class Emulator(BaseModel):
    """An emulator or a runner from a shipped definition, with its releases, packages and actions."""


class EmulatorConfiguration(BaseModel):
    """A named set of values for the fixed settings of one emulator."""


class EnrollmentCode(BaseModel):
    """A short-lived code that an Arcade Agent exchanges for its credential."""


class FirmwareFile(BaseModel):
    """A firmware file of a platform."""


class HotkeyProfile(BaseModel):
    """A hotkey profile with its bindings. A combination is unique within a profile."""


class Session(BaseModel):
    """One play session on one arcade: its games, save slots, emulator, tools and configurations."""


class Shader(BaseModel):
    """A shader Gamer ships, tested on the arcade image, with its parameters."""


class ShaderPreset(BaseModel):
    """A shipped shader with the user's own parameter values."""


class Tool(BaseModel):
    """A tool that runs next to the emulator, shipped or created by the user, with its releases, packages, actions and options."""
