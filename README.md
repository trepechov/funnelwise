# Funnelwise

Local marketing analytics for your brand, inside Claude. Funnelwise connects your website and
social accounts (Google Analytics 4, Search Console, YouTube, Instagram, Facebook, TikTok, Spotify),
keeps every report and the numbers behind it in a **brand folder on your computer**, and ships
ready-made skills:

| Skill | What you get |
|---|---|
| `media-kit` | A sponsor-facing media kit or one-page pitch built from your real reach and engagement |
| `seo-opportunities` | A prioritised list of page changes from Search Console: queries to push into the top 3, titles to rewrite, pages competing with each other, indexing problems |
| `content-performance` | Which videos and posts work (age-fair, against your own channel median), the patterns behind them, first changes to make |
| `onboarding`, `start`, `connection-check` | Set up a brand, see what you can do, check every connection |
| `team-access` | Hand a connected brand to a colleague as one password-protected file, or import one |

Ask for anything else too: *"make a one-pager for a tyre brand in Bulgarian"*, *"compare this
month with July"*. Reports reuse the saved data.

**Read-only and local.** Funnelwise's servers can only read. A hook blocks posting, replying,
deleting and messaging tools of other connectors too. Each connector is pinned to your brand's own
account from `brand.yaml`. Credentials stay on your computer; nothing is sent to us.

> Status: **0.3.0, pilot**. Built for Claude Desktop (Code and Cowork) on macOS and for Claude Code.
> See `docs/spikes/` for what is verified and what isn't yet.

## Before you start

About an hour the first time, mostly spent in the platforms' own settings. You need:

- **A Mac** with Claude Desktop (or Claude Code). Windows isn't supported yet.
- **Admin access to the brand's accounts:**
  - Google Analytics 4: Administrator of the property. Search Console: Owner of the property.
  - YouTube: **Owner or Manager of the channel's Brand Account** (Google Account → Brand accounts).
    Channel permissions given only inside YouTube Studio aren't enough for the API.
  - Facebook + Instagram: admin of the Page in a Meta business portfolio, with Instagram as a
    Business or Creator account linked to the Page.
  - TikTok: the account's login. Spotify: any Spotify account, used to create a free developer app.
- A **Google Cloud** account (free) for the Google key and the YouTube sign-in. The setup walks you through it.

Nothing to install by hand: macOS already has `python3` and `openssl`. On a brand-new Mac, the
first `python3` run may ask to install the Command Line Tools; accept it.

## Install

1. **Add the plugin.**
   - **Claude Desktop:** open a **Code** session (any folder) and type
     `/plugin marketplace add trepechov/funnelwise`, then `/plugin install funnelwise@funnelwise`.
     In Cowork you can also use Settings → Plugins → Add marketplace → `trepechov/funnelwise`.
   - **Claude Code in a terminal:**
     ```bash
     claude plugin marketplace add trepechov/funnelwise
     claude plugin install funnelwise@funnelwise
     ```
2. **Create the brand's project folder**, e.g. `Documents/Funnelwise – <Brand>` (empty is fine).
3. **Open that folder as a project:** Claude Desktop → **Code** → new session → choose the folder
   (Claude Code: `cd` into it and run `claude`).
4. Say **"Set up my brand"** (or `/funnelwise:onboarding`). Four short steps: brand details, its
   channels, your role and goal, then connecting each platform with a live check and a first
   report. Secrets go into files Funnelwise opens in your text editor, never into the chat.
   Skip any platform and add it later with *"connect TikTok"*.

