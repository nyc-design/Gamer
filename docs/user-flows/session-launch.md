## Session Launch Sequence

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant S as Saves API
    participant A as Arcade API
    U->>C: Open Session Builder
    C->>G: List library games
    G-->>C: Games and platforms
    U->>C: Select games
    C->>S: List save slots and checkout status
    C->>A: List available Arcades, emulators, tools and presets
    C-->>U: Show compatible choices
    U->>C: Choose settings and press Play
    C->>A: Start session with selections
    A-->>C: Session ID and startup status
```

[Session Start](session-start.md) covers how Arcade API prepares the host.
