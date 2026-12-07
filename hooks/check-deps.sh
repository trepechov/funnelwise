#!/bin/sh
# SessionStart check: is a usable Python available, and (Windows) can the Claude app find `sh` to start the servers?
# Needs no Python itself, writes nothing, and ALWAYS exits 0 so it can never block a session. Ported from video2aeo.
self=$(printf '%s' "$0" | tr '\\' '/')
here=$(cd "$(dirname "$self")/../servers" && pwd) || exit 0
. "$here/find-python.sh" || exit 0

if ! find_python; then
  echo "Funnelwise: dependency check FAILED."
  python_missing_text
  echo "Tell the user this in plain words. The Funnelwise tools will not work until Python is installed."
  exit 0
fi

if ! command -v openssl >/dev/null 2>&1; then
  echo "Funnelwise: openssl was not found. The Google Analytics / Search Console key login and the team keys archive"
  echo "need it (macOS and Linux have it; on Windows it comes with Git for Windows). Tell the user in plain words."
fi

# Windows: the app starts the servers with `sh`; the PATH it sees is the registry PATH, not this shell's. Fail open.
case "$(uname -s 2>/dev/null)" in
  MINGW*|MSYS*|CYGWIN*)
    ps1=$(cygpath -w "$here/path-check.ps1" 2>/dev/null) || ps1=""
    sh_dir=$(cygpath -w "$(dirname "$(command -v sh)")" 2>/dev/null) || sh_dir=""
    set --
    [ -n "$sh_dir" ] && set -- -ShFolder "$sh_dir"   # the running sh: finds Git in any folder (Scoop, portable)
    if [ -n "$ps1" ] && command -v powershell.exe >/dev/null 2>&1; then
      state=$(powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$ps1" "$@" 2>/dev/null | tr -d '\r')
      case "$state" in
        found:*)
          echo "Funnelwise: dependency check FAILED. The Windows PATH of the Claude app has no 'sh' (from Git for Windows),"
          echo "so the Funnelwise servers cannot start. Explain this to the user in plain words and offer to add Git's folder"
          echo "to their user PATH. Only after they agree, run exactly:"
          printf '  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%s" -Fix -Folder "%s"\n' "$ps1" "${state#found:}"
          echo "It prints added:<folder> or already-present. Then the user must close the Claude app completely and open it again."
          exit 0;;
        git-missing)
          echo "Funnelwise: dependency check FAILED. Git for Windows (it provides 'sh' and 'openssl') was not found, so the"
          echo "Funnelwise servers cannot start. Tell the user in plain words: install Git for Windows from git-scm.com with the"
          echo "default options, then close the Claude app completely and open it again."
          exit 0;;
      esac
    fi;;
esac
exit 0
