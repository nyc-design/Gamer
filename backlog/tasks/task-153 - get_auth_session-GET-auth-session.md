---
id: TASK-153
title: 'get_auth_session: GET /auth/session'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:11Z'
labels:
  - client_api
  - route:login_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
references:
  - services/backend/client_api/app/api/login_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 153000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_auth_session` in the Login Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Login Page: Show whether a user is signed in when the web app opens, so a signed-out user gets the Login Page
- [ ] #2 Settings Page: Show the email of the signed-in account
<!-- AC:END -->
