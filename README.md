# Discord Bot Features
> Built by Gab (echoation)

## Project Overview

Initially created for use in the official Google Developer Groups on Campus NagoyaU Chapter (GDGoC NagoyaU) official Discord server.

## Main Features
### 1. Streamlined Verification Process
  **Initial State:** User is assigned the "UNVERIFIED" role upon arrival.

  **Application:** User submits an application for server access; their answers are routed directly to the #authentication channel.

  **Admin Review (Acceptance):** Grants the user access to the #introductions channel.

  **Admin Review (Denial):** Sends a direct message (DM) to the user, which includes a required explanation from the reviewing admin.

  **Final Onboarding:** The user posts an introduction in #introductions and subsequently receives full access to the rest of the server.

### 2. Role Selection
  **Profile Customization:** Users are provided with options to customize their server profile based on three categories: University name, tech interests, and event interests.

### 3. Automatic Team Creation
  **Functionality:** Allows an admin to automatically generate a new category complete with specific channels for an upcoming event.

  **Command Usage:** To trigger this, send the following command in the #teams channel:

    ```
    !setup_team "<insert role name>" "<insert description>"
    ```
