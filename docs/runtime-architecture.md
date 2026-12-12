# Gamer Runtime architecture

Status: agreed design, 2026-12-10. Nothing here is implemented yet. The research behind the execution-environment decision is in [research/runtime-environment-2026-12.md](research/runtime-environment-2026-12.md). The LikeC4 model for this design is the Runtime API in `.likec4/models/backend/runtime-api/` and the host in `.likec4/models/host/runtime-host.c4`, with flows in `.likec4/views/flows/`.

## Summary

The Gamer Runtime is a small Rust agent that runs on every machine that plays games. It holds no Gamer business logic. The Runtime API decides everything and sends the agent signed Python scripts to run. The scripts report their own progress and results through marker lines that the agent forwards.

Files reach the machine through one rclone mount of a **session WebDAV** that the backend presents for each session. The WebDAV lists exactly the files a session needs: emulators, games, firmware, configs and saves. File reads redirect to presigned storage URLs, so game bytes never pass through the backend. Save writes go to the Save API through the same mount, so Sigil runs on the server.

The loop on the machine is:

1. Redis tells the agent that work is waiting, or the agent's periodic check finds it.
2. The agent claims its released commands from the Runtime API.
3. The agent verifies each script's signature and runs it.
4. The script prints progress and result markers, and the agent forwards them to the Runtime API.
5. The Runtime API records the result and releases the commands that depended on it.

## Execution environment per host OS

| Host | Where the runtime runs | Streaming |
|---|---|---|
| Linux PCs, mini PCs and cloud GPU VMs | A container per session, holding the agent's script runner, rclone, Punktfunk, a headless gamescope and the emulator | Punktfunk inside the container, with NVENC, VA-API or Vulkan Video |
| Windows | Natively on the host | Punktfunk's Windows host, with its own virtual display driver and NVENC, AMF or QSV |
| macOS (Apple silicon) | Natively on the host, with native arm64 emulator builds | Punktfunk's macOS host, with VideoToolbox |

A Linux VM on Windows or macOS was ruled out. On Windows, Linux guests get Vulkan only through Mesa's non-conformant Dozen layer, and the stock WSL kernel has no `CONFIG_UHID` for virtual DualSense and Switch Pro pads. On macOS, no Linux guest can reach a hardware video encoder. Guesthouse was ruled out as too young and too narrow. The research document has the evidence.

Running natively does not take over the user's screen, because Punktfunk creates a virtual display for each session. It does need a logged-in user on Windows and macOS, and game windows share that user's desktop session.

## Components on a runtime machine

| Component | Role |
|---|---|
| **Gamer Runtime agent** (Rust) | Listens for Redis notifications, fetches commands, verifies signatures, runs scripts, forwards markers, cancels scripts. |
| **uv** with a managed Python | Runs command scripts. `uv python install` provides the same self-contained Python on all three OSes, so the user's own Python never matters. |
| **rclone** | Mounts the session WebDAV with a full local cache, and exposes its remote-control API for flushing and refreshing. |
| **Punktfunk** | Virtual displays, virtual input, capture, encode and transport. |
| **Emulators and games** | Run from the mount's cache, or from local extracted copies for archived games. |

The agent's Linux build runs on the host and starts per-session containers through scripts. The same agent binary is built for Windows, macOS and Linux, on x86-64 and arm64.

## The session WebDAV

### Namespace

Each session sees one directory tree, built by the Runtime API from the session's records:

```
/emulators/<emulator>/<version>/   emulator package for this OS and architecture (read-only)
/tools/<tool>/<version>/            tool package for this OS and architecture (read-only)
/games/<game>/                      ROM, disc image or archive (read-only)
/firmware/<platform>/               user-provided BIOS, firmware and keys (read-only)
/configs/<emulator>/                generated and user config files (synced)
/users/<emulator>/                  the emulator's user directory, such as Azahar's sdmc/ and nand/ (read-only on the server)
/users/<emulator>/.../<save folder> the checked-out save slot, at the path where the emulator reads its saves (synced)
/users/<emulator>/.../<state folder> the emulator's save state folder; a state slot serves its current state here, named after the slot (synced)
/scripts/                           helper files that scripts import (read-only)
```

