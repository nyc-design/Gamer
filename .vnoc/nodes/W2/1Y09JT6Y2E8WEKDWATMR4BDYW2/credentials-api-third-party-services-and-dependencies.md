---
node: 1Y09JT6Y2E8WEKDWATMR4BDYW2
hint: services/backend/credentials_api
author: Claude
tags: [plan]
---
# Credentials API third-party services and dependencies

This note lists every outside service, dataset and library the Credentials API would depend on, and for each one the endpoints that use it. The endpoints and their capabilities are in [credentials-api-capabilities.md](credentials-api-capabilities.md).

Every choice here is a proposal from 2026-12-30. Rate limits, terms of use and prices have not been checked. The line format is the one of the Games API note: `- DEP(<third party>, #<Route>: <METHOD /path>, #<DatabaseModel>, …, #<kind>): <text>`, where the kind is `#public-api` for a web service someone else runs, `#dataset` for data we download and keep, and `#library` for a package that runs inside our service. An endpoint that only reads what an earlier call stored has no line.

Which cloud storage providers and which debrid services Gamer supports is not decided. Until it is, each of the two groups is written as one third party, and a line splits into one per provider later.

## Cloud storage provider

The user's own storage, such as Google Drive, OneDrive, Dropbox or an S3-compatible bucket. The first three sign in with OAuth: the web app sends the user to the provider, and the provider sends the user back with a code. A bucket takes an access key instead.

### Connections Route
- DEP(Cloud storage provider, #Connections: POST /connections, #Connection, #public-api): Build the provider's sign-in address for an OAuth login, or check an access key by one test call
- DEP(Cloud storage provider, #Connections: POST /connections/{connection_id}/complete, #Connection, #public-api): Exchange the code the provider sent back for an access token and a refresh token
- DEP(Cloud storage provider, #Connections: DELETE /connections/{connection_id}, #Connection, #public-api): Revoke the tokens at the provider on logout

### Credentials Route
- DEP(Cloud storage provider, #Credentials: GET /connections/{connection_id}/credentials, #Connection, #public-api): Refresh an expired access token before handing it to the Storage API

## Debrid service

A service that downloads a torrent on its own servers and serves the files over HTTPS, such as Real-Debrid, AllDebrid, TorBox or Premiumize. Most take an API key the user copies in, and some offer a device code login.

### Connections Route
- DEP(Debrid service, #Connections: POST /connections, #Connection, #public-api): Check an API key by reading the account, or start a device code login
- DEP(Debrid service, #Connections: GET /connections/{connection_id}, #Connection, #public-api): Ask whether the user has approved a device code login yet

## Steam

The user signs in to Steam once, and arcades then install and launch Steam games without asking again (decided 2026-12-17). Steam's QR login shows a code that the user approves in the Steam mobile app. Whether a stored refresh token can sign in the full Steam client on an arcade is not verified.

### Connections Route
- DEP(Steam, #Connections: POST /connections, #Connection, #public-api): Start a QR login and get the code to show
- DEP(Steam, #Connections: GET /connections/{connection_id}, #Connection, #public-api): Ask whether the user approved the QR code, and store the refresh token when they did
- DEP(Steam, #Connections: DELETE /connections/{connection_id}, #Connection, #public-api): Revoke the refresh token on logout

### Credentials Route
- DEP(Steam, #Credentials: GET /connections/{connection_id}/credentials, #Connection, #public-api): Renew the login token before handing it to the Arcade API for an install or a launch

## Tailscale

An arcade joins the user's own tailnet, so the stream goes directly between the user's devices. The user gives a Tailscale OAuth client or API key once (decided 2026-12-17), and the Credentials API makes a short-lived key for each arcade.

### Connections Route
- DEP(Tailscale, #Connections: POST /connections, #Connection, #public-api): Check the credential the user entered by one test call

### Credentials Route
- DEP(Tailscale, #Credentials: POST /connections/{connection_id}/auth-keys, #Connection, #public-api): Create a single-use, short-lived auth key for an arcade that joins the tailnet

## Google Cloud KMS

A candidate for encrypting the stored tokens and keys. The backend runs on Cloud Run, so the key service of the same cloud needs no extra account. Secret Manager is the alternative, with one secret per connection.

### Connections Route
- DEP(Google Cloud KMS, #Connections: POST /connections, #Connection, #public-api): Encrypt an API key or access key before it is stored
- DEP(Google Cloud KMS, #Connections: POST /connections/{connection_id}/complete, #Connection, #public-api): Encrypt the tokens of a finished login before they are stored

### Credentials Route
- DEP(Google Cloud KMS, #Credentials: GET /connections/{connection_id}/credentials, #Connection, #public-api): Decrypt a stored credential for the Storage API or the Arcade API
- DEP(Google Cloud KMS, #Credentials: POST /connections/{connection_id}/auth-keys, #Connection, #public-api): Decrypt the stored Tailscale credential to create an auth key

## Open questions

1. Which cloud storage providers and which debrid services are supported first?
2. Can a stored Steam refresh token sign in the full Steam client on an arcade, and which package performs the QR login?
3. Are credentials encrypted with Cloud KMS and kept in MongoDB, or kept in Secret Manager?
4. "User account creation and login" has no endpoint in any note. If an identity provider handles it, that provider is a third party of the Client API, not of this service.
