## Capture Management

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant A as Arcade API
    participant H as Arcade Agent
    participant S as Saves API
    participant F as Storage API
    alt Web app
        C->>A: Request screenshot or replay
        H->>A: Claim signed capture action
    else Hotkey
        H->>H: Capture locally
    end
    H->>A: Sync completed file through session WebDAV
    A->>S: Save capture for the session's slot
    S->>F: Store screenshot or clip
    F-->>S: File reference
    C->>S: List captures for the slot
    S-->>C: Gallery entries
    C->>S: View, download, edit or delete a capture
    S->>F: Resolve or remove the file when needed
```

Captures survive even when the session produces no new save version. Failed uploads stay pending for retry.
