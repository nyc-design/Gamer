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
flowchart TD
    Search([Search by title]) --> Client[Client API]
    Client --> Catalog[Games API returns matching games and platforms]
    Catalog --> Pick[Choose a game and platform]
    Pick --> Choice{How do you want to add it?}

    Feeds[Community JSON catalogs] --> Match[Match by store ID or by title and platform]
    Titles[Game catalog IDs and titles] --> Match
    Match --> Index[(Source index by game and platform)]

    Choice -->|Find a download| Options[Library API lists matching releases]
    Index --> Options
    Options --> Release[Choose release, source and debrid provider]
    Release --> Mode{Where should the game live?}
    Mode -->|On demand| Ref[Keep the source URI and file or archive path]
    Mode -->|Save to cloud| Fetch[Resolve the source through the debrid provider]
    Fetch --> Extract[Read the selected game files from the download or archive]
    Extract --> Store[Storage API writes files to the user's cloud]
    Choice -->|Upload my ROM| Upload[Select a local file and confirm the game and platform]
    Upload --> Store
    Store -->|Stored file IDs| Register
    Ref -->|Source reference| Register[Library API registers the game and file locations]
    Register --> Library([Game appears in the user's library])
```

For example, Gamer can match a Digimon Story Time Stranger release in a community catalog to `steam:1984270`. Adding it on demand stores the source reference. When a session needs the files, Gamer checks the Arcade cache first and resolves a fresh provider link on a cache miss. A cloud copy uses the stored files on subsequent launches.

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
