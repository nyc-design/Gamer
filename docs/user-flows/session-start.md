## Session Start Summary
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

### Session Start Sequence

This example follows an emulator session from game selection to the first streamed frames. The Arcade Agent already subscribes to the arcade's Redis channel. The agent claims each released command through the Arcade API and reports progress and results there.

```mermaid
sequenceDiagram
    actor U as Player
    participant B as Session Builder
    participant C as Client API
    participant L as Library API
    participant S as Saves API
    participant A as Arcade API
    participant Q as Command Queue
    participant R as Redis Pub/Sub
    participant G as Arcade Agent
    participant M as rclone
    participant T as Storage API
    participant K as Credentials API
    participant D as File Provider
    participant P as Punktfunk
    participant E as Emulator

    U->>B: Open Session Builder
    B->>C: Request library
    C->>L: List games
    L-->>C: Games and platforms
    C-->>B: Available games
    U->>B: Select games
    B->>C: Request save slots and session options
    par Save selection
        C->>S: List slots for the selected games
        S-->>C: Slots and checkout status
    and Session options
        C->>A: List emulators, arcades, tools and configurations
        A-->>C: Available options and controller mappings
    end
    C-->>B: Show slots and session options
    U->>B: Choose saves, emulator, arcade, tools, controls and settings
    U->>B: Press Play
    B->>C: Submit selections
    C->>A: Start session
    A->>R: Check for an agent subscriber
    R-->>A: Subscriber count
    A->>A: Validate arcade availability and selections
    break Arcade unavailable or selections invalid
        A-->>C: Reject before checkout
        C-->>B: Show why the session cannot start
    end
    loop Each selected save slot
        A->>S: Check out slot
        S-->>A: Lease and current save, if any
    end
    A->>A: Store session and prepare its WebDAV tree
    A->>Q: Queue commands with dependencies and release boot
    A->>R: Publish nudge
    A-->>C: Session ID and starting status
    C-->>B: Show launch progress
    R-->>G: Commands available
    G->>A: Claim released commands
    A->>Q: Claim boot
    Q-->>A: Boot command
    A-->>G: Signed boot command
    G->>G: Start or reuse the guest environment
    G->>A: Report boot result
    A->>Q: Record result and release network and mount

    par Network runs independently
        G->>G: Join the tailnet
        G->>A: Report tailnet addresses
    and Prepare the session
        G->>M: Mount session WebDAV
        M->>A: List session folders
        A-->>M: WebDAV listings
        G->>A: Report mount ready
        A->>Q: Release cache, configure and stream
        par Cache missing files
            loop Each file absent from the Arcade cache
                M->>A: Request file over WebDAV
                alt Game file
                    A->>L: Request game file URL
                    L->>T: Resolve stored file
                else Emulator, tool or firmware
                    A->>T: Resolve package or firmware
                end
                T->>K: Request provider credentials
                K-->>T: Credentials
                alt Game file
                    T-->>L: Signed URL
                    L-->>A: Signed URL
                else Emulator, tool or firmware
                    T-->>A: Signed URL
                end
                A-->>M: HTTP 302 to provider
                M->>D: Follow redirect
                D-->>M: File bytes
            end
            G->>A: Report cache ready
        and Configure emulator
            G->>M: Read session configuration
            M->>A: Request configuration
            A-->>M: Configuration files
            M-->>G: Files for the local emulator directory
            G->>A: Report configuration ready
        and Prepare streaming and controls
            G->>P: Enable pairing
            P-->>G: Pairing PIN and port
            G->>A: Report stream details
            A->>Q: Release apply
            G->>G: Apply controls, hotkeys and replay settings
            G->>A: Report settings applied
        end
        A->>Q: Release launch after cache, configure and apply
        G->>A: Claim launch
        A-->>G: Signed launch command
        G->>E: Launch the game
        E->>M: Read game and save files
        G->>A: Report launch progress
        B->>C: Request session details
        C->>A: Get connection details
        A-->>C: Available addresses, port and pairing PIN
        C-->>B: Connection details for the player
        U->>P: Connect and pair
        E-->>P: Video and audio
        P-->>U: Stream gameplay
        U->>P: Send input
        P->>E: Forward input
        opt Game writes a save
            E->>M: Write native save files
            M->>A: Upload changes over WebDAV
            A->>S: Record working files for the checkout
        end
    end
```
