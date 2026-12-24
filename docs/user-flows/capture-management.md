## Capture Management

Screenshots and replay clips belong to the save slot used for play. They remain available even if [ending the session](session-end.md) creates no new save version.

### Take a screenshot or save a replay

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant H as Arcade

    alt Web app
        U->>C: Take screenshot or save replay
        C->>A: Request action for the active session
        A->>A: Check session ownership and action availability
        break Action unavailable
            A-->>C: Explain why the action cannot run
            C-->>U: Show the issue
        end
        A->>A: Queue action
        H->>A: Claim action
        A-->>H: Signed action command
    else Configured hotkey
        U->>H: Trigger capture locally
    end
    alt Screenshot
        H->>H: Capture the current frame
    else Save replay
        H->>H: Save a clip from the OBS replay buffer
    end
    H->>H: Close the file in /outputs/captures/ and trigger immediate sync
```

### Store the capture during play

```mermaid
sequenceDiagram
    autonumber
    participant H as Arcade
    participant A as Arcade API
    participant S as Saves API
    participant F as Storage API

    H->>A: Sync the completed capture through session WebDAV
    A->>A: Identify the player and save slot from the session
    A->>S: Submit capture file and slot context
    S->>F: Store the file in the player's cloud storage
    alt Storage succeeds
        F-->>S: Stored file reference
        S->>S: Record the capture against the slot
        S-->>A: Capture saved
        A-->>H: Confirm sync
    else Storage fails
        F-->>S: Storage error
        S-->>A: Capture not saved
        A-->>H: Report failed sync for retry
    end
```

### Browse, download or edit a capture

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant S as Saves API
    participant F as Storage API

    U->>C: Open captures for a save slot
    C->>S: List the player's captures for this slot
    S-->>C: Screenshots and clips
    C-->>U: Show gallery
    U->>C: Select a capture
    C->>S: Get capture details
    S-->>C: Capture metadata
    C-->>U: Show details and available actions
    alt View or download
        U->>C: Open or download the file
        C->>S: Request the selected capture file
        S->>F: Resolve the stored file
        F-->>S: File access or availability error
        S-->>C: Download or error
        C-->>U: Display, save or show the issue
    else Edit
        U->>C: Submit metadata changes
        C->>S: Update the selected capture
        S-->>C: Updated details
        C-->>U: Refresh the gallery entry
    end
```

### Delete a capture

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant S as Saves API
    participant F as Storage API

    U->>C: Confirm deletion of a screenshot or clip
    C->>S: Delete the selected capture
    S->>S: Check ownership and identify the stored file
    S->>F: Remove the capture file
    alt File removed or already absent
        F-->>S: File absent
        S->>S: Remove only the capture record
        S-->>C: Deletion complete
        C-->>U: Remove the gallery entry
    else Storage error
        F-->>S: Deletion failed
        S-->>C: Keep capture record for retry
        C-->>U: Show failure and offer retry
    end
```
