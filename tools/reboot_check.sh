#!/usr/bin/env bash
# Run after a reboot, from a background session, to confirm unattended work still functions.
# Covers rendering (needs the logged-in session) and GitHub (needs the Keychain).
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FAIL=0

check() {
  local name="$1"; shift
  if "$@" >/dev/null 2>&1; then echo "PASS  $name"; else echo "FAIL  $name"; FAIL=1; fi
}

check "render to PNG"   "$ROOT/tools/render_test.sh"
check "gh on PATH"      zsh -c 'command -v gh'
check "gh logged in"    zsh -c 'gh auth status'
check "git reaches backup remote" git -C "$ROOT" ls-remote origin HEAD

exit "$FAIL"
