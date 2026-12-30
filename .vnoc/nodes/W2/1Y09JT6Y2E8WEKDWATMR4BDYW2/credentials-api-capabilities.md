---
node: 1Y09JT6Y2E8WEKDWATMR4BDYW2
hint: services/backend/credentials_api
---
# credentials-api-capabilities

## Client API

### Connections Route
- CAP(Client API, #Connections: GET /providers, #Connection): Show list of connected / not connected providers
- CAP(Client API, #Connections: POST /connections, #Connection): Login to a cloud storage provider
- CAP(Client API, #Connections: POST /connections, #Connection): Login to a debrid service
- CAP(Client API, #Connections: POST /connections, #Connection): Login to Steam
- CAP(Client API, #Connections: POST /connections, #Connection): Add a Tailscale credential
- CAP(Client API, #Connections: GET /connections/{connection_id}, #Connection): Show login status while a provider waits for approval (such as the Steam QR code)
- CAP(Client API, #Connections: POST /connections/{connection_id}/complete, #Connection): Finish a login after the provider sends the user back to the web app
- CAP(Client API, #Connections: DELETE /connections/{connection_id}, #Connection): Logout from a provider

## Storage API

### Connections Route
- CAP(Storage API, #Connections: GET /connections, #Connection): List a user's connected storage providers and debrid services

### Credentials Route
- CAP(Storage API, #Credentials: GET /connections/{connection_id}/credentials, #Connection): Get a user's credentials for a cloud storage provider
- CAP(Storage API, #Credentials: GET /connections/{connection_id}/credentials, #Connection): Get a user's credentials for a debrid service

## Arcade API

### Connections Route
- CAP(Arcade API, #Connections: GET /connections, #Connection): Check whether a user has a Steam login

### Credentials Route
- CAP(Arcade API, #Credentials: GET /connections/{connection_id}/credentials, #Connection): Get a user's Steam login to install or launch a Steam game
- CAP(Arcade API, #Credentials: POST /connections/{connection_id}/auth-keys, #Connection): Get a Tailscale key for an arcade joining the user's tailnet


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
