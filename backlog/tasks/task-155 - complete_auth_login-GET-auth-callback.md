---
id: TASK-155
title: 'complete_auth_login: GET /auth/callback'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:12Z'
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
ordinal: 155000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`complete_auth_login` in the Login Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Login Page: Finish the sign-in when ZITADEL sends the user back, and open the Library tab
- [ ] #2 Login Page: Create the Gamer user with default settings the first time an account signs in
- [ ] #3 Login Page: Show that a sign-in failed or was cancelled, with a way to try again
<!-- AC:END -->
