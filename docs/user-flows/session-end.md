## Session End Sequence

The player ends a [running session](session-start.md#session-start-sequence) by selecting **End Session** in the Gamer web app. Closing the emulator or disconnecting from Punktfunk does not trigger this flow. The Arcade API waits for rclone to finish uploading and for the Saves API to finalize every checkout before releasing the working files.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant G as Arcade Agent
    participant M as rclone
    participant W as Internal S3
    participant S as Saves API
    participant T as Storage API

    U->>C: Select End Session in the web app
    C->>A: Stop session
    A->>A: Mark session stopping and queue stop and flush
    G->>A: Claim stop
    A-->>G: Signed stop command
    G->>G: Close the emulator if running and wait for exit
    G->>G: Stop tools and streaming
    G->>A: Report stop complete and claim flush
    A-->>G: Signed flush command
    G->>M: Flush pending writes and wait for uploads
    M->>A: Upload remaining files through session WebDAV
    A->>W: Persist pending writes under each slot prefix
    W-->>A: Writes confirmed
    A-->>M: Acknowledge uploads
    break Flush fails
        G->>A: Report flush failure
        Note over A,M: Keep the mount, cache and environment for retry
    end
    M-->>G: Upload queue empty
    G->>A: Confirm flush complete

    loop Each unfinalized save slot
        A->>W: Read slot manifest and current working files
        W-->>A: Manifest and native file bytes
        A->>A: Refresh file list and hashes, then package ZIP
        A->>S: Commit ZIP with lease ID and base version
        S->>S: Validate checkout and normalize save data
        opt Save content changed
            S->>T: Upload canonical save
            T-->>S: Storage reference
            S->>S: Create a version or branch if the base diverged
        end
        break Validation or storage fails
            S-->>A: Report failure
            Note over A,S: Retain working files and defer cleanup
        end
        S->>S: Release lease
        S-->>A: Confirm finalization
    end

    A->>A: Queue unmount after all slots are finalized
    G->>A: Claim unmount
    A-->>G: Signed unmount command
    G->>M: Unmount session WebDAV
    M-->>G: Unmount complete
    G->>G: Verify the rclone write cache is clean
    break Pending writes cannot be ruled out
        G->>A: Report unmount failure and keep session files for retry
    end
    G->>G: Lock the package store and protect other sessions' packages
    opt Shared cache exceeds the retention budget
        G->>G: Evict oversized inactive packages first<br/>then the least recently used inactive packages
    end
    G->>G: Release this session's package references
    G->>G: Remove the session directory and temporary rclone cache
    G->>A: Confirm cleanup
    A->>W: Delete objects under the finalized slot prefixes
    W-->>A: Cleanup confirmed
    A->>A: Mark session ended
    opt No other session is starting, running or stopping
        A->>A: Queue environment shutdown
    end
    C->>A: Get session status
    A-->>C: Ended
    C-->>U: Session ended
```

If a commit fails or its response is lost, the Arcade API keeps the working files and checks which slots still need finalization before retrying. Cleanup stays blocked until every checkout is confirmed.

### What stays on the Arcade

The shared package store survives unmount. The next session can reuse games, emulators, tools and firmware with matching SHA-256 digests. The [cache procedure](https://github.com/nyc-design/Gamer-Arcade/blob/main/procedures/cache.py) defaults to a **40 GiB** retention budget (`store_budget_gb`). Active packages can exceed that budget.

During [unmount](https://github.com/nyc-design/Gamer-Arcade/blob/main/procedures/unmount.py), [release_packages](https://github.com/nyc-design/Gamer-Arcade/blob/main/procedures/package_store.py) stops evicting once the store fits the budget or only active packages remain. For example, if a 50 GiB game is the only cached package and its last session ends, the default budget evicts it. A 10 GiB game in the same situation stays cached.
