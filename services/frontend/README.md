# Frontend

The Gamer web app, built with React, TypeScript and Vite. The web app calls only the Client API (`services/backend/client_api`).

This app is a scaffold. `src/App.tsx` renders the list of planned pages and nothing else. No page, router, API call or sign-in exists yet.

## Planned pages

The pages come from `docs/gamer-tree.md`.

| Page                       | What the page is for                                           |
| -------------------------- | -------------------------------------------------------------- |
| Library Page               | Browse the user's games and start the Session Builder.         |
| Game Details Page          | Show one game and start the Session Builder for that game.     |
| Game Search Page           | Search for games to add to the library.                        |
| Session Page               | Follow a session while the session loads, and play the stream. |
| Arcades Management Page    | Enroll and manage the user's arcades.                          |
| Save Management Page       | Manage save slots and save versions.                           |
| Tools Page                 | Choose the tools a session can use.                            |
| Configurations Page        | List stored configurations.                                    |
| Configuration Details Page | Edit one stored configuration.                                 |

The Session Builder is not a page. The Session Builder is the sequence of steps (game, save, emulator, arcade, tools, controller mapping, configurations, launch) that `docs/user-flows.md` shows.

## Layout

| Path           | What goes there                                                                                                           |
| -------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `index.html`   | The single HTML page Vite serves.                                                                                         |
| `src/main.tsx` | Mounts `App` on the `#root` element.                                                                                      |
| `src/App.tsx`  | The root component.                                                                                                       |
| `docs/`        | Longer documents about the web app, one topic per file.                                                                   |
| `biome.json`   | Biome formatting and lint rules. `vcs.root` points at the repository root, because the `.gitignore` Biome reads is there. |

Types for Client API responses will be generated from the Client API's OpenAPI document with `openapi-typescript` once the Client API has routes. Do not write response types by hand.

## Run and check

Run these from this folder.

```sh
pnpm install
pnpm dev          # development server
pnpm typecheck    # tsc --noEmit
pnpm check        # Biome formatting and lint, without changing files
pnpm build        # type check, then a production build into dist/
```
