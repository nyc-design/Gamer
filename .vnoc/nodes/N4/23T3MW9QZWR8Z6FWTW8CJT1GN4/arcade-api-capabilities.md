---
node: 23T3MW9QZWR8Z6FWTW8CJT1GN4
hint: services/backend/arcade_api
---
# arcade-api-capabilities

## Client API

### Arcades Route
- CAP(Client API, #Arcades: GET /arcades, #Arcade): Show list of available arcades
- CAP(Client API, #Arcades: DELETE /arcades/{arcade_id}, #Arcade): Delete an arcade
- CAP(Client API, #Arcades: POST /arcades/enrollment-codes, #EnrollmentCode): Create a one-time enrollment code for a signed-in user, which the user gives to the Arcade Agent on a new machine

### Sessions Route
- CAP(Client API, #Sessions: POST /sessions, #Session, #Command): Start session
- CAP(Client API, #Sessions: POST /sessions, #Session, #Command): Start a session with one launch game and any number of other games, each with the save slot chosen for it or none
- CAP(Client API, #Sessions: POST /sessions, #Session, #Command): Take the release chosen for each game of the session, and use the preferred or most recently added release of a game when the request names none
- CAP(Client API, #Sessions: POST /sessions, #Session, #Emulator): Pick the runner of a PC launch game from the game sources each runner handles, without a choice by the user
- CAP(Client API, #Sessions: POST /sessions, #Session): Refuse to start a session when the user does not have one of its games or the games are not all on one platform, by getting each game from the Games API and comparing the platforms in the Arcade API
- CAP(Client API, #Sessions: GET /sessions, #Session): List the user's sessions
- CAP(Client API, #Sessions: GET /sessions, #Session): Filter the user's sessions by active or past, and by arcade
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session): Check session status, including recovering or removing a stale or failed session
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session): Show save version result upon session end
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session): Show Punktfunk connection details
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session, #Emulator, #Tool, #EmulatorConfiguration, #ControllerMapping, #HotkeyProfile, #ShaderPreset): Show what the session runs: its games with the launch game marked, their save slots, the emulator and its release, the tools with their option values, and the configurations
- CAP(Client API, #Sessions: POST /sessions/{session_id}/stop, #Session, #Command): End session
- CAP(Client API, #Sessions: PATCH /sessions/{session_id}, #Session, #ControllerMapping, #HotkeyProfile, #ShaderPreset, #Command): Switch the controller mapping, hotkey profile or shader of a running session, through optional fields of the same request that adds games, save slots and tools
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session, #Command): Show status of configuration change during session
- CAP(Client API, #Sessions: PATCH /sessions/{session_id}, #Session, #Command): Add a game, a save slot for a game that has none, or a tool to a running session, through add-only fields, so nothing is removed from a session
- CAP(Client API, #Sessions: PATCH /sessions/{session_id}, #Session, #Command): Take the release chosen for an added game, and use the preferred or most recently added release when the request names none
- CAP(Client API, #Sessions: PATCH /sessions/{session_id}, #Session, #Command): Return the commands a change queued, so that the status of each can be shown
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session, #Command): Show status of additions to session
- CAP(Client API, #Sessions: POST /sessions/{session_id}/actions, #Session, #Command): Initiate action
- CAP(Client API, #Sessions: GET /sessions/{session_id}/actions, #Session, #Command): Show status of actions
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session, #Emulator, #Tool): List the actions the session's emulator and tools offer, with the parameters of each
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session, #HotkeyProfile): List the bindings of the session's hotkey profile that work in the session, which are those whose action the session's emulator or tools offer
- CAP(Client API, #Sessions: POST /sessions, #Session, #HotkeyProfile, #Command): Give the arcade only the bindings of the hotkey profile whose action the session's emulator or tools offer, each with the trigger of that action
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session, #Command): Show the error and the end of the log when a command such as launch fails
- CAP(Client API, #Sessions: POST /sessions, #Session, #Tool): Take the option values of each selected tool when a session starts
- CAP(Client API, #Sessions: POST /sessions, #Session, #Command): Launch a PC game with the executable path stored on its release, and fail the launch with an error when the release has none or the file is not there after installation

### Emulators Route
- CAP(Client API, #Emulators: POST /emulators/releases, #Emulator): Add emulator release, which takes its launch command and action triggers from the shipped definition
- CAP(Client API, #Emulators: DELETE /emulators/releases/{release_id}, #Emulator): Delete emulator release
- CAP(Client API, #Emulators: GET /emulators, #Emulator): List emulators
- CAP(Client API, #Emulators: GET /emulators, #Emulator): List the runners that start PC games, such as Proton and Steam, with their releases. A runner is an emulator whose kind is runner, and the list can be filtered by kind
- CAP(Client API, #Emulators: GET /emulators/{emulator_id}, #Emulator): Get emulator details and releases
- CAP(Client API, #Emulators: GET /emulators/{emulator_id}, #Emulator): Show the platforms an emulator runs, with the core and whether the emulator is the default for each
- CAP(Client API, #Emulators: GET /emulators/{emulator_id}, #Emulator): List the actions an emulator offers during play, with the platforms each is limited to, whether it is shipped or added by the user, and whether it is a common action
- CAP(Client API, #Emulators: POST /emulators/actions, #Emulator): Add an action to an emulator as a key press with modifiers or a command
- CAP(Client API, #Emulators: POST /emulators/actions, #Emulator): Reject an action whose name a shipped action uses, or whose key a shipped action trigger uses
- CAP(Client API, #Emulators: PATCH /emulators/actions/{action_id}, #Emulator): Modify an action the user added to an emulator
- CAP(Client API, #Emulators: DELETE /emulators/actions/{action_id}, #Emulator): Delete an action the user added to an emulator
- CAP(Client API, #Emulators: DELETE /emulators/actions/{action_id}, #Emulator, #HotkeyProfile): Remove the hotkey bindings of an action when the action is deleted
- CAP(Client API, #Emulators: GET /emulators/{emulator_id}, #Emulator): List the fixed set of settings an emulator's definition offers, with the allowed values, the default and the releases of each
- CAP(Client API, #Emulators: PATCH /emulators/{emulator_id}, #Emulator): Set the default release of an emulator
- CAP(Client API, #Emulators: PUT /emulators/platforms/{platform}/default, #Emulator): Make an emulator the default for a platform
- CAP(Client API, #Emulators: GET /emulators/releases/{release_id}, #Emulator): Show a release with its packages and the launch command that is run for it
- CAP(Client API, #Emulators: POST /emulators/packages, #Emulator): Add a package for one operating system and CPU, with its executable path and whether it is unpacked
- CAP(Client API, #Emulators: DELETE /emulators/packages/{package_id}, #Emulator): Remove a package from a release
- CAP(Client API, #Emulators: GET /emulators/configurations, #EmulatorConfiguration): List emulator configurations for the emulator given in the query
- CAP(Client API, #Emulators: POST /emulators/configurations, #EmulatorConfiguration): Create new emulator configuration
- CAP(Client API, #Emulators: GET /emulators/configurations/{configuration_id}, #EmulatorConfiguration): Show emulator configuration details
- CAP(Client API, #Emulators: PATCH /emulators/configurations/{configuration_id}, #EmulatorConfiguration): Modify emulator configuration
- CAP(Client API, #Emulators: DELETE /emulators/configurations/{configuration_id}, #EmulatorConfiguration): Delete emulator configuration

### Firmware Route
- CAP(Client API, #Firmware: GET /firmware, #FirmwareFile): List required and added firmware files
- CAP(Client API, #Firmware: POST /firmware, #FirmwareFile): Add firmware file
- CAP(Client API, #Firmware: DELETE /firmware/{firmware_id}, #FirmwareFile): Delete firmware file

### Tools Route
- CAP(Client API, #Tools: POST /tools, #Tool): Add tools
- CAP(Client API, #Tools: PATCH /tools/{tool_id}, #Tool): Modify tool settings
- CAP(Client API, #Tools: GET /tools, #Tool): List tools
- CAP(Client API, #Tools: GET /tools/{tool_id}, #Tool): Show tool details and releases
- CAP(Client API, #Tools: DELETE /tools/{tool_id}, #Tool): Delete tools
- CAP(Client API, #Tools: POST /tools/releases, #Tool): Add tool release
- CAP(Client API, #Tools: DELETE /tools/releases/{release_id}, #Tool): Delete tool release
- CAP(Client API, #Tools: GET /tools, #Tool): Mark which tools are shipped and which the user created
- CAP(Client API, #Tools: GET /tools/{tool_id}, #Tool): Show whether a tool is shipped, and so cannot be changed
- CAP(Client API, #Tools: PATCH /tools/{tool_id}, #Tool): Set when a tool runs: before launch, around the emulator, alongside it, or loaded by the emulator
- CAP(Client API, #Tools: PATCH /tools/{tool_id}, #Tool): Set the operating systems, platforms, emulators and runners a tool works with
- CAP(Client API, #Tools: GET /tools/{tool_id}, #Tool): List the options of a tool, and which of them no release's launch command uses
- CAP(Client API, #Tools: POST /tools/options, #Tool): Add an option to a tool the user created: a name, a type of on/off, number, text or choice, the choices and a default
- CAP(Client API, #Tools: PATCH /tools/options/{option_id}, #Tool): Modify an option of a tool the user created
- CAP(Client API, #Tools: DELETE /tools/options/{option_id}, #Tool): Delete an option of a tool the user created
- CAP(Client API, #Tools: GET /tools/releases/{release_id}, #Tool): List the tool's options as placeholders for the launch command
- CAP(Client API, #Tools: GET /tools/{tool_id}, #Tool): List the actions of a tool, each as a key press or a command
- CAP(Client API, #Tools: POST /tools/actions, #Tool): Add an action to a tool the user created, as a key press with modifiers and a target window, or a command with parameters
- CAP(Client API, #Tools: POST /tools/actions, #Tool): Reject an action whose name the tool already uses
- CAP(Client API, #Tools: PATCH /tools/actions/{action_id}, #Tool): Modify an action of a tool the user created
- CAP(Client API, #Tools: DELETE /tools/actions/{action_id}, #Tool): Delete an action of a tool the user created
- CAP(Client API, #Tools: DELETE /tools/actions/{action_id}, #Tool, #HotkeyProfile): Remove the hotkey bindings of an action when the action is deleted
- CAP(Client API, #Tools: PATCH /tools/{tool_id}, #Tool): Set the default release of a tool
- CAP(Client API, #Tools: GET /tools/releases/{release_id}, #Tool): Show a release with its packages, launch command and file placements
- CAP(Client API, #Tools: PATCH /tools/releases/{release_id}, #Tool): Set the launch arguments and environment variables of a release of a tool the user created, for every package or for one
- CAP(Client API, #Tools: PATCH /tools/releases/{release_id}, #Tool): Set the files a release of a tool the user created places inside the emulator's folders, for a tool the emulator loads
- CAP(Client API, #Tools: POST /tools/packages, #Tool): Add a package for one operating system and CPU, with its executable path and whether it is unpacked
- CAP(Client API, #Tools: DELETE /tools/packages/{package_id}, #Tool): Remove a package from a release

### Controller Mappings Route
- CAP(Client API, #Controller Mappings: GET /controller-mappings, #ControllerMapping): List controller mappings
- CAP(Client API, #Controller Mappings: POST /controller-mappings, #ControllerMapping): Create new controller mapping
- CAP(Client API, #Controller Mappings: GET /controller-mappings/controls, #ControllerMapping): List available controls for controller mappings, for the emulator and platform given in the query
- CAP(Client API, #Controller Mappings: GET /controller-mappings/{mapping_id}, #ControllerMapping): Show controller mapping details
- CAP(Client API, #Controller Mappings: PATCH /controller-mappings/{mapping_id}, #ControllerMapping): Modify controller mapping
- CAP(Client API, #Controller Mappings: DELETE /controller-mappings/{mapping_id}, #ControllerMapping): Delete controller mapping

### Hotkey Profiles Route
- CAP(Client API, #Hotkey Profiles: GET /hotkey-profiles, #HotkeyProfile): List hotkey profiles
- CAP(Client API, #Hotkey Profiles: POST /hotkey-profiles, #HotkeyProfile): Create new hotkey profile for a controller or a keyboard, which starts with Gamer's default bindings
- CAP(Client API, #Hotkey Profiles: GET /hotkey-profiles/actions, #Emulator, #Tool): List the actions a hotkey can be bound to: Gamer's actions, the common emulator actions with the emulators that support each, and the specific actions of each emulator and tool
- CAP(Client API, #Hotkey Profiles: GET /hotkey-profiles/{profile_id}, #HotkeyProfile): Show hotkey profile details
- CAP(Client API, #Hotkey Profiles: PATCH /hotkey-profiles/{profile_id}, #HotkeyProfile): Modify hotkey profile
- CAP(Client API, #Hotkey Profiles: DELETE /hotkey-profiles/{profile_id}, #HotkeyProfile): Delete hotkey profile
- CAP(Client API, #Hotkey Profiles: POST /hotkey-profiles/bindings, #HotkeyProfile): Add a binding to a hotkey profile, in one of three groups: Gamer actions, common emulator actions, and actions of one emulator or tool
- CAP(Client API, #Hotkey Profiles: POST /hotkey-profiles/bindings, #HotkeyProfile): Reject a new binding whose combination another binding of the hotkey profile has, and name the binding that has it
- CAP(Client API, #Hotkey Profiles: PATCH /hotkey-profiles/bindings/{binding_id}, #HotkeyProfile): Change the combination or the action of a binding of a hotkey profile
- CAP(Client API, #Hotkey Profiles: PATCH /hotkey-profiles/bindings/{binding_id}, #HotkeyProfile): Reject a change that gives two bindings of a hotkey profile the same combination, and name the binding that has it
- CAP(Client API, #Hotkey Profiles: DELETE /hotkey-profiles/bindings/{binding_id}, #HotkeyProfile): Remove a binding from a hotkey profile

### Shaders Route
- CAP(Client API, #Shaders: GET /shaders, #Shader): List the shaders Gamer ships, which are tested on the Gamer image, each with a short description
- CAP(Client API, #Shaders: GET /shaders/{shader_id}, #Shader): Show the parameters of a shipped shader, each with its range, step and default
- CAP(Client API, #Shaders: GET /shaders/presets, #ShaderPreset): List the user's shader presets
- CAP(Client API, #Shaders: POST /shaders/presets, #ShaderPreset): Create a shader preset from the shipped shader named in the request, with the parameter values the user changed
- CAP(Client API, #Shaders: POST /shaders/presets, #ShaderPreset, #Shader): Reject a shader preset with a parameter the shader does not have or a value outside the parameter's range
- CAP(Client API, #Shaders: GET /shaders/presets/{preset_id}, #ShaderPreset): Show shader preset details
- CAP(Client API, #Shaders: PATCH /shaders/presets/{preset_id}, #ShaderPreset): Modify shader preset
- CAP(Client API, #Shaders: DELETE /shaders/presets/{preset_id}, #ShaderPreset): Delete shader preset

## Arcade Agent

Every call of the Arcade Agent goes to the Agent Route, which no other caller uses. After enrollment the agent sends its credential on each call, and the credential names the arcade, so no path holds an arcade identifier.

### Agent Route
- CAP(Arcade Agent, #Agent: POST /agent/enroll, #EnrollmentCode, #Arcade): Enrollment code validation and registration info return
- CAP(Arcade Agent, #Agent: POST /agent/commands/claim, #Command, #Arcade): Claim commands
- CAP(Arcade Agent, #Agent: POST /agent/commands/claim, #Command, #Session, #Emulator): Get the launch command with the release's arguments and environment filled in for the session
- CAP(Arcade Agent, #Agent: POST /agent/commands/claim, #Command, #Session, #Tool): Get each selected tool's part of the start: a command before launch, arguments around the emulator, or a process alongside it
- CAP(Arcade Agent, #Agent: POST /agent/commands/claim, #Command, #Session, #EmulatorConfiguration, #ControllerMapping): Get the config files to place, with the release's action triggers and controller bindings written in
- CAP(Arcade Agent, #Agent: POST /agent/commands/claim, #Command, #Session, #Emulator, #Tool): Get an action to carry out: the release's trigger for a shipped emulator action, and otherwise the action's key press with its target window or its command
- CAP(Arcade Agent, #Agent: POST /agent/commands/{command_id}/markers, #Command): Report commands progress and results
- CAP(Arcade Agent, #Agent: POST /agent/commands/{command_id}/markers, #Command): Report tailnet address
- CAP(Arcade Agent, #Agent: POST /agent/commands/{command_id}/finished, #Command, #Session): Report that a command finished

## Gamer deployment

### Not mapped
- CAP(Gamer deployment, #unmapped, #Emulator, #Tool): Load the shipped definitions of emulators, which include the runners, and of tools when the service starts
- CAP(Gamer deployment, #unmapped, #Emulator): Give a new release the launch command and action triggers of the definition that covers its version

## rclone through WebDAV

### WebDAV Route
- CAP(rclone through WebDAV, #WebDAV: PROPFIND /webdav/{session_id}/{path}, #Session): WebDAV PROPFIND
- CAP(rclone through WebDAV, #WebDAV: GET /webdav/{session_id}/{path}, #Session): WebDAV read files
- CAP(rclone through WebDAV, #WebDAV: HEAD /webdav/{session_id}/{path}, #Session): WebDAV read the size and modification time of a file without its content
- CAP(rclone through WebDAV, #WebDAV: PUT /webdav/{session_id}/{path}, #Session): WebDAV write files
- CAP(rclone through WebDAV, #WebDAV: MOVE /webdav/{session_id}/{path}, #Session): WebDAV rename files in save folders
- CAP(rclone through WebDAV, #WebDAV: DELETE /webdav/{session_id}/{path}, #Session): WebDAV delete files in save folders
- CAP(rclone through WebDAV, #WebDAV: MKCOL /webdav/{session_id}/{path}, #Session): WebDAV create folders in save folders


# Endpoints

## Arcades Route
- [ ] GET /arcades
- [ ] POST /arcades/enrollment-codes
- [ ] DELETE /arcades/{arcade_id}

## Agent Route
- [ ] POST /agent/enroll
- [ ] POST /agent/commands/claim
- [ ] POST /agent/commands/{command_id}/markers
- [ ] POST /agent/commands/{command_id}/finished

## Sessions Route
- [ ] POST /sessions
- [ ] GET /sessions
- [ ] GET /sessions/{session_id}
- [ ] POST /sessions/{session_id}/stop
- [ ] PATCH /sessions/{session_id}
- [ ] POST /sessions/{session_id}/actions
- [ ] GET /sessions/{session_id}/actions

## Emulators Route
- [ ] GET /emulators
- [ ] GET /emulators/{emulator_id}
- [ ] PATCH /emulators/{emulator_id}
- [ ] PUT /emulators/platforms/{platform}/default
- [ ] POST /emulators/releases
- [ ] GET /emulators/releases/{release_id}
- [ ] DELETE /emulators/releases/{release_id}
- [ ] POST /emulators/packages
- [ ] DELETE /emulators/packages/{package_id}
- [ ] POST /emulators/actions
- [ ] PATCH /emulators/actions/{action_id}
- [ ] DELETE /emulators/actions/{action_id}
- [ ] GET /emulators/configurations
- [ ] POST /emulators/configurations
- [ ] GET /emulators/configurations/{configuration_id}
- [ ] PATCH /emulators/configurations/{configuration_id}
- [ ] DELETE /emulators/configurations/{configuration_id}

## Firmware Route
- [ ] GET /firmware
- [ ] POST /firmware
- [ ] DELETE /firmware/{firmware_id}

## Tools Route
- [ ] GET /tools
- [ ] POST /tools
- [ ] GET /tools/{tool_id}
- [ ] PATCH /tools/{tool_id}
- [ ] DELETE /tools/{tool_id}
- [ ] POST /tools/releases
- [ ] GET /tools/releases/{release_id}
- [ ] PATCH /tools/releases/{release_id}
- [ ] DELETE /tools/releases/{release_id}
- [ ] POST /tools/packages
- [ ] DELETE /tools/packages/{package_id}
- [ ] POST /tools/actions
- [ ] PATCH /tools/actions/{action_id}
- [ ] DELETE /tools/actions/{action_id}
- [ ] POST /tools/options
- [ ] PATCH /tools/options/{option_id}
- [ ] DELETE /tools/options/{option_id}

## Controller Mappings Route
- [ ] GET /controller-mappings
- [ ] POST /controller-mappings
- [ ] GET /controller-mappings/controls
- [ ] GET /controller-mappings/{mapping_id}
- [ ] PATCH /controller-mappings/{mapping_id}
- [ ] DELETE /controller-mappings/{mapping_id}

## Hotkey Profiles Route
- [ ] GET /hotkey-profiles
- [ ] POST /hotkey-profiles
- [ ] GET /hotkey-profiles/actions
- [ ] POST /hotkey-profiles/bindings
- [ ] PATCH /hotkey-profiles/bindings/{binding_id}
- [ ] DELETE /hotkey-profiles/bindings/{binding_id}
- [ ] GET /hotkey-profiles/{profile_id}
- [ ] PATCH /hotkey-profiles/{profile_id}
- [ ] DELETE /hotkey-profiles/{profile_id}

## Shaders Route
- [ ] GET /shaders
- [ ] GET /shaders/presets
- [ ] POST /shaders/presets
- [ ] GET /shaders/presets/{preset_id}
- [ ] PATCH /shaders/presets/{preset_id}
- [ ] DELETE /shaders/presets/{preset_id}
- [ ] GET /shaders/{shader_id}

## WebDAV Route
- [ ] PROPFIND /webdav/{session_id}/{path}
- [ ] GET /webdav/{session_id}/{path}
- [ ] HEAD /webdav/{session_id}/{path}
- [ ] PUT /webdav/{session_id}/{path}
- [ ] MOVE /webdav/{session_id}/{path}
- [ ] DELETE /webdav/{session_id}/{path}
- [ ] MKCOL /webdav/{session_id}/{path}
