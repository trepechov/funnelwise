#!/bin/sh
# PreToolUse wrapper for secret_guard.py. With a Python it runs the real check. Without one it must not fail open
# (a failing hook doesn't block the tool), so it falls back to a crude text match and denies (exit 2) any call
# that mentions a credentials folder. Everything else is allowed, so a missing Python never blocks normal work.
self=$(printf '%s' "$0" | tr '\\' '/')
here=$(cd "$(dirname "$self")" && pwd)
. "$here/../servers/find-python.sh"
if find_python; then
  exec $PY_CMD "$here/secret_guard.py"
fi
if grep -Eiq '\.credentials|\.funnelwise.{0,4}credentials'; then
  echo "Funnelwise keeps credential files out of the chat, so they can't be opened, searched or edited here." >&2
  exit 2
fi
exit 0