The tree is the exact layout the emulator expects, so nothing on the host moves or renames a save. For Azahar the save folder is `/users/azahar/sdmc/Nintendo 3DS/<id0>/<id1>/title/00040000/<title id>/data/`. Only the server knows this mapping, which keeps Sigil and every emulator's save layout out of the Runtime Agent. A tool's `FilePlacement` (Runtime database models) is served the same way, at its destination inside `/users/<emulator>/`. PokeReader appears at `/users/azahar/sdmc/luma/plugins/default.3gx`. Emulator settings that a tool needs, such as Azahar's 3GX plugin loader, are not managed by Gamer. The user enables them in a config of their own or once on the host.

### Synced folders and the local overlay

Only the **synced folders** ever send data to the server: the save folder, the state folder and `/configs`. Everything else an emulator or tool writes, such as shader caches, logs and files next to its own binary, stays on the host and is deleted with the session.

The host gets this split from rclone's `union` backend, which lays a local scratch folder over the WebDAV:

```
[dav]
type = webdav
url = <session WebDAV>

[session]
type = union
upstreams = <local scratch folder> dav:
create_policy = epff
search_policy = ff
action_policy = epall
```

`epff` sends a new file or folder to the first upstream where its parent folder already exists. Before mounting, the mount script lists the folders of the server's tree and creates them in the local scratch folder, leaving out the synced folders. This step is generic and knows nothing about the emulator. From then on:

- A new file or folder outside a synced folder has a local parent, so it is created locally. That includes folders the emulator invents, because their parents are local too.
- A file in a synced folder has a parent only on the server, so it is written to the server.

**Tested on 2026-12-12** with rclone 1.76.1, using `rclone serve webdav` over the union (the same VFS layer as a mount, because the test machine has no FUSE) and a stub server that refuses every write outside the save folder. Overwriting the save, adding a save file, writing a temporary file and renaming it, and creating a subfolder all reached the server at the save's path. A shader file in a new folder, a new folder beside the save folder, a new top-level folder, and new files in the emulator's folder and next to the ROM all stayed local. The server refused nothing and rclone's upload queue ended empty.

### Who serves it

The proposal is that the Runtime API serves the WebDAV, because it already owns sessions and resolved configurations. It delegates to the other APIs per request:

| Request | Handled by |
|---|---|
| `PROPFIND` on any path | Runtime API, from the session's records |
| `GET` / `HEAD` on read-only files | Runtime API asks the Storage API for a presigned URL and answers `302` to it |
| `GET` on configs and saves | Served directly |
| `PUT`, `MOVE`, `DELETE`, `MKCOL` in a save or state folder | Save API records a working file of the slot's checkout |
| `PUT`, `MOVE`, `DELETE`, `MKCOL` under `/configs` | Runtime API stores the user's config change |
| Writes anywhere else | Refused with `403`. The local overlay keeps these on the host, so this should never happen. |

Emulators often save by writing a temporary file and renaming it over the old one. The server therefore has to support `MOVE` and `DELETE` in the synced folders, not just `PUT`.

**Uploads pass through the Runtime API.** rclone does not follow a redirect on `PUT` (tested on 2026-12-12: a `307` to another server failed the upload, with and without `Expect: 100-continue`), so save bytes cannot go straight to storage the way downloads do. Two things follow for Cloud Run. The Runtime API must run an HTTP/2 server (h2c, for example hypercorn), because Cloud Run limits an HTTP/1 request to 32 MiB and some save files and save states are larger. It must also stream each upload to storage and not hold it in memory.

**Tested on 2026-12-10.** A stub server answered `PROPFIND` itself and answered `GET` with a `302` to a separate storage server. rclone 1.76 listed the files, a 4,096-byte read at offset 10,000,000 returned the right bytes, and a full copy of a 64 MB file matched its checksum. The storage server received the request at the right offset, so rclone keeps the byte range across the redirect. The stub never sent file bytes. A real `rclone mount` on top of this was not tested, because the test machine has no FUSE.

