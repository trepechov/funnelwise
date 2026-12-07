# Browser-assisted setup

Claude does the clicking in the user's own browser while the user watches. The user signs in,
picks accounts and approves. Before any console Claude asks whether the user is the **first** to
set up Funnelwise for the brand (path A: create what's needed, after a "yes") or whether **someone
already set it up** (path B: use their access, create nothing). See "First setup or joining?".
Use it when the user asks for it, or offer it when a browser tool is available. Each platform's own guide (`google.md`, `youtube.md`, `meta.md`, `tiktok.md`,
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
| Path B: works in the project, service account, client or app the brand already has | Path B: gets the keys file, access file or permission from the person who set it up |
| Path A: creates a project, service account, client, app or system user **only** after the user said "yes" to that platform's one-sentence plan | Chooses which Google, Meta or TikTok account to use when a page asks |
| Clicks Download for files that hold a key without showing it (Google service-account key) | Clicks the final **Allow / Continue / Approve** on every sign-in or consent screen |
| Adds the Funnelwise robot email as a **Viewer / Restricted** user in GA4 and Search Console, only when the user asks for it and confirms the property | Accepts terms of service and developer agreements |
| Reads non-secret IDs: GA4 property ID, Search Console property name, YouTube channel ID, Page ID | Handles every screen that **shows a secret** (see below) |

Never click Delete, Remove, Revoke, Transfer, billing or payment buttons, and never change
anything outside the setup steps.

## First setup or joining?

Before opening any console, ask once per brand (multiple choice):

> *"Is someone already using Funnelwise for <Brand>, or are you the first to set it up?"*
> - **I'm the first**: create what Funnelwise needs.
> - **Someone already set it up** (a colleague, the agency, the brand's admin): use their setup.
> - **Not sure**

### Path A: first setup, create what's needed

The user sets Funnelwise up for the brand, so Claude creates what each platform needs, in the
user's accounts:

| Platform | Created on path A |
|---|---|
| Google (GA4 + Search Console) | Cloud project "Funnelwise <Brand>", the two APIs, service account `funnelwise` and its key; the robot added as **Viewer** in GA4 and **Restricted** in Search Console |
| YouTube | In the same project: the YouTube APIs, the sign-in screen (published), a Desktop client; then the sign-in |
| Instagram + Facebook | A Meta app (Business) in the brand's business portfolio, system user `funnelwise`, the Page and Instagram account assigned read-only, the token |
| TikTok | A developer app in Sandbox; then the sign-in |
| Spotify | A developer app |

Per platform:
1. **Right account.** Say in one line which account is signed in to that console and ask whether
   it administers the brand (Google: GA4 admin and Search Console owner; Meta: admin of the brand's
   business portfolio; TikTok: the brand's account). If not, the user switches first.
2. **One "yes" per platform.** Say in one sentence what you'll create, with names and the account
   (e.g. *"I'll create the Google Cloud project 'Funnelwise Acme' with a service account `funnelwise`
   in you@example.com and add it as Viewer to GA4 and Restricted to Search Console. OK?"*). Wait
   for "yes". It covers that platform's row only.
3. **Already there?** If you see a project or app that is clearly Funnelwise's for this brand
   (e.g. "Funnelwise <Brand>"), stop and ask: someone may have set it up already (path B for that
   platform).

When everything is connected, offer the `team-access` export: the next person then takes path B
with one keys file in two minutes.

### Path B: someone already set it up, use their setup

Create nothing: no project, service account, client, app or system user, not even when you can't
find what you're looking for.

1. **Best: a Funnelwise keys file.** Ask the person who set it up to say *"share access with my
   colleague"* in their Funnelwise (`team-access` export) and send the `.fwkeys` file and its
   password through different channels. Import it, run the connection check. That covers every
   platform in the file, sign-ins included.
2. **No keys file**: per platform, ask the person who set it up for:

| Platform | What to ask for | Then Claude |
|---|---|---|
| GA4 + Search Console | The service-account key file (`.json`) of the brand's Funnelwise robot (the robot is already Viewer / Restricted), the GA4 property ID and the Search Console property name | `fw_import_credential google-service-account`, live check |
| YouTube | The sign-in client of the brand's Funnelwise Google project (the client `.json`, or ID + secret), **and** Owner or Manager of the channel's Brand Account for the user. Or they do the one sign-in themselves from the link | `fw_import_credential google-oauth-client` (or `fw_paste_credential`), `youtube_login_start` |
| Instagram + Facebook | Either the System User token, or **full-control (admin) access to the brand's business portfolio** for the user's Facebook account | With access: "Find what exists" → the portfolio's existing app and system user → generate a new token for that system user |
| TikTok | The existing app's Client key and secret, and the one sign-in as the brand's TikTok account (they can do it from the link) | `fw_paste_credential tiktok …`, `tiktok_login_start` |
| Spotify | The existing app's Client ID and secret | `fw_paste_credential spotify …` |

3. Can't get it now → say exactly what to ask for (the row above) and move on to the next platform.
4. A platform the existing setup never covered (*"we never connected TikTok"*) → ask whether to set
   it up now; if yes, path A for that platform only.
5. Access works but shows "no access" to the property, Page or channel → the person who set it up
   must add it (the roles above). Don't add it yourself unless the user is that admin and asks.

**Not sure** → suggest asking the brand's admin or agency one question: *"Is Funnelwise already set
up for <Brand>?"* If the user wants to go on now, look with the brand admin's account signed in
("Find what exists"): a Funnelwise project or app for the brand → path B; nothing → ask once more,
then path A.

### Find what exists

On path B (to find the app the brand already uses) and for "Not sure":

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
4. **Found nothing** → the usual cause is the **wrong account** or missing permission, not a
   missing app. Don't create anything. Say which account is signed in and ask the user to sign in
   with the account that has access to the brand's business portfolio / Cloud project, or to ask
   the person who set it up for that access (path B table), then look again.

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
- Path B with a key file: import it, then the live check. No console work.
- Path B, the user has access to the brand's Funnelwise project (found with "Find what exists"):
  open <https://console.cloud.google.com/> with that project → make sure **Google Analytics Data API** and **Google Search Console API** are enabled →
  IAM & Admin → Service accounts → the brand's Funnelwise service account → Keys → Add key → JSON →
  Create (it downloads; the key isn't shown) → `fw_import_credential google-service-account`.
- Path A only (after the user's "yes"): <https://console.cloud.google.com/projectcreate>
  → project "Funnelwise <Brand>" → the same APIs → create service account `funnelwise` → key as above.
- Granting access (path A, or when the user is the property's admin and asks for it; confirm the
  property first): GA4 Admin → Property access management → add the robot email as **Viewer**, "Notify"
  off. Search Console → Settings → Users and permissions → add it as **Restricted**. Never a higher
  role. Read the property ID and the exact property name, then `fw_set_connector`.
- User: signs in to Google; picks the Google account that administers the brand's property.
- If key creation is blocked by an organization policy, stop and explain: a Workspace admin must
  allow service-account keys, or use a project outside the organization.

**YouTube** (`youtube.md`), in the same Google project. Path B: import the client the person who
set it up sent (`fw_import_credential google-oauth-client`) and skip to the sign-in. Path A:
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

**Instagram + Facebook** (`meta.md`). Path B with a token: `fw_paste_credential meta access_token`.
Path B with admin access to the portfolio: "Find what exists" → the portfolio's existing app and
system user → if the system user lacks the Page, Instagram account or app, assign them (after a
"yes") → Generate new token as below. A new token for an existing system user is fine; a new app
or system user is not. Below is path A.
- Claude: <https://developers.facebook.com/apps> → Create app (use case Other, type Business,
  linked to the brand's business portfolio) → <https://business.facebook.com/settings> → System
  users → add `funnelwise` (Employee) → Assign assets: the brand's Page and Instagram account with
  insights/view access only, and the app → Generate new token: the app, expiry **Never**, only
  the five read permissions from `meta.md`.
- User: picks the business portfolio; clicks **Generate token**, then copies the token for
  `fw_paste_credential meta access_token`.
- Claude: Page ID and Instagram username → `fw_set_connector` for both.

**TikTok** (`tiktok.md`). Path B: the existing app's key and secret from the person who set it up
→ `fw_paste_credential`, then the sign-in below. Path A:
- Claude: <https://developers.tiktok.com/apps> → Connect an app → add Login Kit + Display API with
  the four scopes → Login Kit → Desktop redirect URI `http://localhost:3455/callback/` → Sandbox →
  Target users: the brand's account.
- User: logs in to the developer portal; copies the Client key and secret for
  `fw_paste_credential tiktok client_key` and `client_secret`.
- Claude: `fw_set_connector tiktok own <username>` → `tiktok_login_start` → open the link →
  `tiktok_login_status`.
- User: logs in to TikTok **as the brand's account** and clicks **Authorize**.

**Spotify** (`spotify.md`). Path B: the existing app's ID and secret → `fw_paste_credential`.
Path A:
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
