#!/bin/sh
# Start a OnePersonLabs hook script under Claude Code.
# Claude runs shell-form hooks in Git Bash on Windows, where `python3` is often
# the Microsoft Store stub, so prefer `python` and fall back to `python3`.
export ONEPERSONLABS_HOST=claude
if command -v python >/dev/null 2>&1; then
  exec python -B -X utf8 "$@"
fi
exec python3 -B -X utf8 "$@"
