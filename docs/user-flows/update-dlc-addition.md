## Update and DLC Addition

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant F as Storage API
    participant D as Game Catalog
    U->>C: Open Updates and DLC
    C->>G: List additions for game and platform
    G-->>C: Added, pending and available items
    U->>C: Select files or upload an addition
    C->>G: Submit target release and destination
    G->>F: Acquire selected content
    F-->>G: File reference and status
    G->>G: Inspect readable headers, manifests or transfer hash
    G->>D: Check parent game, content type and version
    D-->>G: Available compatibility evidence
    alt Compatible and stored
        G->>G: Create a new release for an update, or attach DLC to the game
    else Unknown or incompatible
        G->>G: Keep inactive and record reason
    end
    G-->>C: Updated status
```

Use [library acquisition](library-management.md) without changing provider torrent selection. An update never changes the release it was added to: the result is a new release, and the older one stays playable. An inseparable bundle cannot supply standalone DLC. A PC installer may require [installation](pc-game-installation.md) before confirmation.
