#!/bin/sh
# Re-applies web/patches/*.patch (template-owned files) and the package.json edits. Idempotent:
# a patch that is already applied (reverse dry-run succeeds) is skipped; a patch that no longer
# applies makes the script fail, which is the signal to re-derive it against the new template.
set -eu
WEB=$(cd "$(dirname "$0")/.." && pwd)
cd "$WEB"
for p in patches/*.patch; do
  if patch -p1 -F0 -R --dry-run -s -f < "$p" >/dev/null 2>&1; then
    echo "already applied: $p"
  elif patch -p1 -F0 --dry-run -s -f < "$p" >/dev/null 2>&1; then
    patch -p1 -F0 -s < "$p"
    echo "applied: $p"
  else
    echo "FAILED (does not apply to the current template): $p" >&2
    exit 1
  fi
done
node patches/package_json.mjs app/package.json
echo "package.json edits applied"
