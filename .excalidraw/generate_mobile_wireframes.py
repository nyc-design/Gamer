"""Generate the mobile wireframes in .excalidraw/mobile/ from the Client API task note.

Each page or modal of the Client API becomes one .excalidraw file with one or more phone screens. A callout
beside the phone gives, for one element of the screen, the CAP lines of the task note that the element serves
and their endpoint label. The CAP text is read from the note, so a callout and a CAP line are matched by the
endpoint label and never by a number.

Run `python3 .excalidraw/generate_mobile_wireframes.py` after changing the note, and add `--check` to only
report whether the committed drawings still match the note. A CAP line that no screen shows, and a callout
that names an endpoint the note does not have, both stop the run with a message.
"""

import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / ".excalidraw/mobile"
NOTE = REPO / ".vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-tasks.md"
NOTE_LINK = "../../" + str(NOTE.relative_to(REPO))

PHONE_W, PHONE_H = 417, 896
BODY_TOP, BODY_BOTTOM = 118, 828
PAD = 16
INNER_W = PHONE_W - 2 * PAD
NOTE_GAP, NOTE_W = 44, 760
PITCH = PHONE_W + NOTE_GAP + NOTE_W
INK, GREY, BLUE, FILL, PICTURE = "#1e1e1e", "#868e96", "#1971c2", "#e9ecef", "#a5d8ff"
TABS = ["Library", "Search", "Sessions", "Arcades"]
CAP_LINE = re.compile(r"^- CAP\(([^()]*)\): (.*)$")
ENDPOINT_LABEL = re.compile(r"^(.+): ((?:GET|POST|PUT|PATCH|DELETE) /\S*)$")


@dataclass
class Cap:
    """One CAP line of the task note."""

    page: str
    endpoint: str  # "GET /sources", or "unmapped" for a task without an endpoint
    label: str  # the TodoForge label, such as "Sources Page: GET /sources"
    text: str
    shown: bool = False


@dataclass
class Calls:
    """A callout for the CAP lines of one endpoint. `only` keeps the lines whose text contains it."""

    endpoint: str
    only: str | None = None


@dataclass
class Hint:
    """A callout that only explains navigation, such as which modal a tap opens."""

    text: str


def read_caps() -> list[Cap]:
    """Read every CAP line of the Client API task note, one Cap per endpoint label of the line."""
    caps = []
    for line in NOTE.read_text().splitlines():
        match = CAP_LINE.match(line)
        if not match:
            continue
        page, *labels = [item.strip() for item in match.group(1).split(",")]
        for label in labels:
            endpoint = ENDPOINT_LABEL.match(label.removeprefix("#"))
            if endpoint:
                caps.append(
                    Cap(
                        page, endpoint.group(2), label.removeprefix("#"), match.group(2)
                    )
                )
            elif label == "#unmapped":
                caps.append(Cap(page, "unmapped", "unmapped", match.group(2)))
    return caps


@dataclass
class Page:
    """One page or modal: its CAP lines from the note and the phone screens that show them."""

    name: str  # the consumer of the CAP lines, such as "Sources Page"
    file_name: str
    caps: list[Cap] = field(default_factory=list)
    screens: list["Screen"] = field(default_factory=list)

    def __post_init__(self):
        self.caps = [cap for cap in read_caps() if cap.page == self.name]
        if not self.caps:
            raise SystemExit(f"the note has no CAP lines for '{self.name}'")

    def screen(
        self, caption: str, tab: str | None, sheet: str | None = None
    ) -> "Screen":
        self.screens.append(Screen(self, len(self.screens), caption, tab, sheet))
        return self.screens[-1]

    def resolve(self, calls: Calls) -> list[Cap]:
        """Return the CAP lines a callout stands for, and mark them as shown."""
        found = [
            cap
            for cap in self.caps
            if cap.endpoint == calls.endpoint
            and (calls.only is None or calls.only.lower() in cap.text.lower())
        ]
        if not found:
            raise SystemExit(
                f"{self.name}: no CAP line for {calls.endpoint} containing {calls.only!r}"
            )
        for cap in found:
            cap.shown = True
        return found

    def skeleton(self) -> list[dict]:
        """Return the elements of the whole drawing, and fail when a CAP line is on no screen."""
        missing = [f"{cap.label} | {cap.text}" for cap in self.caps if not cap.shown]
        if missing:
            raise SystemExit(
                f"{self.name}: CAP lines on no screen:\n  " + "\n  ".join(missing)
            )
        elements = [text_element(0, -92, self.name, 32)]
        for screen in self.screens:
            elements.append(text_element(screen.x0, -38, screen.caption, 18, GREY))
            elements += phone_chrome(screen) + screen.elements
        return elements