### Authentication

Each session gets a short-lived bearer token scoped to that session's tree. rclone's WebDAV backend fetches it through `bearer_token_command`, which runs a small agent subcommand that returns a fresh token. The agent never holds credentials for R2, GCS, Google Drive or any other storage provider; only presigned URLs reach the machine.

### Mount settings

```
rclone mount session: <mountpoint> \
  --vfs-cache-mode full \
  --vfs-cache-max-age 720h \
  --vfs-cache-max-size <per-machine budget> \
  --vfs-write-back <the emulator's save_upload_delay_seconds> \
  --dir-cache-time 5m \
  --cache-dir <runtime cache dir> \
  --rc --rc-addr 127.0.0.1:<port>
```

- `--vfs-cache-mode full` lets emulators seek and write normally, and keeps every byte read on local disk.
- `--vfs-cache-max-age` defaults to 1 hour. That would evict a pre-cached emulator overnight, so it is raised. Open files are never evicted.
- `--vfs-write-back` is a quiet period: rclone uploads a file only after it has been closed and left untouched for that long, and each new write restarts the wait. The local overlay keeps everything except the synced folders off the server, so this delay applies only to saves and configs. It is set per emulator and platform (`save_upload_delay_seconds` in the Runtime database models), because save sizes and autosave habits differ. A system that rewrites a 500 MB save every few seconds would otherwise upload continuously, which keeps the Runtime API busy for the whole session and competes with the video stream for the user's uplink. With a delay of a few minutes that save uploads once, at the session-end flush. **Tested on 2026-12-12** with a 15-second delay: ten rewrites of one save, three seconds apart, caused no upload, and one upload followed after the writes stopped.
- The cost of a longer delay is that the newest save exists only in rclone's cache on the host until it uploads. Pending uploads survive an rclone or agent restart, so only losing the host's disk mid-session loses progress.

| Host | Mount command | Prerequisite |
|---|---|---|
| Linux container | `rclone mount` | `/dev/fuse` and `CAP_SYS_ADMIN` in the container, or a host mount shared into the container |
| Windows | `rclone mount` | WinFsp, installed once with admin rights |
| macOS | `rclone nfsmount` | None. It mounts through macOS's built-in NFS client, so macFUSE and its kernel extension are not needed |

## Saves

Saves are read and written at their native paths on the mount, and Sigil runs on the server.

- **During play.** The emulator writes to rclone's local cache, so a slow network never blocks the game. rclone uploads a file once it is closed and has not been touched for `--vfs-write-back`. Each upload reaches the Save API as a working file of the slot's checkout, one per path, so a temporary file renamed over the save ends as a single row. Pending uploads survive an rclone restart because they live in the cache directory.
- **At session end.** A flush script makes every queued upload due at once with `rclone rc vfs/queue-set-expiry`, then waits until `rclone rc vfs/stats` reports `uploadsInProgress` and `uploadsQueued` as zero, using `vfs/queue` to report what is still pending. Only synced folders are ever queued, so nothing else can delay the flush. Only then does the Runtime API ask the Save API to finalize the save. Finalizing runs Sigil over the working files, makes them one new save version, and releases the checkout lock. If Sigil's clock-free identity hash shows no progress since the parent version, no version is made. If a runtime dies, its checkout lease expires and the Save API finalizes what was uploaded.
- **Server-side restores.** If the server changes a save during a session, a script runs `rclone rc vfs/refresh` so the machine does not keep a stale directory listing for up to 5 minutes.

rclone uploads on **close**, not on each write. An emulator that keeps its save file open for the whole session would upload nothing until it exits. Each emulator's save behaviour must be checked before it is supported.

## Emulators and large games

