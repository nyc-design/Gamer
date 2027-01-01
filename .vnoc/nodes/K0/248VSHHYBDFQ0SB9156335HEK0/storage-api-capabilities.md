---
node: 248VSHHYBDFQ0SB9156335HEK0
hint: services/backend/storage_api
---
# storage-api-capabilities

## Saves API

### Files Route
- CAP(Saves API, #Files: POST /files, #StorageFile): Create the storage record of a save file in a user's cloud storage
- CAP(Saves API, #Files: PUT /files/{file_id}/content, #StorageFile): Upload the content of a save file to a user's cloud storage
- CAP(Saves API, #Files: GET /files/{file_id}/resolve, #StorageFile): Resolve save file download link from a user's cloud storage
- CAP(Saves API, #Files: DELETE /files/{file_id}, #StorageFile): Delete save file from user's cloud storage
- CAP(Saves API, #Files: POST /files, #StorageFile): Create the storage record of a capture file in a user's cloud storage
- CAP(Saves API, #Files: PUT /files/{file_id}/content, #StorageFile): Upload the content of a capture file to a user's cloud storage
- CAP(Saves API, #Files: GET /files/{file_id}/resolve, #StorageFile): Resolve capture file download link from a user's cloud storage
- CAP(Saves API, #Files: DELETE /files/{file_id}, #StorageFile): Delete capture file from a user's cloud storage
- CAP(Saves API, #Files: PATCH /files/{file_id}, #StorageFile): Move save file

## Games API

### Files Route
- CAP(Games API, #Files: POST /files, #StorageFile): Add file(s) from torrent to debrid service
- CAP(Games API, #Files: POST /files, #StorageFile): Create the storage record of a file in cloud storage, either for content that is uploaded next or as a copy of a file link or of a current storage file
- CAP(Games API, #Files: PUT /files/{file_id}/content, #StorageFile): Upload the content of a file to cloud storage
- CAP(Games API, #Files: POST /files, #StorageFile): Add file(s) to storage records from http links
- CAP(Games API, #Files: GET /files/{file_id}/resolve, #StorageFile): Resolve file(s) download links from debrid service, http links, or cloud storage
- CAP(Games API, #Files: GET /files/{file_id}, #StorageFile): Get file status / details
- CAP(Games API, #Files: PATCH /files/{file_id}, #StorageFile): Move file(s) to another storage location
- CAP(Games API, #Files: DELETE /files/{file_id}, #StorageFile): Delete files
- CAP(Games API, #Files: POST /files, #StorageFile): Create the storage record of a game/platform/manufacturer asset
- CAP(Games API, #Files: PUT /files/{file_id}/content, #StorageFile): Upload the content of a game/platform/manufacturer asset
- CAP(Games API, #Files: GET /files/{file_id}/resolve, #StorageFile): Download game/platform/manufacturer assets
- CAP(Games API, #Files: DELETE /files/{file_id}, #StorageFile): Delete assets

### Torrents Route
- CAP(Games API, #Torrents: GET /torrents/{info_hash}): Check if a torrent is cached

## Arcade API

### Files Route
- CAP(Arcade API, #Files: POST /files, #StorageFile): Create the storage record of a new emulator package, tool package or firmware file in user's cloud storage
- CAP(Arcade API, #Files: PUT /files/{file_id}/content, #StorageFile): Upload the content of a new emulator package, tool package or firmware file to user's cloud storage
- CAP(Arcade API, #Files: GET /files/{file_id}/resolve, #StorageFile): Resolve emulator package, tool package or firmware file download link from user's cloud storage
- CAP(Arcade API, #Files: DELETE /files/{file_id}, #StorageFile): Delete emulator package, tool package or firmware file from user's cloud storage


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
