---
node: 1Y09JT6Y2E8WEKDWATMR4BDYW2
hint: services/backend/credentials_api
---
# credentials-api-tasks

## Client API

### Connections Route
- [x] Show list of connected / not connected providers - GET /providers
- [x] Login to a cloud storage provider - POST /connections
- [x] Login to a debrid service - POST /connections
- [x] Login to Steam - POST /connections
- [x] Add a Tailscale credential - POST /connections
- [x] Show login status while a provider waits for approval (such as the Steam QR code) - GET /connections/{connection_id}
- [x] Finish a login after the provider sends the user back to the web app - POST /connections/{connection_id}/complete
- [x] Logout from a provider - DELETE /connections/{connection_id}

## Storage API

### Connections Route
- [x] List a user's connected storage providers and debrid services - GET /connections

### Credentials Route
- [x] Get a user's credentials for a cloud storage provider - GET /connections/{connection_id}/credentials
- [x] Get a user's credentials for a debrid service - GET /connections/{connection_id}/credentials

## Arcade API

### Connections Route
- [x] Check whether a user has a Steam login - GET /connections

### Credentials Route
- [x] Get a user's Steam login to install or launch a Steam game - GET /connections/{connection_id}/credentials
- [x] Get a Tailscale key for an arcade joining the user's tailnet - POST /connections/{connection_id}/auth-keys


# Endpoints

## Connections Route
- [ ] GET /providers
- [ ] GET /connections
- [ ] POST /connections
- [ ] GET /connections/{connection_id}
- [ ] POST /connections/{connection_id}/complete
- [ ] DELETE /connections/{connection_id}

## Credentials Route
- [ ] GET /connections/{connection_id}/credentials
- [ ] POST /connections/{connection_id}/auth-keys
