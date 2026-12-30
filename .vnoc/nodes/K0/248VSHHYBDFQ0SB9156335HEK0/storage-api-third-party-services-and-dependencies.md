---
node: 248VSHHYBDFQ0SB9156335HEK0
hint: services/backend/storage_api
author: Claude
tags: [plan]
---
# Storage API third-party services and dependencies

This note lists every outside service, dataset and library the Storage API would depend on, and for each one the endpoints that use it. The endpoints and their capabilities are in [storage-api-capabilities.md](storage-api-capabilities.md).

Every choice here is a proposal from 2026-12-30. Rate limits, terms of use and prices have not been checked. The line format is the one of the Games API note: `- DEP(<third party>, #<Route>: <METHOD /path>, #<DatabaseModel>, …, #<kind>): <text>`, where the kind is `#public-api` for a web service someone else runs, `#dataset` for data we download and keep, and `#library` for a package that runs inside our service. An endpoint that only reads what an earlier call stored has no line.

Which cloud storage providers and which debrid services Gamer supports is not decided. Until it is, each of the two groups is written as one third party, and a line splits into one per provider later. The Storage API gets the user's token or key for each from the Credentials API.

## Debrid service

A service that downloads a torrent on its own servers and serves the files over HTTPS, such as Real-Debrid, AllDebrid, TorBox or Premiumize. A torrent the service already holds is "cached" and can be read at once.

### Files Route
- DEP(Debrid service, #Files: POST /files, #StorageFile, #public-api): Add a magnet link or torrent to the user's account and select the files to fetch
- DEP(Debrid service, #Files: GET /files/{file_id}, #StorageFile, #public-api): Read the caching progress of a torrent and whether the selected file can be served
- DEP(Debrid service, #Files: GET /files/{file_id}/resolve, #StorageFile, #public-api): Turn a file of a torrent into a temporary direct download link
- DEP(Debrid service, #Files: PATCH /files/{file_id}, #StorageFile, #public-api): Get the download link that a copy to cloud storage reads from
- DEP(Debrid service, #Files: DELETE /files/{file_id}, #StorageFile, #public-api): Remove the torrent from the user's account

### Torrents Route
- DEP(Debrid service, #Torrents: GET /torrents/{info_hash}, #public-api): Ask whether the service already holds a torrent, and list the files inside it

## Cloud storage provider

The user's own storage, such as Google Drive, OneDrive, Dropbox or an S3-compatible bucket. It holds saves, captures, emulator and tool packages, firmware, assets, and the games the user chose to copy to cloud.

### Files Route
- DEP(Cloud storage provider, #Files: POST /files, #StorageFile, #public-api): Start an upload and get the place the content is sent to
- DEP(Cloud storage provider, #Files: PUT /files/{file_id}/content, #StorageFile, #public-api): Send the content, in parts for a large file
- DEP(Cloud storage provider, #Files: GET /files/{file_id}, #StorageFile, #public-api): Read size and upload progress of a file
- DEP(Cloud storage provider, #Files: GET /files/{file_id}/resolve, #StorageFile, #public-api): Create a temporary download link, such as a presigned URL
- DEP(Cloud storage provider, #Files: PATCH /files/{file_id}, #StorageFile, #public-api): Copy a file to this provider from a link or from another provider, and delete the old copy when the new one is complete
- DEP(Cloud storage provider, #Files: DELETE /files/{file_id}, #StorageFile, #public-api): Delete a file

## HTTP file hosts

Any server a source or the user links to directly. There is no account and no API, only the link.

### Files Route
- DEP(HTTP file hosts, #Files: POST /files, #StorageFile, #public-api): Check with one request that a link answers, and read the size and file name
- DEP(HTTP file hosts, #Files: GET /files/{file_id}/resolve, #StorageFile, #public-api): Follow redirects to the link the arcade can read, and report a link that no longer answers
- DEP(HTTP file hosts, #Files: PATCH /files/{file_id}, #StorageFile, #public-api): Read the file when it is copied to cloud storage

## rclone

A candidate. rclone reaches more than seventy storage providers through one interface, and the arcade already uses it for the session mount. Running it inside the Storage API would replace one hand-written client per cloud storage provider, at the cost of a binary in the image and a process per transfer.

### Files Route
- DEP(rclone, #Files: PUT /files/{file_id}/content, #StorageFile, #library): Upload content to any supported provider
- DEP(rclone, #Files: GET /files/{file_id}/resolve, #StorageFile, #library): Create a temporary link on providers that support one
- DEP(rclone, #Files: PATCH /files/{file_id}, #StorageFile, #library): Copy a file from a link or between two providers without passing it through our memory

## Open questions

1. Which cloud storage providers and which debrid services are supported first?
2. Is rclone used for cloud storage, or one client package per provider?
3. Does every supported debrid service still answer whether a torrent is cached? At least one of them is said to have removed that call, which needs checking before the Torrents Route is designed around it.
4. Not every cloud provider can give a temporary download link. For one that cannot, does the Storage API pass the bytes through itself?
5. Where does a large copy run? A Cloud Run request has a time limit, so a multi-gigabyte copy needs a job.
