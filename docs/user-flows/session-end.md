## Session End Sequence

Only **End Session** in the web app triggers this flow. A Punktfunk disconnect or emulator exit leaves the session open.

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant A as Arcade API
    participant H as Arcade Agent
    participant S as Saves API
    participant F as Storage API
    C->>A: End session
    H->>A: Claim stop and flush commands
    H->>A: Sync remaining writes through WebDAV
    H->>A: Confirm flush complete
    loop Each checked-out slot
        A->>S: Commit working ZIP with lease and base version
        S->>F: Store changed save when needed
        S-->>A: Confirm version or branch and lease release
    end
    H->>A: Claim unmount and cleanup
    H->>A: Confirm unmount and local cleanup
    A->>A: Remove finalized working files and release Arcade
    A-->>C: Session ended
```

A failed flush, commit or unmount blocks cleanup. See [recovery](session-recovery.md).

### What stays on the Arcade

Keep reusable packages by digest within the cache budget. Evict oversized inactive packages first, then least recently used inactive packages. Remove session files and temporary rclone data only after successful sync.
