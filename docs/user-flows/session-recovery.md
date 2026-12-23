## Session Recovery

Recovery starts from the last confirmed step of [session start](session-start.md#session-start-sequence) or [session end](session-end.md). A disconnected player, an unreachable agent and a game that exited need different responses.

| What the player sees | What Gamer checks |
| --- | --- |
| Stream disconnected | [Is the original game still running?](#1-reconnect-the-player) |
| Session stuck starting | [Did the agent claim the command?](#2-recover-an-interrupted-start) |
| Arcade offline or restarted | [What survived on the host?](#3-reconcile-the-agent-and-host) |
| Save upload stuck | [Are there local writes left?](#4-recover-pending-writes) |
| Save confirmation missing | [Which slots were committed?](#5-reconcile-save-versions) |
| Previous session still stopping | [Can the Arcade accept another launch?](#6-finish-cleanup-before-reuse) |

These sequences propose how Gamer should handle the [open recovery questions](../arcade-architecture.md#open-questions). Command claims, markers and lost results follow the [Arcade Agent contract](https://github.com/nyc-design/Gamer-Arcade/blob/main/contract/README.md). Retry decisions belong to the Arcade API. The agent reports local state and runs signed commands.

### 1. Reconnect the player

Losing the stream alone does not trigger stop, another checkout or a second launch.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant P as Punktfunk

    U->>C: Reconnect to the existing session
    C->>A: Request status and connection details
    alt Game running and stream available
        A-->>C: Current address, port and pairing details
        C-->>U: Offer reconnect
        U->>P: Reconnect to the same game
        P-->>U: Resume streaming
    else Host state unknown
        A-->>C: Await agent reconciliation
        C-->>U: Show last confirmed progress
    else Emulator exited
        A->>A: Resume session end
        A-->>C: Return current save and cleanup progress
    end
```

### 2. Recover an interrupted start

A claim deadline applies only while a released startup command is unclaimed. On the next status read or claim, also check for commands already marked expired whose session transition was interrupted.

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant A as Arcade API
    participant Q as Command Queue
    participant S as Saves API

    C->>A: Request startup progress
    A->>Q: Check claims, deadlines and recorded results
    alt Still eligible for claim
        A-->>C: Show current startup step
    else Claimed with no result
        A-->>C: Wait for the agent to report its state
    else Required step failed or expired
        A->>Q: Block dependent startup commands
        alt No writer started and no save changes are pending
            A->>S: Release each acquired lease without a new version
            S-->>A: Confirm releases
            A->>A: Clean up partial setup and record failure
        else A writer may have run
            A->>A: Reconcile the host before any cleanup
        end
        A-->>C: Show failed step and recovery progress
    end
```

If checkout fails midway, release only the leases this session acquired. A failed tailnet connection alone does not block local play.

### 3. Reconcile the agent and host

While the host is unreachable, keep the session record and working objects. A stop request can still queue cleanup. A missing Redis subscriber cannot establish that the emulator stopped.

```mermaid
sequenceDiagram
    autonumber
    participant G as Arcade Agent
    participant A as Arcade API
    participant H as Guest environment

    G->>A: Reconnect and claim commands
    A-->>G: Previously claimed and newly released commands
    loop Each previously started command
        G->>H: Check boot ID, unit and saved result
        alt Same boot and unit running
            G->>H: Resume reading output from saved position
            G->>A: Forward markers with sequence numbers
            A->>A: Ignore duplicate markers
        else Result available
            G->>A: Report recorded result
        else Boot changed or unit vanished without a result
            G->>A: Report lost without replaying the command
        end
    end
    A->>A: Reconcile results with any pending stop request
```

If the game is still running and no stop was requested, offer reconnection. If the game exited, resume session end. If launch was lost, establish whether any writer remains and inspect the original cache before attempting a flush. Never start a second emulator to test the first.

### 4. Recover pending writes

The host's rclone write cache can contain newer files than Arcade API's internal S3 prefix. Keep both until the upload outcome is known.

```mermaid
sequenceDiagram
    autonumber
    participant A as Arcade API
    participant G as Arcade Agent
    participant M as rclone
    participant W as Internal S3

    A-->>G: After writers stop, inspect the original mount
    alt Mount stopped but cache survives
        G->>M: Remount the same session with its original cache
    else Cache missing and no confirmed flush
        G->>A: Report that local progress cannot be verified
        break Possible data loss
            A->>A: Retain server files and flag for review
        end
    end
    G->>M: Retry flush
    M->>A: Send pending WebDAV writes
    A->>W: Persist changes under the original slot prefixes
    W-->>A: Confirm writes
    A-->>M: Acknowledge uploads
    alt Queue drained and no upload errors
        G->>A: Confirm flush for this session
    else Upload failed or outcome uncertain
        G->>A: Report failure and keep the mount for retry
    end
```

If the host never returns, show the last committed version separately from any unverified working files. Do not silently promote a partial upload or discard the only recoverable copy. Permanent host loss needs an explicit recovery decision.

### 5. Reconcile save versions

After a confirmed flush, resume each checkout independently. The proposed commit contract needs a durable receipt keyed by checkout and snapshot identity so a lost response cannot create a duplicate version.

```mermaid
sequenceDiagram
    autonumber
    participant A as Arcade API
    participant W as Internal S3
    participant S as Saves API

    loop Each slot without a confirmed outcome
        A->>S: Check the original commit receipt
        alt Already finalized
            S-->>A: Return recorded outcome
        else No commit recorded
            A->>W: Read flushed manifest and working files
            W-->>A: Native files and mount mappings
            A->>S: Retry ZIP with same commit key, lease and base version
            alt Unchanged save
                S-->>A: Confirm no new version
            else Changed save and base still current
                S-->>A: Confirm new current version
            else Changed save and base diverged
                S-->>A: Confirm branch and preserve current version
            end
        else Outcome unavailable
            S-->>A: Retry later
        end
    end
```

Saves API decides whether a late upload is accepted. A rejected commit or missing confirmation blocks cleanup. Never release a newer session's lease. For example, if Pokémon X was finalized before a timeout but Digimon was not, reuse the Pokémon receipt and retry only Digimon.

### 6. Finish cleanup before reuse

A retry resumes at the first unfinished cleanup step. Stop, flush, unmount and shutdown remain eligible after an outage.

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant A as Arcade API
    participant G as Arcade Agent
    participant W as Internal S3

    A->>A: Resume cleanup from recorded session state
    break Session has unresolved writes or checkouts
        A-->>C: Show pending recovery and block new launches
    end
    A-->>G: Finish or verify the previous unmount
    G->>G: Verify mount detached and write cache clean
    break Cleanup cannot be confirmed
        G->>A: Retain session files and report failure
        A-->>C: Keep launch blocked
    end
    G->>A: Confirm cleanup and package reference release
    A->>W: Delete only finalized session prefixes
    W-->>A: Confirm cleanup
    A->>A: Record the previous session's terminal state
    opt Environment shutdown already in progress
        G->>A: Report shutdown result before next boot
    end
    A-->>C: Allow a fresh launch request
```

Normal cleanup runs even if nobody requests another session. The shared [package cache](session-end.md#what-stays-on-the-arcade) follows its retention budget across recovery. A delayed command for an old session must never operate on the new session's mount.
