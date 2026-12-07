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

> Status: **0.3.3, pilot**. Built for Claude Desktop (Code and Cowork) and Claude Code. Tested on
> macOS; Windows and Linux are supported but not yet tested on a real machine.
> See `docs/spikes/` for what is verified and what isn't yet.

## Install by asking Claude

The quickest way. Open Claude Desktop → **Code** → **New session** (any folder, e.g. Documents)
and paste:

> Install the Funnelwise plugin from https://github.com/trepechov/funnelwise in my Claude Code.
> Follow the "Instructions for Claude" in its README: check my computer, install everything it needs,
> verify it, and get me ready to set up a new brand project.

Or in Bulgarian:

> Инсталирай плъгина Funnelwise от https://github.com/trepechov/funnelwise в моя Claude Code.
> Следвай „Instructions for Claude“ в README-то: провери компютъра ми, инсталирай всичко нужно,
> провери, че работи, и ме подготви да настроим нов проект за бранд.

Claude checks your computer and installs what is missing. It then installs the plugin, tests every
connector server and creates the brand's folder. Two things it can't do for you: click through
an installer window if one appears (macOS Command Line Tools, or Python on Windows), and open a
new session in the brand folder at the end. In that new session, say *"Set up my brand"*.

### Instructions for Claude

You are installing Funnelwise for the person you are talking to. They may not be a developer.
Talk to them in their language, in plain words, one step at a time. Run the commands yourself
with your shell tool. Ask them only for what needs their hands: an installer window, a slash
command, a choice. **Never ask for passwords, API keys or tokens in the chat.** The brand setup after
step 7 collects them through files and the clipboard, never through the conversation.

1. **Check the system.** Run `uname -s`: `Darwin` is macOS, `Linux` is Linux, and `MINGW…` or
   `MSYS…` is Windows (Claude Code runs its shell in Git Bash there). Windows and Linux are
   supported but not yet tested on a real machine: say so, and tell the person to report anything
   that doesn't work.
2. **Install what is missing.** Funnelwise needs Python 3.9 or newer, `openssl` and `git`. It
   starts its servers with `sh`, trying `python3`, then `python`, then `py -3`.
   - **macOS:** the Command Line Tools provide `python3`, `git` and `openssl`. Run
     `xcode-select -p`. If it fails, run `xcode-select --install`, tell the person that a macOS
     window opened, that they should click **Install**, and that it takes 5–15 minutes. When they
     say it's done, run `xcode-select -p` again. Python from python.org or Homebrew works too.
   - **Windows:** Git for Windows is already there (Claude Code needs it) and provides `sh` and
     `openssl`. If no Python is found in step 3, ask the person to install it from
     python.org/downloads and to tick **"Add python.exe to PATH"** on the installer's first
     screen (or, with their OK, run `winget install -e --id Python.Python.3.12`). Then they must
     close Claude completely and open it again, because the app reads the PATH only when it starts.
   - **Linux:** install `python3`, `openssl` and `git` with the distribution's package manager
     (e.g. `sudo apt install python3 openssl git`). Ask before running `sudo`. Claude Desktop
     doesn't exist for Linux: use Claude Code.
3. **Check the runtime.** Every command must succeed:
   ```bash
   for PY in python3 python "py -3"; do $PY -c 'import sys; assert sys.version_info >= (3, 9)' 2>/dev/null && break; PY=; done
   [ -n "$PY" ] && $PY -c 'import sys; print("python", sys.version.split()[0])'
   openssl version
   git --version
   ```
   Remember which Python worked (`$PY`) for step 5. Nothing to `pip install`: the Python libraries
   Funnelwise uses (PyYAML, Jinja2, MarkupSafe) ship inside the plugin, and the servers use only
   the standard library. On macOS, if an older `python3` comes first on PATH, show the person
   which one (`which -a python3`). Ask before changing their shell profile.
4. **Install the plugin** for the user (all projects):
   ```bash
   claude plugin marketplace add trepechov/funnelwise
   claude plugin install funnelwise@funnelwise --scope user
   ```
   If it is already installed, update it instead:
   `claude plugin marketplace update funnelwise && claude plugin update funnelwise@funnelwise`.
   If `claude` isn't found, try `~/.local/bin/claude`. If neither exists (it can happen inside
   Claude Desktop), ask the person to type these two lines in the chat box one at a time, and to
   tell you when both have finished:
   `/plugin marketplace add trepechov/funnelwise` and `/plugin install funnelwise@funnelwise`
   (choose *user scope* if asked).
