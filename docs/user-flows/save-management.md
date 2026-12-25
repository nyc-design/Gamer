## Save Management

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant S as Saves API
    participant F as Storage API
    U->>C: Open saves for a game
    C->>S: List slots, current versions and checkout state
    U->>C: Create a slot or select an existing one
    alt New slot
        C->>S: Create empty slot or import save files
        opt Imported save
            S->>F: Store normalized save
        end
    else Restore progress
        C->>S: Request version history and branches
        S-->>C: Versions, parents and pins
        U->>C: Choose a version
        C->>S: Set current version for future checkouts
    else Export
        C->>S: Request version and format
        S->>F: Resolve stored save
        S-->>C: Converted download
    end
    C-->>U: Show result
```

An empty slot has no version until its first commit. Changing the current version leaves active mounts unchanged. Players can rename slots and pin versions. Deleting a slot removes its history and branches and is blocked during checkout.
