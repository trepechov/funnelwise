"""Encrypted credentials archive (.fwkeys) and saving secrets from the clipboard."""
from __future__ import annotations

import io
import json
import os
import stat
import zipfile

import pytest

import core
from conftest import write_creds
from lib import bundle
from lib import credentials as creds
from lib.mcp_stdio import ToolError
from lib.workspace import find_brand_dir

PASSWORD = "correct horse battery"
SA = {"type": "service_account", "client_email": "fw@p.iam.gserviceaccount.com", "private_key": "-----BEGIN-----x"}
TOKEN = {"refresh_token": "1//rt", "token_uri": "https://oauth2.googleapis.com/token"}


@pytest.fixture
def password(monkeypatch):
    box = {"pw": PASSWORD}
    monkeypatch.setattr(bundle, "ask_password", lambda purpose, confirm: box["pw"])
    return box


@pytest.fixture
def exported(brand_dir, tmp_path, password):
    write_creds(brand_dir, "google-service-account.json", SA)
    write_creds(brand_dir, "token.json", TOKEN)
    (brand_dir / ".credentials" / "tiktok_token.json.pending").write_text("{}", encoding="utf-8")
    out = core.fw_export_credentials(str(tmp_path / "out"))
    return out


def test_export_is_encrypted_private_and_complete(exported):
    path = exported["archive"]
    blob = open(path, "rb").read()
    assert blob.startswith(bundle.MAGIC) and b"private_key" not in blob and b"1//rt" not in blob
    assert stat.S_IMODE(os.stat(path).st_mode) == 0o600
    assert path.endswith(".fwkeys") and "acme-funnelwise-keys-" in path
    assert set(exported["contains"]) == {"google-service-account.json", "token.json", "brand.yaml"}
    assert "revoke" in exported["risk"].lower()


def test_import_into_new_folder_sets_up_brand(exported, tmp_path, monkeypatch):
    monkeypatch.delenv("FUNNELWISE_BRAND_DIR")
    target = tmp_path / "colleague" / "Acme"
    out = core.fw_import_credentials(exported["archive"], folder=str(target))
    assert out["brand"] == "Acme Outdoor" and sorted(out["imported"]) == ["google-service-account.json", "token.json"]
    assert (target / "brand.yaml").is_file() and (target / "CLAUDE.md").is_file()
    cred_dir = core.load_brand(target).credentials_dir()
    saved = cred_dir / "token.json"
    assert json.loads(saved.read_text()) == TOKEN and stat.S_IMODE(os.stat(saved).st_mode) == 0o600
    assert find_brand_dir() == target.resolve()  # the imported brand is now the active one


def test_import_keeps_existing_unless_overwrite(exported, brand_dir):
    write_creds(brand_dir, "token.json", {"refresh_token": "mine"})
    out = core.fw_import_credentials(exported["archive"])
    assert out["kept_existing"] == ["google-service-account.json", "token.json"]
    assert json.loads((brand_dir / ".credentials" / "token.json").read_text())["refresh_token"] == "mine"
    core.fw_import_credentials(exported["archive"], overwrite=True)
    assert json.loads((brand_dir / ".credentials" / "token.json").read_text()) == TOKEN


def test_wrong_password_and_tampering_import_nothing(exported, brand_dir, password):
    (brand_dir / ".credentials" / "token.json").unlink()
    password["pw"] = "wrong password!!"
    with pytest.raises(ToolError, match="Wrong password"):
        core.fw_import_credentials(exported["archive"])
    password["pw"] = PASSWORD
    blob = bytearray(open(exported["archive"], "rb").read())
    blob[40] ^= 1
    open(exported["archive"], "wb").write(bytes(blob))
    with pytest.raises(ToolError, match="Wrong password, or the archive is damaged"):
        core.fw_import_credentials(exported["archive"])
    assert not (brand_dir / ".credentials" / "token.json").exists()


def test_refuses_archive_of_another_brand(exported, brand_dir):
    text = (brand_dir / "brand.yaml").read_text(encoding="utf-8").replace("Acme Outdoor", "Other Brand")
    (brand_dir / "brand.yaml").write_text(text, encoding="utf-8")
    with pytest.raises(ToolError, match="archive is for"):
        core.fw_import_credentials(exported["archive"])


def test_rejects_unsafe_names_inside_archive():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("manifest.json", "{}")
        z.writestr("credentials/../../evil.json", "{}")
    with pytest.raises(ToolError, match="unexpected file"):
        bundle.read(buf.getvalue())


def test_export_needs_credentials(brand_dir, tmp_path, password):
    with pytest.raises(ToolError, match="no saved credentials"):
        core.fw_export_credentials(str(tmp_path / "out"))


def test_export_refuses_credentials_folder_as_destination(brand_dir, password):
    write_creds(brand_dir, "token.json", TOKEN)
    with pytest.raises(ToolError, match="outside the credentials folder"):
        core.fw_export_credentials(str(brand_dir / ".credentials"))


@pytest.fixture
def clipboard(monkeypatch):
    box = {"value": "", "cleared": False}
    monkeypatch.setattr(creds, "read_clipboard", lambda: box["value"])
    monkeypatch.setattr(creds, "clear_clipboard", lambda: box.update(cleared=True))
    return box


def test_paste_credential_fills_fields_without_returning_them(brand_dir, clipboard):
    clipboard["value"] = "1234-abc.apps.googleusercontent.com"
    out = core.fw_paste_credential("google-oauth-client", "client_id")
    assert out["still_to_fill"] == ["client_secret"] and clipboard["cleared"]
    assert "apps.googleusercontent" not in json.dumps(out)
    clipboard["value"] = "GOCSPX-abcdefghijklmnopqrstu"
    out = core.fw_paste_credential("google-oauth-client", "client_secret")
    assert out["still_to_fill"] == [] and "GOCSPX" not in json.dumps(out)
    data = json.loads((brand_dir / ".credentials" / "client_secret.json").read_text())
    assert data["installed"]["client_id"].startswith("1234") and "_how_to" not in data
    assert stat.S_IMODE(os.stat(brand_dir / ".credentials" / "client_secret.json").st_mode) == 0o600


def test_paste_credential_rejects_wrong_clipboard(brand_dir, clipboard):
    clipboard["value"] = "Hello, this is not a token"
    with pytest.raises(ToolError, match="doesn't hold a long token starting with EAA"):
        core.fw_paste_credential("meta", "access_token")
    assert not clipboard["cleared"] and not (brand_dir / ".credentials" / "meta.json").exists()
    with pytest.raises(ToolError, match="can't be saved from the clipboard"):
        core.fw_paste_credential("google-service-account", "private_key")
