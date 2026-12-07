"""One marketer, several brands: each brand folder stays on its own, and a session outside a brand folder
asks which brand it is for instead of silently using the last one."""
from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import core
from conftest import ROOT
from lib.mcp_stdio import ToolError
from lib.workspace import _active_brand_file, brand_source, known_brands, load_brand


def _two_brands(tmp_path, monkeypatch):
    a = tmp_path / "Funnelwise – Nova"
    b = tmp_path / "Funnelwise – Orbit"
    core.fw_init_brand(str(a), "Nova Coffee", "de", short="Nova")
    core.fw_set_connector("ga4", "own", "111111111")
    core.fw_init_brand(str(b), "Orbit Club", "bg", short="Orbit")
    core.fw_set_connector("ga4", "own", "222222222")
    return a, b


def _hook(cwd, home):
    env = {k: v for k, v in os.environ.items() if k not in ("FUNNELWISE_BRAND_DIR", "CLAUDE_PROJECT_DIR")}
    proc = subprocess.run([sys.executable, str(ROOT / "hooks" / "session_start.py")], input="{}",
                          capture_output=True, text=True, cwd=cwd, env={**env, "FUNNELWISE_HOME": str(home)})
    return json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]


def test_each_brand_keeps_its_own_accounts_and_folders(tmp_path, monkeypatch):
    a, b = _two_brands(tmp_path, monkeypatch)
    ba, bb = load_brand(a), load_brand(b)
    assert ba.scope_id("ga4") == "111111111" and bb.scope_id("ga4") == "222222222"
    assert ba.credentials_dir() != bb.credentials_dir()
    assert ba.reports_dir() != bb.reports_dir() and ba.data_dir() != bb.data_dir()


def test_registry_lists_every_brand_and_keeps_a_pre_registry_brand(tmp_path, monkeypatch):
    old = tmp_path / "Old Brand"
    core.fw_init_brand(str(old), "Old Brand", "en")
    (_active_brand_file().parent / "brands.json").unlink()  # as written by 0.3.0: only the marker knew it
    core.fw_init_brand(str(tmp_path / "New Brand"), "New Brand", "en")
    assert {b["name"] for b in known_brands()} == {"Old Brand", "New Brand"}


def test_outside_a_brand_folder_the_brand_is_only_last_used(tmp_path, monkeypatch):
    a, b = _two_brands(tmp_path, monkeypatch)
    assert brand_source() == (b.resolve(), "last-used")  # cwd is an empty work folder
    out = core.fw_brand()
    assert out["selected_by"] == "last-used" and [x["name"] for x in out["other_brands"]] == ["Nova Coffee"]
    monkeypatch.chdir(a / "reports")
    out = core.fw_brand()
    assert out["brand"]["name"] == "Nova Coffee" and out["selected_by"] == "this session's folder"
    listed = core.fw_list_brands()["brands"]
    assert [(x["name"], x["active"], x["connected"]) for x in listed] == [
        ("Nova Coffee", True, ["ga4"]), ("Orbit Club", False, ["ga4"])]


def test_slug_clash_is_refused(tmp_path, monkeypatch):
    _two_brands(tmp_path, monkeypatch)
    with pytest.raises(ToolError, match="already uses the short name"):
        core.fw_init_brand(str(tmp_path / "Other"), "Nova Roasters", "en", short="Nova")
    with pytest.raises(ToolError, match="already uses the short name"):
        core.fw_update_brand({"brand": {"short": "Nova"}})  # active brand is Orbit Club
    core.fw_update_brand({"brand": {"short": "Orbit BG"}})  # a free name is fine


def test_session_start_asks_which_brand_outside_brand_folders(tmp_path, monkeypatch):
    a, b = _two_brands(tmp_path, monkeypatch)
    home = os.environ["FUNNELWISE_HOME"]
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    ctx = _hook(elsewhere, home)
    assert "ask the user which brand" in ctx and "Nova Coffee" in ctx and "Orbit Club" in ctx
    assert "111111111" not in ctx and "222222222" not in ctx  # no account is presented as the one to use
    ctx = _hook(a, home)
    assert ctx.startswith("Funnelwise brand: Nova Coffee") and "- ga4: 111111111 via own" in ctx
    assert "Other brands on this computer: Orbit Club" in ctx and "222222222" not in ctx
