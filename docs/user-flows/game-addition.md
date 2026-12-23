## Add a Game to the Library

```mermaid
sequenceDiagram
    autonumber
    actor U as User
    participant UI as Web App
    participant C as Client API
    participant G as Games API
    participant DB as Third-party game databases
    participant F as User's JSON sources
    participant L as Library API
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
        G->>F: Read the JSON catalogs the user added
        F-->>G: Release titles and download links
        G->>G: Match by store ID or by title and platform
        G-->>C: Matching releases and source types
    end
    C-->>UI: Game details and available releases
    UI-->>U: Show releases and the option to upload a ROM

    alt Torrent release
        U->>UI: Select a torrent and debrid provider
        U->>UI: Choose debrid only, Google Drive or Dropbox
    else Direct download
        U->>UI: Select a release and choose Google Drive or Dropbox
    else Manual upload
        U->>UI: Pick a ROM and choose Google Drive or Dropbox
    end
    U->>UI: Add to library
    UI->>C: Submit game, platform, source or ROM bytes, and destination
    C->>L: Add the game with the selected source and destination
    alt Debrid only
        L->>S: Resolve the torrent and selected file or archive entry
        S-->>L: Provider, torrent hash and file path
        L->>L: Save the source reference for on-demand access
    else Google Drive or Dropbox
        L->>S: Import the selected release or store the uploaded ROM
        S->>S: Read the game files and write them to the chosen cloud
        S-->>L: Stored file IDs
        L->>L: Associate the cloud files with the game
    end
    L-->>C: Library entry
    C-->>UI: Game added
    UI-->>U: Show the game in the library
```
