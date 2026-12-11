## User Flow 1
```mermaid
flowchart TD
    A([User]) --> B[Library Page]
    B --> C[Client API]
    C --> E[Library API]
    B --> D[Game Details Page]
    D --> C
    C --> F[Games API]
    B & D --> G

    subgraph G[Session Builder]
        G1["Game(s) Selection"]
        G2[Save Selection]
        G3[Emulator Selection]
        G4[Runtime Selection]
        G5[Tools Selection]
        G6[Controller Mapping]
        G7[Session Configurations]
    end

    G --> C
    C --> H[Runtime API]
    C --> I[Saves API]
    H --> I
    H --> J
    H --> K[Storage API]
    K --> L[Credentials API]

    subgraph J[Host]
        J1[Runtime Agent]
        J4[WebDAV]
    end
```

## Seassion Start Flow
```mermaid
flowchart LR
    A([User]) --> B

    subgraph B[Session Builder]
        B1["Game(s) Selection"]
        B2[Save Selection]
        B3[Emulator Selection]
        B4[Runtime Selection]
        B5[Tools Selection]
        B6[Controller Mapping]
        B7[Session Configurations]
        B8[Session Launch]
    end

    subgraph C[Client API]
        C1[Library Route]
        C3[Saves Route]
        C4[Runtime Route]
    end

    subgraph D[Library API]
        D1[Library Route]
    end

    subgraph E[Saves API]
        E1[Saves Route]
    end

    subgraph F[Runtime API]
        F1[Session Route]
        F2[Emulator Route]
        F3[Runtime Route]
        F4[Tools Route]
        F5[Configurations Route]
        F6[WebDAV Route]
    end

    subgraph H[Storage API]
        H1[Files Route]
    end

    subgraph J[Host]
        J1[Rclone]
        J2[Runtime Agent]
    end

    B1 --> C1
    C1 --> D1
    B2 --> C3
    B3 & B4 & B5 & B6 & B7 & B8 --> C4
    C3 --> E1
    C4 --> F1 & F2 & F4 & F5

    F6 --> H1 & E1 & D1
    F3 --> G[Redis Pub/Sub]
    J2 --> G
    J2 --> F3
    J1 --> F6
```
