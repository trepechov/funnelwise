---
name: team-access
description: Share a connected brand with a team member, or receive one. Exports all of the brand's saved credentials and sign-ins into one password-encrypted file (.fwkeys), and imports such a file so the colleague skips setup and sign-ins. Use when the user says "export the keys", "share access with my colleague", "send the credentials to a teammate", "a colleague sent me a Funnelwise keys file", "import the keys", or has a .fwkeys file.
---

# Team access: export and import connected accounts

The archive holds every key and sign-in of one brand, encrypted with a password the user types in
a password window of their computer. Neither the keys nor the password pass through the chat. Never ask for the
password in the chat, never read the archive or credential files yourself, and never send the
archive anywhere: the user transfers it.

## Export (the person who did the setup)

1. `fw_brand`, then `fw_connection_status`. Say which platforms are connected and which would be
   missing from the file. If none are ready, say so and stop.
2. Before exporting, say these points in a few short lines, then ask to go on:
   - Anyone who has **both** the file and the password can read the brand's data (read-only) on
     their computer until the keys are revoked.
   - The YouTube and TikTok sign-ins in the file are the exporter's own. The colleague's reports
     will use them. If that person loses access to the channel, both of you need to sign in again.
   - Send the file and the password through **different** channels, e.g. the file by email and the
     password by phone.
3. `fw_export_credentials()` (default folder: Downloads; `destination_folder` if they name
   another). A password window opens twice: the password must be at least 12 characters.
4. Tell them where the file is and what it contains (platform names, not file names). Pass on the
   `risk` text from the result in plain words: how to revoke each key if the file leaks or the
   colleague leaves.

## Import (the colleague)

1. Find the file: the path the user gives, or a `*.fwkeys` file in Downloads. If there are
   several, ask which one.
2. Folder: if a brand folder is active and it is the same brand, import into it. Otherwise
   suggest the session's working folder if it's empty, or `~/Documents/Funnelwise – <Brand>`.
   Confirm the folder with the user.
3. `fw_import_credentials(archive_path, folder)`. A password window opens. On "Wrong password",
   let them try once more, then suggest asking the sender to check the password.
   `kept_existing` means files were already there: ask before running it again with
   `overwrite: true`.
4. Run the `connection-check` skill and show the result.
5. If there's no `notes/profile.md`, ask role and goal as in onboarding step 3: the profile is per
   person. Then suggest opening the brand folder as the project (Claude Desktop → Code → choose the
   folder), and offer to delete the archive file.
