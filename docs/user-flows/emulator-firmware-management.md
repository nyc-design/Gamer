## Emulator and Firmware Management

Arcade API manages emulator releases and each player's firmware. Storage API holds file references. This proposed flow separates publishing emulator packages from uploading personal firmware. PC runners follow [PC Game Installation](pc-game-installation.md).

### Publish an emulator release

A release can offer different packages for Linux ARM64 and AMD64 guests. Package selection uses the environment that runs the emulator. A new release should leave existing sessions on their original packages.

```mermaid
sequenceDiagram
    autonumber
    participant E as Release Manager
    participant A as Arcade API
    participant S as Storage API

    E->>A: Register emulator, platforms, capabilities and version
    loop Each supported runtime target
        E->>A: Supply package, target and launch instructions
        A->>A: Validate target and calculate package digest
        A->>S: Store package file
        S-->>A: Storage file ID and status
        A->>A: Record file ID, size and SHA-256 for the target
    end
    break Package missing or upload incomplete
        A-->>E: Report incomplete release and keep previous default
    end
    E->>A: Enable release and choose default version
    A-->>E: Confirm supported targets and platforms
```

### Identify and store personal firmware

For example, a DS BIOS upload is identified by its contents. The recorded filename is the name the emulator expects. Arcade API stores the match and the RetroBIOS data version so startup can check the record without uploading the file again.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant B as RetroBIOS Adapter
    participant S as Storage API

    U->>C: Choose platform and upload firmware
    C->>A: Submit file for this player
    A->>A: Calculate size, SHA-1, MD5 and CRC32
    A->>B: Identify file against platform data
    B-->>A: Matching names and database version
    break Unknown file or wrong platform
        A-->>C: Report identification failure
        C-->>U: Show which requirement remains unmet
    end
    A->>S: POST /files with bytes and relative firmware path
    S-->>A: Storage file ID and status
    A->>A: Register verified file once storage is available
    A-->>C: Updated firmware inventory
    C-->>U: Show recognized file and compatible platform
```

### Check readiness before save checkout

The Session Builder can show missing requirements early. Arcade API repeats the checks at [session start](session-start.md#1-check-out-saves) before acquiring save leases.

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant A as Arcade API
    participant B as RetroBIOS Adapter
    participant H as Arcade Agent

    C->>A: Validate emulator, platform, version and Arcade
    A->>A: Select enabled release and compatible package
    break No compatible package
        A-->>C: Show supported versions or another Arcade
    end
    opt Emulator has firmware requirements
        A->>B: Read profile for the emulator and platform
        B-->>A: Required files and valid alternatives
        A->>A: Compare requirements with the player's inventory
        break Required firmware missing
            A-->>C: List unmet requirements before checkout
        end
    end
    A-->>C: Emulator and firmware checks passed
    H->>A: Claim cache command after session mount
    A-->>H: Package and firmware paths with digests
    H->>H: Reuse matching files and fetch missing ones
```

### Replace or remove firmware

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant S as Storage API

    U->>C: Choose a replacement or remove a file
    C->>A: Request inventory change
    opt Replacement
        A->>A: Identify replacement and wait for its stored copy
    end
    A-->>C: Show affected emulator requirements
    C-->>U: Confirm the change
    U->>C: Confirm
    C->>A: Apply inventory change
    A->>A: Preserve file references held by active sessions
    opt Old file no longer referenced
        A->>S: Remove obsolete firmware file
        S-->>A: Removal result
    end
    A-->>C: Recomputed readiness
    C-->>U: Show updated firmware status
```
