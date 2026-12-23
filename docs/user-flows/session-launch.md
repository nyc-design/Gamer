## Session Launch Sequence

The player chooses what to play and where to run it. Pressing Play sends one request to the Arcade API, where [session startup](session-start.md#session-start-sequence) begins.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant B as Session Builder
    participant C as Client API
    participant L as Library API
    participant S as Saves API
    participant A as Arcade API

    U->>B: Open Session Builder
    B->>C: Request library
    C->>L: List games
    L-->>C: Games and platforms
    C-->>B: Available games
    U->>B: Select games
    B->>C: Request save slots and session options
    par Save selection
        C->>S: List slots for the selected games
        S-->>C: Slots and checkout status
    and Session options
        C->>A: List emulators, arcades, tools and configurations
        A-->>C: Available options and controller mappings
    end
    C-->>B: Show slots and session options
    U->>B: Choose saves, emulator, arcade, tools, controls and settings
    U->>B: Press Play
    B->>C: Submit selections
    C->>A: Start session
```
