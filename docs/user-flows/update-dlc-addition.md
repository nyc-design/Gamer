## Update and DLC Addition

[Source management](game-source-management.md) supplies candidates. The player can add just an update or DLC without importing another copy of the base game.

### Choose content on Game Details

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant I as Source Index

    U->>C: Open Updates and DLC for a game
    C->>G: Get additions for the game and platform
    G->>I: Find this player's enabled sources by parent game
    I-->>G: Candidate releases, members and claimed versions
    G->>G: Compare with library files and pending additions
    G-->>C: Added, pending and available content
    C-->>U: Show versions, sources and any bundle restrictions
    alt Available source
        U->>C: Select update or DLC and destination
    else New source
        U->>C: Add a link or torrent for this game
        C->>G: Register and match the source
        G-->>C: Candidate entries or unresolved pack
        U->>C: Choose the entry or pack and destination
    else Manual upload
        U->>C: Choose file and cloud destination
    end
    C->>G: Submit target game, platform, selected content and destination
    G->>G: Record pending addition without changing active files
    G-->>C: Addition ID and status
    C-->>U: Show progress on Game Details
```

### Acquire only the selected content

Use [Library Management](library-management.md) for caching, scheduled status checks and cloud copies. A selected member is a Gamer path within a pack. Keep the provider's torrent selection unchanged.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant S as Storage API

    alt Manual upload
        G->>S: POST /files with bytes, cloud provider and relative path
    else HTTP or torrent
        G->>S: POST /files with link or torrent and known path
    end
    S-->>G: File ID and status
    loop While caching or uploading
        G->>S: GET /files/{id}
        S-->>G: Progress, available or failed
    end
    break Acquisition failed
        G-->>C: Mark addition failed and preserve existing content
        C-->>U: Offer retry or another source
    end
    opt Pack needs member selection
        G->>S: Request listing for the selected pack
        S-->>G: Member paths or no separable content
        break Inseparable release
            G-->>C: Report bundle-only release
            C-->>U: Offer another source or the full release
        end
        G-->>C: Show candidate members
        C-->>U: Ask which files to add
        U->>C: Select only the desired members
        C->>G: Save member paths against the source file ID
    end
```

### Stage 2 — Inspect and attach

For Pokémon Sword, check that the selected package identifies Sword as its parent and distinguish the update from The Isle of Armor. A title ID alone may leave the version unknown. An installer advertising “all DLC” cannot establish which PC add-ons are usable.

```mermaid
sequenceDiagram
    autonumber
    participant G as Games API
    participant S as Storage API
    participant D as Game Catalog
    participant C as Client API
    actor U as Player

    loop Each selected file
        G->>S: Resolve selected file or member for inspection
        S-->>G: Temporary access and range support
        G->>G: Inspect supported headers or manifests, or use a known hash from transfer
        G->>D: Look up available identifiers or digest
        D-->>G: Known parent, kind, version and compatibility evidence
    end
    alt Wrong game, incompatible release or wrong content type
        G->>G: Reject association and preserve active files
    else Insufficient evidence or missing prerequisite
        G->>G: Keep inactive and record what is missing
    else Compatible addition
        opt Copy from HTTP or debrid to cloud
            G->>S: POST /files with selected source, destination and path
            S-->>G: New destination file ID
            G->>S: Check destination status until complete or failed
            S-->>G: Final status
        end
        alt All required files available
            G->>G: Attach final file IDs and paths to the target release
            G->>G: Replace the active update or add distinct DLC for future sessions
        else Copy failed
            G->>G: Preserve the previous version and offer retry
        end
    end
    C->>G: Refresh addition status
    G-->>C: Result, version if known and any unresolved requirements
    C-->>U: Refresh Updates and DLC
```

An active session keeps its original files. If inspection requires installation, defer confirmation to [PC Game Installation](pc-game-installation.md). A file match does not establish store entitlement.
