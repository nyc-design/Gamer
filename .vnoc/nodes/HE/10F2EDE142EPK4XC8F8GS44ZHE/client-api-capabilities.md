---
node: 10F2EDE142EPK4XC8F8GS44ZHE
hint: services/backend/client_api
---
# client-api-capabilities

The pages are listed in the order a user meets them: the Login Page, then each bottom tab followed by the pages and modals reached from it. A page reached from a tab keeps the tab bar and has a back label at the top left, such as "< Library". A modal is a sheet that covers the page and the tab bar, and closes with X.

The web app has five bottom tabs. Library is the shelf of the user's games, and its Add game button opens the Game Search Page, which in turn opens the Sources Page. Configurations holds controller mappings, hotkeys and shaders. Play holds the sessions and the arcades, and both can open the Session Builder Page. Workshop holds the emulators and the tools. Settings holds the account, the preferences and the providers.

## Login Page

The page a signed-out user gets, with no tab bar. Gamer keeps no passwords: ZITADEL, the identity provider, shows the sign-in and the account creation forms on its own pages, and sends the user back to the web app. The first sign-in of an account creates the Gamer user.

Not decided yet (set aside on 2026-12-31): whether the sign-in and account creation forms stay on ZITADEL's pages or become forms of the web app, and whether anyone can create an account or only invited people. The wireframe shows ZITADEL's pages until that is decided.

Wireframe: [login-page.excalidraw](../../../../.excalidraw/mobile/login-page.excalidraw)

