## Session Start Sequence

The [launch request](session-launch.md) returns while startup continues. The agent claims each command when its prerequisites are met.

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant A as Arcade API
    participant H as Arcade Agent
    participant S as Saves API
    participant W as Internal S3
    C->>A: Start selected session
    A->>A: Check Arcade availability and prerequisites
    A->>S: Check out selected save slots
    S-->>A: ZIP files, leases and base versions
    A->>W: Write manifests and native working files
    A-->>C: Session ID and starting status
    H->>A: Claim signed boot and preparation commands
    H->>A: Mount session and request files over WebDAV
    A-->>H: Serve settings and redirect missing packages or games
    H->>A: Report readiness and stream details
    H->>A: Claim launch and report game started
    C->>A: Get session status
    A-->>C: Connection details and pairing PIN
    H->>A: Sync native save changes over WebDAV
    A->>W: Update slot working files
```

Arcade API uses `aioboto3` under `temp/sessions/{session_id}/saves/{slot_id}/` in internal storage. Empty slots start with a manifest only. WebDAV handles requests on demand. See [PC installation](pc-game-installation.md) and [recovery](session-recovery.md).

<details>
<summary>Original session architecture flowcharts</summary>

## Session Start Summary
```mermaid
flowchart TD
    A([User]) --> B[Library Page]
    B --> C[Client API]
    C --> E[Games API]
    B --> D[Game Details Page]
    D --> C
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

## Session Start Detail Flow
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

    subgraph D[Games API]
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
        F5[Controller Mappings, Hotkey Profiles and Shaders Routes]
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

</details>
