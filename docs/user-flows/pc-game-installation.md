## PC Game Installation

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant A as Arcade API
    participant G as Games API
    participant H as Arcade Agent
    C->>A: Launch PC game on selected Arcade
    A->>G: Get release type and available store IDs
    G-->>A: Release and launch metadata
    A->>A: Check runner and host compatibility
    H->>A: Claim preparation command
    alt Portable release
        H->>H: Reuse or extract game files
    else Installer
        H->>H: Run installer in guest
    else Steam
        H->>H: Install or update by App ID
    end
    H->>A: Report result and executable candidates
    opt Ambiguous executable
        A-->>C: Request executable selection
        C->>A: Submit player choice
    end
    H->>A: Claim launch command with save bindings
    H->>A: Report game process started
```

Block launch if installation fails or the executable is unresolved. Bind the session’s writable save paths before starting the game.
