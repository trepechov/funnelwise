"""Small operating-system helpers shared by the servers (macOS, Linux, Windows)."""
from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import List, Optional


def _openssl_candidates() -> List[str]:
    found = shutil.which("openssl")
    cands = [found] if found else []
    if os.name == "nt":
        # Git for Windows ships openssl.exe; the app's PATH often has only Git's cmd folder, or none.
        for root in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)"),
                     os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")):
            if root:
                cands += [os.path.join(root, "Git", "usr", "bin", "openssl.exe"),
                          os.path.join(root, "Git", "mingw64", "bin", "openssl.exe")]
    else:
        cands += ["/usr/bin/openssl", "/opt/homebrew/bin/openssl", "/usr/local/bin/openssl"]
    return cands


def openssl() -> Optional[str]:
    """Path of an openssl program, or None."""
    for candidate in _openssl_candidates():
        if candidate and Path(candidate).is_file():
            return candidate
    return None
