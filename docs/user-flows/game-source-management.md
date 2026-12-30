## Game Source Management

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant D as Game Catalog
    U->>C: Add a feed or catalog in a supported format, a link or a torrent
    C->>G: Register source or refresh existing entries
    G->>G: Read supplied metadata and listed pack paths
    G->>D: Match IDs or compare titles, aliases and platform
    D-->>G: Candidate games and parent relationships
    G->>G: Index each member or retain unresolved entries
    G-->>C: Matches and entries needing review
    C-->>U: Show source status
    opt Correct one match
        U->>C: Select file, game and content type
        C->>G: Save the association for that entry
    end
```

Indexing never opens game files or starts debrid caching. Keep unlisted packs intact until selection. A failed refresh preserves the last index. Disabling or removing a source leaves library files intact.
