## Configuration Management

| Kind| Example | Compatibility |
| --- | --- | --- |
| Emulator | Azahar graphics settings | Emulator and optional platform |
| Controller | 3DS button layout | Platform |
| Hotkeys | RNG shortcuts | Available actions and selected tools |
| Appearance | LCD 3x shader | Supported platforms and preset |

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant F as Storage API
    participant H as Arcade Agent
    U->>C: Create or edit a preset
    C->>A: Save settings and scope
    opt File-backed preset
        A->>F: Store preset file
        F-->>A: File reference
    end
    A-->>C: Validated preset ID
    C-->>U: Show compatible presets and preferences
    U->>C: Choose launch overrides
    C->>A: Start session with selected IDs
    A-->>H: Supply resolved settings when the agent claims configuration
    H->>A: Report application result
```

Client API remembers preferences. Launch overrides apply once. Arcade API checks compatibility and uses a compatible default for omitted settings when available. Deleting a preset clears stale preferences.
