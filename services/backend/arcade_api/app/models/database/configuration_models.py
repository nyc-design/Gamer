"""What a session applies on the arcade outside the emulator's own settings: controller mappings, hotkey profiles and shaders.

The three kinds are separate collections, because they share no fields beyond the owner and the name. Which one a user prefers is not stored here. That is a user setting, which the Client API keeps.

Collections:
    controller_mappings  ControllerMapping
    hotkey_profiles      HotkeyProfile
    shaders              Shader
    shader_presets       ShaderPreset
"""

from typing import Literal

from pydantic import BaseModel, Field

from app.models.database.shared_models import MongoDocument

# The device a hotkey profile's combinations are pressed on.
HotkeyDevice = Literal["controller", "keyboard"]

# "gamer": an action of Gamer itself, on the stream or the arcade, which every session has.
# "common": one of Gamer's fixed list of common emulator actions, such as save state, bound once for every emulator.
# "specific": an action of one emulator or one tool.
HotkeyGroup = Literal["gamer", "common", "specific"]


class ControllerMapping(MongoDocument):
    """Which input on the user's controller presses each control of one emulator on one platform. `id` is generated.

    Index: (user_id, emulator_id, platform).
    """

    # Written by: create_controller_mapping
    # Read by: list_controller_mappings, get_controller_mapping, update_controller_mapping, delete_controller_mapping, create_session, update_session
    user_id: str = Field(description="The user who owns the mapping.")
    # Written by: create_controller_mapping, update_controller_mapping
    # Read by: list_controller_mappings, get_controller_mapping, get_session
    name: str = Field(description="The name the user sees.")
    # Written by: create_controller_mapping
    # Read by: list_controller_mappings, get_controller_mapping, create_session, update_session
    emulator_id: str = Field(description="The emulator the mapping is for.")
    # Written by: create_controller_mapping
    # Read by: list_controller_mappings, get_controller_mapping, create_session, update_session
    platform: str = Field(
        description="The platform the mapping is for, which is one the emulator runs."
    )
    # Written by: create_controller_mapping, update_controller_mapping
    # Read by: get_controller_mapping, claim_agent_commands
    bindings: dict[str, str] = Field(
        default_factory=dict,
        description='The input for each control: the control\'s name in the emulator\'s definition, then the input by its SDL game controller name, such as {"a": "b", "l": "leftshoulder"}. A control that is not here keeps the definition\'s default.',
    )


class HotkeyBinding(BaseModel):
    """One combination of a hotkey profile and the action it starts."""

    # Written by: create_hotkey_profile, create_hotkey_profile_binding
    # Read by: get_hotkey_profile, update_hotkey_profile_binding, delete_hotkey_profile_binding
    id: str = Field(description="The binding's identifier, unique across all profiles.")
    # Written by: create_hotkey_profile, create_hotkey_profile_binding, update_hotkey_profile_binding
    # Read by: get_hotkey_profile, get_session, create_session, update_session, claim_agent_commands
    group: HotkeyGroup = Field(description="Which kind of action is bound.")
    # Written by: create_hotkey_profile, create_hotkey_profile_binding, update_hotkey_profile_binding
    # Read by: get_hotkey_profile, get_session, create_session, update_session, claim_agent_commands, delete_emulator_action, delete_tool_action
    action: str = Field(
        description='The action. For the groups "gamer" and "common" it is the action\'s fixed name, such as "save_state". For the group "specific" it is the name of a shipped action, or the identifier of an action a user added.'
    )
    # Written by: create_hotkey_profile_binding, update_hotkey_profile_binding
    # Read by: get_hotkey_profile, get_session, create_session, update_session
    emulator_id: str | None = Field(
        default=None,
        description="The emulator whose specific action this is. None otherwise.",
    )
    # Written by: create_hotkey_profile_binding, update_hotkey_profile_binding
    # Read by: get_hotkey_profile, get_session, create_session, update_session, delete_tool
    tool_id: str | None = Field(
        default=None,
        description="The tool whose specific action this is. None otherwise.",
    )
    # Written by: create_hotkey_profile, create_hotkey_profile_binding, update_hotkey_profile_binding
    # Read by: get_hotkey_profile, get_session, create_hotkey_profile_binding, update_hotkey_profile_binding, claim_agent_commands
    inputs: list[str] = Field(
        description='The inputs held together, sorted so that two equal combinations compare equal. For a controller they are SDL game controller names, such as ["back", "rightshoulder"]. For a keyboard they are modifiers and one key, such as ["ctrl", "f5"]. No two bindings of a profile have the same inputs.'
    )


