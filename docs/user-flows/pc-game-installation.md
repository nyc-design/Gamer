## PC Game Installation

A game can be available in the [library](library-management.md) before it is installed on a particular Arcade. This proposed host flow expands [session startup](session-start.md) for PC games. The Arcade API chooses the runner. PC games skip emulator selection, firmware checks, emulator settings and save states.

### Choose the runner and check this Arcade

The Games API records how the game runs (`portable`, `repack` or `steam`) separately from where its bytes live. For example, moving a repack from a debrid provider to Google Drive leaves its installation steps unchanged.

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant A as Arcade API
    participant G as Games API
    participant H as Arcade Agent
    participant L as Local Data Disk

    C->>A: Start session with launch game and Arcade
    A->>G: Read source, platform, release and file references
    G-->>A: Game details and Steam app ID when known
    A->>A: Select compatible runner and validate availability
    break No compatible runner or source unavailable
        A-->>C: Explain the launch blocker before checkout
    end
    A->>A: Queue startup with install only for repack or Steam
    A-->>C: Session starting
    H->>A: Claim cache after boot and mount
    A-->>H: Signed cache command with requested release
    H->>L: Check for matching complete content
    L-->>H: Reusable files or missing content
    H->>A: Report cache progress
```

### Prepare the playable files

The agent runs signed commands in the guest. On a cache miss, [file delivery](session-start.md#5-fetch-missing-files) supplies the portable files or installer. A Steam entry uses the player's Steam library on the data disk.

```mermaid
sequenceDiagram
    autonumber
    participant A as Arcade API
    participant H as Arcade Agent
    participant P as PC Runner
    participant L as Local Data Disk

    alt Portable
        H->>L: Cache and extract missing game files
        H->>A: Report cache ready and skip install
    else Repack or Steam
        opt Repack installation missing
            H->>L: Cache missing installer files
        end
        H->>A: Report cache ready and claim install
        A-->>H: Signed install command
        alt Matching installation already complete
            H->>L: Verify installed launch target
        else Repack
            H->>P: Run installer in the guest
            P->>L: Write game into a staging folder
        else Steam
            H->>P: Request install by Steam app ID
            P->>L: Download or update the Steam library
        end
        break Sign-in, user input or installer repair required
            H->>A: Report blocker and withhold launch
        end
        H->>L: Verify installed files and mark complete
        H->>A: Report install result
    end
```

### Resolve the launch target and restore saves

For Digimon Story Time Stranger, the Steam app ID is `1984270`. Steam launches by app ID. For a portable or installed copy, use the release's saved executable path when valid. Multiple candidates require a player choice.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant H as Arcade Agent
    participant P as PC Runner

    opt Non-Steam executable path missing or ambiguous
        H->>A: Report candidates inside the game directory
        A-->>C: Request executable selection
        C-->>U: Show candidate paths
        U->>C: Choose the game executable
        C->>A: Save validated relative path for this release
    end
    A->>A: Wait for game files and remaining startup prerequisites
    H->>A: Claim launch
    A-->>H: Signed launch command and save mount bindings
    H->>P: Prepare the game directory and user environment
    opt A save slot was selected
        H->>P: Bind writable save paths to the session mount
    end
    H->>P: Start executable or launch Steam app
    P-->>H: Game process started
    H->>A: Report launch progress
```

At [session end](session-end.md), keep reusable installations within the Arcade's retention budget. Save files and account credentials stay outside shared packages. A missing installation can be rebuilt on the next launch.
