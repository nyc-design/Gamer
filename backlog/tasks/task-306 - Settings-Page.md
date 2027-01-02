---
id: TASK-306
title: Settings Page
status: To Do
assignee: []
created_date: '2027-01-02T00:01:39Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-273
  - TASK-274
  - TASK-275
  - TASK-276
  - TASK-277
  - TASK-278
  - TASK-153
  - TASK-156
references:
  - .excalidraw/mobile/settings-page.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 306000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Settings Page of the web app is not built yet. Each acceptance criterion is one capability line of the page in the Client API's capability note, and the wireframe shows where each one sits. The page calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 List settings for user
- [ ] #2 Show list of connected / not connected providers through Credentials API
- [ ] #3 Set settings (including defaults for providers)
- [ ] #4 Login to providers through Credentials API
- [ ] #5 Show login status while a provider waits for approval through Credentials API
- [ ] #6 Finish a login after the provider sends the user back to the web app through Credentials API
- [ ] #7 Logout from providers through Credentials API
- [ ] #8 Show the email of the signed-in account
- [ ] #9 Sign out of Gamer in this browser, and show the Login Page
<!-- AC:END -->