**Pre-caching.** Before launching, a script reads each needed file all the way through the mount, which fills rclone's cache. rclone has no "cache this file" command (its VFS commands are `vfs/forget`, `vfs/list`, `vfs/queue`, `vfs/refresh` and `vfs/stats`), so reading the file is the mechanism. The emulator then runs from the cache like any local program.

**Archived games.** PC games, Steam libraries and large games such as Switch titles are delivered as archives, because WebDAV pays a round trip for every directory and thousands of small files would be slow. A script pre-caches the archive, extracts it to local disk, and then calls `vfs/forget` on the archive so the game is not stored twice. rclone 1.76 also has an `archive` backend that reads inside archives without extracting; its supported formats and random-read speed have not been tested.

## Commands

### Command loop

The MongoDB command queue in the Runtime API is the source of truth. Redis carries only a nudge, because Redis pub/sub drops messages sent while a subscriber is disconnected.

1. The agent subscribes to its runtime's Redis channel. It also asks the Runtime API for work on startup, after every reconnect, and every 60 seconds.
2. On a nudge or a check, the agent calls `POST /api/runtimes/{runtime_id}/commands/claim`. The claim moves every released command to claimed in one step. It returns all the commands this runtime holds claimed, plus the commands whose cancellation was requested, so an agent that lost a response gets its work back. An agent that sees a claimed command it is not running, because it restarted, reports the command as lost instead of running it again. This follows RomM's device install queue (see [romm-reference.md](romm-reference.md)).
3. For each new command, the agent verifies the signature and starts the script. Commands released together run concurrently. Ordering comes from the queue's dependencies, which the server enforces by releasing a command only after the commands it depends on finish.
4. The agent forwards each marker line to `POST /api/runtimes/{runtime_id}/commands/{command_id}/markers` as it appears.
5. When the script exits, the agent calls `POST /api/runtimes/{runtime_id}/commands/{command_id}/finished` with the exit code and the end of the log. A `404` means the command no longer exists, and the agent treats the report as already handled.
6. For a cancellation, the agent kills the script and all of its child processes, and reports the command as cancelled.

These endpoint paths are proposals. Their Pydantic request and response contracts come next.

### Script contract

Scripts are Python files run with `uv run --script`. Each script declares its own dependencies in a PEP 723 header, which uv installs into a cache the first time.

The agent passes context as environment variables:

| Variable | Value |
|---|---|
| `GAMER_COMMAND_ID` | The command being run |
| `GAMER_SESSION_ID` | The session the command belongs to, if any |
| `GAMER_MOUNT` | Path of the session WebDAV mount |
| `GAMER_RCLONE_RC` | Address of rclone's remote-control API |
| `GAMER_WORK_DIR` | A local working directory for this session |

A script reports through marker lines on standard output. A marker line is `::<kind>:: <json>`, and every other line is log output.

| Kind | Meaning |
|---|---|
| `progress` | A stage or percentage, for example `{"stage": "caching", "percent": 40}` |
| `result` | The script's outcome. The last `result` marker is the command's result. |

The result comes from the script. The agent adds only what a script cannot report about itself: the exit code, and a "finished without a result" outcome when a script exits or crashes before printing a `result` marker.

A launch script builds the emulator's command from the release's launch spec in the Runtime database (`LaunchSpec` in `services/backend/runtime_api/app/models/database_models.py`). The spec holds argument groups and environment variables with placeholders such as `{rom}` and `{state}`, optional setup arguments, and a stop method. The script fills the placeholders, drops any group whose placeholder has no value, and starts the process without a shell. A launch script keeps running while the emulator runs. It waits for the emulator to exit and then prints its result. Stopping a session cancels the launch script, and the agent's cancellation kills the emulator with it. On Windows the agent puts each script in a job object so that killing it reaches every child process.

