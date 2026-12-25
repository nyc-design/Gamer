---
node: 248VSHHYBDFQ0SB9156335HEK0
hint: services/backend/storage_api
---
# API Tasks Ideation

## Saves API
- [x] Upload save files to a user's cloud storage - POST /files
- [x] Resolve save file download link from a user's cloud storage - GET /files resolve
- [x] Delete save file from user's cloud storage - DELETE /files
- [x] Upload capture file to a user's cloud storage - POST /files
- [x] Resolve capture file download link from a user's cloud storage - GET /files resolve
- [x] Delete capture file from a user's cloud storage - DELETE /files
- [x] Move save file - PATCH /files

## Games API
- [x] Check if a torrent is cached - GET /torrents
- [x] Add file(s) from torrent to debrid service - POST /files
- [x] Upload file(s), file links, or current storage file ids to cloud storage - POST /files
- [x] Add file(s) to storage records from http links - POST /files
- [x] Resolve file(s) download links from debrid service, http links, or cloud storage - GET /files resolve
- [x] Get file status / details - GET /files
- [x] Delete files - DELETE /files
- [x] Upload game/platform/manufacturer assets - POST /files
- [x] Download game/platform/manufacturer assets - GET /files resolve
- [x] Delete assets - DELET /files

## Arcade API
- [x] Add new emulator or fimware file to user's cloud storage - POST /files
- [x] Resolve emulator or fimware file download link from user's cloud storage - GET /files resolve
- [x] Delete emulator or fimrware file from user's cloud storage - DELETE /files


# Endpoints

## Files Route
- [ ] POST /files
- [ ] GET /files/{id}
- [ ] GET /files/{id}/resolve
- [ ] DELETE /files/{id}
- [ ] PATCH /files{id}

## Torrents Route
- [ ] GET /torrents/{id}


