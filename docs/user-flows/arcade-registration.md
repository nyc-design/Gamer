## Arcade Registration

The player installs the Arcade Agent on the host. The Gamer web app issues a one-time code that links the machine to the player's account.

### Enroll the host

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant G as Arcade Agent

    U->>C: Select Add Arcade
    C->>A: POST /api/sessions/arcades/enrollment-codes
    A->>A: Store a single-use code for this player
    A-->>C: Code and expiration
    C-->>U: Display code in the web app
    U->>G: Enter the code on the host
    G->>A: POST /api/arcades/enroll with code, name, OS, CPU and agent version
    alt Code valid
        A->>A: Consume code and register the Arcade
        A->>A: Store a hash of the new credential
        A-->>G: Arcade ID, credential, Redis URL and channel
        G->>G: Save connection settings locally
    else Unknown, expired or used code
        A-->>G: 403 Forbidden
        G-->>U: Request a new code from the web app
    end
```

### Show the Arcade in Session Builder

The agent authenticates subsequent API calls with its Arcade credential. The Arcade API checks the Redis subscription when listing machines and again at [session start](session-start.md#1-check-out-saves).

```mermaid
sequenceDiagram
    autonumber
    participant G as Arcade Agent
    participant R as Redis Pub/Sub
    participant A as Arcade API
    participant C as Client API
    actor U as Player

    G->>R: Subscribe to the assigned Arcade channel
    G->>A: Claim pending commands using the credential
    A-->>G: Claimed commands or empty list
    U->>C: Open Arcade selection
    C->>A: GET /api/sessions/arcades
    A->>R: PUBSUB NUMSUB for registered Arcades
    R-->>A: Subscriber counts
    A-->>C: Machines with online and session status
    C-->>U: Show which Arcades can start a session
```

### Remove the Arcade

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant G as Arcade Agent

    U->>C: Remove the Arcade
    C->>A: DELETE /api/sessions/arcades/{arcade_id}
    A->>A: Verify ownership and revoke the credential
    A-->>C: Removal confirmed
    C-->>U: Refresh Arcade list
    G->>A: Next request using the old credential
    A-->>G: 401 Unauthorized
    G->>G: Stop requesting commands until enrolled again
```
