# arcade_api/app/models/contracts/procedure_contracts.py

"""What each procedure takes as `parameters` in a command's envelope, and what the result marker of some procedures holds.

A procedure is a fixed Python script in `app/procedures/<kind>@<version>.py`, named in a command as `<kind>@<version>`. The scripts were copied from the Gamer-Arcade repository (`nyc-design/Gamer-Arcade`, `procedures/`) on 2026-12-17 and are changed here from now on. These models copy the parameters that each script's own description lists at version 1, as of Gamer-Arcade pull request 17. Change a model only together with its script.

A path in a parameter that starts with "/" is a path inside the session's mount, such as "/configs/dolphin/Dolphin.ini". The launch parameters can also hold three placeholders that the script fills in: {mount}, the session's mount; {work}, the session's work folder; and {package:<sha256>}, a package the cache procedure stored, which is the extracted folder or the file itself.

A parameters model is written into the envelope with `model_dump(by_alias=True, exclude_none=True)`. `exclude_none` matters because a procedure tells a value that is absent from one that is set, and `by_alias` because the configure procedure's file entries use the names "from" and "to", and `from` is a Python keyword.

Every result marker has a `status`. A script that fails prints the status "failed" with an `error` text and exits with a code other than 0. Only the results that the server reads values from have a model here.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

# The procedure version the Arcade API queues for each command kind.
PROCEDURE_VERSIONS: dict[str, int] = {
    "boot": 1,
    "network": 1,
    "mount": 1,
    "cache": 1,
    "configure": 1,
    "stream": 1,
    "install": 1,
    "launch": 1,
    "apply": 1,
    "action": 1,
    "stop": 1,
    "flush": 1,
    "unmount": 1,
    "shutdown": 1,
}

# --- boot@1, runs on the host ---


class BootParameters(BaseModel):
    """Starts the Gamer environment on the machine if it is not running. The server chooses which image and VM runtime an arcade runs by naming a release manifest (Gamer-Arcade, docs/release-manifest.md)."""

    # The manifest and its SHA-256. The script refuses a manifest that does not match.
    manifest_url: str | None = None
    manifest_sha256: str | None = None
    # Folders already on the machine that take the place of the manifest's entries. A Mac arcade still needs `runtime_dir`, because no Mac runtime is published in a manifest yet.
    runtime_dir: str | None = None
    image_dir: str | None = None
    # None: the script's default, 6144. The script sizes the guest from the memory the machine has free and refuses below 3072.
    maximum_memory_mb: int | None = None
    # None: the script's default, 64.
    data_disk_gb: int | None = None


class BootResult(BaseModel):
    status: Literal["ready"]
    # True when the environment was already running, and the fields below are then absent.
    already: bool = False
    memory_mb: int | None = None
    cpus: int | None = None
    # The machine's IPv4 address on its own network, where Punktfunk's port is forwarded into the environment.
    stream_address: str | None = None


# --- network@1 ---


class NetworkParameters(BaseModel):
    """Joins the environment to the user's own tailnet with Tailscale and reports its address there. The command's secrets hold `tailscale_auth_key` when the user has stored a Tailscale credential, and the arcade then joins without the approval link. Provisional: the network script in Gamer-Arcade does not read that secret yet."""

    # The arcade's name in the tailnet, used when it joins.
    hostname: str | None = None
    # How long to wait for the user's approval. None: the script's default, 600.
    wait_seconds: int | None = None


class NetworkResult(BaseModel):
    """While the arcade is not in a tailnet yet, the script first prints a progress marker with the stage "needs_approval" and the `url` the user has to open, and then waits."""

    # "needs_approval": the wait ran out. Running the procedure again continues from there.
    status: Literal["connected", "needs_approval"]
    # The arcade's name and addresses in the tailnet, when connected.
    name: str | None = None
    addresses: list[str] = []
    # The approval link, when approval is still needed.
    url: str | None = None


# --- mount@1 ---


class MountParameters(BaseModel):
    """Lays a local scratch folder over the session WebDAV and mounts the result. The command's secrets hold `webdav_token`."""

    webdav_url: str
    # The folders whose files go to the server, such as ["/users/dolphin/GC", "/outputs/captures"]. A file anywhere else stays on the arcade.
    synced_folders: list[str]
    # How long a closed file waits before it uploads. None: the script's default, 60.
    write_back_seconds: int | None = None


# --- cache@1 ---


