"""Sample records of the Arcade API, which its tests and the database `example_arcade_api` use.

Write one realistic record per database model as a constant, such as `POKEMON_X = Game(...)`, and list it in `SAMPLES`. A record that names something of another service uses the identifier from that service's `tests/samples.py`.

The records tell one story. A user enrolled a MacBook as an arcade and plays Pokemon X in Azahar with the PokeReader plugin, a CRT shader preset and their own controller mapping and hotkey profile. The session is running, its launch command has succeeded and the user has just started a save state action.
"""

from datetime import UTC, datetime

from pydantic import BaseModel

from app.models.database.arcade_models import Arcade, EnrollmentCode
from app.models.database.configuration_models import (
    ControllerMapping,
    HotkeyBinding,
    HotkeyProfile,
    Shader,
    ShaderParameter,
    ShaderPreset,
)
from app.models.database.emulator_models import (
    Emulator,
    EmulatorConfiguration,
    EmulatorRelease,
    FirmwareFile,
)
from app.models.database.session_models import (
    Command,
    CommandAction,
    Session,
    SessionConnection,
    SessionFile,
    SessionGame,
    SessionSave,
    SessionTool,
)
from app.models.database.shared_models import (
    Action,
    ActionParameter,
    KeyPress,
    LaunchSpec,
    Package,
)
from app.models.database.tool_models import (
    FilePlacement,
    Tool,
    ToolOption,
    ToolRelease,
)

# Identifiers of other services. The Games API, the Saves API and the Storage API have no sample records yet, so these are placeholders to replace with the identifiers of their `tests/samples.py`.
USER_ID = "user-neil"
POKEMON_X_GAME_ID = "game-pokemon-x"
POKEMON_X_RELEASE_ID = "release-pokemon-x-eur-1-5"
POKEMON_X_GAME_FILE_ID = "game-file-pokemon-x-cia"
POKEMON_X_SAVE_SLOT_ID = "slot-pokemon-x-main"
POKEMON_X_SAVE_LEASE_ID = "lease-pokemon-x-main-1"
POKEMON_X_SAVE_VERSION_ID = "version-pokemon-x-main-7"
POKEMON_X_SAVE_FILE_ID = "save-file-pokemon-x-main-7"
AZAHAR_PACKAGE_STORAGE_FILE_ID = "storage-file-azahar-2123-macos-arm64"
POKEREADER_PACKAGE_STORAGE_FILE_ID = "storage-file-pokereader-0-9-3"
AES_KEYS_STORAGE_FILE_ID = "storage-file-3ds-aes-keys"

ENROLLED_AT = datetime(2027, 1, 2, 18, 0, tzinfo=UTC)
ADDED_AT = datetime(2027, 1, 2, 18, 30, tzinfo=UTC)
SESSION_STARTED_AT = datetime(2027, 1, 2, 20, 0, tzinfo=UTC)
GAME_UP_AT = datetime(2027, 1, 2, 20, 1, 30, tzinfo=UTC)
ACTION_STARTED_AT = datetime(2027, 1, 2, 20, 45, tzinfo=UTC)

# --- arcades ---

MACBOOK = Arcade(
    id="arcade-macbook-pro",
    created_at=ENROLLED_AT,
    updated_at=ACTION_STARTED_AT,
    user_id=USER_ID,
    name="MacBook Pro",
    os="linux",
    arch="arm64",
    host_os="macos",
    credential_sha256="9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
    agent_version="0.4.2",
    last_seen_at=ACTION_STARTED_AT,
    local_address="192.168.1.42",
    tailnet_name="macbook-pro-arcade",
    tailnet_addresses=["100.101.102.103"],
    cache_budget_gb=64,
)

# The code that enrolled the MacBook, so it is used.
MACBOOK_ENROLLMENT_CODE = EnrollmentCode(
    id="K7M2-9QXD",
    created_at=datetime(2027, 1, 2, 17, 55, tzinfo=UTC),
    updated_at=ENROLLED_AT,
    user_id=USER_ID,
    expires_at=datetime(2027, 1, 2, 18, 10, tzinfo=UTC),
    used_at=ENROLLED_AT,
)

# --- emulators ---

AZAHAR_2123 = EmulatorRelease(
    id="emulator-release-azahar-2123",
    version="2123",
    packages=[
        Package(
            id="emulator-package-azahar-2123-linux-arm64",
            os="linux",
            arch="arm64",
            storage_file_id=AZAHAR_PACKAGE_STORAGE_FILE_ID,
            size_bytes=61_342_720,
            sha256="2c26b46b68ffc68ff99b453c1d30413413422d706483bfa0f98a5e886266e7ae",
            is_unpacked=False,
            executable_path="azahar.AppImage",
        )
    ],
    launch=LaunchSpec(
        arguments=[["-f"], ["{rom}"]],
        environment={"QT_QPA_PLATFORM": "wayland"},
    ),
    action_triggers={
        "save_state": KeyPress(key="c", modifiers=["ctrl"]),
        "load_state": KeyPress(key="v", modifiers=["ctrl"]),
        "swap_screens": KeyPress(key="F9"),
    },
)

