## User Flow 1
```mermaid
flowchart TD
    A([User]) --> B[Library Page]
    B --> C[Client API]
    C --> E[Library API]
    B --> D[Game Details Page]
    D --> C
    C --> F[Games API]
    B & D --> G

    subgraph G[Session Builder]
        G1["Game(s) Selection"]
        G2[Save Selection]
        G3[Emulator Selection]
        G4[Arcade Selection]
        G5[Tools Selection]
        G6[Controller Mapping]
        G7[Session Configurations]
    end

    G --> C
    C --> H[Arcade API]
    C --> I[Saves API]
    H --> I
    H --> J
    H --> K[Storage API]
    K --> L[Credentials API]

    subgraph J[Host]
        J1[Arcade Agent]
        J2[Rclone]
    end
```

## Add a Game to the Library

```mermaid
sequenceDiagram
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

## Session Start Flow
```mermaid
flowchart LR
    A([User]) --> B

    subgraph B[Session Builder]
        B1["Game(s) Selection"]
        B2[Save Selection]
        B3[Emulator Selection]
        B4[Arcade Selection]
        B5[Tools Selection]
        B6[Controller Mapping]
        B7[Session Configurations]
        B8[Session Launch]
    end

    subgraph C[Client API]
        C1[Library Route]
        C2[Saves Route]
        C3[Arcade Route]
    end

    subgraph D[Library API]
        D1[Library Route]
    end

    subgraph E[Saves API]
        E1[Saves Route]
    end

    subgraph F[Arcade API]
        F1[Session Route]
        F2[Emulator Route]
        F3[Arcade Route]
        F4[Tools Route]
        F5[Configurations Route]
        F6[WebDAV Route]
    end

    subgraph H[Storage API]
        H1[Files Route]
    end

    subgraph J[Host]
        J1[Rclone]
        J2[Arcade Agent]
        J3[Emulator]
        J4[Punktfunk]
    end

    G[Redis Pub/Sub]
    K[(Command Queue)]
    L[Credentials API]
    M[(Object Storage / Providers)]

    B1 --> C1
    C1 --> D1
    B2 --> C2
    B3 & B4 & B5 & B6 & B7 & B8 --> C3
    C2 --> E1
    C3 --> F1 & F2 & F4 & F5

    F1 -->|check out save| E1
    F1 -->|queue session commands| K
    F1 -->|publish nudge| G
    F3 -->|pending commands, results| K

    F6 --> H1 & E1 & D1
    H1 --> L
    J2 -->|subscribe| G
    J2 -->|fetch commands, report markers| F3
    J2 -->|run scripts: mount, cache, launch| J1 & J3 & J4
    J1 -->|WebDAV listings and save writes| F6
    J1 -->|302 redirect, file bytes| M
    J3 -->|reads games, writes saves| J1
    J4 -->|capture, input| J3
    A -.->|stream| J4
```
