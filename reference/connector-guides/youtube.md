# Connect YouTube

Funnelwise reads YouTube with your own Google sign-in client and one sign-in by an Owner or
Manager of the channel's Brand Account. About 20 minutes, once.

- **Public numbers** (subscribers, views, likes, comments, the video list).
- **YouTube Analytics** (watch time, average view duration, traffic sources, countries, age and
  gender, new subscribers per period).

Funnelwise asks only for read access (`youtube.readonly`, `yt-analytics.readonly`). It can't
upload, edit, comment or delete.

## Someone already set it up?

Don't create a new project or client. Ask the person who set it up for a Funnelwise keys file
(`.fwkeys`, `team-access` skill: it includes the sign-in), or for the brand's Funnelwise sign-in
client (the client `.json`, or Client ID + secret). With the client, Claude imports it and you do
only steps 6 and 7, signing in as an Owner or Manager of the Brand Account (see below), or that
person signs in from the link.

## What you need (first setup)

- The Google Cloud project you made for Analytics and Search Console (`google.md`), or a new one.
- The person who will sign in must be an **Owner or Manager of the channel's Brand Account**.

### Studio permissions vs Brand Account permissions

YouTube has two separate permission systems, and only one of them works with the API:

| | YouTube Studio → Settings → **Permissions** | Google Account → **Brand accounts** |
|---|---|---|
| Roles | Owner (one), Manager, Editor, Viewer… | Primary owner (one), **Owner (several allowed)**, Manager, Communications manager |
| Works in YouTube Studio | Yes | Yes |
| Works with the API (Funnelwise) | **No**, not even Manager. A sign-in acts as the person's own account, which has no channel | **Yes**. Google's account chooser lists the channel itself, and the sign-in belongs to the channel |

Only the *Primary* owner is limited to one person. The Primary owner can make anyone else an
**Owner** or **Manager**.

**Check:** open <https://myaccount.google.com/brandaccounts> signed in as the person who will
sign in. If the channel is listed, they can do step 7. If it isn't, the Primary owner adds them
there (the channel → **Manage permissions** → invite as Owner or Manager), or the Primary owner
does the step-7 sign-in themselves (the link works from another computer).

If the channel is not a Brand Account (it is the personal Google account's own channel), only
that Google account can sign in.

## Steps

1. **Turn on the two APIs.** <https://console.cloud.google.com/> → the project → **APIs &
   Services → Library**. Enable **YouTube Data API v3**, then **YouTube Analytics API**.
2. **Set up the sign-in screen.** Menu → **Google Auth Platform** (or **APIs & Services → OAuth
   consent screen**) → **Get started**. App name e.g. "Funnelwise <Brand>", your email as support
   contact, audience **External**, then **Create**.
3. **Publish it (important).** **Audience → Publishing status → Publish app → Confirm**, so the
   status reads **In production**. An app left in **Testing** ends every sign-in after 7 days and
   YouTube disconnects every week. You don't need Google's verification for the brand's own use:
   the sign-in just shows a "Google hasn't verified this app" warning once (step 7). If the brand
   uses Google Workspace, choosing audience **Internal** also avoids the 7-day limit.
4. **Create the client.** **Clients → Create client** → application type **Desktop app** → name
   "Funnelwise" → **Create**. Keep the window with the **Client ID** and **Client secret** open.
5. **Give the client to Funnelwise without pasting it into the chat.** Claude runs
   `fw_prepare_credentials youtube`, which creates `client_secret.json` in the brand's private
   credentials folder and opens it in your text editor. Replace the two `<paste …>` values (keep
   the quotes) and save. Or click **Download JSON** and tell Claude *"the YouTube client file is in
   my Downloads"*: it imports the file with `fw_import_credential kind=google-oauth-client`.
6. **Channel ID.** YouTube Studio → **Settings → Channel → Advanced settings**, or
   <https://www.youtube.com/account_advanced>: the ID starts with `UC`. Claude saves it with
   `fw_set_connector youtube own <UC…> {"handle": "@…"}`.
7. **Sign in once.** Claude runs `youtube_login_start` and gives you a link. Open it, choose the
   **brand's channel** if Google asks which account or channel. On "Google hasn't verified this
   app", click **Advanced → Go to Funnelwise <Brand>** (it's your own app), then **Continue** /
   **Allow**. The browser says "Google sign-in received". Claude checks with `youtube_login_status`.
   If the owner is somewhere else, send them the link: their browser ends on a page that doesn't
   load (`http://127.0.0.1:3456/?…code=…`). They copy that whole address and send it back, and
   Claude finishes with `youtube_login_finish`.

Funnelwise saves the sign-in only if the account can read **this channel's** Analytics. If the
wrong account signs in, nothing is saved and Claude tells you which account it was.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| "Google says this sign-in ends in 7 days" right after signing in | App still in **Testing** | Step 3 (Publish app), then sign in again |
| "The Google sign-in has expired or was revoked" after about a week | Same: Testing mode | Step 3, then `youtube_login_start` again |
| "Signed in as … which can't read the Analytics of the brand's channel" | A personal account signed in, or the person has only Studio permissions (even Manager) | See *Studio permissions vs Brand Account permissions*; sign in again picking the channel itself |
| "The signed-in account can't read this channel's Analytics" on a report | The saved sign-in lost its Brand Account role, or was made by the wrong account | Same as above |
| "YouTube's API limit is used up for now" | Daily quota or rate limit (not a sign-in problem) | Try again later; the quota resets at midnight Pacific time |
| "The saved YouTube sign-in was not made by Funnelwise" | An older YouTube connector's `token.json` (it can also upload/edit) | Remove the old app at myaccount.google.com → Security → Third-party connections, then `youtube_login_start` |
| "Access blocked: … has not completed the Google verification process" / `access_denied` | App in Testing and the person isn't a test user | Step 3 |
| `redirect_uri_mismatch` | Client type isn't **Desktop app** | Step 4 again with Desktop app |
| "The YouTube Data API or YouTube Analytics API is not enabled" | API not enabled | Step 1, in the same project as the client |
| "Port 3456 is busy" | Another sign-in is still waiting | Wait 10 minutes or use the other-computer route |
