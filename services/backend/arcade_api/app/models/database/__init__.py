"""Database models of the Arcade API, one class per MongoDB document, split by area.

    arcade_models.py         Arcade, EnrollmentCode
    session_models.py        Session, Command
    emulator_models.py       Emulator, EmulatorConfiguration, FirmwareFile
    tool_models.py           Tool
    configuration_models.py  ControllerMapping, HotkeyProfile, Shader, ShaderPreset
    shared_models.py         What several of them embed: releases, packages and actions

Each document class is one object label of the capability note and one collection of the LikeC4 model. The comment above a field names the route functions and jobs that write and read it.
"""
