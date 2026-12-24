## Session Update

The player can change a [running session](session-start.md#session-start-sequence) without starting a second emulator. The launch game, emulator and existing checkouts stay in place. The session has one controller mapping, hotkey configuration and appearance configuration.

### Change controls, hotkeys or appearance

For example, switching Pokémon X to the LCD 3x shader changes this session. Emulator settings that require a restart belong in [Session Launch](session-launch.md).

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant R as Redis Pub/Sub
    participant G as Arcade Agent

    U->>C: Choose a new session setting
    C->>A: PATCH session configurations
    A->>A: Validate ownership, session state and compatibility
    break Session stopping or change unsupported
        A-->>C: Reject change and keep existing settings
        C-->>U: Explain why the change cannot be applied
    end
    A->>A: Resolve settings and queue apply
    A->>R: Publish nudge
    A-->>C: Update pending
    R-->>G: Commands available
    G->>A: Claim apply
    A-->>G: Signed apply command
    G->>G: Apply settings on the host
    G->>A: Report result
    C->>A: Refresh session details
    A-->>C: Applied, failed or expired
    C-->>U: Show the result
```

### Add a game or tool during play

Adding games and tools would use a proposed session update operation. For example, the player could make another compatible game available to the running emulator or open PokéFinder alongside it.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant D as Games API
    participant S as Saves API

    U->>C: Choose a game, optional save slot or tool
    C->>A: Request additions to the running session
    opt Additional game
        A->>D: Check library access, platform and availability
        D-->>A: Game and file references
    end
    A->>A: Validate live support and tool options before checkout
    break Change requires a different emulator or restart
        A-->>C: Reject additions
        C-->>U: Keep the current session unchanged
    end
    opt New game has a selected slot
        A->>S: Check out one slot for the new game
        S-->>A: Lease and native save ZIP
        A->>A: Prepare the new slot's working files in internal S3
    end
    A->>A: Store pending additions and queue host preparation
    A-->>C: Update pending
```

### Prepare the additions on the host

The existing mount stays in place. The agent follows the same [command delivery and file caching](session-start.md#2-boot-the-host) steps used at startup.

```mermaid
sequenceDiagram
    autonumber
    participant A as Arcade API
    participant G as Arcade Agent
    participant M as rclone
    participant S as Saves API

    G->>A: Claim update commands
    A-->>G: Signed preparation commands
    G->>M: Refresh affected folders
    M->>A: PROPFIND changed paths
    A-->>M: Build listings from updated session records
    G->>G: Cache missing files and prepare selected tools
    alt Preparation succeeds
        G->>G: Expose the game or launch the tool
        G->>A: Report success
        A->>A: Mark additions active
    else Preparation fails before any new save writer starts
        G->>A: Report failure
        A->>A: Remove pending additions only
        opt New slot was acquired
            A->>S: Release only the new unused checkout
        end
    else A new writer may have started
        G->>A: Report uncertain state
        A->>A: Preserve checkout and working files for recovery
    end
```

An added game becomes available without replacing the launch game. If a write may have occurred, use [Session Recovery](session-recovery.md) before releasing its checkout.