```python
# /// script
# requires-python = ">=3.12"
# ///
import json, os, subprocess

def mark(kind, **data):
    print(f"::{kind}:: {json.dumps(data)}", flush=True)

mount = os.environ["GAMER_MOUNT"]
mark("progress", stage="launching")
emulator = subprocess.Popen([f"{mount}/emulators/azahar/2125/azahar", f"{mount}/games/pokemon-x/game.3ds"])
mark("progress", stage="running", pid=emulator.pid)
exit_code = emulator.wait()
mark("result", status="exited", exit_code=exit_code)
```

### Script signing

Running whatever the server sends is remote code execution by design. If Redis or the Runtime API were compromised, every user's machine would be too. So every command is signed:

- The Runtime API signs each command with an Ed25519 private key that only the signing code can reach.
- The agent has the matching public key built in, and refuses any command whose signature fails.
- The signature covers the command ID, the runtime ID, the SHA-256 of the script, and an expiry time. This stops a captured command from being replayed later or on another machine.

## Flows

The sequence views are `Flow: Session start` and `Flow: Session end` in the LikeC4 model.

### Session start

1. The user presses Play. The Client API asks the Runtime API to start a session.
2. The Runtime API checks out the save slot through the Save API, builds the session's WebDAV tree, and queues the session's commands with their dependencies:
   1. **mount**: create the local scratch folder with the tree's folders, then start the rclone mount of the session WebDAV (on Linux, start the session container first).
   2. **cache**: pre-cache the emulator package and the game; for archives, extract and forget.
   3. **configure**: write generated configs into `/configs`.
   4. **stream**: prepare the Punktfunk session.
   5. **launch**: start the emulator and wait for it to exit.
3. The Runtime API publishes a nudge to the runtime's Redis channel.
4. The agent runs each command as the queue releases it, forwarding progress markers that the frontend shows as loading stages.

### During play

- A save file uploads through the mount once it has been left untouched for the emulator's upload delay, and the Save API records it as a working file of the checkout.
- Commands such as a save-state request or a stop request arrive through the same loop.

### Session end

1. The session ends because the user stopped it or the launch script reported that the emulator exited.
2. The Runtime API queues:
   1. **stop**: end the emulator with its release's stop method (a signal, or closing its window) so it writes unsaved data, then cancel the launch script if it is still running.
   2. **flush**: make every queued upload due and wait for rclone's upload queue to drain.
   3. **unmount**: unmount the session WebDAV and delete the local scratch folder (on Linux, stop the session container).
3. After the flush command's result arrives, the Runtime API asks the Save API to finalize the save. Sigil turns the working files into one save version on the server, and the checkout lock is released.

## Open questions

- **Who serves the WebDAV.** This document proposes the Runtime API. A separate WebDAV service is the alternative, if WebDAV handling turns out to be large.
- **Per-emulator save behaviour.** Each emulator must be checked to see whether it closes its save files promptly.
- **The union overlay on a real mount.** The local overlay was tested through rclone's VFS layer, not through `rclone mount` or `nfsmount`. It needs a check on each OS, including one unexplained "Failed to stat node" log line that appeared with a rename in the test.
- **Large uploads on Cloud Run.** Uploading a file over 32 MiB through an HTTP/2 Runtime API has not been tried on a deployed service. If it fails, the fallbacks are Nextcloud-style chunked uploads, which rclone supports, or serving the WebDAV from its own service.
- **Upload delay per emulator.** `save_upload_delay_seconds` needs a value for each emulator and platform, chosen from its save size and how often it autosaves.
- **Executables on mounts.** Running emulators from a WinFsp mount on Windows and an NFS mount on macOS needs a check, including Gatekeeper behaviour for `.app` bundles.
- **Linux session containers.** Punktfunk has never been run in a container. Wolf is the fallback if it cannot be.
- **Multiple sessions per machine.** Two simultaneous sessions, such as a Pokémon trade between two Azahar instances, get two mounts and two working directories. On Windows and macOS they share one Punktfunk host, which supports up to 4 concurrent sessions.
- **In-game clocks.** libfaketime works only on Linux in practice. The emulators' own clock settings (Dolphin's custom RTC, Azahar's fixed start time, melonDS's RTC offset) should be checked as the replacement on every OS.
