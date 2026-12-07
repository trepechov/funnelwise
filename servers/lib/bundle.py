"""Encrypted credentials archive (.fwkeys) for handing a connected brand to a team member.

Format: MAGIC | mac_salt (16) | openssl ciphertext | HMAC-SHA256 (32).
- The payload is a zip: manifest.json, credentials/<file>.json and, optionally, brand.yaml.
- Encryption: the system `openssl enc -aes-256-cbc -pbkdf2 -iter 600000 -md sha256 -salt`. The password
  reaches openssl through an environment variable, never the command line.
- Integrity: encrypt-then-MAC. HMAC-SHA256 over MAGIC|mac_salt|ciphertext with a key from PBKDF2-SHA256
  (600,000 rounds, its own salt), checked before anything is decrypted. A wrong password and a damaged
  file give the same error.
- Passwords are typed by the user in a system window (ask_password: macOS dialog, Windows credential
  window, zenity/kdialog on Linux), so they never pass through the chat.
"""
from __future__ import annotations

import hashlib
import hmac
import io
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from typing import Dict, List, Optional

from lib import system
from lib.mcp_stdio import ToolError

MAGIC = b"FWKEYS1\n"
ITERATIONS = 600_000
MIN_PASSWORD = 12
MAX_FILE = 1_000_000
SAFE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*\.json$")
EXTENSION = ".fwkeys"


def credential_files(cred_dir: Path) -> List[Path]:
    """Finished credential files worth sending: *.json, not temp, pending or hidden files."""
    if not cred_dir.is_dir():
        return []
    return sorted(p for p in cred_dir.iterdir() if p.is_file() and SAFE_NAME.match(p.name))


def _mac_key(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)


def _openssl(args: List[str], data: bytes, password: str) -> bytes:
    env = dict(os.environ, FW_BUNDLE_PASSWORD=password)
    exe = system.openssl()
    if not exe:
        raise ToolError("openssl was not found on this computer; it is needed to encrypt the archive "
                        "(on Windows it comes with Git for Windows).")
    try:
        out = subprocess.run([exe, "enc", "-aes-256-cbc", "-pbkdf2", "-iter", str(ITERATIONS), "-md", "sha256",
                              "-pass", "env:FW_BUNDLE_PASSWORD", *args],
                             input=data, capture_output=True, env=env, timeout=120)
    except OSError:
        raise ToolError("openssl was not found on this computer; it is needed to encrypt the archive.")
    if out.returncode != 0:
        raise ToolError("Encryption failed (openssl). The archive was not changed.")
    return out.stdout


def encrypt(payload: bytes, password: str) -> bytes:
    salt = secrets.token_bytes(16)
    body = _openssl(["-salt"], payload, password)
    head = MAGIC + salt + body
    return head + hmac.new(_mac_key(password, salt), head, hashlib.sha256).digest()


def decrypt(blob: bytes, password: str) -> bytes:
    if not blob.startswith(MAGIC) or len(blob) < len(MAGIC) + 16 + 16 + 32:
        raise ToolError("This is not a Funnelwise keys archive (.fwkeys).")
    head, tag = blob[:-32], blob[-32:]
    salt = head[len(MAGIC):len(MAGIC) + 16]
    if not hmac.compare_digest(hmac.new(_mac_key(password, salt), head, hashlib.sha256).digest(), tag):
        raise ToolError("Wrong password, or the archive is damaged. Nothing was imported.")
    return _openssl(["-d"], head[len(MAGIC) + 16:], password)


