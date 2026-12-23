## Session End Sequence

The player can end a [running session](session-start.md#session-start-sequence) or close the emulator. The Arcade API waits for rclone to finish uploading and for the Saves API to finalize every checkout before releasing the working files.

```mermaid
sequenceDiagram
    actor U as Player
    participant C as Client API
    participant A as Arcade API
    participant G as Arcade Agent
    participant M as rclone
    participant W as Internal S3
    participant S as Saves API
    participant T as Storage API

    alt Player ends the session
        U->>C: End session
        C->>A: Stop session
    else Emulator exits
        G->>A: Report emulator exit
    end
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
    G->>G: Remove session scratch files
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