# What the user added to the shipped emulator "azahar": one release and one action of their own.
AZAHAR = Emulator(
    id="azahar",
    created_at=ADDED_AT,
    updated_at=ADDED_AT,
    user_id=USER_ID,
    releases=[AZAHAR_2123],
    default_release_id=AZAHAR_2123.id,
    actions=[
        Action(
            id="emulator-action-azahar-toggle-layout",
            name="Toggle screen layout",
            key_press=KeyPress(key="F10"),
            platforms=["3ds"],
        )
    ],
    default_for_platforms=["3ds"],
)

AZAHAR_SHARP = EmulatorConfiguration(
    id="emulator-configuration-azahar-sharp",
    created_at=ADDED_AT,
    updated_at=ADDED_AT,
    user_id=USER_ID,
    emulator_id=AZAHAR.id,
    name="Sharp 3x",
    values={"resolution_factor": 3, "use_vsync": True, "texture_filter": "none"},
)

AES_KEYS = FirmwareFile(
    id="firmware-3ds-aes-keys",
    created_at=ADDED_AT,
    updated_at=ADDED_AT,
    user_id=USER_ID,
    platform="3ds",
    file_name="aes_keys.txt",
    storage_file_id=AES_KEYS_STORAGE_FILE_ID,
    size_bytes=1_512,
    sha256="fcde2b2edba56bf408601fb721fe9b5c338d10ee429ea04fae5511b68fbf8fb9",
    known_as=["aes_keys.txt"],
    retrobios_version="2026.12.1",
)

# --- tools ---

POKEREADER_0_9_3 = ToolRelease(
    id="tool-release-pokereader-0-9-3",
    version="0.9.3",
    packages=[
        Package(
            id="tool-package-pokereader-0-9-3-linux-arm64",
            os="linux",
            arch="arm64",
            storage_file_id=POKEREADER_PACKAGE_STORAGE_FILE_ID,
            size_bytes=412_672,
            sha256="b5d4045c3f466fa91fe2cc6abe79232a1a57cdf104f7a26e716e0a1e2789df78",
            is_unpacked=True,
            executable_path="default.3gx",
        )
    ],
    placements=[
        FilePlacement(
            source="default.3gx",
            destination="{user_dir}/sdmc/luma/plugins/default.3gx",
            emulator_ids=["azahar"],
        )
    ],
)

# A tool the user created, so the document holds everything.
POKEREADER = Tool(
    id="tool-pokereader",
    created_at=ADDED_AT,
    updated_at=ADDED_AT,
    user_id=USER_ID,
    is_shipped=False,
    name="PokeReader",
    description="Shows RNG state and hidden values of Pokemon games on the second screen.",
    timing="loaded_by_emulator",
    operating_systems=["linux"],
    platforms=["3ds"],
    emulator_ids=["azahar"],
    options=[
        ToolOption(
            id="tool-option-pokereader-view",
            name="view",
            type="choice",
            choices=["rng", "party", "wild"],
            default="rng",
        )
    ],
    actions=[
        Action(
            id="tool-action-pokereader-next-view",
            name="Next view",
            key_press=KeyPress(key="F7", target_window="emulator"),
        ),
        Action(
            id="tool-action-pokereader-dump-seed",
            name="Dump seed",
            command="pokereader-dump --format {format}",
            parameters=[
                ActionParameter(
                    name="format",
                    type="choice",
                    choices=["json", "text"],
                    default="json",
                )
            ],
        ),
    ],
    releases=[POKEREADER_0_9_3],
    default_release_id=POKEREADER_0_9_3.id,
)

# --- configurations ---

XBOX_3DS = ControllerMapping(
    id="controller-mapping-xbox-3ds",
    created_at=ADDED_AT,
    updated_at=ADDED_AT,
    user_id=USER_ID,
    name="Xbox layout for 3DS",
    emulator_id=AZAHAR.id,
    platform="3ds",
    bindings={"a": "b", "b": "a", "x": "y", "y": "x", "l": "leftshoulder"},
)

COUCH_CONTROLLER = HotkeyProfile(
    id="hotkey-profile-couch-controller",
    created_at=ADDED_AT,
    updated_at=ADDED_AT,
    user_id=USER_ID,
    name="Couch controller",
    device="controller",
    bindings=[
        HotkeyBinding(
            id="hotkey-binding-couch-stop",
            group="gamer",
            action="stop_session",
            inputs=["back", "start"],
        ),
        HotkeyBinding(
            id="hotkey-binding-couch-save-state",
            group="common",
            action="save_state",
            inputs=["back", "rightshoulder"],
        ),
        HotkeyBinding(
            id="hotkey-binding-couch-next-view",
            group="specific",
            action="tool-action-pokereader-next-view",
            tool_id=POKEREADER.id,
            inputs=["back", "dpright"],
        ),
    ],
)