def text_element(x, y, text, size=14, color=INK, family=1) -> dict:
    return {
        "type": "text",
        "x": x,
        "y": y,
        "text": text,
        "fontSize": size,
        "fontFamily": family,
        "strokeColor": color,
    }


class Screen:
    """One phone screen. Widgets stack downwards from `self.y`, and notes stack beside the phone."""

    def __init__(
        self,
        page: "Page",
        index: int,
        caption: str,
        tab: str | None,
        sheet: str | None = None,
    ):
        self.page = page
        self.x0 = index * PITCH
        self.caption = caption
        self.tab = tab
        self.elements: list[dict] = []
        self.y = BODY_TOP
        self.note_y = 0
        self.left = self.x0 + PAD
        if sheet:
            self._rect(
                self.x0 + 2,
                42,
                PHONE_W - 4,
                PHONE_H - 44,
                bg=GREY,
                stroke="transparent",
                opacity=35,
                radius=False,
            )
            self._rect(self.x0 + 2, 170, PHONE_W - 4, PHONE_H - 172, bg="#ffffff")
            self._text(self.left, 184, sheet, 20)
            self._text(self.x0 + PHONE_W - 36, 184, "X", 18)
            self.y = 226

    # drawing helpers
    def _rect(
        self,
        x,
        y,
        w,
        h,
        bg="transparent",
        stroke=INK,
        label=None,
        label_color=INK,
        fill="solid",
        opacity=100,
        radius=True,
        size=12,
    ):
        element = {
            "type": "rectangle",
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "backgroundColor": bg,
            "strokeColor": stroke,
            "fillStyle": fill,
            "strokeWidth": 1,
            "roughness": 0,
            "opacity": opacity,
        }
        if radius:
            element["roundness"] = {"type": 3}
        if label:
            element["label"] = {
                "text": label,
                "fontSize": size,
                "fontFamily": 1,
                "strokeColor": label_color,
            }
        self.elements.append(element)

    def _text(self, x, y, text, size=14, color=INK, family=1):
        self.elements.append(text_element(x, y, text, size, color, family))

    def _note(self, y_mid: float, notes: list[Calls | Hint] | None):
        """Write the callouts of one widget beside the phone and join them to the widget."""
        if not notes:
            return
        note_x = self.x0 + PHONE_W + NOTE_GAP
        top = max(self.note_y, y_mid - 9)
        edge = self.x0 + PHONE_W - PAD + 4
        line = {
            "type": "line",
            "x": edge,
            "y": y_mid,
            "points": [[0, 0], [note_x - 8 - edge, top + 9 - y_mid]],
        }
        self.elements.append(
            line
            | {
                "strokeColor": BLUE,
                "strokeWidth": 1,
                "strokeStyle": "dashed",
                "roughness": 0,
            }
        )
        for note in notes:
            if isinstance(note, Hint):
                self._text(note_x, top, note.text, 13, GREY)
                top += 22
                continue
            caps = self.page.resolve(note)
            for cap in caps:
                self._text(note_x, top, cap.text, 13)
                top += 17
            self._text(note_x, top, caps[0].label, 13, BLUE, family=3)
            top += 25
        self.note_y = top + 6

    def _advance(self, height: float):
        self.y += height + 8
        if self.y > BODY_BOTTOM + 8:
            raise SystemExit(f"screen '{self.caption}' is too tall: {self.y}")

    # widgets
    def heading(self, text, notes=None):
        self._text(self.left, self.y + 4, text, 18)
        self._note(self.y + 14, notes)
        self._advance(28)

    def text(self, text, notes=None, color=GREY):
        self._text(self.left, self.y, text, 13, color)
        self._note(self.y + 9, notes)
        self._advance(18 * (text.count("\n") + 1))

    def input(self, placeholder, notes=None):
        self._rect(self.left, self.y, INNER_W, 36)
        self._text(self.left + 10, self.y + 9, placeholder, 14, GREY)
        self._note(self.y + 18, notes)
        self._advance(36)

    def field(self, label, value, notes=None):
        self._text(self.left, self.y, label, 12, GREY)
        self._rect(self.left, self.y + 18, INNER_W, 34)
        self._text(self.left + 10, self.y + 26, value, 14)
        self._text(self.left + INNER_W - 22, self.y + 26, "v", 14, GREY)
        self._note(self.y + 35, notes)
        self._advance(52)

    def row(self, title, sub=None, actions=(), notes=None, thumb=False):
        height = 54 if sub else 40
        self._rect(self.left, self.y, INNER_W, height, bg="#ffffff")
        text_x = self.left + 10
        if thumb:
            self._rect(
                self.left + 6,
                self.y + 6,
                height - 12,
                height - 12,
                bg=PICTURE,
                fill="cross-hatch",
            )
            text_x += height - 6
        self._text(text_x, self.y + (8 if sub else 11), title, 14)
        if sub:
            self._text(text_x, self.y + 30, sub, 11, GREY)
        right = self.left + INNER_W - 6
        for action in reversed(actions):
            width = len(action) * 7.5 + 16
            self._rect(
                right - width,
                self.y + (height - 26) / 2,
                width,
                26,
                bg=FILL,
                label=action,
            )
            right -= width + 5
        self._note(self.y + height / 2, notes)
        self._advance(height)

    def buttons(self, labels, notes=None, primary=None):
        x = self.left
        for label in labels:
            width = len(label) * 8.5 + 26
            dark = label == primary
            self._rect(
                x,
                self.y,
                width,
                34,
                bg="#000000" if dark else FILL,
                label=label,
                label_color="#ffffff" if dark else INK,
                size=13,
            )
            x += width + 8
        self._note(self.y + 17, notes)
        self._advance(34)

    def chips(self, labels, active=None, notes=None):
        x = self.left
        for label in labels:
            width = len(label) * 7.5 + 20
            dark = label == active
            self._rect(
                x,
                self.y,
                width,
                26,
                bg="#000000" if dark else "#ffffff",
                label=label,
                label_color="#ffffff" if dark else INK,
            )
            x += width + 6
        self._note(self.y + 13, notes)
        self._advance(26)

    def picture(self, height, label=None, notes=None):
        self._rect(
            self.left,
            self.y,
            INNER_W,
            height,
            bg=PICTURE,
            fill="cross-hatch",
            label=label,
            size=14,
        )
        self._note(self.y + height / 2, notes)
        self._advance(height)

    def grid(self, rows, notes=None):
        for row in range(rows):
            for column in range(3):
                self._rect(
                    self.left + 6 + column * 124,
                    self.y + row * 80,
                    112,
                    70,
                    bg=PICTURE,
                    fill="cross-hatch",
                )
        self._note(self.y + 35, notes)
        self._advance(rows * 80 - 10)


