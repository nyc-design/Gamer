## Save Management

A slot is a named playthrough, such as **Shiny Hunt 1** for Pokémon X. A version records progress within that slot. The Saves API owns the version history, branch decisions and conversion between native files and canonical storage.

### Create or import a slot

The proposed ZIP transport contains `manifest.json` and native files under `files/`. An empty slot needs no stored version. Its first [checkout](session-start.md#1-check-out-saves) still returns a manifest with writable mounts.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant S as Saves API
    participant T as Storage API

    U->>C: Open saves for a game
    C->>S: List slots for the game
    S-->>C: Slots, current versions and checkout state
    C-->>U: Show playthroughs
    U->>C: Name a new slot and choose a starting point
    C->>S: Create slot for the selected game
    alt Start empty
        S->>S: Leave current version unset
    else Start from an existing version
        S->>S: Verify ownership and game, then seed an independent slot
    else Import a save ZIP
        S->>S: Validate native files and normalize the save
        S->>T: Store canonical file under saves/ in the user's cloud
        T-->>S: Storage file ID
        S->>S: Set the first version after storage confirms availability
    end
    S-->>C: New slot and current version, if any
    C-->>U: Offer slot in Session Builder
```

### Restore a version or choose a branch

For example, two sessions start from v1. The first commits v2. A late commit from the second becomes v3 on a branch. The player can keep v2 or switch to v3 without deleting either version.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant S as Saves API

    U->>C: View slot history
    C->>S: Get slot and list its versions
    S-->>C: Current version, branch tips, parents and pins
    C-->>U: Show v2 as current and v3 as an alternative
    alt Keep v2
        U->>C: Leave the slot unchanged
    else Restore v1 or switch to v3
        U->>C: Choose a version to make current
        C->>S: PATCH slot with current_version_id
        S->>S: Validate the selection and preserve the previous line
        S-->>C: Updated current version and branches
        C-->>U: Show the version used on the next checkout
    end
```

Changing the current version does not replace files in an active mount. To play both versions separately, create another slot from one of them. Ending a branch removes its tip from the live branch list and leaves its versions subject to retention.

### Export or pin a version

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant S as Saves API
    participant T as Storage API

    alt Download a save
        U->>C: Select a version or the current slot
        C->>S: Request export
        S->>T: Resolve canonical file by storage file ID
        T-->>S: Download location
        S->>S: Read and convert to the selected export format
        S-->>C: Export bytes
        C-->>U: Download save
    else Change retention
        U->>C: Pin or unpin a version
        C->>S: Update the version pin
        S-->>C: Updated pin state
        C-->>U: Show retention status
    end
```

### Edit or delete a slot

A pin protects a version from automatic pruning. Deleting the entire slot also deletes pinned versions.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant S as Saves API
    participant T as Storage API

    alt Edit slot details
        U->>C: Change name, favorite or tags
        C->>S: PATCH slot metadata
        S-->>C: Updated slot
        C-->>U: Refresh slot details
    else Delete a slot
        U->>C: Select Delete Slot
        C-->>U: Warn that all versions and branches will be removed
        U->>C: Confirm deletion
        C->>S: DELETE slot
        S->>S: Verify ownership and check for an active checkout
        break Slot still checked out
            S-->>C: Reject deletion
            C-->>U: Show active checkout
        end
        S->>S: Mark slot and versions for deletion
        loop Each storage file no longer referenced
            S->>T: Delete file by storage file ID
            T-->>S: Confirm removal
        end
        S->>S: Finish deleting the slot and its versions
        S-->>C: Deletion complete
        C-->>U: Refresh save list
    end
```

For version creation after play, see [Session End](session-end.md). For a lost commit response, see [Session Recovery](session-recovery.md#4-reconcile-save-versions).
