## Game Addition Sequence

See [Game Source Management](game-source-management.md) for indexing and [Update and DLC Addition](update-dlc-addition.md) for adding individual extras.

```mermaid
sequenceDiagram
    autonumber
    actor U as User
    participant UI as Web App
    participant C as Client API
    participant G as Games API
    participant DB as Third-party game databases
    participant I as Source Index
    participant S as Storage API

    U->>UI: Open Game Search
    loop As the user types
        U->>UI: Enter or edit the title
        UI->>C: Search for the current text
        C->>G: Search games
        G->>DB: Look up matching titles
        DB-->>G: Games and platforms
        G-->>C: Matching games with IDs
        C-->>UI: Search results
        UI-->>U: Show results for the latest query
    end

    U->>UI: Select a game and open Game Details
    UI->>C: Request details and sources for the game and platform
    par Game details
        C->>G: Get game details
        G->>DB: Look up the game by ID
        DB-->>G: Game metadata
        G-->>C: Game details
    and Game sources
        C->>G: Get sources for this user and game
        G->>I: Find candidates in the player's enabled sources
        I-->>G: Matching releases and member paths
        G->>G: Compare with added and pending library files
        G-->>C: Base games, updates and DLC grouped by status
    end
    C-->>UI: Game details and available releases
    UI-->>U: Show added and available games, updates, DLC and save slots

    alt Torrent release
        U->>UI: Select a torrent and debrid provider
        U->>UI: Choose debrid only, Google Drive or Dropbox
    else Direct download
        U->>UI: Choose direct HTTP, Google Drive or Dropbox
    else Manual upload
        U->>UI: Pick a ROM and choose Google Drive or Dropbox
    end
    U->>UI: Add to library
    UI->>C: Submit game, platform, source or ROM bytes, and destination
    C->>G: Add the game with the selected source and destination
    alt Debrid only or direct HTTP
        G->>S: Register the HTTP link or torrent and selected path
        S-->>G: File ID and availability
        G->>G: Save the source reference for on-demand access
    else Google Drive or Dropbox
        G->>S: Import the selected release or store the uploaded ROM
        S->>S: Read the game files and write them to the chosen cloud
        S-->>G: Stored file IDs
        G->>G: Associate the cloud files with the game
    end
    G->>G: Inspect selected files when available before marking playable
    G-->>C: Library entry and acquisition status
    C-->>UI: Game added with current status
    UI-->>U: Show the game in the library
```