def build(cred_dir: Path, brand_name: str, brand_yaml: Optional[Path]) -> bytes:
    files = credential_files(cred_dir)
    if not files:
        raise ToolError("There are no saved credentials for this brand yet: connect a platform first.")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        manifest = {"format": 1, "brand": brand_name, "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                    "files": [p.name for p in files], "brand_yaml": bool(brand_yaml and brand_yaml.is_file())}
        z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        for p in files:
            z.writestr(f"credentials/{p.name}", p.read_bytes())
        if manifest["brand_yaml"]:
            z.writestr("brand.yaml", brand_yaml.read_bytes())
    return buf.getvalue()


def read(payload: bytes) -> Dict[str, object]:
    """Unpack and check a decrypted payload: {manifest, files: {name: bytes}, brand_yaml: bytes|None}."""
    try:
        z = zipfile.ZipFile(io.BytesIO(payload))
        manifest = json.loads(z.read("manifest.json"))
    except (zipfile.BadZipFile, KeyError, ValueError):
        raise ToolError("The archive opened but its contents are not readable. Nothing was imported.")
    files = {}
    for info in z.infolist():
        if not info.filename.startswith("credentials/"):
            continue
        name = info.filename[len("credentials/"):]
        if not SAFE_NAME.match(name) or info.file_size > MAX_FILE:
            raise ToolError(f"The archive holds an unexpected file ({info.filename!r}). Nothing was imported.")
        data = z.read(info)
        try:
            json.loads(data)
        except ValueError:
            raise ToolError(f"{name} in the archive is not valid JSON. Nothing was imported.")
        files[name] = data
    brand_yaml = z.read("brand.yaml") if "brand.yaml" in z.namelist() else None
    return {"manifest": manifest, "files": files, "brand_yaml": brand_yaml}


def write_private(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    tmp.replace(path)


_MAC_DIALOG = ('on run argv\n'
               'display dialog (item 1 of argv) default answer "" with hidden answer with title "Funnelwise" '
               'buttons {"Cancel", "OK"} default button "OK" giving up after 300\n'
               'set r to result\n'
               'if gave up of r then error number -128\n'
               'return text returned of r\n'
               'end run')

# Windows: the standard credential window. The prompt comes in through an environment variable (no quoting
# problems), and the answer goes out as UTF-8 (the console code page would garble non-ASCII passwords).
_WIN_DIALOG = ("$ErrorActionPreference='Stop';[Console]::OutputEncoding=[Text.Encoding]::UTF8;"
               "$c=Get-Credential -UserName 'Funnelwise' -Message $env:FW_DIALOG_PROMPT;"
               "if(-not $c){exit 1};[Console]::Out.Write($c.GetNetworkCredential().Password)")


def _dialog_command(prompt: str) -> Optional[List[str]]:
    """The command that shows a hidden-answer window on this computer, or None when there is none."""
    if sys.platform == "darwin":
        return ["osascript", "-e", _MAC_DIALOG, prompt]
    if os.name == "nt":
        return ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command",
                _WIN_DIALOG]
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return None
    if shutil.which("zenity"):
        return ["zenity", "--entry", "--hide-text", "--title=Funnelwise", "--text=" + prompt, "--timeout=300"]
    if shutil.which("kdialog"):
        return ["kdialog", "--title", "Funnelwise", "--password", prompt]
    return None


def _dialog(prompt: str) -> str:
    cmd = _dialog_command(prompt)
    if cmd is None:
        raise ToolError("Couldn't show a password window on this computer (on Linux it needs a desktop session "
                        "with zenity or kdialog). Nothing was done.")
    try:
        # stdin must not be the server's own JSON-RPC pipe.
        out = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, timeout=320,
                             env=dict(os.environ, FW_DIALOG_PROMPT=prompt))
    except (OSError, subprocess.TimeoutExpired):
        raise ToolError("Couldn't show the password window.")
    if out.returncode != 0:
        raise ToolError("The password window was cancelled or closed. Nothing was done.")
    return out.stdout.decode("utf-8", "replace").rstrip("\r\n")


def ask_password(purpose: str, confirm: bool) -> str:
    """Ask for the archive password in a window of the operating system, so it never appears in the chat."""
    if purpose == "export":
        pw = _dialog(f"Choose a password for the keys archive (at least {MIN_PASSWORD} characters). "
                     "Send it to your colleague separately from the file, e.g. by phone or another app.")
        if len(pw) < MIN_PASSWORD:
            raise ToolError(f"The password must have at least {MIN_PASSWORD} characters. Nothing was exported.")
        if confirm and _dialog("Type the same password again.") != pw:
            raise ToolError("The two passwords differ. Nothing was exported.")
        return pw
    return _dialog("Type the password of the Funnelwise keys archive.")
