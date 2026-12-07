# Changelog

## 0.3.4 (2026-12-07)

- **Setup starts with "are you the first?"** Before any console, onboarding asks once per brand
  whether you are the first to set up Funnelwise for it, or whether someone already did.
  - **First:** Claude creates what each platform needs (Google Cloud project and service account,
    YouTube sign-in client, Meta app and system user, TikTok and Spotify apps). For each platform it
    checks that the signed-in account runs the brand and waits for your "yes" to a one-sentence plan.
    At the end it offers the keys-file export for the next person.
  - **Someone already set it up:** nothing is created. Claude asks for their Funnelwise keys file, or
    per platform for the right access: the Google key file; the Meta token, or admin access to the
    brand's business portfolio so it can reuse the existing app and system user; the existing
    YouTube, TikTok or Spotify app's values plus the sign-in.
  - **Not sure:** ask the brand's admin, or let Claude look for an existing setup with the admin's
    account signed in. Finding nothing usually means the wrong Google or Facebook account is signed
    in, not that the brand has no app.
- Every connector guide starts with a "Someone already set it up?" section.

## 0.3.3 (2026-12-07)

- **Two brands at the same time.** A brand picked in a session (setting it up, or choosing it) now
  belongs to that session only. Before, sessions outside their brand folder shared one "last used"
  brand, so setting up a second brand in another session could switch the first one and save its
  keys into the wrong brand. Every server and hook of a session shares its session ID.
- **Nothing is saved to a brand that is only "last used"** while there are several brands: saving
  settings, keys, sign-ins, snapshots and reports asks which brand first.

## 0.3.2 (2026-12-07)

- **Setup uses the access you already have.** Before opening any console, onboarding asks whether
  you have a Funnelwise keys file, access files from the brand's admin (a Google service-account key
  with Viewer/Restricted access, a Meta token) or an existing Google Cloud project or app to reuse.
  It creates a new project, service account, app or system user only when you ask for new ones and
  confirm what and where. It adds the Funnelwise robot to GA4 or Search Console only when you are
  the admin and ask for it, and never with more than read access.
- **Windows and Linux.** Servers and hooks start through `sh servers/launch.sh`, which finds
  `python3`, `python` or `py -3` (Windows' python.org install has no `python3`). On Windows `sh`
  and `openssl` come from Git for Windows. A new SessionStart check (`hooks/check-deps.sh`, needs
  no Python) says what is missing; on Windows it also checks that the Claude app can find `sh`.
- **UTF-8 everywhere.** Servers and hooks switch their streams to UTF-8, so Cyrillic no longer
  crashes them under a Windows code page.
- **Credential guard without Python** denies any tool call that mentions a credentials folder
  instead of letting it through.
- **Password window** for the team keys archive on Windows (credential window) and Linux
  (zenity or kdialog), not only macOS.
- Fixed: `youtube_login_start` / `tiktok_login_start` with `open_in_browser` failed with a NameError.

## 0.3.1 (2026-12-07)

- **Several brands.** A folder without `brand.yaml` no longer silently becomes the last brand used:
  outside a brand folder Funnelwise asks which brand, and `fw_list_brands` lists the known ones.
  Onboarding asks "which brand, or a new one". A second brand with the same name is refused.
- **YouTube errors name the real cause.** A 403 from YouTube is no longer always reported as
  "not an Owner or Manager": quota and rate limits, a disabled API and a missing scope each get
  their own message (from Google's error reason, kept by `lib/http.HttpError`). A failed check
  during sign-in that isn't an access problem (e.g. a network error) is no longer called "wrong
  account".
- **YouTube refuses a foreign sign-in.** A YouTube sign-in file that Funnelwise didn't write, or
  that has write scopes (the 0.1.0 third-party server's can upload and edit), is refused with steps
  to remove the old access and sign in again. **Upgrading: sign in to YouTube once more.**
- Wording: the sign-in needs an Owner or Manager of the channel's **Brand Account**. YouTube
  Studio permissions, even Manager, don't work with the API. The YouTube guide explains the two
  permission systems and how to check (myaccount.google.com/brandaccounts).
- **Install by asking Claude.** The README opens with a prompt to paste into a Claude Code
  session and step-by-step instructions Claude follows: check the Mac, install the Command Line
  Tools, check Python, openssl and git, install and verify the plugin, create the brand folder.

## 0.3.0 (2026-12-07)

- **Browser-assisted setup** (`reference/connector-guides/browser-setup.md`): Claude does the
  clicking in the user's Chrome (or the built-in browser). The user signs in, picks accounts,
  clicks the final Allow, and handles any screen that shows a secret.
- `fw_paste_credential`: saves a copied secret from the macOS clipboard into the credentials file,
  checks its format, returns only its length and clears the clipboard.
- `youtube_login_start` / `tiktok_login_start` accept `open_in_browser`.
- **Team access** (`team-access` skill): `fw_export_credentials` packs the brand's credentials,
  sign-ins and (optionally) brand.yaml into a `.fwkeys` archive encrypted with
  AES-256-CBC + PBKDF2 (system openssl) and authenticated with HMAC-SHA256.
  `fw_import_credentials` restores it, and can set up a new brand folder from it. Passwords are
  typed in a macOS window, never in the chat. Onboarding offers the import path.

## 0.2.0 (2026-12-07)

Upgrading from 0.1.0 replaces the third-party YouTube, Instagram and Facebook servers, which had
posting and deleting tools and read YouTube Analytics for whichever channel signed in (zeros for
Brand Account channels).

- The brand folder is a **project**: setup writes a `CLAUDE.md` with the brand's working rules
  and a section for the user's standing notes; `fw_use_brand` adds it to older brand folders.
  Onboarding tells the user to open the folder as the project (Claude Desktop → Code).
- YouTube sign-in always shows Google's account chooser, so the Brand Account channel can be picked.
- README rewritten for a first-time user: what access is needed, install, everyday use, updating.

- Own read-only servers for **YouTube** (Data + Analytics API, terminal-free Google sign-in),
  **Instagram** and **Facebook** (one Meta System User token). Metricool removed as a path.
- Google sign-in in **Testing** mode is detected at sign-in (`refresh_token_expires_in`) and on
  expiry (`invalid_grant`), with the "Publish app" fix.
- Credentials: `fw_prepare_credentials` writes files with `<paste …>` placeholders for the user to
  fill in a text editor; new brands keep them in the brand folder's hidden `.credentials/`, or in
  `~/.funnelwise/credentials/<brand>/` when the folder is cloud-synced. A hook blocks Claude's
  file and shell tools from credential folders.
- Onboarding rewritten as 4 numbered steps (brand, channels, about you, connect + first report);
  `brand.channels` records every channel the brand has.

## 0.1.0 (2026-10-22, pilot)

First version, built from plan Phases 0–3 plus the Phase 4 pilot kit.

- Brand folder (`brand.yaml`, `reports/`, `data/`, `notes/`) with schema validation; credentials in
  `~/.funnelwise/credentials/<brand>/`.
- Own read-only MCP servers on standard-library Python 3.9: core, GA4, Search Console (with
  `gsc_opportunities`), Spotify, TikTok (terminal-free sign-in). Every server enforces the account
  from `brand.yaml`.
- Hooks: session scope summary; write guard (read-only + account scope) for all marketing connectors.
- Skills: onboarding, start, connection-check, media-kit, seo-opportunities, content-performance.
- Reference: metrics dictionary, skill catalog with role hints, metric → tool map, connector
  guides, gotchas, report conventions.
- Phase 0 spike notes and the pilot kit.
