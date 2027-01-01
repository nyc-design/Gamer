## Arcade Registration

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant H as Arcade Agent
    participant R as Redis
    U->>C: Add an Arcade
    C->>A: Request a single-use enrollment code
    A-->>C: Code for the player
    U->>H: Enter code on the host
    H->>A: Enroll with code and machine details
    A-->>H: Arcade ID and credential
    H->>R: Subscribe to command notifications
    C->>A: List my Arcades
    A->>R: Check active subscribers
    A-->>C: Online status and session availability
    opt Remove Arcade
        C->>A: Revoke the Arcade credential
    end
```

An expired or used code requires a new one. After removal, the agent can no longer claim commands.