def phone_chrome(screen: Screen) -> list[dict]:
    """Draw the phone outline, the status bar, the menu button and the four bottom tabs of one screen."""
    chrome = Screen.__new__(Screen)
    chrome.elements = []
    x = screen.x0
    chrome._rect(x, 0, PHONE_W, PHONE_H, radius=False)
    chrome._text(x + 16, 8, "10:47", 14)
    chrome._rect(x + PHONE_W - 50, 10, 30, 13, radius=False)
    for offset in (0, 6, 12):
        chrome.elements.append(
            {
                "type": "line",
                "x": x + 24,
                "y": 74 + offset,
                "points": [[0, 0], [18, 0]],
                "strokeColor": INK,
                "strokeWidth": 2,
                "roughness": 0,
            }
        )
    chrome._text(x + 54, 68, "Menu", 18)
    chrome.elements.append(
        {
            "type": "line",
            "x": x,
            "y": 108,
            "points": [[0, 0], [PHONE_W, 0]],
            "strokeColor": GREY,
            "strokeWidth": 1,
            "roughness": 0,
        }
    )
    for number, tab in enumerate(TABS):
        active = tab == screen.tab
        chrome._rect(
            x + 16 + number * 98,
            839,
            91,
            41,
            bg="#000000" if active else FILL,
            label=tab,
            label_color="#ffffff" if active else INK,
            size=14,
        )
    return chrome.elements


