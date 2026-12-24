## Game Source Management

Players add JSON feeds to discover releases for games in the catalog. Games API owns each player's feed list and the proposed matching index. Storage API gets involved only after the player chooses a file in [Game Addition](game-addition.md).

### Add a JSON feed

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant F as JSON Feed

    U->>C: Enter a source URL
    C->>G: Add source for this player
    G->>G: Validate URL and check for an existing subscription
    G->>F: Fetch the JSON catalog
    F-->>G: Feed name and release entries
    break Fetch fails or the feed format is invalid
        G-->>C: Return a source error
        C-->>U: Show the issue and allow retry
    end
    G->>G: Save subscription and stage entries for matching
    G-->>C: Source ID and indexing status
    C-->>U: Show source and progress
```

### Match releases to games

For example, a feed title can include a release group or edition without a Steam ID. Prefer an explicit store and ID. If only a title is supplied, compare normalized title variants within the appropriate platform and keep distinct editions separate.

```mermaid
sequenceDiagram
    autonumber
    participant G as Games API
    participant D as Game Catalog
    participant I as Source Index

    G->>D: Load catalog IDs, titles, aliases and platforms
    D-->>G: Candidate catalog records
    loop Each release
        alt Store and game ID supplied
            G->>G: Verify the ID and platform
        else Title only
            G->>G: Normalize release metadata and rank compatible matches
        end
        alt One confident match
            G->>I: Store game ID, platform, source and release links
        else Missing or ambiguous match
            G->>I: Keep unmatched entry out of automatic suggestions
        end
    end
    G->>I: Publish completed index for this feed
```

### Browse and refresh sources

Source status describes whether the feed can be read. A successful match says nothing about whether a torrent is cached.

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant I as Source Index
    participant F as JSON Feed

    U->>C: Open game details
    C->>G: Get sources for game and platform
    G->>I: Look up releases in the player's enabled feeds
    I-->>G: Matching release records
    G-->>C: Title, source, size, date and available link types
    C-->>U: Show options or offer manual upload
    U->>C: Refresh a source
    C->>G: Request refresh
    G->>F: Fetch latest catalog
    alt Valid update
        F-->>G: New feed contents
        G->>I: Match entries and replace the previous index
    else Feed unavailable or invalid
        G->>I: Keep last successful index
    end
    G-->>C: Last successful refresh and current errors
    C-->>U: Show refresh result
```

### Disable or remove a source

```mermaid
sequenceDiagram
    autonumber
    actor U as Player
    participant C as Client API
    participant G as Games API
    participant I as Source Index

    U->>C: Disable or remove a source
    C->>G: Update this player's subscription
    G->>I: Exclude the feed from this player's results
    G->>G: Keep existing game and storage file references
    G-->>C: Updated source list
    C-->>U: Refresh available releases
```