5. **Verify the install.** Find where it was installed, then start every server once:
   ```bash
   FW="$($PY -c 'import json,os; d=json.load(open(os.path.expanduser("~/.claude/plugins/installed_plugins.json"))); print(d["plugins"]["funnelwise@funnelwise"][0]["installPath"])')"
   echo "$FW"
   cd "$HOME" && sh "$FW/servers/launch.sh" dev/smoke.py
   ```
   All 8 lines (funnelwise, ga4, search-console, spotify, tiktok, youtube, instagram, facebook)
   must start with ✓. If one doesn't, show the person the error and stop there. This step makes
   no network calls and needs no keys. The servers start the same way the app starts them.
6. **Create the brand folder.** Ask for the brand's name and whether a colleague already sent
   them a brand folder or a Funnelwise keys file. Otherwise create a new, empty folder:
   `mkdir -p "$HOME/Documents/Funnelwise – <Brand>"`. Use a separate folder for each brand, and
   never create one inside another brand's folder. Don't write `brand.yaml` or anything else
   into it: the brand setup does that.
7. **Hand over.** The plugin loads in new sessions only, and the brand setup has to run in a
   session opened in the brand folder. Tell the person, with the exact folder path:
   - Claude Desktop → **Code** → **New session** → choose the folder.
     (Claude Code in a terminal: `cd` into the folder and run `claude`.)
   - Then say *"Set up my brand"* (*„Настрой моя бранд“*). With a keys file from a colleague,
     say *"a colleague sent me the Funnelwise keys"* instead.
   - Before that, optionally install [Claude in Chrome](https://claude.com/chrome), so Claude can
     do the clicking in Google, Meta, TikTok and Spotify during setup.
   - Have ready the admin access listed under [Before you start](#before-you-start): about an
     hour the first time, mostly in the platforms' own settings.

## Before you start

Setup starts with one question: are you the **first** to set up Funnelwise for this brand, or has
**someone already set it up**? If someone has, Funnelwise creates nothing: ask them for a
Funnelwise keys file (two minutes) or for the access listed in each platform's guide.

If you're the first: about an hour, mostly spent in the platforms' own settings. You need:

- **A computer with Claude Desktop or Claude Code:** macOS (tested), Windows or Linux (supported,
  not yet tested on a real machine; on Linux, Claude Code only).
- **Admin access to the brand's accounts:**
  - Google Analytics 4: Administrator of the property. Search Console: Owner of the property.
  - YouTube: **Owner or Manager of the channel's Brand Account** (Google Account → Brand accounts).
    Channel permissions given only inside YouTube Studio aren't enough for the API.
  - Facebook + Instagram: admin of the Page in a Meta business portfolio, with Instagram as a
    Business or Creator account linked to the Page.
  - TikTok: the account's login. Spotify: any Spotify account, used to create a free developer app.
- A **Google Cloud** account (free) for the Google key and the YouTube sign-in. The setup walks you through it.

Software: **Python 3.9 or newer**, `openssl` and `git`. Python libraries need no installing,
because they ship inside the plugin.

| | macOS | Windows | Linux |
|---|---|---|---|
| Python 3.9+ | Apple's Command Line Tools (on a brand-new Mac the first `python3` run offers to install them; accept), or python.org / Homebrew | python.org/downloads: tick **"Add python.exe to PATH"** on the installer's first screen | `python3` from the package manager |
| `sh`, `openssl`, `git` | built in / Command Line Tools | **Git for Windows** (git-scm.com, default options; Claude Code needs it anyway) | package manager |

After installing Python or Git, close the Claude app completely and open it again: it reads the
PATH only when it starts. At the start of every session Funnelwise checks that Python (and on
Windows, `sh`) can be found and says what is missing.
On Windows, file permissions don't lock the keys down the way they do on macOS and Linux; they
stay in your own user folder, so don't share that Windows account.
[Install by asking Claude](#install-by-asking-claude) checks all of this for you.

## Install by hand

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
   (Claude Code: `cd` into it and run `claude`). Step by step in
   [A project per brand in Claude Desktop](#a-project-per-brand-in-claude-desktop).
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

## A project per brand in Claude Desktop

One brand, one folder, one project. The folder holds everything Claude needs to know about the
brand, so every new chat started in it begins with the full context.

**Code session (recommended, tested)**

1. **Make the folder.** In Finder create `Documents/Funnelwise – <Brand>`, e.g.
   `Funnelwise – Acme`. Use a separate folder for every brand, and don't put it inside another
   brand's folder.
2. **Start a session in it.** Claude Desktop → **Code** → **New session** → choose the folder.
   Later chats for this brand start the same way. The folder stays in the recent-folders list, so
   it is one click.
3. **Fill in the context (first time only).** Say *"Set up my brand"*. Setup writes into the
   folder:
   - `brand.yaml`: name, website, report language, one account per platform
   - `notes/profile.md`: your role and goal
   - `CLAUDE.md`: the brand context Claude reads at the start of every chat
   - `reports/`, `data/`: empty, filled by the first report

   Already have a brand folder (from a colleague, or set up earlier)? Start a session in it and
   say *"use this folder as my brand"*. Funnelwise adds the missing `CLAUDE.md`.
4. **Add your standing instructions.** Open `CLAUDE.md` in a text editor and write under
   *Notes for this brand* what every chat should know: audience, tone, sponsors to keep in mind,
   what each report must include. Or just tell Claude *"add to the brand notes: …"*.
5. **Check that the context loads.** Start a **new** session in the folder and ask
   *"Which brand is this and what is connected?"*. Claude should answer with the brand name, its
   report language and the connected platforms without asking you. Then start chatting:
   *"Check my connections"*, *"How did last month go?"*.

**Cowork project (beta, not tested with Funnelwise yet)**

Claude Desktop → **Cowork** → **Projects** → **+** → **Use an existing folder** → choose the brand
folder. Name the project after the brand. In the project's instructions write: *"Funnelwise brand
folder for <Brand>. Read CLAUDE.md first and use only the Funnelwise tools for data."* Funnelwise
must be installed in Cowork too (Settings → Plugins). If step 5 above doesn't work in a Cowork
project, use a Code session.

## On your phone

Funnelwise's servers and keys stay on your Mac, so the Claude phone app can't use them on its
own. Instead, the phone drives a session that runs on the Mac. You can check numbers and ask for
reports from anywhere, with the same brand context and the same read-only tools.

**Remote Control (Code sessions; not yet tested with Funnelwise)**

1. On the Mac, open the brand's Code session (steps above) and type `/remote-control`.
   In a terminal, run `claude --remote-control` from the brand folder instead.
2. On the phone, open the Claude app with the same account → **Code** → pick the session
   (or scan the QR code the Mac shows).
3. Ask as usual: *"How did Instagram do last week?"*, *"Make the monthly report and give me the
   summary here."* Reports are saved in the brand folder on the Mac. Ask for the summary in the
   chat to read it on the phone.

What it needs:
- The Mac switched on, awake and online, with the session open. Plugged in, set System
  Settings → Battery/Energy → *Prevent automatic sleeping when the display is off*.
- The latest Claude Desktop and Claude phone apps, signed in to the same account.
- Installing and updating Funnelwise (`/plugin …`) still happens on the Mac.

**Cowork from the phone.** Cowork projects can also take tasks from the phone (Cowork on the web
and phone: choose your computer under **Devices**, and Claude asks before it uses the folder). On
Team and Enterprise plans an admin must turn on *Computer access* (*Remote control*). The older
**Dispatch** feature is being retired, so don't build a new setup on it.

**Without the Mac.** To read and discuss finished reports when the Mac is off, upload the files
from `reports/` to a project on claude.ai. That copy doesn't update itself: its numbers are as old
as the reports, and it can't pull fresh data.

The phone gets the same access as the session on the Mac. Funnelwise only reads data and keeps
Claude out of credential files, but Claude can still read the brand folder.

## Everyday use

Open the brand folder as the project and ask in your own words, in any language:

- *"What can I do?"*: reports suggested for your role and goal.
- *"Check my connections"*
- *"Make a media kit"*, *"Where can we get more Google traffic?"*, *"Which videos work best?"*
- *"Compare 2026 with 2025 for our New Year presentation, as slides"*: anything custom.

Reports land in `reports/`, their numbers in `data/`, so *"what changed since last month?"* works.

**Sharing with a colleague:** *"export the keys for a colleague"* packs every key and sign-in of
the brand into one file, encrypted with a password you type in a password window of your computer (never in the
chat; on Linux it needs `zenity` or `kdialog`). Send the file and the password through different channels. Whoever has both can read the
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
