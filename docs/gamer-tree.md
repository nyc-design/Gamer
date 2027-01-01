## Proposed File Tree

The tree lists each service and the routes or pages planned for that service. The status table below says how far each service has come.

```tree

services
  backend
    gamer_shared
      cache
      clients
      contracts
      core
      database
      dependencies
      http
      middleware
      pagination
      runtime.py
    client_api
      session-route
      configurations-route
      library-route
      search-route
      games-route
      saves-route
    games_api
      library-route
    storage_api
      files-route
    credentials_api
    saves_api
      saves-route
      captures-route
    arcade_api
      session-route
      arcade-route
    romm_api
    scripts
  frontend
    game-details-page
    library-page
    session-page
    arcades-management-page
    save-management-page
    game-search-page
    tools-page
    configurations-page
    configuration-details-page

```

The Arcade Agent, the Gamer image and the command scripts that run on an arcade are not in this repository. They are in `nyc-design/Gamer-Arcade`.

## Status

A scaffold is a service that starts and answers `GET /healthz`, with the shared folder layout and one passing test, and no routes. Stubs means that every endpoint of the service's capability note is a typed route function that answers 501, and that the database models and contracts are empty classes.

| Service | Folder | Status on `main` |
|---|---|---|
| Shared package | `services/backend/gamer_shared` | Ported from WatchParty-Link and tested. |
| Client generator | `services/backend/scripts` | Working. Writes `gamer_shared/clients/`. |
| Client API | `services/backend/client_api` | Stubs: 126 endpoints. |
| Games API | `services/backend/games_api` | Stubs. |
| Storage API | `services/backend/storage_api` | Stubs. |
| Credentials API | `services/backend/credentials_api` | Stubs. |
| RomM API | `services/backend/romm_api` | Scaffold. |
| Saves API | `services/backend/saves_api` | Stubs. The branch `saves-api` (closed pull request 30) holds an older design, kept to copy from. |
| Arcade API | `services/backend/arcade_api` | Stubs. The branch `arcade-api` (closed pull request 29) holds an older design with `start_session` implemented, kept to copy from. |
| Frontend | `services/frontend` | Scaffold: a Vite and React app that lists the planned pages. |
