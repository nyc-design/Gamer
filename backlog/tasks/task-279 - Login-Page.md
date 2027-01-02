---
id: TASK-279
title: Login Page
status: To Do
assignee: []
created_date: '2027-01-02T00:01:21Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-153
  - TASK-154
  - TASK-155
references:
  - .excalidraw/mobile/login-page.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 279000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Login Page of the web app is not built yet. Each acceptance criterion is one capability line of the page in the Client API's capability note, and the wireframe shows where each one sits. The page calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show whether a user is signed in when the web app opens, so a signed-out user gets the Login Page
- [ ] #2 Start a sign-in at ZITADEL and send the browser to its sign-in page
- [ ] #3 Start account creation at ZITADEL and send the browser to its registration page
- [ ] #4 Finish the sign-in when ZITADEL sends the user back, and open the Library tab
- [ ] #5 Create the Gamer user with default settings the first time an account signs in
- [ ] #6 Show that a sign-in failed or was cancelled, with a way to try again
<!-- AC:END -->
