# Browser-assisted setup

Claude does the clicking in the user's own browser while the user watches. The user signs in,
picks accounts and approves. Use it when the user asks for it, or offer it when a browser tool is
available. Each platform's own guide (`google.md`, `youtube.md`, `meta.md`, `tiktok.md`,
`spotify.md`) still has the full steps and the troubleshooting table. This page says which steps
Claude does and which the user does.

## Which browser

1. **Claude in Chrome** (tools `mcp__claude-in-chrome__*`): the user's real Chrome, already signed
   in to Google, Meta and TikTok. Preferred. Load the tools in one ToolSearch call, call
   `tabs_context_mcp` first and work in a new tab.
2. **The built-in browser** of Claude Desktop (`mcp__Claude_Browser__*`): starts signed out, so
   the user signs in there first.
3. **Neither:** follow the platform guide by hand. The sign-in tools can still open their link
   with `open_in_browser: true`.

## Who does what

| Claude | The user |
|---|---|
| Opens pages, fills in names, redirect URIs, app types and scopes, enables APIs, ticks permissions, clicks Create / Next / Save | Types passwords and 2FA codes, solves captchas |
| Creates the Google project, service account, sign-in client, Meta app, system user, TikTok and Spotify apps | Chooses which Google, Meta or TikTok account to use when a page asks |
| Clicks Download for files that hold a key without showing it (Google service-account key) | Clicks the final **Allow / Continue / Approve** on every sign-in or consent screen |
| Adds the Funnelwise robot email as a **Viewer / Restricted** user in GA4 and Search Console, after the user confirms the property | Accepts terms of service and developer agreements |
| Reads non-secret IDs: GA4 property ID, Search Console property name, YouTube channel ID, Page ID | Handles every screen that **shows a secret** (see below) |

Never click Delete, Remove, Revoke, Transfer, billing or payment buttons, and never change
anything outside the setup steps. Before changing who can access an account (GA4, Search
Console, Meta assets), say in one sentence what you'll add and where, and wait for "yes".

## Secrets never pass through Claude

A secret is a client secret, an access token, or a key's content. When the next click will
**show** a secret (Google client created, Meta "Generate token", TikTok or Spotify app credentials):

1. Stop. Don't take a screenshot, read the page text or the page tree until the user says the
   secret is no longer on screen.
2. Ask the user to click the page's **Copy** button next to the value (or select it and press
   Cmd+C), then say "copied".
3. Call `fw_paste_credential(kind, field)`. It saves the clipboard into the private credentials
   file, checks the format, returns only the length and clears the clipboard. Repeat for each
   field: client ID, then client secret.
4. Then the user closes the dialog and you continue.

Downloaded key files: `fw_import_credential(kind, path)` from `~/Downloads`, then offer to delete
the download. Not on macOS (no clipboard tool): `fw_prepare_credentials` and the user pastes into
the file it opens.

## Per platform

Use the IDs from the brand's channel links (onboarding step 2) to pick the right account
everywhere. If a page offers several properties, Pages or channels, ask the user which one
matches before going on.

**Google: GA4 + Search Console** (`google.md`)
- Claude: <https://console.cloud.google.com/projectcreate> → project "Funnelwise <Brand>" → enable
  **Google Analytics Data API** and **Google Search Console API** (APIs & Services → Library) →
  IAM & Admin → Service accounts → create `funnelwise` → Keys → Add key → JSON → Create (it
  downloads; the key isn't shown) → `fw_import_credential google-service-account`.
- Claude, after the user confirms: GA4 Admin → Property access management → add the robot email
  as **Viewer**, "Notify" off. Search Console → Settings → Users and permissions → add it as
  **Restricted**. Read the property ID and the exact property name, then `fw_set_connector`.
- User: signs in to Google; picks the Google account that administers the brand's property.
- If key creation is blocked by an organization policy, stop and explain: a Workspace admin must
  allow service-account keys, or use a project outside the organization.

**YouTube** (`youtube.md`), in the same Google project
- Claude: enable **YouTube Data API v3** and **YouTube Analytics API** → Google Auth Platform →
  Get started (name "Funnelwise <Brand>", user's email, audience External) → Audience → **Publish
  app** → Clients → Create client → **Desktop app**.
- User: when the client dialog shows the Client ID and secret, copies each one in turn for
  `fw_paste_credential google-oauth-client client_id`, then `client_secret`.
- Claude: channel ID from <https://www.youtube.com/account_advanced> or the channel link →
  `fw_set_connector youtube own <UC…>` → `youtube_login_start` → open `login_link` in the
  browser → `youtube_login_status` until it finishes.
- User: in Google's chooser picks the **brand's channel** (the Brand Account), not a personal
  account; on "Google hasn't verified this app" clicks Advanced → Go to Funnelwise; clicks
  **Continue / Allow**. Only an Owner or Manager of the Brand Account can do this. Channel
  permissions in YouTube Studio, even Manager, don't work with the API.

**Instagram + Facebook** (`meta.md`)
- Claude: <https://developers.facebook.com/apps> → Create app (use case Other, type Business,
  linked to the brand's business portfolio) → <https://business.facebook.com/settings> → System
  users → add `funnelwise` (Employee) → Assign assets: the brand's Page and Instagram account with
  insights/view access only, and the app → Generate new token: the app, expiry **Never**, only
  the five read permissions from `meta.md`.
- User: picks the business portfolio; clicks **Generate token**, then copies the token for
  `fw_paste_credential meta access_token`.
- Claude: Page ID and Instagram username → `fw_set_connector` for both.

**TikTok** (`tiktok.md`)
- Claude: <https://developers.tiktok.com/apps> → Connect an app → add Login Kit + Display API with
  the four scopes → Login Kit → Desktop redirect URI `http://localhost:3455/callback/` → Sandbox →
  Target users: the brand's account.
- User: logs in to the developer portal; copies the Client key and secret for
  `fw_paste_credential tiktok client_key` and `client_secret`.
- Claude: `fw_set_connector tiktok own <username>` → `tiktok_login_start` → open the link →
  `tiktok_login_status`.
- User: logs in to TikTok **as the brand's account** and clicks **Authorize**.

**Spotify** (`spotify.md`)
- Claude: <https://developer.spotify.com/dashboard> → Create app (redirect
  `http://127.0.0.1:8888/callback`, Web API) → Settings.
- User: clicks "View client secret" and copies the Client ID and secret for
  `fw_paste_credential spotify client_id` and `client_secret`. The app owner's account needs Premium.

After each platform, run its live check (the same call `connection-check` uses) and tell the user
the one number it returned.

## When it gets stuck

A page layout differs, a button isn't there, or the same step fails twice: stop clicking and
tell the user what you see and which step of the platform guide you're on. They can finish that
step by hand, then you continue. Don't loop.
