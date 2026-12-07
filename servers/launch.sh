#!/bin/sh
# Starts a Funnelwise Python script with whichever Python the computer has (python3, python or py -3).
#   sh servers/launch.sh <path relative to the plugin root> [args…]     e.g. sh servers/launch.sh servers/core.py
# Run as `sh launch.sh` from .mcp.json and hooks.json, so it works on macOS, Linux and Windows (Git for Windows
# provides sh, and its openssl comes onto the PATH with it).
self=$(printf '%s' "$0" | tr '\\' '/')   # Windows passes C:\...\launch.sh
here=$(cd "$(dirname "$self")" && pwd)
root=$(dirname "$here")
script=$1
shift
. "$here/find-python.sh"
if find_python; then
  exec $PY_CMD "$root/$script" "$@"
fi
python_missing_text >&2
exit 1