def texts_of(elements: list[dict]) -> list[str]:
    """Return the text of every element, sorted, with a shape's label counted as text."""
    texts = []
    for element in elements:
        if element["type"] == "text":
            texts.append(element.get("originalText") or element["text"])
        elif "label" in element:
            texts.append(element["label"]["text"])
    return sorted(texts)


def write(page: Page, check_only: bool) -> bool:
    """Write the drawing of one page, or with `check_only` report whether the committed drawing matches."""
    skeleton = page.skeleton()
    target = OUT / f"{page.file_name}.excalidraw"
    if check_only:
        current = (
            texts_of(json.loads(target.read_text())["elements"])
            if target.exists()
            else []
        )
        matches = current == texts_of(skeleton)
        print(("ok       " if matches else "OUTDATED ") + target.name)
        return matches
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "skeleton.json"
        source.write_text(
            json.dumps({"type": "excalidraw", "version": 2, "elements": skeleton})
        )
        subprocess.run(
            ["excalidraw", "render", str(source), "--out", str(target)],
            check=True,
            capture_output=True,
        )
    scene = json.loads(target.read_text())
    labels = {cap.label for cap in page.caps}
    for element in scene["elements"]:
        element.pop("index", None)
        if element["type"] == "text" and element["text"] in labels:
            element["link"] = NOTE_LINK
    scene.setdefault("appState", {})["viewBackgroundColor"] = "#ffffff"
    target.write_text(json.dumps(scene, indent=2) + "\n")
    print("wrote    " + target.name)
    return True


c, h = Calls, Hint


def sources_page() -> Page:
    page = Page("Sources Page", "sources-page")
    a = page.screen("Source list", None)
    a.heading("Game sources", [c("GET /sources")])
    a.buttons(["+ Add source"], [c("POST /sources")])
    a.row(
        "NES collection feed",
        "1,204 matched - 12 to review",
        ["Refresh", "On", "Del"],
        [
            c("POST /sources/{source_id}/refresh"),
            c("PUT /sources/{source_id}/enabled"),
            c("DELETE /sources/{source_id}"),
        ],
    )
    a.row("PS2 pack (torrent)", "Last refresh failed", ["Refresh", "Off", "Del"])
    a.row("Uploaded catalog", "310 matched - 0 to review", ["Refresh", "On", "Del"])
    b = page.screen("Entries of all sources", None)
    b.heading("Source entries")
    b.input("Search all sources", [c("GET /sources/entries")])
    b.row("Super Mario Bros (USA).zip", "Super Mario Bros. - Game", ["Fix"])
    b.row(
        "smb3_v1.1.nes",
        "Needs review",
        ["Fix"],
        [h("Fix opens the sheet on the next screen")],
    )
    b.row("Zelda DLC pack 2.nsp", "Breath of the Wild - DLC", ["Fix"])
    s = page.screen("Correct a match (sheet)", None, sheet="Correct match")
    s.text("smb3_v1.1.nes")
    s.field("Game", "Super Mario Bros. 3")
    s.text("Content type")
    s.chips(["Game", "Update", "DLC"], "Game")
    s.buttons(["Save"], [c("PUT /sources/entries/{entry_id}/match")], primary="Save")
    return page


def game_search_page() -> Page:
    page = Page("Game Search Page", "game-search-page")
    a = page.screen("Search", "Search")
    a.input("Search games", [c("GET /search")])
    a.chips(["All", "SNES", "PS2", "Switch", "PC"], "All")
    a.row(
        "Chrono Trigger",
        "SNES - 1995 - in library",
        thumb=True,
        notes=[h("Tap a result to open the Game Details Page")],
    )
    a.row("Chrono Cross", "PS1 - 1999", thumb=True)
    a.row("Chrono Trigger DS", "NDS - 2008", thumb=True)
    return page


