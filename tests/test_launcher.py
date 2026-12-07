"""Cross-platform start-up: the sh launcher, the hooks without Python, UTF-8 streams and the password window.

The PATH tricks simulate Windows (no `python3`, only `python`, or only the Microsoft Store stub) on macOS/Linux.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

import pytest

from conftest import ROOT

import lib.bundle as bundle
from lib import system
from lib.mcp_stdio import ToolError

INIT = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}}
# "Ё" is UTF-8 D0 81; 0x81 is undefined in cp1252, so a hook reading stdin as cp1252 can't even decode it.
DELETE_EVENT = {"tool_name": "mcp__facebook__delete_post", "tool_input": {"post_id": "1", "note": "Ёлка"}}


@pytest.fixture
def tool_path(tmp_path):
    """A PATH with only the POSIX tools the scripts use, plus `extra` (name -> executable path or script text)."""
    count = [0]

    def make(extra):
        count[0] += 1
        bindir = tmp_path / f"bin{count[0]}"
        bindir.mkdir()
        for tool in ("sh", "tr", "dirname", "cat", "grep"):
            (bindir / tool).symlink_to(shutil.which(tool))
        for name, target in extra.items():
            if target.startswith("#!"):
                (bindir / name).write_text(target)
                (bindir / name).chmod(0o755)
            else:
                (bindir / name).symlink_to(target)
        return bindir
    return make


def run_sh(bindir, script, *args, stdin=""):
    env = {"PATH": str(bindir), "HOME": os.environ["FUNNELWISE_HOME"]}
    return subprocess.run([str(bindir / "sh"), str(ROOT / script), *args], input=stdin, capture_output=True,
                          text=True, env=env, timeout=60)


def test_launcher_falls_back_to_python(tool_path):
    only_python = tool_path({"python": sys.executable})  # `python` exists, `python3` does not (python.org on Windows)
    r = run_sh(only_python, "servers/launch.sh", "servers/spotify.py", stdin=json.dumps(INIT) + "\n")
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout.splitlines()[0])["result"]["serverInfo"]["name"]


def test_launcher_explains_missing_python(tool_path):
    store_stub = tool_path({"python": "#!/bin/sh\nexit 9\n"})  # the Microsoft Store stub fails the version probe
    r = run_sh(store_stub, "servers/launch.sh", "servers/spotify.py", stdin=json.dumps(INIT) + "\n")
    assert r.returncode == 1
    assert "Python 3.9" in r.stderr and "Git for Windows" in r.stderr


def test_launcher_passes_stdin_to_hooks(tool_path):
    bindir = tool_path({"python3": sys.executable})
    r = run_sh(bindir, "servers/launch.sh", "hooks/write_guard.py", stdin=json.dumps(DELETE_EVENT))
    assert json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny", r.stderr


def test_secret_guard_wrapper_allows_ordinary_calls(tool_path):
    plain = {"tool_name": "Read", "tool_input": {"file_path": "/Users/a/Acme/reports/x.md"}}
    for extra in ({"python3": sys.executable}, {}):
        r = run_sh(tool_path(extra), "hooks/secret-guard.sh", stdin=json.dumps(plain))
        assert r.returncode == 0 and "deny" not in r.stdout


@pytest.mark.parametrize("label", ["python", "stub", "none"])
def test_check_deps_always_exits_0(tool_path, label):
    extra = {"python": {"python": sys.executable}, "stub": {"python": "#!/bin/sh\nexit 9\n"}, "none": {}}[label]
    r = run_sh(tool_path({**extra, "openssl": "#!/bin/sh\nexit 0\n"}), "hooks/check-deps.sh")
    assert r.returncode == 0
    assert ("FAILED" in r.stdout) == (label != "python"), r.stdout


def test_check_deps_reports_missing_openssl(tool_path):
    r = run_sh(tool_path({"python": sys.executable}), "hooks/check-deps.sh")
    assert r.returncode == 0 and "openssl was not found" in r.stdout


@pytest.mark.parametrize("answer,expect_fail", [("on-path", False), ("found:C:\\Git\\bin", True), ("git-missing", True)])
def test_check_deps_windows_sh_on_path(tool_path, tmp_path, answer, expect_fail):
    args_log = tmp_path / "ps-args.txt"
    win = tool_path({"python": sys.executable, "openssl": "#!/bin/sh\nexit 0\n",
                     "uname": "#!/bin/sh\necho MINGW64_NT-10.0\n", "cygpath": "#!/bin/sh\necho \"$2\"\n",
                     "powershell.exe": f"#!/bin/sh\necho \"$*\" > '{args_log}'\nprintf '%s\\n' '{answer}'\n"})
    r = run_sh(win, "hooks/check-deps.sh")
    assert r.returncode == 0
    assert ("FAILED" in r.stdout) == expect_fail, r.stdout
    assert ('-Fix -Folder "C:\\Git\\bin"' in r.stdout) == answer.startswith("found:"), r.stdout
    assert "-ShFolder" in args_log.read_text()


def test_server_speaks_utf8_under_a_legacy_code_page():
    """Windows' default stdio encoding (cp1252) can't encode Cyrillic; the server must switch to UTF-8."""
    msgs = [INIT, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "Ёлка-отчет", "arguments": {}}}]
    proc = subprocess.run([sys.executable, str(ROOT / "servers" / "spotify.py")],
                          input="".join(json.dumps(m, ensure_ascii=False) + "\n" for m in msgs).encode("utf-8"),
                          capture_output=True, timeout=60, env={**os.environ, "PYTHONIOENCODING": "cp1252"})
    replies = [json.loads(line) for line in proc.stdout.decode("utf-8").splitlines()]
    assert "Unknown tool: Ёлка-отчет" in replies[-1]["result"]["content"][0]["text"], proc.stderr


def test_hook_reads_utf8_under_a_legacy_code_page():
    """Without the UTF-8 switch the hook can't decode the event and lets the delete through."""
    proc = subprocess.run([sys.executable, str(ROOT / "hooks" / "write_guard.py")],
                          input=json.dumps(DELETE_EVENT, ensure_ascii=False).encode("utf-8"), capture_output=True,
                          timeout=30, env={**os.environ, "PYTHONIOENCODING": "cp1252"})
    assert json.loads(proc.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny", proc.stderr


def test_launch_config_never_uses_bare_python3():
    mcp = json.loads((ROOT / ".mcp.json").read_text())["mcpServers"]
    assert all(spec["command"] == "sh" for spec in mcp.values())
    hooks = (ROOT / "hooks" / "hooks.json").read_text()
    assert "python3" not in hooks and "check-deps.sh" in hooks and "secret-guard.sh" in hooks


def test_openssl_found():
    assert system.openssl()  # macOS and Linux have it


def test_openssl_windows_candidates(monkeypatch):
    monkeypatch.setattr(system.os, "name", "nt")
    monkeypatch.setattr(system.shutil, "which", lambda name: None)
    monkeypatch.setenv("ProgramFiles", "C:\\Program Files")
    cands = system._openssl_candidates()
    assert any(c.endswith(os.path.join("Git", "usr", "bin", "openssl.exe")) for c in cands)


@pytest.mark.parametrize("platform,osname,env,which,expect", [
    ("darwin", "posix", {}, None, "osascript"),
    ("win32", "nt", {}, None, "powershell.exe"),
    ("linux", "posix", {"DISPLAY": ":0"}, "zenity", "zenity"),
    ("linux", "posix", {"WAYLAND_DISPLAY": "wayland-0"}, "kdialog", "kdialog"),
    ("linux", "posix", {"DISPLAY": ":0"}, None, None),
    ("linux", "posix", {}, "zenity", None),  # no desktop session (ssh, server)
])
def test_password_window_per_platform(monkeypatch, platform, osname, env, which, expect):
    monkeypatch.setattr(bundle.sys, "platform", platform)
    monkeypatch.setattr(bundle.os, "name", osname)
    monkeypatch.delenv("DISPLAY", raising=False)
    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(bundle.shutil, "which", lambda name: "/usr/bin/" + name if name == which else None)
    cmd = bundle._dialog_command("Type the password.")
    assert (cmd[0] if cmd else None) == expect
    if expect is None:
        with pytest.raises(ToolError, match="password window"):
            bundle._dialog("Type the password.")


def test_password_window_gets_the_prompt_and_returns_the_answer(monkeypatch):
    seen = {}

    def fake_run(cmd, **kw):
        seen.update(kw)
        return subprocess.CompletedProcess(cmd, 0, stdout="пароль-123456\r\n".encode("utf-8"), stderr=b"")
    monkeypatch.setattr(bundle, "_dialog_command", lambda prompt: ["powershell.exe"])
    monkeypatch.setattr(bundle.subprocess, "run", fake_run)
    assert bundle._dialog("Въведи паролата") == "пароль-123456"
    assert seen["env"]["FW_DIALOG_PROMPT"] == "Въведи паролата"
    assert seen["stdin"] is subprocess.DEVNULL  # never the server's JSON-RPC pipe
