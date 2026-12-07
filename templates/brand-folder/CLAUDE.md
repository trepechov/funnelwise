# Funnelwise brand project

This folder is one brand's marketing workspace for the Funnelwise plugin. Open it as the project
folder (Claude Desktop → **Code** → choose this folder, or run `claude` here) so every session
starts with this brand. Other brands have their own folders: don't read or mix their data here
unless the user asks for a comparison across brands.

## Where things are

- `brand.yaml`: brand name, report language, and the **only** account per platform to use.
- `notes/profile.md`: who is asking (role and goal). Shape suggestions around it.
- `notes/`: brand facts worth remembering. Add new ones to `notes/brand-facts.md` when the user
  tells you something lasting (audience, tone, sponsors, campaigns).
- `reports/`: finished reports. `data/`: the numbers behind them. Reuse them before fetching again,
  and compare with earlier snapshots when it helps.

## Rules

- Get platform data only through the Funnelwise connectors. They are read-only and locked to the
  accounts in `brand.yaml`.
- Never post, reply, delete, schedule or message on any platform.
- Save the numbers behind every report with `fw_save_snapshot` and the report with `fw_save_report`,
  in the brand's report language.
- Never open, print, copy or edit credential files (`.credentials/`, `~/.funnelwise/credentials/`).
  When a platform fails, run the `connection-check` skill and follow its advice; for a missing or
  broken connection, the `onboarding` skill reconnects it.
- Say where a number comes from and the period it covers. If a platform can't give a number
  (for example Spotify listener counts), say so instead of estimating it.

## Things to ask

- "What can I do?": reports suggested for your role and goal.
- "Check my connections"
- "Make a media kit", "Where can we get more Google traffic?", "Which videos and posts work best?"
- Anything custom, e.g. "Compare 2026 with 2025 for our New Year presentation, as slides."
- "Connect TikTok", "Set up my brand": add or fix a platform.

## Notes for this brand

<!-- Your own standing instructions: tone, audience, what every report should include. Claude reads
this file at the start of every session. -->