### Login Page Route
- CAP(Login Page, #Login Page: GET /auth/session, #User): Show whether a user is signed in when the web app opens, so a signed-out user gets the Login Page
- CAP(Login Page, #Login Page: GET /auth/login, #User): Start a sign-in at ZITADEL and send the browser to its sign-in page
- CAP(Login Page, #Login Page: GET /auth/login, #User): Start account creation at ZITADEL and send the browser to its registration page
- CAP(Login Page, #Login Page: GET /auth/callback, #User): Finish the sign-in when ZITADEL sends the user back, and open the Library tab
- CAP(Login Page, #Login Page: GET /auth/callback, #User, #UserSettings): Create the Gamer user with default settings the first time an account signs in
- CAP(Login Page, #Login Page: GET /auth/callback, #User): Show that a sign-in failed or was cancelled, with a way to try again

## Game Library Page

The Library tab. It shows only the games, as shelves of box art: one shelf per platform that scrolls sideways, while the page scrolls down through the shelves. A game stands on its shelf as its box, or as its cartridge or disc when it has no box art. Adding a game and managing sources start from its Add game button.

Wireframe: [game-library-page.excalidraw](../../../../.excalidraw/mobile/game-library-page.excalidraw)

### Game Library Page Route
- CAP(Game Library Page, #Game Library Page: GET /library, #LibraryItem): games lists + search through games api
- CAP(Game Library Page, #Game Library Page: DELETE /library/{game_id}, #LibraryItem): game deletions through games api

## Game Search Page (from Game Library Page)

The page opens from the Add game button of the Library tab. Its Sources button opens the Sources Page, where the user adds and changes the places games come from.

Wireframe: [game-search-page.excalidraw](../../../../.excalidraw/mobile/game-search-page.excalidraw)

### Game Search Page Route
- CAP(Game Search Page, #Game Search Page: GET /search, #Game): Game search through games api
- CAP(Game Search Page, #Game Search Page: GET /search, #Game, #LibraryItem): Mark each search result that is already in the library through games api

## Sources Page (from Game Search Page)

Wireframe: [sources-page.excalidraw](../../../../.excalidraw/mobile/sources-page.excalidraw)

### Sources Page Route
- CAP(Sources Page, #Sources Page: GET /sources, #Source): List game sources with their status through Games API
- CAP(Sources Page, #Sources Page: DELETE /sources/{source_id}, #Source): Delete a game source or catalog through Games API
- CAP(Sources Page, #Sources Page: POST /sources/{source_id}/refresh, #Source, #SourceEntry): Refresh a game source through Games API
- CAP(Sources Page, #Sources Page: PUT /sources/{source_id}/enabled, #Source): Disable / enable a game source through Games API

## Source Addition Modal (from Sources Page)

The modal adds a source. The Edit button of a source on the Sources Page opens the same modal with that source's values, to change them.

Wireframe: [source-addition-modal.excalidraw](../../../../.excalidraw/mobile/source-addition-modal.excalidraw)

### Sources Page Route
- CAP(Source Addition Modal, #Sources Page: POST /sources, #Source): Add a game source that is a feed in a supported format, by its address, through Games API
- CAP(Source Addition Modal, #Sources Page: POST /sources, #Source): Add a game source that is a catalog file in a supported format, by uploading the file, through Games API
- CAP(Source Addition Modal, #Sources Page: POST /sources, #Source): Show that a feed or uploaded file is in no supported format, with the list of supported formats, through Games API
- CAP(Source Addition Modal, #Sources Page: POST /sources, #Source): Add a game source that is a single link or a torrent, by its address, magnet link or torrent file, through Games API
- CAP(Source Addition Modal, #Sources Page: POST /sources, #Source, #SourceEntry): Show how many entries the new source has, and how many are matched, need review or are unresolved, through Games API
- CAP(Source Addition Modal, #Sources Page: PATCH /sources/{source_id}, #Source, #SourceEntry): Change the name, address or catalog file of a game source, and show the entry counts again when the address or file changed, through Games API

## Source Entry Search Modal (from Sources Page and Game Details Page)

Wireframe: [source-entry-search-modal.excalidraw](../../../../.excalidraw/mobile/source-entry-search-modal.excalidraw)

### Source Entry Search Modal Route
- CAP(Source Entry Search Modal, #Source Entry Search Modal: GET /source-entries, #SourceEntry, #Source): Search the entries of all game sources and catalogs through Games API
- CAP(Source Entry Search Modal, #Source Entry Search Modal: GET /source-entries, #SourceEntry, #Source): Search the entries of one game source, when the modal is opened from that source, through Games API
- CAP(Source Entry Search Modal, #Source Entry Search Modal: GET /source-entries, #SourceEntry): Filter entries by match status, such as needs review or unresolved, through Games API
- CAP(Source Entry Search Modal, #Source Entry Search Modal: GET /source-entries/game-options, #Game): Show live game search results while the user types the game an entry belongs to, through Games API
- CAP(Source Entry Search Modal, #Source Entry Search Modal: PUT /source-entries/{entry_id}/match, #SourceEntry): Correct the game or content type matched to a source entry through Games API
- CAP(Source Entry Search Modal, #Source Entry Search Modal: PUT /source-entries/{entry_id}/match, #SourceEntry): Confirm that a match that needs review is right, without opening the correction sheet, through Games API
- CAP(Source Entry Search Modal, #Source Entry Search Modal: PUT /source-entries/{entry_id}/match, #SourceEntry): Match an entry to the game the modal was opened from in one tap, through Games API

## Game Details Page

Wireframe: [game-details-page.excalidraw](../../../../.excalidraw/mobile/game-details-page.excalidraw)

### Game Details Page Route
- CAP(Game Details Page, #Game Details Page: GET /games/{game_id}, #Game, #LibraryItem, #GameRelease, #GameDlc, #SourceEntry, #SaveSlot): game details, releases, DLC, sources, saves, and statuses through games api + storage api + saves api
- CAP(Game Details Page, #Game Details Page: GET /games/{game_id}, #Asset): Show game / platform / manufacturer assets through games api
- CAP(Game Details Page, #Game Details Page: GET /games/{game_id}, #Capture): Show captures for a game / save slot through saves api
- CAP(Game Details Page, #Game Details Page: POST /games/releases, #LibraryItem, #GameRelease, #GameFile): Add a release of a game through ROM upload, torrent magnet, http link or a source entry through games api
- CAP(Game Details Page, #Game Details Page: POST /games/releases, #GameRelease, #GameFile): Add an update to a release, which creates a new release and keeps the old one, through games api
- CAP(Game Details Page, #Game Details Page: POST /games/releases, #GameRelease, #GameFile): Replace a release of a game through games api
- CAP(Game Details Page, #Game Details Page: GET /games/{game_id}/additions, #GameRelease, #GameDlc, #GameFile): release and DLC addition status through games api
- CAP(Game Details Page, #Game Details Page: GET /games/files/{file_id}/resolve, #GameFile): Download a file of a release or a DLC through games api
- CAP(Game Details Page, #Game Details Page: PUT /games/{game_id}/preferred-release, #LibraryItem): Choose the release that Play launches, or clear the choice so the most recently added release launches, through games api
- CAP(Game Details Page, #Game Details Page: PUT /games/releases/{release_id}/identification, #GameRelease): Correct the identification of a release through games api
- CAP(Game Details Page, #Game Details Page: PUT /games/releases/{release_id}/executable-path, #GameRelease, #GameFile): Choose the file of a PC release that Play starts, from the files of the release, when Gamer found none or found the wrong one, through games api
- CAP(Game Details Page, #Game Details Page: POST /games/releases/{release_id}/move, #GameRelease, #GameFile): Move storage location of a release through games api
- CAP(Game Details Page, #Game Details Page: POST /games/releases/{release_id}/dismiss-warnings, #GameRelease): Dismiss identification warnings of a release through games api
- CAP(Game Details Page, #Game Details Page: DELETE /games/releases/{release_id}, #GameRelease, #GameFile): release deletion through games api
- CAP(Game Details Page, #Game Details Page: POST /games/dlc, #GameDlc, #GameFile): DLC addition through ROM upload, torrent magnet, http link or a source entry through games api
- CAP(Game Details Page, #Game Details Page: PUT /games/dlc/{dlc_id}/identification, #GameDlc): Correct the identification of a DLC through games api
- CAP(Game Details Page, #Game Details Page: POST /games/dlc/{dlc_id}/move, #GameDlc, #GameFile): Move storage location of a DLC through games api
- CAP(Game Details Page, #Game Details Page: POST /games/dlc/{dlc_id}/dismiss-warnings, #GameDlc): Dismiss identification warnings of a DLC through games api
- CAP(Game Details Page, #Game Details Page: DELETE /games/dlc/{dlc_id}, #GameDlc, #GameFile): DLC deletion through games api
- CAP(Game Details Page, #Game Details Page: GET /games/{game_id}, #SourceEntry): List the source entries matched to the game, with their content type, through games API
- CAP(Game Details Page, #Game Details Page: POST /games/assets, #Asset): Upload game / platform / manufacturer assets through games api
- CAP(Game Details Page, #Game Details Page: DELETE /games/assets/{asset_id}, #Asset): Delete game / platform / manufacturer assets through games api
- CAP(Game Details Page, #Game Details Page: GET /games/captures/{capture_id}/resolve, #Capture): Download / view capture for a game / save slot through saves api
- CAP(Game Details Page, #Game Details Page: PATCH /games/captures/{capture_id}, #Capture): Rename a capture or change its caption through saves api
- CAP(Game Details Page, #Game Details Page: DELETE /games/captures/{capture_id}, #Capture): Delete capture for a game / save slot through saves api

## Save Slot Modal (from Game Details Page)

Wireframe: [save-slot-modal.excalidraw](../../../../.excalidraw/mobile/save-slot-modal.excalidraw)

### Save Slot Modal Route
- CAP(Save Slot Modal, #Save Slot Modal: GET /save-slots/{slot_id}, #SaveSlot, #SaveVersion): Show save slot details, with the branch the slot is pinned to, the latest version of that branch, and whether the slot is checked out, which turns off uploading, pinning, going back, ending a branch and deleting, through saves api
- CAP(Save Slot Modal, #Save Slot Modal: GET /save-slots/{slot_id}, #SaveVersion): List the other branches of the slot, each with the version it split off after and its latest version, through saves api
- CAP(Save Slot Modal, #Save Slot Modal: GET /save-slots/{slot_id}, #SaveVersion): List the save versions of a branch when the user expands them through saves api
- CAP(Save Slot Modal, #Save Slot Modal: PUT /save-slots/{slot_id}/name, #SaveSlot): Rename a save slot through saves api
- CAP(Save Slot Modal, #Save Slot Modal: DELETE /save-slots/{slot_id}, #SaveSlot, #SaveVersion): Delete a save slot through saves api
- CAP(Save Slot Modal, #Save Slot Modal: PUT /save-slots/{slot_id}/branch, #SaveSlot, #SaveVersion): Pin the slot to another branch through saves api
- CAP(Save Slot Modal, #Save Slot Modal: POST /save-slots/versions/{version_id}/restore, #SaveSlot, #SaveVersion): Restore an older version, which makes a copy of it as the first version of a new branch and pins the slot to that branch, so the branch it came from keeps every version, through saves api
- CAP(Save Slot Modal, #Save Slot Modal: DELETE /save-slots/branches/{branch_id}, #SaveVersion): End a branch, which hides it, through saves api
- CAP(Save Slot Modal, #Save Slot Modal: PUT /save-slots/versions/{version_id}/keep, #SaveVersion): Keep a save version, so automatic pruning skips it, or stop keeping it, through saves api
- CAP(Save Slot Modal, #Save Slot Modal: GET /save-slots/versions/{version_id}/export, #SaveVersion): Download a save version in a chosen format through saves api
- CAP(Save Slot Modal, #Save Slot Modal: POST /save-slots/branches/{branch_id}/copy, #SaveSlot, #SaveVersion): Create a save slot from the latest version of a branch through saves api
- CAP(Save Slot Modal, #Save Slot Modal: POST /save-slots/{slot_id}/saves, #SaveVersion): Upload a save to the slot, which becomes the next version of the branch the slot is pinned to, through saves api

## Save Slot Creation Modal (from Game Details Page)

Wireframe: [save-slot-creation-modal.excalidraw](../../../../.excalidraw/mobile/save-slot-creation-modal.excalidraw)

### Game Details Page Route
- CAP(Save Slot Creation Modal, #Game Details Page: POST /games/save-slots, #SaveSlot): Create an empty save slot through saves api
- CAP(Save Slot Creation Modal, #Game Details Page: POST /games/save-slots, #SaveSlot, #SaveVersion): Create a save slot from uploaded save version, which becomes the first version of the branch the slot is pinned to, through saves api

## Configurations Page

The page holds the configurations the user reuses across sessions, in three tabs: Controller mappings, Hotkeys and Shaders. It is the Configurations tab. Emulator configurations stay on the Emulator Details Page, because their settings belong to one emulator.

Gamer ships a list of shaders that were tested on the arcade image. A shader preset is one of those shaders with the user's own parameter values, such as scanline strength. A session uses a shipped shader as it is, a shader preset, or no shader.

Wireframe: [configurations-page.excalidraw](../../../../.excalidraw/mobile/configurations-page.excalidraw)

### Configurations Page Route
- CAP(Configurations Page, #Configurations Page: GET /hotkey-profiles, #HotkeyProfile): List hotkey profiles, each with its device, its number of bindings and whether it is the default, through arcade api
- CAP(Configurations Page, #Configurations Page: POST /hotkey-profiles, #HotkeyProfile): Create a hotkey profile for a controller or a keyboard, which starts with Gamer's default bindings, through arcade api
- CAP(Configurations Page, #Configurations Page: PUT /hotkey-profiles/{profile_id}/default, #UserSettings): Make a hotkey profile the default for new sessions
- CAP(Configurations Page, #Configurations Page: GET /shaders, #Shader): List the shaders Gamer ships, each with a short description, through arcade api
- CAP(Configurations Page, #Configurations Page: GET /shaders, #ShaderPreset): List the user's shader presets, each with the shader it is based on, through arcade api
- CAP(Configurations Page, #Configurations Page: DELETE /shaders/presets/{preset_id}, #ShaderPreset): Delete a shader preset through arcade api
- CAP(Configurations Page, #Configurations Page: GET /controller-mappings, #ControllerMapping, #Emulator): List the controller mappings of every emulator, each with its emulator and platform, through arcade api
- CAP(Configurations Page, #Configurations Page: DELETE /controller-mappings/{mapping_id}, #ControllerMapping): Delete a controller mapping through arcade api

## Controller Mapping Modal (from Configurations Page)

Wireframe: [controller-mapping-modal.excalidraw](../../../../.excalidraw/mobile/controller-mapping-modal.excalidraw)

### Configurations Page Route
- CAP(Controller Mapping Modal, #Configurations Page: GET /controller-mappings/{mapping_id}, #ControllerMapping): Show controller mapping details through arcade api
- CAP(Controller Mapping Modal, #Configurations Page: GET /controller-mappings/emulators, #Emulator): List the emulators and their platforms a mapping can be made for through arcade api
- CAP(Controller Mapping Modal, #Configurations Page: GET /controller-mappings/emulators/{emulator_id}/controls, #ControllerMapping): List the controls of the chosen emulator and platform through arcade api
- CAP(Controller Mapping Modal, #Configurations Page: POST /controller-mappings, #ControllerMapping): Create a controller mapping for one emulator and platform through arcade api
- CAP(Controller Mapping Modal, #Configurations Page: PATCH /controller-mappings/{mapping_id}, #ControllerMapping): Modify controller mapping through arcade api

## Hotkey Profile Modal (from Configurations Page)

A profile binds a combination of controller buttons or keys to an action. Its bindings are in three groups: Gamer's own actions, the common emulator actions that are bound by name for every emulator, and the actions of one emulator or one tool. A session uses the bindings whose action its emulator or tools offer, and the rest do nothing in that session.

Wireframe: [hotkey-profile-modal.excalidraw](../../../../.excalidraw/mobile/hotkey-profile-modal.excalidraw)

### Configurations Page Route
- CAP(Hotkey Profile Modal, #Configurations Page: GET /hotkey-profiles/{profile_id}, #HotkeyProfile): Show a hotkey profile with its bindings in three groups: Gamer actions, common emulator actions, and actions of one emulator or tool, through arcade api
- CAP(Hotkey Profile Modal, #Configurations Page: GET /hotkey-profiles/{profile_id}, #HotkeyProfile, #Emulator): Show how many emulators support each bound common action through arcade api
- CAP(Hotkey Profile Modal, #Configurations Page: PATCH /hotkey-profiles/{profile_id}, #HotkeyProfile): Rename a hotkey profile through arcade api
- CAP(Hotkey Profile Modal, #Configurations Page: DELETE /hotkey-profiles/{profile_id}, #HotkeyProfile): Delete a hotkey profile through arcade api
- CAP(Hotkey Profile Modal, #Configurations Page: DELETE /hotkey-profiles/bindings/{binding_id}, #HotkeyProfile): Remove a binding from a hotkey profile through arcade api

## Hotkey Binding Modal (from Hotkey Profile Modal)

Wireframe: [hotkey-binding-modal.excalidraw](../../../../.excalidraw/mobile/hotkey-binding-modal.excalidraw)

### Configurations Page Route
- CAP(Hotkey Binding Modal, #Configurations Page: GET /hotkey-actions, #Emulator, #Tool): List the actions a binding can use: Gamer's, the common emulator actions, and the specific actions of each emulator and tool, through arcade api
- CAP(Hotkey Binding Modal, #Configurations Page: GET /hotkey-actions, #Emulator): Show which emulators support a common emulator action through arcade api
- CAP(Hotkey Binding Modal, #Configurations Page: POST /hotkey-profiles/bindings, #HotkeyProfile): Bind a combination of controller buttons, or of a key with modifiers, to an action through arcade api
- CAP(Hotkey Binding Modal, #Configurations Page: POST /hotkey-profiles/bindings, #HotkeyProfile): Reject a combination that another binding of the profile uses, and name that binding, through arcade api
- CAP(Hotkey Binding Modal, #Configurations Page: PATCH /hotkey-profiles/bindings/{binding_id}, #HotkeyProfile): Change the combination or the action of a binding through arcade api

## Shader Preset Modal (from Configurations Page)

Wireframe: [shader-preset-modal.excalidraw](../../../../.excalidraw/mobile/shader-preset-modal.excalidraw)

### Configurations Page Route
- CAP(Shader Preset Modal, #Configurations Page: GET /shaders/{shader_id}, #Shader): Show the parameters of a shipped shader, each with its range, step and default, through arcade api
- CAP(Shader Preset Modal, #Configurations Page: POST /shaders/presets, #ShaderPreset): Create a shader preset from a shipped shader, with a name and the parameter values the user changed, through arcade api
- CAP(Shader Preset Modal, #Configurations Page: GET /shaders/presets/{preset_id}, #ShaderPreset): Show a shader preset with its parameter values through arcade api
- CAP(Shader Preset Modal, #Configurations Page: PATCH /shaders/presets/{preset_id}, #ShaderPreset): Rename a shader preset or change its parameter values through arcade api

## Play Page

The Play tab, with a Sessions tab first and an Arcades tab second. Both have a button that opens the Session Builder Page: from the Sessions tab with no arcade chosen, and from an arcade with that arcade chosen.

Wireframe: [play-page.excalidraw](../../../../.excalidraw/mobile/play-page.excalidraw)

### Play Page Route
- CAP(Play Page, #Play Page: GET /sessions, #Session): List the active sessions, each with its game, arcade and status, through Arcade API
- CAP(Play Page, #Play Page: GET /sessions, #Session): List past sessions when the user expands them through Arcade API
- CAP(Play Page, #Play Page: GET /arcades, #Arcade): Show list of arcades with online status through Arcade API
- CAP(Play Page, #Play Page: GET /arcades, #Arcade, #Session): Show the active sessions of each arcade when the user expands it through Arcade API
- CAP(Play Page, #Play Page: POST /arcades/enrollment-codes, #EnrollmentCode): request arcade enrollment code from Arcade API
- CAP(Play Page, #Play Page: DELETE /arcades/{arcade_id}, #Arcade): delete an arcade through the Arcade API

## Session Builder Page (from Play Page and Game Details Page)

The page opens from the Sessions tab of the Play Page with nothing chosen, from an arcade on the Arcades tab with that arcade chosen, and from the Play button of the Game Details Page with that game chosen.

Wireframe: [session-builder-page.excalidraw](../../../../.excalidraw/mobile/session-builder-page.excalidraw)

### Session Builder Page Route
- CAP(Session Builder Page, #Session Builder Page: GET /session-builder, #Arcade): Show list of available arcades through arcade api
- CAP(Session Builder Page, #Session Builder Page: GET /session-builder/games, #LibraryItem): Search the library as the user types, to add a game to the session, through games api
- CAP(Session Builder Page, #Session Builder Page: GET /session-builder/choices, #LibraryItem, #GameRelease): List the releases of each added game that are ready, to choose one per game, with the preferred release chosen first, or the most recently added release when the game has no preferred one, through games api
- CAP(Session Builder Page, #Session Builder Page: GET /session-builder/choices, #SaveSlot): List the save slots of each added game, to choose one or none per game, through saves api
- CAP(Session Builder Page, #Session Builder Page: GET /session-builder/choices, #Emulator, #Arcade, #Tool, #EmulatorConfiguration, #ControllerMapping, #HotkeyProfile, #ShaderPreset): emulators, arcades, tools, and configurations through arcade api
- CAP(Session Builder Page, #Session Builder Page: GET /session-builder/choices, #Shader, #ShaderPreset): List the shipped shaders and the user's shader presets, to choose one or no shader, through arcade api
- CAP(Session Builder Page, #Session Builder Page: GET /session-builder/choices, #FirmwareFile): Show missing firmware for the selected emulator through arcade api
- CAP(Session Builder Page, #Session Builder Page: GET /session-builder/choices, #Tool): Show the options of each selected tool, with their defaults, through arcade api
- CAP(Session Builder Page, #Session Builder Page: GET /session-builder/choices, #HotkeyProfile, #Emulator, #Tool): Show how many bindings of the chosen hotkey profile work with the chosen emulator and tools through arcade api
- CAP(Session Builder Page, #Session Builder Page: GET /session-builder/choices, #EmulatorConfiguration, #Emulator): Warn about each setting of the chosen emulator configuration that the chosen emulator release does not have, through arcade api
- CAP(Session Builder Page, #Session Builder Page: POST /session-builder/start, #Session): session start through arcade api
- CAP(Session Builder Page, #Session Builder Page: POST /session-builder/start, #Session): Mark one added game as the launch game, which is the game the emulator starts, through arcade api
- CAP(Session Builder Page, #Session Builder Page: POST /session-builder/start, #Session, #GameRelease): Start each game with the release chosen for it through arcade api
- CAP(Session Builder Page, #Session Builder Page: POST /session-builder/start, #Session, #SaveSlot): Require a save slot, existing or new, for the launch game only through arcade api

## Session Management Page (from Play Page)

The page of one session, with two tabs. The Overview tab has a status card and four summary boxes: the games, the saves, the emulator and tools, and the configurations. Each box has its own button to add to or change that part of the running session: the three add buttons open the Session Addition Modal, and Change opens the Session Configuration Modal. The emulator or runner of a session cannot be changed, because another emulator is another session. The Actions tab lays the session's actions out as tiles, grouped by Gamer, the emulator and each tool.

Wireframe: [session-management-page.excalidraw](../../../../.excalidraw/mobile/session-management-page.excalidraw)

### Session Management Page Route
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session): show session status through Arcade API
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session, #LibraryItem): Show the games of the session, with the launch game marked, through Arcade API
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session, #SaveSlot, #SaveVersion): Show the save slot of each game in the session and its latest version through Arcade API + Saves API
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session, #Emulator, #Tool): Show the emulator, its release and the tools of the session, with the option values of each tool, through Arcade API
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session, #EmulatorConfiguration, #ControllerMapping, #HotkeyProfile, #ShaderPreset): Show the emulator configuration, controller mapping, hotkey profile and shader of the session through Arcade API
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session, #Command): Show status of configuration change through Arcade API
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session, #Command): Show status of additions to session through Arcade API
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session, #Emulator, #Tool): List the actions the session's emulator and tools offer, with the parameters of each, through Arcade API
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session, #Command): Show status of actions through Arcade API
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session, #HotkeyProfile): List the bindings of the session's hotkey profile that work in this session through Arcade API
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session, #Command): Show the error and the end of the log when a command such as launch fails through Arcade API
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session): show Punktfunk connection details through Arcade API
- CAP(Session Management Page, #Session Management Page: GET /sessions/{session_id}, #Session, #SaveVersion): show save slot result, which is the new version and its branch, through Arcade API
- CAP(Session Management Page, #Session Management Page: POST /sessions/{session_id}/actions, #Session, #Command): Initiate action through Arcade API
- CAP(Session Management Page, #Session Management Page: POST /sessions/{session_id}/stop, #Session): end session through Arcade API

## Session Addition Modal (from Session Management Page)

One sheet with three forms, opened by + Add game, + Add save or + Add tool of a running session. A game added during a session is never the launch game: its files are placed for the emulator that is already running.

Wireframe: [session-addition-modal.excalidraw](../../../../.excalidraw/mobile/session-addition-modal.excalidraw)

### Session Management Page Route
- CAP(Session Addition Modal, #Session Management Page: GET /sessions/{session_id}/games, #LibraryItem): Search the library as the user types, for a game to add to the running session, through games api
- CAP(Session Addition Modal, #Session Management Page: GET /sessions/{session_id}/choices, #LibraryItem, #GameRelease): List the releases of the chosen game that are ready, to choose one, with the preferred release chosen first, or the most recently added release when the game has no preferred one, through games api
- CAP(Session Addition Modal, #Session Management Page: GET /sessions/{session_id}/choices, #SaveSlot): List the save slots of a game of the session, to choose one, a new one or none, through saves api
- CAP(Session Addition Modal, #Session Management Page: GET /sessions/{session_id}/choices, #Tool): List the tools that work with the session's emulator, with the options of each, through arcade api
- CAP(Session Addition Modal, #Session Management Page: PATCH /sessions/{session_id}, #Session, #LibraryItem, #GameRelease, #SaveSlot): Add a game to the running session, with the release chosen for it and a save slot or none, through Arcade API
- CAP(Session Addition Modal, #Session Management Page: PATCH /sessions/{session_id}, #Session, #SaveSlot): Give a save slot to a game of the session that has none through Arcade API
- CAP(Session Addition Modal, #Session Management Page: PATCH /sessions/{session_id}, #Session, #Tool): Add a tool to the running session, with its option values, through Arcade API

## Session Configuration Modal (from Session Management Page)

The sheet behind the Change button of a running session.

Wireframe: [session-configuration-modal.excalidraw](../../../../.excalidraw/mobile/session-configuration-modal.excalidraw)

### Session Management Page Route
- CAP(Session Configuration Modal, #Session Management Page: GET /sessions/{session_id}/choices, #ControllerMapping, #HotkeyProfile, #ShaderPreset): List the controller mappings, hotkey profiles and shaders the session can switch to through arcade api
- CAP(Session Configuration Modal, #Session Management Page: GET /sessions/{session_id}/choices, #HotkeyProfile, #Emulator, #Tool): Show how many bindings of each hotkey profile work in this session through arcade api
- CAP(Session Configuration Modal, #Session Management Page: PATCH /sessions/{session_id}, #Session, #ControllerMapping, #HotkeyProfile, #ShaderPreset): Change controls, hotkeys, or shaders during session through Arcade API

## Workshop Page

The Workshop tab, with an Emulators tab and a Tools tab.

Wireframe: [workshop-page.excalidraw](../../../../.excalidraw/mobile/workshop-page.excalidraw)

### Emulator Pages Route
- CAP(Workshop Page, #Emulator Pages: GET /emulators, #Emulator): List the emulators Gamer ships a definition for, with whether each has a release, through arcade api
- CAP(Workshop Page, #Emulator Pages: GET /emulators, #Emulator): List the runners that start PC games, such as Proton and Steam, which are emulators of the kind runner, through arcade api
### Tools Pages Route
- CAP(Workshop Page, #Tools Pages: GET /tools, #Tool): List available tools through arcade api
- CAP(Workshop Page, #Tools Pages: GET /tools, #Tool): Mark which tools Gamer ships and which the user created through arcade api
- CAP(Workshop Page, #Tools Pages: POST /tools, #Tool): Create new tool through arcade api

## Emulator Details Page (from Workshop Page)

Wireframe: [emulator-details-page.excalidraw](../../../../.excalidraw/mobile/emulator-details-page.excalidraw)

### Emulator Pages Route
- CAP(Emulator Details Page, #Emulator Pages: GET /emulators/{emulator_id}, #Emulator): Show emulator details and releases through arcade api
- CAP(Emulator Details Page, #Emulator Pages: GET /emulators/{emulator_id}, #Emulator): Show the platforms the emulator runs, with the core and whether the emulator is the default for each, through arcade api
- CAP(Emulator Details Page, #Emulator Pages: GET /emulators/{emulator_id}, #Emulator): List the actions the emulator offers during play, such as save state, with the platforms each is limited to, through arcade api
- CAP(Emulator Details Page, #Emulator Pages: GET /emulators/{emulator_id}, #Emulator): Mark which actions Gamer ships and which the user added through arcade api
- CAP(Emulator Details Page, #Emulator Pages: GET /emulators/{emulator_id}, #Emulator): Mark which shipped actions are common actions, which a hotkey profile binds once for every emulator, through arcade api
- CAP(Emulator Details Page, #Emulator Pages: DELETE /emulators/actions/{action_id}, #Emulator): Delete an action the user added to an emulator through arcade api
- CAP(Emulator Details Page, #Emulator Pages: PATCH /emulators/{emulator_id}, #Emulator): Set the default release of the emulator through arcade api
- CAP(Emulator Details Page, #Emulator Pages: PUT /emulators/platforms/{platform}/default, #Emulator): Make the emulator the default for a platform through arcade api
- CAP(Emulator Details Page, #Emulator Pages: GET /emulators/{emulator_id}, #FirmwareFile): List required and added firmware files through arcade api
- CAP(Emulator Details Page, #Emulator Pages: GET /emulators/{emulator_id}, #EmulatorConfiguration): List emulator configurations through arcade api
- CAP(Emulator Details Page, #Emulator Pages: DELETE /emulators/releases/{release_id}, #Emulator): Delete emulator release through arcade api
- CAP(Emulator Details Page, #Emulator Pages: POST /emulators/firmware, #FirmwareFile): Add firmware file through arcade api
- CAP(Emulator Details Page, #Emulator Pages: DELETE /emulators/firmware/{firmware_id}, #FirmwareFile): Delete firmware file through arcade api
- CAP(Emulator Details Page, #Emulator Pages: DELETE /emulators/configurations/{configuration_id}, #EmulatorConfiguration): delete emulator configuration through arcade api

## Emulator Release Modal (from Emulator Details Page)

Wireframe: [emulator-release-modal.excalidraw](../../../../.excalidraw/mobile/emulator-release-modal.excalidraw)

### Emulator Pages Route
- CAP(Emulator Release Modal, #Emulator Pages: GET /emulators/releases/{release_id}, #Emulator): Show a release with its packages for each operating system and CPU through arcade api
- CAP(Emulator Release Modal, #Emulator Pages: GET /emulators/releases/{release_id}, #Emulator): Show the launch command Gamer runs for a release, read-only, through arcade api
- CAP(Emulator Release Modal, #Emulator Pages: POST /emulators/releases, #Emulator): Add a release, which takes its launch command and action triggers from Gamer's definition, through arcade api
- CAP(Emulator Release Modal, #Emulator Pages: POST /emulators/packages, #Emulator): Add a package for one operating system and CPU, with its executable path and whether it is unpacked, through arcade api
- CAP(Emulator Release Modal, #Emulator Pages: DELETE /emulators/packages/{package_id}, #Emulator): Remove a package from a release through arcade api

## Emulator Configuration Modal (from Emulator Details Page)

Wireframe: [emulator-configuration-modal.excalidraw](../../../../.excalidraw/mobile/emulator-configuration-modal.excalidraw)

### Emulator Pages Route
- CAP(Emulator Configuration Modal, #Emulator Pages: GET /emulators/configurations/{configuration_id}, #EmulatorConfiguration): Show emulator configuration details through arcade api
- CAP(Emulator Configuration Modal, #Emulator Pages: GET /emulators/{emulator_id}/configuration-settings, #Emulator): List the fixed set of settings the emulator's definition offers, with the allowed values and default of each, through arcade api
- CAP(Emulator Configuration Modal, #Emulator Pages: POST /emulators/configurations, #EmulatorConfiguration): Create emulator configuration through arcade api
- CAP(Emulator Configuration Modal, #Emulator Pages: PATCH /emulators/configurations/{configuration_id}, #EmulatorConfiguration): Modify emulator configuration through arcade api

## Tool Details Page (from Workshop Page)

Wireframe: [tool-details-page.excalidraw](../../../../.excalidraw/mobile/tool-details-page.excalidraw)

### Tools Pages Route
- CAP(Tool Details Page, #Tools Pages: GET /tools/{tool_id}, #Tool): Show tool details and releases through arcade api
- CAP(Tool Details Page, #Tools Pages: GET /tools/{tool_id}, #Tool): Show a tool Gamer ships as read-only, because only a tool the user created can be changed, through arcade api
- CAP(Tool Details Page, #Tools Pages: DELETE /tools/releases/{release_id}, #Tool): Delete tool release through arcade api
- CAP(Tool Details Page, #Tools Pages: PATCH /tools/{tool_id}, #Tool): Modify tool settings through arcade api
- CAP(Tool Details Page, #Tools Pages: PATCH /tools/{tool_id}, #Tool): Set when the tool runs: before launch, around the emulator, alongside it, or loaded by the emulator, through arcade api
- CAP(Tool Details Page, #Tools Pages: PATCH /tools/{tool_id}, #Tool): Set the operating systems, platforms, emulators and runners the tool works with through arcade api
- CAP(Tool Details Page, #Tools Pages: GET /tools/{tool_id}, #Tool): List the options of the tool, which are the values the user chooses for the tool in the Session Builder, through arcade api
- CAP(Tool Details Page, #Tools Pages: GET /tools/{tool_id}, #Tool): Warn about an option that no release's launch command uses through arcade api
- CAP(Tool Details Page, #Tools Pages: DELETE /tools/options/{option_id}, #Tool): Delete an option of a tool the user created through arcade api
- CAP(Tool Details Page, #Tools Pages: GET /tools/{tool_id}, #Tool): List the actions of the tool, each as a key press or a command, through arcade api
- CAP(Tool Details Page, #Tools Pages: DELETE /tools/actions/{action_id}, #Tool): Delete an action of a tool the user created through arcade api
- CAP(Tool Details Page, #Tools Pages: PATCH /tools/{tool_id}, #Tool): Set the default release of the tool through arcade api
- CAP(Tool Details Page, #Tools Pages: DELETE /tools/{tool_id}, #Tool): Delete tool through arcade api

## Tool Release Modal (from Tool Details Page)

Wireframe: [tool-release-modal.excalidraw](../../../../.excalidraw/mobile/tool-release-modal.excalidraw)

### Tools Pages Route
- CAP(Tool Release Modal, #Tools Pages: GET /tools/releases/{release_id}, #Tool): Show a release with its packages for each operating system and CPU through arcade api
- CAP(Tool Release Modal, #Tools Pages: GET /tools/releases/{release_id}, #Tool): Show the launch command of a release and the placeholders it can use through arcade api
- CAP(Tool Release Modal, #Tools Pages: GET /tools/releases/{release_id}, #Tool): List the tool's options as placeholders for the launch command through arcade api
- CAP(Tool Release Modal, #Tools Pages: POST /tools/releases, #Tool): Add a release, which for a shipped tool takes its launch command and file placements from Gamer's definition, through arcade api
- CAP(Tool Release Modal, #Tools Pages: POST /tools/packages, #Tool): Add a package for one operating system and CPU, with its executable path and whether it is unpacked, through arcade api
- CAP(Tool Release Modal, #Tools Pages: DELETE /tools/packages/{package_id}, #Tool): Remove a package from a release through arcade api
- CAP(Tool Release Modal, #Tools Pages: PATCH /tools/releases/{release_id}, #Tool): Set the launch arguments and environment variables of a release of a tool the user created, for every package or for one, through arcade api
- CAP(Tool Release Modal, #Tools Pages: PATCH /tools/releases/{release_id}, #Tool): Set the files a release of a tool the user created places inside the emulator's folders, for a tool the emulator loads, through arcade api

## Option Modal (from Tool Details Page)

Wireframe: [option-modal.excalidraw](../../../../.excalidraw/mobile/option-modal.excalidraw)

### Tools Pages Route
- CAP(Option Modal, #Tools Pages: POST /tools/options, #Tool): Add an option to a tool the user created: a name, a type of on/off, number, text or choice, the choices and a default, through arcade api
- CAP(Option Modal, #Tools Pages: PATCH /tools/options/{option_id}, #Tool): Modify an option of a tool the user created through arcade api

## Action Modal (from Emulator Details Page and Tool Details Page)

Wireframe: [action-modal.excalidraw](../../../../.excalidraw/mobile/action-modal.excalidraw)

### Emulator Pages Route
- CAP(Action Modal, #Emulator Pages: POST /emulators/actions, #Emulator): Add an action to an emulator, next to the actions Gamer ships, as a key press with modifiers or a command, through arcade api
- CAP(Action Modal, #Emulator Pages: POST /emulators/actions, #Emulator): Reject an action whose name one of Gamer's actions uses, or whose key one of Gamer's action triggers uses, through arcade api
- CAP(Action Modal, #Emulator Pages: PATCH /emulators/actions/{action_id}, #Emulator): Modify an action the user added to an emulator through arcade api

### Tools Pages Route
- CAP(Action Modal, #Tools Pages: POST /tools/actions, #Tool): Add an action to a tool the user created, as a key press with modifiers or a command with parameters, through arcade api
- CAP(Action Modal, #Tools Pages: POST /tools/actions, #Tool): Choose the window a tool's key press goes to, the emulator's or the tool's own, through arcade api
- CAP(Action Modal, #Tools Pages: POST /tools/actions, #Tool): Reject an action whose name the tool already uses through arcade api
- CAP(Action Modal, #Tools Pages: PATCH /tools/actions/{action_id}, #Tool): Modify an action of a tool the user created through arcade api

## Settings Page

The Settings tab.

Wireframe: [settings-page.excalidraw](../../../../.excalidraw/mobile/settings-page.excalidraw)

### Settings Page Route
- CAP(Settings Page, #Settings Page: GET /settings, #UserSettings): List settings for user
- CAP(Settings Page, #Settings Page: GET /settings, #Connection): Show list of connected / not connected providers through Credentials API
- CAP(Settings Page, #Settings Page: PATCH /settings, #UserSettings): Set settings (including defaults for providers)
- CAP(Settings Page, #Settings Page: POST /settings/providers/{provider_id}/login, #Connection): Login to providers through Credentials API
- CAP(Settings Page, #Settings Page: GET /settings/providers/{provider_id}/login, #Connection): Show login status while a provider waits for approval through Credentials API
- CAP(Settings Page, #Settings Page: POST /settings/providers/{provider_id}/login/complete, #Connection): Finish a login after the provider sends the user back to the web app through Credentials API
- CAP(Settings Page, #Settings Page: POST /settings/providers/{provider_id}/logout, #Connection): Logout from providers through Credentials API

### Login Page Route
- CAP(Settings Page, #Login Page: GET /auth/session, #User): Show the email of the signed-in account
- CAP(Settings Page, #Login Page: POST /auth/logout, #User): Sign out of Gamer in this browser, and show the Login Page

# Endpoints

Each route is one page or modal. Its first endpoint loads everything the page shows, and the others are the page's actions.

The list under an endpoint names the service endpoints it calls. "No service call" means the Client API answers from its own data or from ZITADEL.

The paths follow [docs/api-conventions.md](../../../../docs/api-conventions.md). In short, a path holds an identifier only for the thing the call acts on, a create names its parent in the request model, and a list filters by parent in the query. The same rules hold for the internal services.

## Login Page Route
- [ ] GET /auth/session
  - no service call
- [ ] GET /auth/login
  - no service call
- [ ] GET /auth/callback
  - no service call
- [ ] POST /auth/logout
  - no service call

## Game Library Page Route
- [ ] GET /library
  - Games API: GET /library
  - Games API: GET /assets
- [ ] DELETE /library/{game_id}
  - Games API: DELETE /library/{item_id}

## Game Search Page Route
- [ ] GET /search
  - Games API: GET /games
  - Games API: GET /library

## Sources Page Route
- [ ] GET /sources
  - Games API: GET /sources
- [ ] POST /sources
  - Games API: POST /sources
- [ ] PATCH /sources/{source_id}
  - Games API: PATCH /sources/{source_id}
- [ ] POST /sources/{source_id}/refresh
  - Games API: POST /sources/{source_id}/refresh
- [ ] PUT /sources/{source_id}/enabled
  - Games API: PATCH /sources/{source_id}
- [ ] DELETE /sources/{source_id}
  - Games API: DELETE /sources/{source_id}

## Source Entry Search Modal Route
- [ ] GET /source-entries
  - Games API: GET /sources/entries
- [ ] GET /source-entries/game-options
  - Games API: GET /games
- [ ] PUT /source-entries/{entry_id}/match
  - Games API: PATCH /sources/entries/{entry_id}

## Game Details Page Route
- [ ] GET /games/{game_id}
  - Games API: GET /games/{game_id}
  - Games API: GET /library/{item_id}
  - Games API: GET /sources/entries
  - Games API: GET /assets
  - Saves API: GET /slots
  - Saves API: GET /captures
- [ ] GET /games/{game_id}/additions
  - Games API: GET /library/{item_id}
- [ ] PUT /games/{game_id}/preferred-release
  - Games API: PATCH /library/{item_id}
- [ ] POST /games/releases
  - Games API: POST /library
  - Games API: POST /library/releases
- [ ] PUT /games/releases/{release_id}/identification
  - Games API: PATCH /library/releases/{release_id}
- [ ] PUT /games/releases/{release_id}/executable-path
  - Games API: PATCH /library/releases/{release_id}
- [ ] POST /games/releases/{release_id}/move
  - Games API: PATCH /library/releases/{release_id}
- [ ] POST /games/releases/{release_id}/dismiss-warnings
  - Games API: PATCH /library/releases/{release_id}
- [ ] DELETE /games/releases/{release_id}
  - Games API: DELETE /library/releases/{release_id}
- [ ] POST /games/dlc
  - Games API: POST /library/dlc
- [ ] PUT /games/dlc/{dlc_id}/identification
  - Games API: PATCH /library/dlc/{dlc_id}
- [ ] POST /games/dlc/{dlc_id}/move
  - Games API: PATCH /library/dlc/{dlc_id}
- [ ] POST /games/dlc/{dlc_id}/dismiss-warnings
  - Games API: PATCH /library/dlc/{dlc_id}
- [ ] DELETE /games/dlc/{dlc_id}
  - Games API: DELETE /library/dlc/{dlc_id}
- [ ] POST /games/assets
  - Games API: POST /assets
- [ ] DELETE /games/assets/{asset_id}
  - Games API: DELETE /assets/{asset_id}
- [ ] GET /games/files/{file_id}/resolve
  - Games API: GET /library/files/{file_id}/resolve
- [ ] GET /games/captures/{capture_id}/resolve
  - Saves API: GET /captures/{capture_id}/resolve
- [ ] PATCH /games/captures/{capture_id}
  - Saves API: PATCH /captures/{capture_id}
- [ ] DELETE /games/captures/{capture_id}
  - Saves API: DELETE /captures/{capture_id}
- [ ] POST /games/save-slots
  - Saves API: POST /slots

## Save Slot Modal Route
- [ ] GET /save-slots/{slot_id}
  - Saves API: GET /slots/{slot_id}
  - Saves API: GET /versions
- [ ] PUT /save-slots/{slot_id}/name
  - Saves API: PATCH /slots/{slot_id}
- [ ] PUT /save-slots/{slot_id}/branch
  - Saves API: PATCH /slots/{slot_id}
- [ ] DELETE /save-slots/branches/{branch_id}
  - Saves API: DELETE /branches/{branch_id}
- [ ] POST /save-slots/{slot_id}/saves
  - Saves API: POST /slots/{slot_id}/saves
- [ ] PUT /save-slots/versions/{version_id}/keep
  - Saves API: PATCH /versions/{version_id}
- [ ] POST /save-slots/versions/{version_id}/restore
  - Saves API: POST /branches
  - Saves API: PATCH /slots/{slot_id}
- [ ] GET /save-slots/versions/{version_id}/export
  - Saves API: GET /versions/{version_id}/export
- [ ] POST /save-slots/branches/{branch_id}/copy
  - Saves API: POST /slots
- [ ] DELETE /save-slots/{slot_id}
  - Saves API: DELETE /slots/{slot_id}

## Configurations Page Route
- [ ] GET /hotkey-profiles
  - Arcade API: GET /hotkey-profiles
- [ ] GET /hotkey-actions
  - Arcade API: GET /hotkey-profiles/actions
- [ ] POST /hotkey-profiles
  - Arcade API: POST /hotkey-profiles
- [ ] GET /hotkey-profiles/{profile_id}
  - Arcade API: GET /hotkey-profiles/{profile_id}
- [ ] PATCH /hotkey-profiles/{profile_id}
  - Arcade API: PATCH /hotkey-profiles/{profile_id}
- [ ] DELETE /hotkey-profiles/{profile_id}
  - Arcade API: DELETE /hotkey-profiles/{profile_id}
- [ ] POST /hotkey-profiles/bindings
  - Arcade API: POST /hotkey-profiles/bindings
- [ ] PATCH /hotkey-profiles/bindings/{binding_id}
  - Arcade API: PATCH /hotkey-profiles/bindings/{binding_id}
- [ ] DELETE /hotkey-profiles/bindings/{binding_id}
  - Arcade API: DELETE /hotkey-profiles/bindings/{binding_id}
- [ ] PUT /hotkey-profiles/{profile_id}/default
  - no service call
- [ ] GET /shaders
  - Arcade API: GET /shaders
  - Arcade API: GET /shaders/presets
- [ ] POST /shaders/presets
  - Arcade API: POST /shaders/presets
- [ ] GET /shaders/presets/{preset_id}
  - Arcade API: GET /shaders/presets/{preset_id}
- [ ] PATCH /shaders/presets/{preset_id}
  - Arcade API: PATCH /shaders/presets/{preset_id}
- [ ] DELETE /shaders/presets/{preset_id}
  - Arcade API: DELETE /shaders/presets/{preset_id}
- [ ] GET /shaders/{shader_id}
  - Arcade API: GET /shaders/{shader_id}
- [ ] GET /controller-mappings
  - Arcade API: GET /controller-mappings
- [ ] POST /controller-mappings
  - Arcade API: POST /controller-mappings
- [ ] GET /controller-mappings/emulators
  - Arcade API: GET /emulators
- [ ] GET /controller-mappings/emulators/{emulator_id}/controls
  - Arcade API: GET /controller-mappings/controls
- [ ] GET /controller-mappings/{mapping_id}
  - Arcade API: GET /controller-mappings/{mapping_id}
- [ ] PATCH /controller-mappings/{mapping_id}
  - Arcade API: PATCH /controller-mappings/{mapping_id}
- [ ] DELETE /controller-mappings/{mapping_id}
  - Arcade API: DELETE /controller-mappings/{mapping_id}

## Play Page Route
- [ ] GET /sessions
  - Arcade API: GET /sessions
- [ ] GET /arcades
  - Arcade API: GET /arcades
  - Arcade API: GET /sessions
- [ ] POST /arcades/enrollment-codes
  - Arcade API: POST /arcades/enrollment-codes
- [ ] DELETE /arcades/{arcade_id}
  - Arcade API: DELETE /arcades/{arcade_id}

## Session Builder Page Route
- [ ] GET /session-builder
  - Arcade API: GET /arcades
- [ ] GET /session-builder/games
  - Games API: GET /library
- [ ] GET /session-builder/choices
  - Games API: GET /library/{item_id}
  - Saves API: GET /slots
  - Arcade API: GET /arcades
  - Arcade API: GET /emulators
  - Arcade API: GET /emulators/{emulator_id}
  - Arcade API: GET /firmware
  - Arcade API: GET /emulators/configurations
  - Arcade API: GET /tools
  - Arcade API: GET /tools/{tool_id}
  - Arcade API: GET /controller-mappings
  - Arcade API: GET /hotkey-profiles
  - Arcade API: GET /hotkey-profiles/{profile_id}
  - Arcade API: GET /shaders
  - Arcade API: GET /shaders/presets
- [ ] POST /session-builder/start
  - Arcade API: POST /sessions

## Session Management Page Route
- [ ] GET /sessions/{session_id}
  - Arcade API: GET /sessions/{session_id}
  - Arcade API: GET /sessions/{session_id}/actions
  - Saves API: GET /slots/{slot_id}
- [ ] GET /sessions/{session_id}/choices
  - Games API: GET /library/{item_id}
  - Saves API: GET /slots
  - Arcade API: GET /tools
  - Arcade API: GET /controller-mappings
  - Arcade API: GET /hotkey-profiles
  - Arcade API: GET /shaders
  - Arcade API: GET /shaders/presets
- [ ] GET /sessions/{session_id}/games
  - Games API: GET /library
- [ ] PATCH /sessions/{session_id}
  - Arcade API: PATCH /sessions/{session_id}
- [ ] POST /sessions/{session_id}/actions
  - Arcade API: POST /sessions/{session_id}/actions
- [ ] POST /sessions/{session_id}/stop
  - Arcade API: POST /sessions/{session_id}/stop

## Emulator Pages Route
- [ ] GET /emulators
  - Arcade API: GET /emulators
- [ ] GET /emulators/{emulator_id}
  - Arcade API: GET /emulators/{emulator_id}
  - Arcade API: GET /firmware
  - Arcade API: GET /emulators/configurations
- [ ] PATCH /emulators/{emulator_id}
  - Arcade API: PATCH /emulators/{emulator_id}
- [ ] PUT /emulators/platforms/{platform}/default
  - Arcade API: PUT /emulators/platforms/{platform}/default
- [ ] POST /emulators/releases
  - Arcade API: POST /emulators/releases
- [ ] GET /emulators/releases/{release_id}
  - Arcade API: GET /emulators/releases/{release_id}
- [ ] DELETE /emulators/releases/{release_id}
  - Arcade API: DELETE /emulators/releases/{release_id}
- [ ] POST /emulators/packages
  - Arcade API: POST /emulators/packages
- [ ] DELETE /emulators/packages/{package_id}
  - Arcade API: DELETE /emulators/packages/{package_id}
- [ ] POST /emulators/actions
  - Arcade API: POST /emulators/actions
- [ ] PATCH /emulators/actions/{action_id}
  - Arcade API: PATCH /emulators/actions/{action_id}
- [ ] DELETE /emulators/actions/{action_id}
  - Arcade API: DELETE /emulators/actions/{action_id}
- [ ] POST /emulators/firmware
  - Arcade API: POST /firmware
- [ ] DELETE /emulators/firmware/{firmware_id}
  - Arcade API: DELETE /firmware/{firmware_id}
- [ ] GET /emulators/{emulator_id}/configuration-settings
  - Arcade API: GET /emulators/{emulator_id}
- [ ] POST /emulators/configurations
  - Arcade API: POST /emulators/configurations
- [ ] GET /emulators/configurations/{configuration_id}
  - Arcade API: GET /emulators/configurations/{configuration_id}
- [ ] PATCH /emulators/configurations/{configuration_id}
  - Arcade API: PATCH /emulators/configurations/{configuration_id}
- [ ] DELETE /emulators/configurations/{configuration_id}
  - Arcade API: DELETE /emulators/configurations/{configuration_id}

## Tools Pages Route
- [ ] GET /tools
  - Arcade API: GET /tools
- [ ] POST /tools
  - Arcade API: POST /tools
- [ ] GET /tools/{tool_id}
  - Arcade API: GET /tools/{tool_id}
- [ ] PATCH /tools/{tool_id}
  - Arcade API: PATCH /tools/{tool_id}
- [ ] DELETE /tools/{tool_id}
  - Arcade API: DELETE /tools/{tool_id}
- [ ] POST /tools/releases
  - Arcade API: POST /tools/releases
- [ ] GET /tools/releases/{release_id}
  - Arcade API: GET /tools/releases/{release_id}
- [ ] PATCH /tools/releases/{release_id}
  - Arcade API: PATCH /tools/releases/{release_id}
- [ ] DELETE /tools/releases/{release_id}
  - Arcade API: DELETE /tools/releases/{release_id}
- [ ] POST /tools/packages
  - Arcade API: POST /tools/packages
- [ ] DELETE /tools/packages/{package_id}
  - Arcade API: DELETE /tools/packages/{package_id}
- [ ] POST /tools/actions
  - Arcade API: POST /tools/actions
- [ ] PATCH /tools/actions/{action_id}
  - Arcade API: PATCH /tools/actions/{action_id}
- [ ] DELETE /tools/actions/{action_id}
  - Arcade API: DELETE /tools/actions/{action_id}
- [ ] POST /tools/options
  - Arcade API: POST /tools/options
- [ ] PATCH /tools/options/{option_id}
  - Arcade API: PATCH /tools/options/{option_id}
- [ ] DELETE /tools/options/{option_id}
  - Arcade API: DELETE /tools/options/{option_id}

## Settings Page Route
- [ ] GET /settings
  - Credentials API: GET /providers
- [ ] PATCH /settings
  - no service call
- [ ] POST /settings/providers/{provider_id}/login
  - Credentials API: POST /connections
- [ ] GET /settings/providers/{provider_id}/login
  - Credentials API: GET /connections/{connection_id}
- [ ] POST /settings/providers/{provider_id}/login/complete
  - Credentials API: POST /connections/{connection_id}/complete
- [ ] POST /settings/providers/{provider_id}/logout
  - Credentials API: DELETE /connections/{connection_id}
