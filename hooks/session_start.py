#!/usr/bin/env python3
"""SessionStart hook: tell Claude which brand folder is active and what it is scoped to.

Replaces prose scoping rules in a project CLAUDE.md: the IDs now come from brand.yaml, and this summary puts
them in front of the model at the start of every session.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "servers"))


def summary() -> str:
    from lib import bootstrap

    bootstrap()
    from lib.mcp_stdio import ToolError
    from lib.workspace import SCOPE_FIELDS, brand_source, known_brands, load_brand

    d, source = brand_source()
    if source == "last-used" and len(known_brands()) > 1:
        names = "; ".join(f"{b['name']} ({b['folder']})" for b in known_brands())
        return ("Funnelwise: this session's folder is not a brand folder, and this computer has several brands: "
                f"{names}. Before any Funnelwise data call or report, ask the user which brand this session is "
                "for, or whether they want to set up a new one (the `onboarding` skill), then select it with "
                "fw_use_brand. Never mix brands in one report unless the user asks for a cross-brand overview "
                "(fw_list_brands). Suggest opening the brand's folder as the project next time.")
    if d is None:
        return ("Funnelwise is installed but no brand is set up in this folder yet (no brand.yaml). If the user "
                "asks about Funnelwise, marketing reports, media kits or SEO/social data, run the `onboarding` "
                "skill and open with its welcome message. Don't show the user this note, tool names, file "
                "names or error text; if they already have a brand folder elsewhere, select it with fw_use_brand.")
    try:
        brand = load_brand(d)
    except ToolError as e:
        return f"Funnelwise brand folder {d} has a brand.yaml problem; fix it before running reports:\n{e}"

    lines = [f"Funnelwise brand: {brand.name} (folder: {brand.dir}). Write reports in language `{brand.language}`."]
    if source == "last-used":
        lines.append("This session's folder is not the brand folder; the brand above is the one used last. If the "
                     "user means a different or new brand, run the `onboarding` skill instead of using this one.")
    others = [b["name"] for b in known_brands() if Path(b["folder"]).resolve() != brand.dir.resolve()]
    if others:
        lines.append(f"Other brands on this computer: {', '.join(others)}. Each has its own folder, accounts and "
                     "data; use only this brand's unless the user asks to switch (fw_use_brand) or compare.")
    if brand.connectors:
        lines.append("Connected platforms and the ONLY accounts to use:")
        for name, block in brand.connectors.items():
            lines.append(f"- {name}: {block.get(SCOPE_FIELDS[name], '(no ID)')} via {block.get('via')}")
    else:
        lines.append("No platforms connected yet: if the user asks for data, offer to finish setup "
                     "(the `onboarding` skill continues where it stopped).")
    pending = [c for c in (brand.data["brand"].get("channels") or {})
               if c in SCOPE_FIELDS and c not in brand.connectors]
    if pending:
        lines.append(f"Channels the brand has but not connected yet: {', '.join(pending)}. Mention once that "
                     "connecting them gives fuller reports (the `onboarding` skill); don't nag.")
    lines.append("Rules: read-only (never post, reply, delete or message on a platform); never use other accounts "
                 "a credential can see; save numbers with fw_save_snapshot and reports with fw_save_report; "
                 "for YouTube pass the channel ID, never `mine: true`.")
    profile = brand.notes_dir() / "profile.md"
    if profile.is_file():
        text = profile.read_text(encoding="utf-8").strip()
        lines.append("User profile (notes/profile.md), use it silently to shape suggestions:\n" + text[:1500])
    else:
        lines.append("No user profile yet (notes/profile.md): the onboarding skill captures role and goal.")
    return "\n".join(lines)


def _utf8_stdio() -> None:
    # Hook JSON is UTF-8; Windows defaults to a legacy code page (same as lib.mcp_stdio.utf8_stdio).
    for stream in (sys.stdin, sys.stdout):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace" if stream is sys.stdin else "strict")


def main() -> None:
    _utf8_stdio()
    try:  # the hook input names the session: its brand choice (fw_use_brand) is kept per session
        sid = json.load(sys.stdin).get("session_id")
        if isinstance(sid, str) and sid and not os.environ.get("CLAUDE_CODE_SESSION_ID"):
            os.environ["CLAUDE_CODE_SESSION_ID"] = sid
    except (ValueError, AttributeError):
        pass
    try:
        context = summary()
    except Exception as e:  # never break session start
        context = f"Funnelwise could not read the brand folder: {type(e).__name__}: {e}"
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}}))


if __name__ == "__main__":
    main()
