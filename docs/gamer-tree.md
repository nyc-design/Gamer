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
    library_api
      library-route
    games_api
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

A scaffold is a service that starts and answers `GET /healthz`, with the shared folder layout and one passing test, and no routes.

| Service | Folder | Status on `main` |
|---|---|---|
| Shared package | `services/backend/gamer_shared` | Ported from WatchParty-Link and tested. |
| Client generator | `services/backend/scripts` | Working. Writes `gamer_shared/clients/`. |
| Client API | `services/backend/client_api` | Scaffold. |
| Library API | `services/backend/library_api` | Scaffold. |
| Games API | `services/backend/games_api` | Scaffold. |
| Storage API | `services/backend/storage_api` | Scaffold. |
| Credentials API | `services/backend/credentials_api` | Scaffold. |
| RomM API | `services/backend/romm_api` | Scaffold. |
| Saves API | `services/backend/saves_api` | Scaffold. Routes are stubbed on the branch `saves-api` (pull request 30). |
| Arcade API | `services/backend/arcade_api` | Scaffold. Routes are stubbed and `start_session` is implemented on the branch `arcade-api` (pull request 29). |
| Frontend | `services/frontend` | Scaffold: a Vite and React app that lists the planned pages. |
