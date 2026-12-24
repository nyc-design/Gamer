## Game Addition Sequence

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant D as Game Catalog
    U->>C: Type a game title
    C->>G: Search as the query changes
    G->>D: Find matching games
    G-->>C: Latest results
    U->>C: Open Game Details
    C->>G: Get details, library status and indexed sources
    G-->>C: Added and available releases, updates and DLC
    U->>C: Select source or upload a ROM and choose storage
    C->>G: Add the selected release
    G-->>C: Library entry and current status
```

See [source matching](game-source-management.md), [file acquisition](library-management.md) and [adding updates or DLC](update-dlc-addition.md).
