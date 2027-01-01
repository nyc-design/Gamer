## Library Management

| Source| Destination | When Play becomes available |
| --- | --- | --- |
| Cached torrent | Debrid | The provider can serve the selected file |
| Uncached torrent | Debrid | Caching finishes and the selected file is accessible |
| HTTP | Direct | A usable link can be resolved |
| HTTP | Cloud | The destination upload completes |
| Cached torrent | Cloud | The destination upload completes |
| Uncached torrent | Cloud | Caching finishes, then the destination upload completes |

```mermaid
sequenceDiagram
    autonumber
    participant C as Client API
    participant G as Games API
    participant F as Storage API
    participant A as Arcade API
    C->>G: Add or replace a release
    G->>F: Register HTTP or torrent source, or upload ROM
    F-->>G: File ID and status
    G-->>C: Library entry and readiness
    opt Cloud copy from a remote source
        G->>F: Once readable, copy selected file to cloud
        F-->>G: Destination file ID
    end
    loop While caching or uploading
        G->>F: Check pending file status
        F-->>G: Progress, availability or failure
    end
    C->>G: Refresh library
    G-->>C: Playable when all required files are ready
    A->>G: Request game file on cache miss
    G->>F: Resolve current file link
    G-->>A: Temporary file location
```

Keep the previous release on failure. Active sessions retain their original files. Removing a game preserves saves and only deletes unreferenced cloud files when explicitly requested.