def game_library_page() -> Page:
    page = Page("Game Library Page", "game-library-page")
    a = page.screen("Library", "Library")
    a.input("Search library", [c("GET /library")])
    a.chips(["All", "SNES", "PS2", "Switch", "PC"], "All")
    a.grid(4, [h("Tap a game to open the Game Details Page")])
    b = page.screen("Selecting games to delete", "Library")
    b.text("2 selected")
    b.grid(3)
    b.buttons(
        ["Delete selected", "Cancel"],
        [c("DELETE /library/{game_id}")],
        primary="Delete selected",
    )
    return page


def game_details_page() -> Page:
    page = Page("Game Details Page", "game-details-page")
    item = "/games/{game_id}/additions/{item_id}"
    a = page.screen("Top of the page", "Library")
    a.picture(
        120,
        "Game art",
        [
            c("GET /games/{game_id}", "game details"),
            c("GET /games/{game_id}", "assets"),
        ],
    )
    a.heading("Chrono Trigger")
    a.text("SNES - Square - 1995")
    a.buttons(
        ["Play", "+ Add game file"],
        [c("POST /games/{game_id}/additions", "game addition")],
        primary="Play",
    )
    a.heading("In library")
    a.row(
        "Chrono Trigger (USA)",
        "Cloud - ready",
        ["Replace", "Move", "Del"],
        [
            c("POST /games/{game_id}/additions", "replace"),
            c(f"POST {item}/move"),
            c(f"DELETE {item}", "game deletion"),
        ],
    )
    a.row(
        "Chrono Trigger (EU)",
        "Adding - caching 40 %",
        [],
        [c("GET /games/{game_id}/additions", "game addition status")],
    )
    a.row(
        "Chrono Trigger (JP)",
        "Warning: hash does not match",
        ["Dismiss"],
        [c(f"POST {item}/dismiss-warnings")],
    )
    a.heading("Save slots")
    a.row("Slot 1", "v12 - checked in", [], [h("Tap to open the Save Slot Modal")])
    a.buttons(["+ New save slot"], [h("Opens the Save Slot Creation Modal")])
    b = page.screen("Scrolled: updates, DLC and sources", "Library")
    b.heading("Updates and DLC")
    b.row(
        "Update v1.1",
        "Cloud - ready",
        ["Edit", "Move", "Del"],
        [c(f"PUT {item}/identification"), c(f"DELETE {item}", "DLC / update deletion")],
    )
    b.row(
        "DLC pack 1",
        "Adding - uploading 70 %",
        [],
        [c("GET /games/{game_id}/additions", "DLC / update addition status")],
    )
    b.row("DLC pack 2", "Warning: hash does not match", ["Dismiss"])
    b.buttons(["+ Add update or DLC"], [h("Same call as + Add game file")])
    b.heading("Sources")
    b.input("Search sources", [c("GET /games/{game_id}/sources")])
    b.row(
        "Chrono Trigger (USA) Rev 1",
        "NES collection feed - 4 MB",
        ["Add"],
        [h("Add uses the same call as + Add game file")],
    )
    b.row("Chrono Trigger (EU)", "Uploaded catalog - 4 MB", ["Add"])
    d = page.screen("Scrolled: assets and captures", "Library")
    d.heading("Assets")
    d.chips(["Game", "Platform", "Manufacturer"], "Game")
    d.row(
        "boxart.png",
        None,
        ["Del"],
        [c("DELETE /games/{game_id}/assets/{asset_id}")],
        thumb=True,
    )
    d.row("logo.png", None, ["Del"], thumb=True)
    d.buttons(["Upload asset"], [c("POST /games/{game_id}/assets")])
    d.heading("Captures", [c("GET /games/{game_id}", "captures")])
    capture = "/games/{game_id}/captures/{capture_id}"
    d.row(
        "Screenshot",
        "Slot 1 - 20 Dec",
        ["View", "Edit", "Del"],
        [c(f"GET {capture}/download"), c(f"PATCH {capture}"), c(f"DELETE {capture}")],
        thumb=True,
    )
    d.row("Clip 0:30", "Slot 1 - 19 Dec", ["View", "Edit", "Del"], thumb=True)
    return page