class CachePackage(BaseModel):
    """One file for the arcade's package store, where it outlives the session and is shared by later sessions. It lands in the store under its SHA-256, and the launch parameters name it as {package:<sha256>}. An emulator package, a tool package, a game file and a firmware file are each one of these, because each has a hash and never changes. Saves, states, configurations and captures are never stored here."""

    # Where the session WebDAV serves it, such as "/emulators/dolphin/2509/dolphin.tar.zst".
    path: str
    sha256: str
    # The package is an archive to unpack.
    extract: bool = False
    # The package is a single program file, such as an AppImage, which is made executable.
    executable: bool = False


class CacheParameters(BaseModel):
    packages: list[CachePackage]
    # How large the package store may grow. None: the script's default, 40.
    store_budget_gb: int | None = None


# --- install@1 ---


class InstallParameters(BaseModel):
    """Provisional: Gamer-Arcade has no install script yet, so these are the values the Arcade API can give one, and the script's author settles the names.

    Makes a PC game ready to launch and keeps the result on the arcade's data disk, so a later session of the same game finds it there and the command finishes at once. Exactly one of `installer` and `steam_app_id` is set. For a "steam" game the command's secrets hold `steam_token`, the user's Steam refresh token, with which Steam signs in.
    """

    # A "repack" game: the installer that the cache command stored, written as {package:<sha256>}. The installed folder is kept under that SHA-256.
    installer: str | None = None
    # A "steam" game: the game's ID in Steam, which Steam downloads into its library folder on the arcade's data disk.
    steam_app_id: int | None = None
    # The runner's package, written as {package:<sha256>}, when the runner is delivered and not part of the Gamer image. A "repack" installer runs under it.
    runner: str | None = None
    # The same budget as the cache command's `store_budget_gb`, because installed games count toward it.
    store_budget_gb: int | None = None


# --- configure@1 ---


class ConfigureFile(BaseModel):
    """One config file to copy. The copy is outside the synced folders, so it is local and the emulator's own changes to it never reach the server."""

    model_config = ConfigDict(populate_by_name=True)

    # Both are paths inside the session's mount, such as "/configs/dolphin/Dolphin.ini" to "/users/dolphin/Config/Dolphin.ini".
    source: str = Field(alias="from")
    destination: str = Field(alias="to")


class ConfigureParameters(BaseModel):
    files: list[ConfigureFile]


# --- stream@1 ---


class StreamParameters(BaseModel):
    """Makes Punktfunk ready for the session's player to connect, by arming pairing."""

    # How long the PIN stays valid. None: the script's default, 600.
    pairing_seconds: int | None = None


class StreamResult(BaseModel):
    status: Literal["ready"]
    # The pairing PIN, which the server hands to the player's client.
    pin: str
    # Punktfunk's UDP port in the environment.
    port: int


# --- launch@1 ---


class LaunchAppearance(BaseModel):
    """The session's shader pass, turned on when the emulator starts. An emulator launched without one cannot get one during play."""

    # The path of a .slangp file. It may hold the launch placeholders.
    preset: str
    # The size of the game's own picture, such as "320x240".
    source_resolution: str | None = None
    # True for an emulator that presents with OpenGL, such as mGBA or melonDS. The image's OpenGL shader hook is then preloaded into the emulator and draws the preset. Without it vkSlang, a Vulkan layer, draws the pass.
    opengl: bool | None = None


class LaunchParameters(BaseModel):
    """Starts the session's emulator and waits for it to exit. The script places no window."""

    # The command as a list of words, which may hold the placeholders, such as ["{package:9f86…}/dolphin-emu", "-e", "{mount}/games/colosseum/game.iso"].
    argv: list[str] = Field(min_length=1)
    # Extra environment variables, with the same placeholders.
    environment: dict[str, str] = {}
    # Where the emulator starts. None: the session's work folder.
    directory: str | None = None
    appearance: LaunchAppearance | None = None


class LaunchResult(BaseModel):
    """Printed when the emulator exits. Before that the script prints a progress marker with the stage "running", which is how the server learns that the emulator is up."""

    status: Literal["exited"]
    exit_code: int


# --- apply@1 ---


class PadHotkey(BaseModel):
    """What a button does while the modifier button is held: press keys, or run a command in the environment."""

    # Key names such as ["KEY_LEFTSHIFT", "KEY_F1"].
    keys: list[str] = []
    # A command as a list of words, such as ["/usr/lib/gamer/gamer-screens", "place", "--window", "active", "--screen", "next"].
    run: list[str] | None = None


class PadMapping(BaseModel):
    """The controller mapping and pad hotkeys for the image's pad broker, by Linux input names. An empty mapping passes every pad through unchanged."""

    # Button to button or button to key, such as {"BTN_SOUTH": "BTN_EAST", "BTN_THUMBL": "KEY_F1"}.
    buttons: dict[str, str] = {}
    # Axis to axis, such as {"ABS_X": "ABS_RX"}.
    axes: dict[str, str] = {}
    # The button that turns the buttons in `hotkeys` into hotkeys while it is held, such as "BTN_MODE".
    modifier: str | None = None
    hotkeys: dict[str, PadHotkey] = {}


