## Emulator and Firmware Management

```mermaid
sequenceDiagram
    autonumber
    participant E as Release Manager
    participant C as Client API
    participant A as Arcade API
    participant F as Storage API
    E->>A: Publish emulator version and supported targets
    A->>F: Store packages with digests
    F-->>A: Package references and availability
    C->>A: Upload or replace personal firmware
    A->>A: Identify firmware and compatible platforms
    A->>F: Store recognized firmware
    F-->>A: Firmware reference and status
    C->>A: Check selected emulator and platform
    A-->>C: Compatible guest package and missing requirements
```

Keep the previous package or firmware until its replacement is available. Recheck readiness after removal and before [save checkout](session-start.md).