def save_slot_modal() -> Page:
    page = Page("Save Slot Modal", "save-slot-modal")
    version = "/save-slots/{slot_id}/versions/{version_id}"
    a = page.screen("Sheet over the Game Details Page", "Library", sheet="Save slot")
    a.row(
        "Slot 1",
        "Chrono Trigger - not checked out",
        ["Rename", "Del"],
        [
            c("GET /save-slots/{slot_id}", "details"),
            c("PUT /save-slots/{slot_id}/name"),
            c("DELETE /save-slots/{slot_id}"),
        ],
    )
    a.heading("Versions", [c("GET /save-slots/{slot_id}", "versions and branches")])
    a.row(
        "v12 - current",
        "20 Dec - pinned",
        ["Pin", "Get", "Copy"],
        [
            c(f"PUT {version}/pin"),
            c(f"GET {version}/download"),
            c(f"POST {version}/copy"),
        ],
    )
    a.row(
        "v11",
        "18 Dec",
        ["Restore", "Pin", "Get"],
        [c("PUT /save-slots/{slot_id}/current-version")],
    )
    a.heading("Branches")
    a.row(
        "v10b - from v9",
        "17 Dec",
        ["Promote", "End"],
        [
            h("Promote uses the same call as Restore"),
            c("DELETE /save-slots/{slot_id}/branches/{version_id}"),
        ],
    )
    a.buttons(["Upload a save version"], [c("POST /save-slots/{slot_id}/versions")])
    return page


def save_slot_creation_modal() -> Page:
    page = Page("Save Slot Creation Modal", "save-slot-creation-modal")
    a = page.screen(
        "Sheet over the Game Details Page", "Library", sheet="New save slot"
    )
    a.field("Name", "Slot 2")
    a.text("Start from")
    a.chips(["Empty", "Save file"], "Save file")
    a.row("Choose a save file", "chrono.srm", ["Browse"])
    a.buttons(["Create"], [c("POST /games/{game_id}/save-slots")], primary="Create")
    return page


def arcade_management_page() -> Page:
    page = Page("Arcade Management Page", "arcade-management-page")
    a = page.screen("Arcades", "Arcades")
    a.heading("Arcades", [c("GET /arcades")])
    a.row(
        "Living-room PC",
        "Online - Linux x86_64",
        ["Del"],
        [c("DELETE /arcades/{arcade_id}")],
    )
    a.row("MacBook", "Offline - macOS arm64", ["Del"])
    a.buttons(["+ Add arcade"], [c("POST /arcades/enrollment-codes")])
    a.picture(70, "Code ABCD-1234 - valid 10 min")
    a.text("Type the code into the Arcade Agent on the new machine.")
    return page


def emulator_page() -> Page:
    page = Page("Emulator Page", "emulator-page")
    a = page.screen("Emulators", None)
    a.heading("Emulators", [c("GET /emulators")])
    a.row(
        "Dolphin",
        "GameCube, Wii",
        thumb=True,
        notes=[h("Tap to open the Emulator Details Page")],
    )
    a.row("mGBA", "Game Boy, GBA", thumb=True)
    a.row("Eden", "Switch", thumb=True)
    a.row("Cemu", "Wii U", thumb=True)
    return page


