## Session Update

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant A as Arcade API
    participant G as Games API
    participant S as Saves API
    participant H as Arcade Agent
    C->>A: Request a live change
    A->>A: Check ownership, compatibility and live support
    opt Add game
        A->>G: Check release availability
        A->>S: Check out optional save slot if selected
    end
    H->>A: Claim signed settings, game or tool command
    H->>A: Request changed files over WebDAV
    H->>A: Report result
    alt Applied
        A->>A: Activate changes
    else Failed
        A->>A: Roll back pending additions and release unused leases
    end
    C->>A: Refresh session
    A-->>C: Current settings, additions and status
```

Keep the previous session state on validation failure. If the host result is uncertain, [reconcile it](session-recovery.md) before releasing resources.
