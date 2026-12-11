#!/bin/sh
# Template upgrade path. Never contacts the Hugging Face remote: the template source is a LOCAL clone.
#   1. update the clone yourself:   git -C <clone> pull   (or fetch a newer revision)
#   2. dry run (default):           sh web/tools/sync_local.sh <clone>
#   3. apply:                       sh web/tools/sync_local.sh <clone> --apply
# --apply runs the template's own sync (preserves app/src/content, tools, .gitignore, README.md, lockfiles),
# then post_sync.sh (deletes what we never ship), apply_patches.sh (re-applies web/patches and the package.json
# edits, including the playwright 1.64.0 pin) and records the template commit in web/TEMPLATE_VERSION.
# Afterwards: cd web/app && npm install --ignore-scripts --package-lock-only, review `git diff`, run `make web`.
set -eu
CLONE=${1:?usage: sync_local.sh <path to local template clone> [--apply]}
MODE=${2:---dry-run}
WEB=$(cd "$(dirname "$0")/.." && pwd)
export ASTRO_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1
export TEMPLATE_REPO=$(cd "$CLONE" && pwd)
cd "$WEB/app"
case "$MODE" in
  --apply)
    node ./scripts/sync-template.mjs
    ;;
  --dry-run)
    node ./scripts/sync-template.mjs --dry-run
    rm -rf "$WEB/.temp-template-sync"
    exit 0
    ;;
  *) echo "unknown mode: $MODE" >&2; exit 2 ;;
esac
sh "$WEB/tools/post_sync.sh"
sh "$WEB/tools/apply_patches.sh"
git -C "$TEMPLATE_REPO" rev-parse --short HEAD > "$WEB/TEMPLATE_VERSION"
echo "synced to template $(cat "$WEB/TEMPLATE_VERSION"); now: npm install, review git diff, make web"
