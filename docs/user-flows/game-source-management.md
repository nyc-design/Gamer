## Game Source Management

A player can add a source once for the whole library or start from [Game Details](game-addition.md). A game selected there is a hint for the chosen entry. Other files in the same pack can belong to different games.

### Register a source

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant F as JSON Feed

    U->>C: Add a source from Sources or Game Details
    C->>G: Submit source and optional game and platform
    alt Catalog URL
        G->>F: Fetch catalog JSON
        F-->>G: Entries or fetch error
    else Uploaded JSON
        G->>G: Parse the uploaded catalog
    else One-off HTTP link, magnet or torrent file
        G->>G: Create one release record, preserving any pack metadata
    end
    break Invalid input or fetch failed
        G-->>C: Explain the error
        C-->>U: Offer correction or retry
    end
    G->>G: Check for duplicates within this player's sources
    G-->>C: Existing source or new source ID and indexing status
    C-->>U: Show source and progress
```

### Stage 1 — Match from metadata only

Use the catalog entry, torrent name and any supplied file list. Do not resolve links, start caching, open archives or read game bytes. If a magnet has no file list, retain the release and defer member selection until a listing is available.

```mermaid
sequenceDiagram
    autonumber
    participant G as Games API
    participant D as Game Catalog
    participant I as Source Index

    loop Each listed file or unexpanded release
        G->>G: Extract IDs, title, platform, version and content hints
        alt Explicit identifier
            G->>D: Look up identifier within its store or platform
        else No identifier
            G->>D: Match names, aliases, paths and available sizes
        end
        D-->>G: Candidates and known parent game relationships
        alt One consistent match
            G->>I: Index candidate by player, game, platform and source entry
            G->>I: Keep member path, claimed kind and version when known
        else Ambiguous, conflicting or unknown
            G->>I: Keep unresolved for review without auto-assignment
        end
    end
    G->>I: Publish completed source revision
```

### Review matches

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant I as Source Index

    U->>C: Review a source or correct a match
    C->>G: List entries and possible matches
    G->>I: Read this player's entries
    I-->>G: Paths, candidates and unmatched items
    G-->>C: Return matches for review
    C-->>U: Show each file in its pack
    U->>C: Choose game, platform and content type for one entry
    C->>G: Save the player's choice
    G->>I: Override only this entry and retain it across unchanged refreshes
    G-->>C: Candidate saved for inspection on addition
    C-->>U: Show the entry on Game Details
```

See [Update and DLC Addition](update-dlc-addition.md) for selection and inspection. A manual match is still a candidate.

### Refresh a catalog

Source status describes whether the feed can be read. A successful match says nothing about whether a torrent is cached.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant I as Source Index
    participant F as JSON Feed

    U->>C: Refresh a feed or replace uploaded JSON
    C->>G: Request refresh
    opt URL subscription
        G->>F: Fetch latest catalog
        F-->>G: Catalog or error
    end
    alt Valid update
        G->>G: Repeat Stage 1 on the new metadata
        G->>I: Replace this source revision after indexing
    else Unavailable or invalid catalog
        G->>I: Keep last successful index
    end
    G-->>C: Last successful refresh and current errors
    C-->>U: Show refresh result
```

### Disable or remove a source

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant I as Source Index

    U->>C: Disable or remove a source
    C->>G: Update this player's source
    G->>I: Exclude the source from this player's results
    G->>G: Keep existing game and storage file references
    G-->>C: Updated source list
    C-->>U: Refresh available releases
```