CRT_ROYALE = Shader(
    id="crt-royale",
    created_at=ENROLLED_AT,
    updated_at=ENROLLED_AT,
    name="CRT Royale",
    description="A detailed CRT look with scanlines, a shadow mask and bloom.",
    preset_path="crt/crt-royale.slangp",
    parameters=[
        ShaderParameter(
            name="SCANLINE_STRENGTH",
            title="Scanline strength",
            minimum=0.0,
            maximum=1.0,
            step=0.05,
            default=0.5,
        ),
        ShaderParameter(
            name="BLOOM_AMOUNT",
            title="Bloom",
            minimum=0.0,
            maximum=2.0,
            step=0.1,
            default=1.0,
        ),
    ],
)

SOFT_CRT = ShaderPreset(
    id="shader-preset-soft-crt",
    created_at=ADDED_AT,
    updated_at=ADDED_AT,
    user_id=USER_ID,
    name="Soft CRT",
    shader_id=CRT_ROYALE.id,
    parameter_values={"SCANLINE_STRENGTH": 0.3},
)

# --- sessions ---

POKEMON_X_SESSION = Session(
    id="session-pokemon-x-1",
    created_at=SESSION_STARTED_AT,
    updated_at=ACTION_STARTED_AT,
    user_id=USER_ID,
    arcade_id=MACBOOK.id,
    platform="3ds",
    games=[
        SessionGame(
            game_id=POKEMON_X_GAME_ID,
            release_id=POKEMON_X_RELEASE_ID,
            is_launch_game=True,
            files=[
                SessionFile(
                    file_id=POKEMON_X_GAME_FILE_ID,
                    relative_path="Pokemon X (Europe) (v1.5).cia",
                    size_bytes=1_811_939_328,
                    role="launch",
                )
            ],
            save=SessionSave(
                slot_id=POKEMON_X_SAVE_SLOT_ID,
                lease_id=POKEMON_X_SAVE_LEASE_ID,
                lease_expires_at=datetime(2027, 1, 2, 21, 45, tzinfo=UTC),
                base_version_id=POKEMON_X_SAVE_VERSION_ID,
                files=[
                    SessionFile(
                        file_id=POKEMON_X_SAVE_FILE_ID,
                        relative_path="main",
                        size_bytes=483_328,
                    )
                ],
            ),
        )
    ],
    emulator_id=AZAHAR.id,
    emulator_release_id=AZAHAR_2123.id,
    tools=[
        SessionTool(
            tool_id=POKEREADER.id,
            release_id=POKEREADER_0_9_3.id,
            option_values={"view": "rng"},
        )
    ],
    emulator_configuration_id=AZAHAR_SHARP.id,
    controller_mapping_id=XBOX_3DS.id,
    hotkey_profile_id=COUCH_CONTROLLER.id,
    shader_preset_id=SOFT_CRT.id,
    status="running",
    connection=SessionConnection(pairing_pin="4821", port=47989),
)

# The last start command of the session, which reported that the game is up.
POKEMON_X_LAUNCH = Command(
    id="command-pokemon-x-1-launch",
    created_at=SESSION_STARTED_AT,
    updated_at=GAME_UP_AT,
    arcade_id=MACBOOK.id,
    session_id=POKEMON_X_SESSION.id,
    kind="launch",
    purpose="start",
    parameters={
        "executable": "/emulators/azahar/2123/azahar.AppImage",
        "arguments": ["-f", "/games/pokemon-x/Pokemon X (Europe) (v1.5).cia"],
        "environment": {"QT_QPA_PLATFORM": "wayland"},
    },
    depends_on=["command-pokemon-x-1-apply"],
    status="succeeded",
    last_marker_sequence=2,
    progress={"stage": "waiting_for_window"},
    result={"pid": 4242},
    exit_code=0,
    claimed_at=datetime(2027, 1, 2, 20, 1, tzinfo=UTC),
    finished_at=GAME_UP_AT,
)

# A save state the user started from the web app, which the agent has not claimed yet.
POKEMON_X_SAVE_STATE = Command(
    id="command-pokemon-x-1-save-state",
    created_at=ACTION_STARTED_AT,
    updated_at=ACTION_STARTED_AT,
    arcade_id=MACBOOK.id,
    session_id=POKEMON_X_SESSION.id,
    kind="action",
    purpose="action",
    action=CommandAction(action_id="save_state"),
    parameters={"key": "c", "modifiers": ["ctrl"], "target_window": "emulator"},
    status="released",
    claim_deadline_at=datetime(2027, 1, 2, 20, 46, tzinfo=UTC),
)

# Each collection name with the records the collection starts with.
SAMPLES: dict[str, list[BaseModel]] = {
    "arcades": [MACBOOK],
    "enrollment_codes": [MACBOOK_ENROLLMENT_CODE],
    "emulators": [AZAHAR],
    "emulator_configurations": [AZAHAR_SHARP],
    "firmware_files": [AES_KEYS],
    "tools": [POKEREADER],
    "controller_mappings": [XBOX_3DS],
    "hotkey_profiles": [COUCH_CONTROLLER],
    "shaders": [CRT_ROYALE],
    "shader_presets": [SOFT_CRT],
    "sessions": [POKEMON_X_SESSION],
    "commands": [POKEMON_X_LAUNCH, POKEMON_X_SAVE_STATE],
}