def emulator_details_page() -> Page:
    page = Page("Emulator Details Page", "emulator-details-page")
    emulator = "/emulators/{emulator_id}"
    a = page.screen("Top: releases and firmware", None)
    a.heading("Dolphin", [c(f"GET {emulator}", "details and releases")])
    a.text("GameCube, Wii")
    a.heading("Releases")
    a.row(
        "2412 - default",
        "linux x86_64, linux arm64",
        ["Del"],
        [c(f"DELETE {emulator}/releases/{{release_id}}")],
    )
    a.row("2409", "linux x86_64", ["Del"])
    a.buttons(["+ Add release"], [c(f"POST {emulator}/releases")])
    a.heading("Firmware", [c(f"GET {emulator}", "firmware")])
    a.row(
        "gc-ipl.bin",
        "Added",
        ["Del"],
        [c(f"DELETE {emulator}/firmware/{{firmware_id}}")],
    )
    a.row("wii-nand", "Required - missing", ["Add"], [c(f"POST {emulator}/firmware")])
    b = page.screen("Scrolled: configurations and controller mappings", None)
    configuration = f"{emulator}/configurations/{{configuration_id}}"
    mapping = f"{emulator}/controller-mappings/{{mapping_id}}"
    b.heading(
        "Emulator configurations", [c(f"GET {emulator}", "emulator configurations")]
    )
    b.row("Gamer default", "System default")
    b.row(
        "High resolution",
        "3x internal resolution",
        ["Edit", "Del"],
        [
            c(f"GET {configuration}"),
            c(f"PATCH {configuration}"),
            c(f"DELETE {configuration}"),
        ],
    )
    b.buttons(["+ New configuration"], [c(f"POST {emulator}/configurations")])
    b.heading("Controller mappings", [c(f"GET {emulator}", "controller mappings")])
    b.row(
        "Xbox pad",
        "GameCube",
        ["Edit", "Del"],
        [c(f"GET {mapping}"), c(f"PATCH {mapping}"), c(f"DELETE {mapping}")],
    )
    b.buttons(
        ["+ New mapping"],
        [c(f"POST {emulator}/controller-mappings"), c(f"GET {emulator}/controls")],
    )
    return page


def tools_page() -> Page:
    page = Page("Tools Page", "tools-page")
    a = page.screen("Tools", None)
    a.heading("Tools", [c("GET /tools")])
    a.row(
        "MangoHud",
        "FPS overlay",
        thumb=True,
        notes=[h("Tap to open the Tools Detail Page")],
    )
    a.row("Cheat engine", "Memory cheats", thumb=True)
    a.buttons(["+ New tool"], [c("POST /tools")])
    return page


def tools_detail_page() -> Page:
    page = Page("Tools Detail Page", "tools-detail-page")
    a = page.screen("Tool", None)
    a.heading("MangoHud", [c("GET /tools/{tool_id}")])
    a.field("Name", "MangoHud")
    a.field("Works with", "All emulators and runners")
    a.buttons(["Save"], [c("PATCH /tools/{tool_id}")], primary="Save")
    a.heading("Releases")
    a.row(
        "0.7.2 - default",
        "linux x86_64, linux arm64",
        ["Del"],
        [c("DELETE /tools/{tool_id}/releases/{release_id}")],
    )
    a.row("0.7.1", "linux x86_64", ["Del"])
    a.buttons(["+ Add release"], [c("POST /tools/{tool_id}/releases")])
    a.buttons(["Delete tool"], [c("DELETE /tools/{tool_id}")])
    return page


def session_builder_page() -> Page:
    page = Page("Session Builder Page", "session-builder-page")
    a = page.screen("Step 1: arcade and games", "Sessions")
    a.heading("Arcade", [c("GET /session-builder")])
    a.chips(["Living-room PC", "MacBook (offline)"], "Living-room PC")
    a.heading("Games")
    a.input("Search library", [c("GET /session-builder/games")])
    a.row("Chrono Trigger", "SNES - selected", ["Remove"], thumb=True)
    a.row("Super Metroid", "SNES", ["Add"], thumb=True)
    a.row("Zelda: A Link to the Past", "SNES", ["Add"], thumb=True)
    a.buttons(["Next"], primary="Next")
    b = page.screen("Step 2: choices for the selected games", "Sessions")
    b.field(
        "Save slot", "Slot 1 - v12", [c("GET /session-builder/choices", "saves slots")]
    )
    b.field(
        "Emulator",
        "bsnes 115",
        [c("GET /session-builder/choices", "emulators, arcades")],
    )
    b.row(
        "Missing firmware: none",
        None,
        [],
        [c("GET /session-builder/choices", "missing firmware")],
    )
    b.text("Tools")
    b.chips(["MangoHud", "Cheat engine"], "MangoHud")
    b.field("Emulator configuration", "Gamer default")
    b.field("Controller mapping", "Xbox pad")
    b.field("Hotkeys", "My hotkeys")
    b.field("Shader", "CRT Royale")
    b.buttons(
        ["Start session"], [c("POST /session-builder/start")], primary="Start session"
    )
    return page


