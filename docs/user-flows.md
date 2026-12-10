## User Flow 1
```mermaid
flowchart TD
    A([User]) --> B[Gamer Library]
    B --> C[Game Details]

    C --> D[Select Version / DLCs]
    C --> E[Select Emulator]
    C --> F[Select Save]
    C --> G[Select Runtime]
    C --> H

    subgraph H[Select Configurations]
        H1[Emulator Configs]
        H2[Shaders]
        H3[Bezels / Overlays]
        H4[Controller Mapping]
        H5[Hotkeys]
        H6[Tools]
    end

    D & E & F & G & H --> I[Launch Game on Runtime]
    I --> J[Stream into Runtime]
```