**Let Claude do the clicking.** With [Claude in Chrome](https://claude.com/chrome) installed,
choose *"do the clicking for me in my browser"* during setup. Claude creates the Google project,
the Meta app and the TikTok and Spotify apps in your own Chrome. You type passwords, pick
accounts and click the final **Allow**. Whenever a page shows a key, you click its Copy button and
Funnelwise saves it straight from the clipboard, so Claude never sees it.

**A colleague already connected the brand?** Ask them for a keys file (below) and say *"a
colleague sent me the Funnelwise keys"* instead: setup takes two minutes.

Setup writes a `CLAUDE.md` into the folder: it gives Claude the brand's context every time you
open the project, and its last section is yours for standing instructions (tone, audience, what
every report should include).

## Everyday use

Open the brand folder as the project and ask in your own words, in any language:

- *"What can I do?"*: reports suggested for your role and goal.
- *"Check my connections"*
- *"Make a media kit"*, *"Where can we get more Google traffic?"*, *"Which videos work best?"*
- *"Compare 2026 with 2025 for our New Year presentation, as slides"*: anything custom.

Reports land in `reports/`, their numbers in `data/`, so *"what changed since last month?"* works.

**Sharing with a colleague:** *"export the keys for a colleague"* packs every key and sign-in of
the brand into one file, encrypted with a password you type in a macOS window (never in the
chat). Send the file and the password through different channels. Whoever has both can read the
brand's data until the keys are revoked; the export result says how to revoke each one.

**Updating:** `/plugin marketplace update funnelwise`, then `/plugin update funnelwise@funnelwise`
(terminal: `claude plugin marketplace update funnelwise && claude plugin update funnelwise@funnelwise`),
then start a new session.

## How connecting works

| Platform | Easiest path | Limits to know |
|---|---|---|
| GA4 + Search Console | One Google service-account key (`reference/connector-guides/google.md`) | — |
| YouTube | Own Google sign-in client + one sign-in by the channel owner/manager (`youtube.md`) | Publish the Google app ("In production") or the sign-in ends after 7 days |
| Instagram, Facebook | One Meta System User token, never expires (`meta.md`) | Instagram must be a Business/Creator account linked to the Page |
| TikTok | Own TikTok app in Sandbox + one sign-in, no terminal | Display API: profile and per-video totals only |
| Spotify | Own Spotify app (2 values) | No listener or stream numbers exist in any Spotify API |

## The brand folder

```
Funnelwise – <Brand>/
├── CLAUDE.md      project context Claude reads at every start, plus your own standing notes
├── brand.yaml     name, report language, colours, one account ID per platform, competitors, sponsors
├── reports/       <topic>-<YYYY-MM>.md / .html
├── data/          <topic>-<YYYY-MM>.json: the numbers behind each report
└── notes/         profile.md (your role and goal) and brand facts
```

Credentials live in the brand folder's hidden `.credentials/` (folder 700, files 600, git-ignored),
or in `~/.funnelwise/credentials/<brand>/` when the brand folder is synced to a cloud drive (iCloud
Desktop & Documents, Dropbox, Google Drive, OneDrive), so keys never leave the computer.
`fw_prepare_credentials` writes each file with `<paste …>` placeholders for the user to fill in a
text editor; `fw_connection_status` says which fields are still missing without showing values,
and a hook stops Claude from opening, searching or editing credential files. Example: `templates/brand.example.yaml`; schema:
`schemas/brand.schema.json`; a demo brand with fabricated data: `examples/demo-brand/`.

### Output contract

Every report skill saves `data/<topic>-<YYYY-MM>.json`:
`{topic, period: {from, to}, generated_at, brand, language, metrics: {<metrics.yaml id>: number|null},
source, caveats[], extra}`, plus the report in `reports/`, and diffs against the previous
snapshot of the same topic (`fw_diff_snapshot`). KPI definitions: `reference/metrics.yaml`.

## Repository layout

| Path | Contents |
|---|---|
| `.claude-plugin/` | `plugin.json`, `marketplace.json` |
| `.mcp.json` | The 8 own MCP servers |
| `servers/` | `core.py` (brand folder, credentials, snapshots, reports, catalog), `ga4.py`, `search_console.py`, `spotify.py`, `tiktok.py`, `youtube.py`, `instagram.py`, `facebook.py`; `lib/` shared code; `_vendor/` PyYAML, Jinja2, MarkupSafe |
| `hooks/` | `session_start.py` (brand scope summary), `write_guard.py` (read-only + scope guard), `secret_guard.py` (keeps Claude out of credential files) |
| `skills/` | The six skills |
| `reference/` | `metrics.yaml`, `skill-catalog.yaml`, `sources.md`, `connector-guides/`, `connector-gotchas.md`, `report-templates/` |
| `docs/spikes/` | Phase 0 findings; `docs/pilot/` the pilot kit |
| `tests/`, `dev/` | Test suite; `smoke.py` (MCP handshake + optional live calls), `package.sh` |
| `CLAUDE.md` | Rules for working on this repo with Claude Code (not packaged, not loaded by the plugin) |

## Development

```bash
/usr/bin/python3 -m venv .venv && .venv/bin/pip install pytest jsonschema   # once; /usr/bin/python3 is the oldest supported (3.9)
.venv/bin/pytest                                                               # tests
/usr/bin/python3 dev/smoke.py                                                  # every server starts and lists tools
FUNNELWISE_BRAND_DIR=/path/to/test-brand /usr/bin/python3 dev/smoke.py --live  # one real read call per own server
claude --plugin-dir .                                                          # try a local checkout in Claude Code
dev/package.sh                                                                 # dist/funnelwise-<version>.plugin
```

Opening this repo itself in Claude Code also loads its `.mcp.json` as project servers; they fail
there because `${CLAUDE_PLUGIN_ROOT}` is only set for an installed plugin. Use `--plugin-dir` instead.

Rules the tests enforce: servers stay standard-library Python 3.9; every skill in the catalog has a
`SKILL.md` and names only real tools and files; the repo contains no customer identifiers or
secrets; no top-level `bin/` (it blocks installation in Cowork).

## Licence

Not decided yet (plan Q2). Until then: all rights reserved, see `LICENSE`. Third-party code:
`THIRD_PARTY_NOTICES.md`.