class ApplyAppearance(BaseModel):
    """A change to the shader pass of an emulator that `launch` started with an appearance."""

    # Switches the pass on or off without unloading it.
    enabled: bool | None = None
    # .slangp paths that replace the current ones. Several are chained. They may hold the launch placeholders.
    presets: list[str] | None = None
    # Preset parameters by name.
    parameters: dict[str, float] | None = None


class ApplyAudio(BaseModel):
    """The session's sound, which every connected device hears."""

    # 0.0 to 1.0 on the scale of a desktop volume slider.
    volume: float | None = Field(default=None, ge=0.0, le=1.0)
    muted: bool | None = None


class ApplyParameters(BaseModel):
    """Makes the running session use its controller mapping, hotkeys, replay buffer, appearance and sound. It runs once after `stream`, and again whenever the user changes one of them during play. A field that is None leaves that part as it is."""

    pad: PadMapping | None = None
    # How many seconds the replay buffer holds. 0 stops it.
    replay_seconds: int | None = Field(default=None, ge=0)
    appearance: ApplyAppearance | None = None
    audio: ApplyAudio | None = None


# --- action@1 ---

# What the action procedure can do at version 1.
# "screenshot": saves a PNG of the stream's picture. "save_replay": saves what the replay buffer holds as a video; `apply` must have started the buffer.
# "shortcut": presses a key in the emulator's window. "list_windows": reports the devices' screens and the open windows. "place_window": puts one window on one screen.
ProcedureAction = Literal[
    "screenshot", "save_replay", "shortcut", "list_windows", "place_window"
]

WindowLayout = Literal["fullscreen", "left", "right"]

# The actions every session has, which a request names with no tool. "shortcut" is not one of them: the Arcade API uses it to carry out an emulator's action that has a `key`.
SESSION_ACTIONS: frozenset[ProcedureAction] = frozenset(
    {"screenshot", "save_replay", "list_windows", "place_window"}
)


class ActionParameters(BaseModel):
    """One thing to do in the running session that the user asked for from the app."""

    action: ProcedureAction
    # For "shortcut": the key, such as "F1", and the modifiers held with it, such as "SHIFT".
    key: str | None = None
    mods: str | None = None
    # For "shortcut": selects the window in Hyprland's form, such as "class:dolphin-emu". For "place_window": a window's `window` value from "list_windows".
    window: str | None = None
    # For "place_window": the screen's number. Every connected device has its own screen, and screen 0 connected first.
    screen: int | None = None
    # For "place_window". None: "fullscreen". "left" and "right" fill that half of the screen.
    layout: WindowLayout | None = None


class ActionResult(BaseModel):
    status: Literal["done"]
    # For "screenshot" and "save_replay": the file the action made, relative to the mount. It is in /outputs/captures/, which uploads it.
    file: str | None = None
    # For "list_windows", for a picker in the web app. A screen is {"screen": 0, "output": "PF-…", "width": 2400, "height": 1504}. A window is {"window": "<address>", "title": "…", "class": "…", "pid": 123, "screen": 0, "fullscreen": true}, where `screen` is None for a window that no screen shows.
    screens: list[dict[str, Any]] = []
    windows: list[dict[str, Any]] = []


# --- stop@1 ---


class StopParameters(BaseModel):
    """Asks the session's emulator to close by closing its windows, so that it can write its saves, and waits for it."""

    # How long to wait. None: the script's default, 20.
    timeout_seconds: int | None = None


class StopResult(BaseModel):
    # "exited": the emulator ended, or none was running. "running": it is still there after the wait. In both cases the server then cancels the launch command, which ends whatever is left.
    status: Literal["exited", "running"]


# --- flush@1 ---


class FlushParameters(BaseModel):
    """Makes every waiting upload of the session due now and waits until rclone has sent them. The script fails, and changes nothing, when files are still waiting at the end."""

    # None: the script's default, 600.
    timeout_seconds: int | None = None


# --- unmount@1 ---


class UnmountParameters(BaseModel):
    """Stops the session's rclone and removes the session's folder. The script refuses while files are still waiting to upload."""

    # True removes the waiting files anyway, for a session the user chose to abandon.
    discard_pending: bool | None = None


# --- shutdown@1, runs on the host ---


class ShutdownParameters(BaseModel):
    """Stops the Gamer environment. The script refuses while a session's rclone still runs."""

    # True shuts down anyway.
    force: bool | None = None
