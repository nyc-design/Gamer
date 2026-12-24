## Library Management

This proposed flow expands [Game Addition](game-addition.md) to cover direct HTTP access, delayed acquisition and changes to existing games. Games API owns library entries and readiness. Storage API tracks each file by ID. A pending game appears in the library with Play disabled.

| Source | Destination | When Play becomes available |
| --- | --- | --- |
| Cached torrent | Debrid | The provider can serve the selected file |
| Uncached torrent | Debrid | Caching finishes and the selected file is accessible |
| HTTP | Direct | A usable link can be resolved |
| HTTP | Cloud | The destination upload completes |
| Cached torrent | Cloud | The destination upload completes |
| Uncached torrent | Cloud | Caching finishes, then the destination upload completes |

For multi-file games, every required file must be available. Local [PC installation](pc-game-installation.md) can still be necessary.

### Browse a game and its files

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant S as Storage API

    U->>C: Search my library by title or platform
    C->>G: List matching library entries
    G-->>C: Games, cover art and acquisition status
    C-->>U: Show playable and pending games
    U->>C: Open a game
    C->>G: Get library details
    G->>S: GET /files/{id} for each file being checked
    S-->>G: Provider, availability, progress and errors
    G-->>C: Release, required files, updates, DLC and status
    C-->>U: Show Play or the pending step and retry options
```

### Register a source and wait only when needed

Games API stores the requested destination alongside the source file ID. For a torrent pack, the source includes the torrent hash and the selected file or archive member. A shared hash alone cannot identify a game.

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant G as Games API
    participant S as Storage API
    participant Q as QStash

    C->>G: Add a release or replace its source
    G->>S: POST /files with HTTP URL or debrid file selection
    S-->>G: Source file ID and initial status
    G->>G: Record pending acquisition
    G-->>C: Library ID and current status
    loop Only while the source is caching
        G->>Q: Schedule a delayed status check
        Q->>G: Resume this acquisition
        break Acquisition cancelled or superseded
            G-->>Q: Acknowledge without starting more work
        end
        G->>S: GET /files/{source_id}
        S-->>G: Current status and progress
    end
    alt Source failed or selected file missing
        G->>G: Record failure and keep any previous playable release
    else Direct HTTP or debrid only
        G->>G: Activate available source file ID
    else Cloud destination
        G->>G: Start cloud copy using the source file ID
    end
```

### Copy to cloud or upload a ROM

The same flow moves a game from debrid to Google Drive or between cloud providers. Games API supplies a relative path such as `games/{game_id}/{release_id}/game.zip`. Storage API scopes it under `Gamer/`. The destination has its own ID, including while uploading.

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant G as Games API
    participant S as Storage API
    participant J as Cloud Run Job
    participant V as Cloud Provider

    alt Cloud copy
        G->>S: POST /files with source file ID, provider and path
    else Manual ROM upload
        C->>G: Submit ROM and destination
        G->>S: POST /files with bytes, provider and path
        S->>S: Stage bytes for the worker
    end
    S->>J: Start upload for destination file ID
    S-->>G: Destination file ID and uploading status
    opt Source is a storage file ID
        J->>S: Resolve source when the job starts
        S-->>J: Current readable URL or file stream
    end
    J->>V: Upload selected bytes
    V-->>J: Provider reference or error
    J->>S: Record result against destination file ID
    G->>S: GET /files/{destination_id} on scheduled checks
    S-->>G: Progress or final status
    alt All required destination files available
        G->>G: Switch library references to the new files
    else Upload failed
        G->>G: Keep original references and offer retry
    end
```

### Resolve files at launch

Use the file ID across sessions. A temporary provider URL can expire between game addition and launch.

```mermaid
sequenceDiagram
    autonumber
    participant A as Arcade API
    participant G as Games API
    participant S as Storage API
    participant X as Debrid Provider

    A->>G: Resolve game file on an Arcade cache miss
    G->>S: GET /files/{id}/resolve
    alt Direct HTTP
        opt Supported debrid provider configured
            S->>X: Request unrestricted link
            X-->>S: Link or unavailable
        end
        S->>S: Prefer unrestricted link, otherwise use original URL
    else Debrid
        S->>X: Resolve the selected torrent file
        X-->>S: Current provider link
        S->>S: Scope access to the selected archive member if needed
    else Cloud
        S->>S: Resolve stored provider file
    end
    S-->>G: Usable URL or availability error
    G-->>A: Fresh file location or reason launch cannot proceed
```

### Manage updates, DLC and removal

See [Update and DLC Addition](update-dlc-addition.md) for selection, inspection and activation. A new release can change which files belong together. Keep an active session on its original files until it ends. Removing a library entry leaves [save slots](save-management.md) intact.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant S as Storage API

    U->>C: Choose a library change
    C->>G: Submit game and requested change
    alt Add update or DLC
        G->>G: Check the target release and queue the selection
        G->>G: Acquire and inspect files before enabling the addition
    else Remove content or delete library entry
        G->>G: Identify affected files and active references
        G-->>C: Show removal scope and optional cloud deletion
        C-->>U: Confirm exactly which files will be removed
        U->>C: Confirm removal
        C->>G: Apply confirmed scope
        G->>G: Detach selected library references
        opt Player requested deletion and file is no longer in use
            G->>S: DELETE /files/{id} with confirmed deletion scope
            S-->>G: Removal result
        end
    end
    G-->>C: Updated library state
    C-->>U: Refresh game details
```
