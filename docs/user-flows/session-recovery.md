## Session Recovery

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant A as Arcade API
    participant H as Arcade Agent
    participant S as Saves API
    C->>A: Check interrupted session
    H->>A: Reconnect and report command results
    A->>A: Reconcile host state and pending commands
    alt Startup interrupted
        A->>A: Resume safe steps or cancel outstanding work
        A->>S: Release unused checkouts after confirmed cancellation
    else Finalization interrupted
        H->>A: Retry outstanding writes and confirm flush
        A->>S: Check prior commit receipts
        A->>S: Retry missing commits with original keys and leases
        S-->>A: Confirm versions or branches and released leases
        H->>A: Confirm unmount and clean cache
        A->>A: Remove finalized files and release Arcade
    end
    A-->>C: Current status or outstanding recovery step
```

Keep the Arcade unavailable for a new session while host state, writes or commits remain uncertain. Preserve the original working files and cache for retry. A stream disconnect alone requires no recovery.
