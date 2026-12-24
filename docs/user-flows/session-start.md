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

After [Play](session-launch.md), the Arcade API prepares the saves and queues work for the host. The agent claims each released command through the Arcade API and reports progress and results there.

[Checkout](#1-check-out-saves) · [Boot](#2-boot-the-host) · [Mount](#3-mount-the-session) · [Preparation](#4-prepare-the-emulator-and-stream) · [File delivery](#5-fetch-missing-files) · [Launch](#6-launch-and-connect) · [Save writes](#7-read-and-write-saves)

#### 1. Check out saves

The Arcade API allocates a session ID and uses `aioboto3` to write directly to its internal S3-compatible bucket. Each slot gets a prefix under `temp/sessions/{session_id}/saves/{slot_id}/`. Storage API handles permanent storage separately.

```mermaid
sequenceDiagram
    %%{init: {'themeVariables': {'sequenceNumberColor': '#00554d'}}}%%
    autonumber
    participant C as Client API
    participant A as Arcade API
    participant R as Redis Pub/Sub
    participant S as Saves API
    participant W as Internal S3

    C->>A: Start session
    A->>R: Check agent subscription
    R-->>A: Subscriber count
    A->>A: Validate availability and selections
    break Arcade unavailable or selections invalid
        A-->>C: Reject before checkout
    end
    loop Each selected slot
        A->>S: Check out slot
        S-->>A: Lease, base version and ZIP
        A->>A: Validate manifest and relative paths
        A->>W: Write manifest.json under the slot prefix
        opt Existing save
            A->>A: Extract native files from the ZIP
            A->>W: Write files under files/ by mount ID
        end
    end
    A->>A: Store session, leases and prefix mappings
```

A new slot has a manifest with writable mounts and an empty file list. The first save creates the first file object. Checkout does not build a WebDAV tree.

#### 2. Boot the host

```mermaid
sequenceDiagram
    %%{init: {'themeVariables': {'sequenceNumberColor': '#00554d'}}}%%
    autonumber
    participant C as Client API
    participant A as Arcade API
    participant Q as Command Queue
    participant R as Redis Pub/Sub
    participant G as Arcade Agent

    A->>Q: Queue commands and release boot
    A->>R: Publish nudge
    A-->>C: Session ID and starting status
    R-->>G: Commands available
    G->>A: Claim released commands
    A->>Q: Claim boot
    Q-->>A: Boot command
    A-->>G: Signed boot command
    G->>G: Start or reuse the guest
    G->>A: Report boot result
    A->>Q: Release network and mount
```

#### 3. Mount the session

The network command runs independently. A player on the local network can connect before the tailnet is ready.

```mermaid
sequenceDiagram
    %%{init: {'themeVariables': {'sequenceNumberColor': '#00554d'}}}%%
    autonumber
    participant G as Arcade Agent
    participant M as rclone
    participant A as Arcade API
    participant W as Internal S3

    par Network
        G->>G: Join the tailnet
        G->>A: Report tailnet addresses
    and Mount
        G->>M: Mount session WebDAV
        M->>A: PROPFIND on a session path
        opt Listing includes a save mount
            A->>W: Read manifest and list working files
            W-->>A: Writable mounts and current files
        end
        A->>A: Build only the requested listing
        A-->>M: WebDAV listing
        G->>A: Report mount ready
    end
```

#### 4. Prepare the emulator and stream

Once the mount is ready, the Arcade API releases cache, configure and stream together. Only apply depends on stream. Launch waits for cache, configure and apply.

```mermaid
sequenceDiagram
    %%{init: {'themeVariables': {'sequenceNumberColor': '#00554d'}}}%%
    autonumber
    participant A as Arcade API
    participant G as Arcade Agent
    participant M as rclone
    participant P as Punktfunk

    par Cache
        G->>M: Fetch missing game files and packages
        M-->>G: Files available locally
        G->>A: Report cache ready
    and Configure
        G->>M: Read session configuration
        M->>A: Request configuration over WebDAV
        A-->>M: Configuration files
        M-->>G: Files for the emulator directory
        G->>A: Report configuration ready
    and Stream and apply
        G->>P: Enable pairing
        P-->>G: Pairing PIN and port
        G->>A: Report stream details
        G->>A: Claim released apply command
        A-->>G: Signed apply command
        G->>G: Apply controls, hotkeys and replay settings
        G->>A: Report settings applied
    end
```

#### 5. Fetch missing files

This happens inside the cache step above, once per cache miss. Storage API obtains provider credentials from Credentials API when needed.

```mermaid
sequenceDiagram
    %%{init: {'themeVariables': {'sequenceNumberColor': '#00554d'}}}%%
    autonumber
    participant M as rclone
    participant A as Arcade API
    participant L as Games API
    participant T as Storage API
    participant D as File Provider

    M->>A: Request file over WebDAV
    alt Game file
        A->>L: Request game file URL
        L->>T: Resolve stored file
        T-->>L: Signed URL
        L-->>A: Signed URL
    else Emulator, tool or firmware
        A->>T: Resolve package or firmware
        T-->>A: Signed URL
    end
    A-->>M: HTTP 302 to provider
    M->>D: Follow redirect
    D-->>M: File bytes
```

#### 6. Launch and connect

```mermaid
sequenceDiagram
    %%{init: {'themeVariables': {'sequenceNumberColor': '#00554d'}}}%%
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant G as Arcade Agent
    participant E as Emulator
    participant P as Punktfunk

    A->>A: Release launch when prerequisites finish
    G->>A: Claim launch
    A-->>G: Signed launch command
    G->>E: Launch the game
    G->>A: Report launch progress
    U->>C: Request session details in Session Builder
    C->>A: Get connection details
    A-->>C: Available addresses, port and pairing PIN
    C-->>U: Show connection details
    U->>P: Connect and pair
    E-->>P: Video and audio
    P-->>U: Stream gameplay
    U->>P: Send input
    P->>E: Forward input
```

#### 7. Read and write saves

The Arcade API maps each WebDAV save path to the slot prefix and mount from checkout. For example, Pokémon X's `main` file lives at `files/savedata/main` under that prefix.

```mermaid
sequenceDiagram
    %%{init: {'themeVariables': {'sequenceNumberColor': '#00554d'}}}%%
    autonumber
    participant E as Emulator
    participant M as rclone
    participant A as Arcade API
    participant W as Internal S3

    opt Existing save
        E->>M: Read native save
        M->>A: GET save file
        A->>W: Read working object
        W-->>A: Native bytes
        A-->>M: File contents
        M-->>E: Native save
    end
    E->>M: Create or update a save file
    M->>A: PUT file over WebDAV
    A->>W: Write object under the slot prefix
    W-->>A: Write confirmed
    A-->>M: Acknowledge upload
```

At [session end](session-end.md), the Arcade API packages the flushed working files for the Saves API. The prefix survives until finalization and unmount succeed.
