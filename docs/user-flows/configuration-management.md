## Configuration Management

The Arcade API stores reusable configurations and checks compatibility. The Client API remembers the player's preferred IDs. A selection in [Session Builder](session-launch.md) applies to that launch unless the player also saves it as a preference.

| Kind | Example | Compatibility |
| --- | --- | --- |
| Emulator | Azahar graphics settings | Emulator and optional platform |
| Controller | 3DS button layout | Platform |
| Hotkeys | RNG shortcuts | Available actions and selected tools |
| Appearance | LCD 3x shader | Supported platforms and preset |

### Create or edit a configuration

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant S as Storage API

    U->>C: Create a preset or edit an owned preset
    C->>A: Request compatible settings and actions
    A-->>C: Supported fields and binding targets
    C-->>U: Show editor for the chosen kind
    U->>C: Save name, scope and settings
    C->>A: Create or update configuration
    A->>A: Check ownership, scope, fields and bindings
    break Invalid or incompatible settings
        A-->>C: Return field errors
        C-->>U: Keep edits open for correction
    end
    opt Appearance includes a shader package
        A->>S: Store package and verify availability
        S-->>A: Storage file ID and status
        A->>A: Record preset path, size, SHA-256 and parameters
    end
    A->>A: Persist the configuration
    A-->>C: Saved configuration ID
    C-->>U: Show saved preset
```

### Choose preferences and launch overrides

For Pokémon X, a player could keep a preferred 3DS layout and choose LCD 3x just for this session. Each kind is resolved independently.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API

    U->>C: Open Session Builder for Pokémon X and Azahar
    C->>A: List compatible configurations
    A-->>C: Personal and system configurations
    C->>C: Preselect preferred IDs that still apply
    C-->>U: Show current choices
    U->>C: Change this session's selections
    opt Player chooses to remember a selection
        C->>C: Save the preferred ID for that context
    end
    C->>A: Start session with selected IDs
    loop Each applicable configuration kind
        alt Explicit ID provided
            A->>A: Validate access, kind and compatibility
        else Kind omitted
            A->>A: Use compatible system default if present
        end
    end
    A->>A: Record effective settings for the session
    A-->>C: Session starting
```

### Apply the settings on the Arcade

If no compatible system default exists, leave the omitted kind unset. A PC runner skips the emulator configuration.

```mermaid
sequenceDiagram
    autonumber
    participant A as Arcade API
    participant H as Arcade Agent
    participant M as rclone

    Note over A,M: Configure and stream setup can run in parallel
    H->>A: Claim configure after mount
    A-->>H: Signed configuration command
    H->>M: Read configuration files
    M->>A: GET session configuration over WebDAV
    A-->>M: Rendered files with required session paths
    M-->>H: Configuration bytes
    H->>H: Copy files into the emulator's working directory
    H->>A: Report configure result
    H->>A: Claim apply after stream setup
    A-->>H: Resolved controller, hotkeys and replay settings
    H->>A: Report apply result
    H->>A: Claim launch after all prerequisites finish
    A-->>H: Launch settings including appearance
    H->>H: Start game with the selected shader when configured
```

### Remove a preset or repair a stale preference

Editing a reusable preset does not implicitly update an active game. Use [Session Update](session-update.md) for live changes to controls, hotkeys or appearance.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API

    alt Player deletes a personal preset
        U->>C: Delete selected preset
        C->>A: Remove owned configuration
        A-->>C: Confirm removal
        C->>C: Clear preferences pointing to the deleted ID
    else Another client already deleted the preset
        C->>A: Start session with a stale ID
        A-->>C: 404 for missing configuration
        C->>C: Drop the stale preference
    end
    C->>A: Reload compatible configurations
    A-->>C: Remaining presets and system defaults
    C-->>U: Review replacement or leave the kind unset
```