class HotkeyProfile(MongoDocument):
    """A user's hotkeys for one input device, the same for every emulator and tool. `id` is generated.

    At session start a binding is given to the arcade only when the session's emulator or tools offer its action, so the other bindings do nothing in that session.

    Index: user_id, bindings.id.
    """

    # Written by: create_hotkey_profile
    # Read by: every function of the Hotkey Profiles Route, create_session, update_session
    user_id: str = Field(description="The user who owns the profile.")
    # Written by: create_hotkey_profile, update_hotkey_profile
    # Read by: list_hotkey_profiles, get_hotkey_profile, get_session
    name: str = Field(description="The name the user sees.")
    # Written by: create_hotkey_profile
    # Read by: list_hotkey_profiles, get_hotkey_profile, create_hotkey_profile_binding, update_hotkey_profile_binding, claim_agent_commands
    device: HotkeyDevice = Field(
        description="The device the combinations are pressed on."
    )
    # Written by: create_hotkey_profile, create_hotkey_profile_binding, update_hotkey_profile_binding, delete_hotkey_profile_binding, delete_emulator_action, delete_tool_action, delete_tool
    # Read by: list_hotkey_profiles, get_hotkey_profile, get_session, create_session, update_session, claim_agent_commands
    bindings: list[HotkeyBinding] = Field(
        default_factory=list,
        description="The bindings of the profile. A new profile starts with Gamer's default bindings for its device.",
    )


class ShaderParameter(BaseModel):
    """One parameter of a shader, as the parameter lines of its files declare it."""

    # Written by: load_shipped_shaders
    # Read by: get_shader, create_shader_preset, update_shader_preset
    name: str = Field(
        description='The name the shader gives the parameter, such as "SCANLINE_STRENGTH".'
    )
    # Written by: load_shipped_shaders
    # Read by: get_shader
    title: str = Field(description="What the user sees.")
    # Written by: load_shipped_shaders
    # Read by: get_shader, create_shader_preset, update_shader_preset
    minimum: float = Field(description="The lowest allowed value.")
    # Written by: load_shipped_shaders
    # Read by: get_shader, create_shader_preset, update_shader_preset
    maximum: float = Field(description="The highest allowed value.")
    # Written by: load_shipped_shaders
    # Read by: get_shader
    step: float = Field(description="The distance between two allowed values.")
    # Written by: load_shipped_shaders
    # Read by: get_shader
    default: float = Field(description="The value the shader uses by itself.")


class Shader(MongoDocument):
    """A shader Gamer ships, from the subset of the libretro slang shaders that is tested on the Gamer image. `id` is its identifier in that subset, such as "crt-royale". The same documents serve every user.

    The documents are written by `load_shipped_shaders`, a job that runs when the service starts and replaces the collection with the shaders of the running image.
    """

    # Written by: load_shipped_shaders
    # Read by: list_shaders, get_shader, get_session
    name: str = Field(description="The name the user sees.")
    # Written by: load_shipped_shaders
    # Read by: list_shaders
    description: str = Field(description="A short description of the look.")
    # Written by: load_shipped_shaders
    # Read by: claim_agent_commands
    preset_path: str = Field(
        description='The preset file the shader layer loads, relative to the shader collection in the Gamer image, such as "crt/crt-royale.slangp".'
    )
    # Written by: load_shipped_shaders
    # Read by: get_shader, create_shader_preset, update_shader_preset
    parameters: list[ShaderParameter] = Field(
        default_factory=list, description="The parameters the user can change."
    )


class ShaderPreset(MongoDocument):
    """A shipped shader with a user's own parameter values. `id` is generated.

    Index: user_id.
    """

    # Written by: create_shader_preset
    # Read by: list_shader_presets, get_shader_preset, update_shader_preset, delete_shader_preset, create_session, update_session
    user_id: str = Field(description="The user who owns the preset.")
    # Written by: create_shader_preset, update_shader_preset
    # Read by: list_shader_presets, get_shader_preset, get_session
    name: str = Field(description="The name the user sees.")
    # Written by: create_shader_preset
    # Read by: list_shader_presets, get_shader_preset, update_shader_preset, claim_agent_commands
    shader_id: str = Field(description="The shipped shader the preset is based on.")
    # Written by: create_shader_preset, update_shader_preset
    # Read by: get_shader_preset, claim_agent_commands
    parameter_values: dict[str, float] = Field(
        default_factory=dict,
        description="The value of each parameter the user changed, by the parameter's name. A parameter that is not here keeps the shader's default.",
    )
