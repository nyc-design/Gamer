---
node: 248VSHHYBDFQ0SB9156335HEK0
hint: services/backend/storage_api
---
# API Tasks Ideation

## Saves API

### Files Route
- [x] Upload save files to a user's cloud storage - POST /files, then PUT /files/{file_id}/content
- [x] Resolve save file download link from a user's cloud storage - GET /files/{file_id}/resolve
- [x] Delete save file from user's cloud storage - DELETE /files/{file_id}
- [x] Upload capture file to a user's cloud storage - POST /files, then PUT /files/{file_id}/content
- [x] Resolve capture file download link from a user's cloud storage - GET /files/{file_id}/resolve
- [x] Delete capture file from a user's cloud storage - DELETE /files/{file_id}
- [x] Move save file - PATCH /files/{file_id}

## Games API

### Files Route
- [x] Add file(s) from torrent to debrid service - POST /files
- [x] Upload file(s), file links, or current storage file ids to cloud storage - POST /files, then PUT /files/{file_id}/content for an uploaded file
- [x] Add file(s) to storage records from http links - POST /files
- [x] Resolve file(s) download links from debrid service, http links, or cloud storage - GET /files/{file_id}/resolve
- [x] Get file status / details - GET /files/{file_id}
- [x] Move file(s) to another storage location - PATCH /files/{file_id}
- [x] Delete files - DELETE /files/{file_id}
- [x] Upload game/platform/manufacturer assets - POST /files, then PUT /files/{file_id}/content
- [x] Download game/platform/manufacturer assets - GET /files/{file_id}/resolve
- [x] Delete assets - DELETE /files/{file_id}

### Torrents Route
- [x] Check if a torrent is cached - GET /torrents/{info_hash}

## Arcade API

### Files Route
- [x] Add new emulator package, tool package or firmware file to user's cloud storage - POST /files, then PUT /files/{file_id}/content for an uploaded file
- [x] Resolve emulator package, tool package or firmware file download link from user's cloud storage - GET /files/{file_id}/resolve
- [x] Delete emulator package, tool package or firmware file from user's cloud storage - DELETE /files/{file_id}


# Endpoints

## Files Route
- [ ] POST /files
- [ ] PUT /files/{file_id}/content
- [ ] GET /files/{file_id}
- [ ] GET /files/{file_id}/resolve
- [ ] PATCH /files/{file_id}
- [ ] DELETE /files/{file_id}

## Torrents Route
- [ ] GET /torrents/{info_hash}
