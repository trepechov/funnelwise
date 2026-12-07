# Browser-assisted setup

Claude does the clicking in the user's own browser while the user watches. The user signs in,
picks accounts and approves. Claude uses what the brand **already has**: it never creates a cloud
project, service account, app or system user on its own (see "Existing access first"). Use it when the user asks for it, or offer it when a browser tool is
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
| Opens pages, fills in names, redirect URIs, app types and scopes, enables APIs, ticks permissions, clicks Next / Save | Types passwords and 2FA codes, solves captchas |
| Works in the project, service account, client or app the user named | Says which existing project, service account or app to use, or gets the access file from the brand's admin |
| Creates a project, service account, client, app or system user **only** after the user asked for a new one and said "yes" to the one-sentence summary | Chooses which Google, Meta or TikTok account to use when a page asks |
| Clicks Download for files that hold a key without showing it (Google service-account key) | Clicks the final **Allow / Continue / Approve** on every sign-in or consent screen |
| Adds the Funnelwise robot email as a **Viewer / Restricted** user in GA4 and Search Console, only when the user asks for it and confirms the property | Accepts terms of service and developer agreements |
| Reads non-secret IDs: GA4 property ID, Search Console property name, YouTube channel ID, Page ID | Handles every screen that **shows a secret** (see below) |

Never click Delete, Remove, Revoke, Transfer, billing or payment buttons, and never change
anything outside the setup steps.

## Existing access first

Access to a brand is given by whoever administers its accounts. A team member gets **files** with
the right access level from them; Funnelwise doesn't make new access by itself. Before opening
any console for a platform, ask one multiple-choice question:

1. **"A colleague sent me a Funnelwise keys file (.fwkeys)"** → `team-access` import, no browser.
2. **"I have the access file"** (Google: a service-account key `.json` whose robot is already
   **Viewer** in GA4 and **Restricted** in Search Console; Meta: a System User token) → import it
   (`fw_import_credential` / `fw_paste_credential`), then run the live check. If the check fails
   with "no access", the robot hasn't been added yet: ask the admin to add it with those roles. Don't
   add it yourself unless the user is that admin and asks you to.
3. **"Use what the brand already has"** (Google Cloud project, service account, Meta app, system
   user) → the user may name it; if not, **find it** (see "Find what exists" below), show the user
   what you found and ask which one to use. Work inside exactly that one.
4. **"Create new ones for me"** → only on this answer, and only after "Find what exists" came back
   empty with the right account signed in. Say in one sentence what you'll create and in
   which account (e.g. *"I'll create a Google Cloud project 'Funnelwise Acme' with a service account
   `funnelwise` in the account you're signed in as, you@example.com. OK?"*) and wait for "yes".

### Find what exists

Before any create step, and whenever the user doesn't name the project or app:

1. **Check who is signed in.** Read the account shown in the console (Google account email, Meta
   profile name and the business portfolios it can open). Tell the user in one line and ask
   whether that is the account that administers the brand's accounts.
2. **Look in the lists** (read only, don't open settings you don't need):
   - Google: the project picker in <https://console.cloud.google.com/>, then IAM & Admin → Service
     accounts in each likely project (names like the brand, "funnelwise", "analytics").
   - Meta: <https://business.facebook.com/settings> → the brand's business portfolio → **Accounts →
     Apps** and **Users → System users**; also <https://developers.facebook.com/apps> (apps of the
     signed-in person). Any app connected to the brand's portfolio works; it doesn't have to be
     called Funnelwise.
   - TikTok / Spotify: the developer portal's app list.
3. **Found something** → list it (name, ID, which portfolio/project) and ask which to use.
4. **Found nothing** → the usual cause is the **wrong account**, not a missing app. Don't create
   anything. Say which account is signed in, ask the user to sign in with the account that owns
   the brand's business portfolio / Cloud project (or to ask its admin to add them), and look
   again. Only when the user confirms the brand really has none, offer option 4.

If the user is not an admin of the brand's accounts, options 1 and 2 are the way: tell them what to
ask the admin for (the file, and the roles above), and stop for that platform until they have it.
Never create a project, service account, OAuth client, app or system user just because none was
found, and never grant more than read access. Before changing who can access an account (GA4, Search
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
- Options 1–2 above: import the file the user has, then the live check. No console work.
- Option 3 (existing project): open <https://console.cloud.google.com/> with the project the user
  named → make sure **Google Analytics Data API** and **Google Search Console API** are enabled →
  IAM & Admin → Service accounts → the service account the user named → Keys → Add key → JSON →
  Create (it downloads; the key isn't shown) → `fw_import_credential google-service-account`.
- Option 4 only (user asked for new ones and said "yes"): <https://console.cloud.google.com/projectcreate>
  → project "Funnelwise <Brand>" → the same APIs → create service account `funnelwise` → key as above.
- Granting access (only when the user is the property's admin and asks for it, after confirming the
  property): GA4 Admin → Property access management → add the robot email as **Viewer**, "Notify"
  off. Search Console → Settings → Users and permissions → add it as **Restricted**. Never a higher
  role. Read the property ID and the exact property name, then `fw_set_connector`.
- User: signs in to Google; picks the Google account that administers the brand's property.
- If key creation is blocked by an organization policy, stop and explain: a Workspace admin must
  allow service-account keys, or use a project outside the organization.

**YouTube** (`youtube.md`), in the same Google project (option 3 or 4 above; with option 2 the
user may already have the sign-in client file: `fw_import_credential google-oauth-client`)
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

**Instagram + Facebook** (`meta.md`). Option 2 = a System User token from the business admin.
Option 3 (the usual one): "Find what exists" in the brand's business portfolio → use its existing
app and system user → if the system user lacks the Page, Instagram account or app, assign them
(after a "yes") → Generate new token as below. A new token for an existing system user is fine;
a new app or system user is not.
Below is option 4, only after "Find what exists" found no app with the right account signed in.
- Claude: <https://developers.facebook.com/apps> → Create app (use case Other, type Business,
  linked to the brand's business portfolio) → <https://business.facebook.com/settings> → System
  users → add `funnelwise` (Employee) → Assign assets: the brand's Page and Instagram account with
  insights/view access only, and the app → Generate new token: the app, expiry **Never**, only
  the five read permissions from `meta.md`.
- User: picks the business portfolio; clicks **Generate token**, then copies the token for
  `fw_paste_credential meta access_token`.
- Claude: Page ID and Instagram username → `fw_set_connector` for both.

**TikTok** (`tiktok.md`). Option 3 = the app the user names; below is option 4.
- Claude: <https://developers.tiktok.com/apps> → Connect an app → add Login Kit + Display API with
  the four scopes → Login Kit → Desktop redirect URI `http://localhost:3455/callback/` → Sandbox →
  Target users: the brand's account.
- User: logs in to the developer portal; copies the Client key and secret for
  `fw_paste_credential tiktok client_key` and `client_secret`.
- Claude: `fw_set_connector tiktok own <username>` → `tiktok_login_start` → open the link →
  `tiktok_login_status`.
- User: logs in to TikTok **as the brand's account** and clicks **Authorize**.

**Spotify** (`spotify.md`). Option 3 = the app the user names; below is option 4.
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