def session_management_page() -> Page:
    page = Page("Session Management Page", "session-management-page")
    session = "/sessions/{session_id}"
    a = page.screen("Session list", "Sessions")
    a.heading("Sessions", [c("GET /sessions")])
    a.row(
        "Chrono Trigger",
        "Living-room PC - running",
        thumb=True,
        notes=[h("Tap to open the session on the next screen")],
    )
    a.row("Mario Kart 8", "MacBook - starting 60 %", thumb=True)
    a.row("Civilization V", "Living-room PC - ended", thumb=True)
    b = page.screen("One session", "Sessions")
    b.heading("Chrono Trigger", [c(f"GET {session}", "show session status")])
    b.row("Status: running", "Living-room PC", ["End"], [c(f"POST {session}/end")])
    b.row(
        "Connect with Punktfunk",
        "100.64.0.12 - PIN 4821",
        [],
        [c(f"GET {session}", "Punktfunk")],
    )
    b.row(
        "Controls, hotkeys, shader",
        "Change applied",
        ["Change"],
        [
            c(f"PUT {session}/configurations"),
            c(f"GET {session}", "configuration change"),
        ],
    )
    b.row(
        "Games, save slots, tools",
        "Adding Super Metroid 40 %",
        ["Add"],
        [c(f"POST {session}/additions"), c(f"GET {session}", "status of additions")],
    )
    b.row(
        "Actions",
        "save_state - done",
        ["Run"],
        [c(f"POST {session}/actions"), c(f"GET {session}", "status of actions")],
    )
    b.row(
        "Choose the executable",
        "game.exe or launcher.exe",
        ["Pick"],
        [c(f"PUT {session}/executable")],
    )
    b.row(
        "Save result",
        "Slot 1 - new version v13",
        [],
        [c(f"GET {session}", "save slot result")],
    )
    return page


def settings_account_page() -> Page:
    page = Page("Settings / Account Page", "settings-account-page")
    login = "/settings/providers/{provider_id}/login"
    profile = "/settings/hotkey-profiles/{profile_id}"
    a = page.screen("Settings", None)
    a.heading("Account", [c("unmapped")])
    a.row("neil@example.com", "Signed in", ["Sign out"])
    a.heading("Preferences", [c("GET /settings", "List settings")])
    a.field("Default storage provider", "Google Drive", [c("PATCH /settings")])
    a.field("Default debrid service", "Real-Debrid")
    a.heading("Providers", [c("GET /settings", "providers")])
    a.row(
        "Google Drive",
        "Connected",
        ["Logout"],
        [c("POST /settings/providers/{provider_id}/logout")],
    )
    a.row("Real-Debrid", "Not connected", ["Login"], [c(f"POST {login}")])
    a.row("Steam", "Waiting for approval - scan the QR code", [], [c(f"GET {login}")])
    a.text(
        "Returning from a provider's login page finishes the login.",
        [c(f"POST {login}/complete")],
    )
    b = page.screen("Scrolled: hotkey profiles", None)
    b.heading("Hotkey profiles", [c("GET /settings", "hotkey profiles")])
    b.row("Gamer default", "System default")
    b.row(
        "My hotkeys",
        "12 bindings",
        ["Edit", "Del"],
        [c(f"GET {profile}"), c(f"PATCH {profile}"), c(f"DELETE {profile}")],
    )
    b.buttons(
        ["+ New profile"],
        [c("POST /settings/hotkey-profiles"), c("GET /settings/hotkey-actions")],
    )
    return page


PAGES = [
    sources_page,
    game_search_page,
    game_library_page,
    game_details_page,
    save_slot_modal,
    save_slot_creation_modal,
    arcade_management_page,
    emulator_page,
    emulator_details_page,
    tools_page,
    tools_detail_page,
    session_builder_page,
    session_management_page,
    settings_account_page,
]

if __name__ == "__main__":
    check_only = "--check" in sys.argv
    pages = [build() for build in PAGES]
    undrawn = sorted({cap.page for cap in read_caps()} - {page.name for page in pages})
    if undrawn:
        raise SystemExit(f"the note has pages with no drawing: {undrawn}")
    results = [write(page, check_only) for page in pages]
    if not all(results):
        raise SystemExit(
            "Run python3 .excalidraw/generate_mobile_wireframes.py to regenerate the drawings."
        )
