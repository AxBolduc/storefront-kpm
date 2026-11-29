#!/bin/sh
# Simulates KPM install / upgrade / uninstall of a .kpkg against a fake KOReader.
#   sh scripts/test_install.sh dist/storefront_26.11.20.kpkg
set -eu
KPKG=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
export STOREFRONT_KOREADER_DIR="$T/koreader"
mkdir -p "$STOREFRONT_KOREADER_DIR/plugins" "$T/pkg"
fail() { echo "FAIL: $*" >&2; exit 1; }

tar -tzf "$KPKG" | grep -qx manifest.json || fail "manifest.json not at archive root"
tar -xzf "$KPKG" -C "$T/pkg"
python3 -c "import json,sys; m=json.load(open(sys.argv[1])); assert m['manifest_version']==2 and len(m['version'])==3" "$T/pkg/manifest.json" \
  || fail "bad manifest"

echo "== install"
(cd "$T/pkg" && sh install.sh)
[ -f "$STOREFRONT_KOREADER_DIR/plugins/storefront.koplugin/main.lua" ] || fail "plugin not installed"

echo "== upgrade"
(cd "$T/pkg" && sh uninstall.sh upgrade)
[ -d "$STOREFRONT_KOREADER_DIR/plugins/storefront.koplugin" ] || fail "upgrade removed plugin"
rm -rf "$T/pkg" && mkdir "$T/pkg" && tar -xzf "$KPKG" -C "$T/pkg"
echo stale > "$STOREFRONT_KOREADER_DIR/plugins/storefront.koplugin/stale.lua"
(cd "$T/pkg" && sh install.sh)
[ ! -e "$STOREFRONT_KOREADER_DIR/plugins/storefront.koplugin/stale.lua" ] || fail "old files survived upgrade"

echo "== uninstall"
(cd "$T/pkg" && sh uninstall.sh)
[ ! -e "$STOREFRONT_KOREADER_DIR/plugins/storefront.koplugin" ] || fail "plugin not removed"

echo "== no KOReader"
rm -rf "$STOREFRONT_KOREADER_DIR" "$T/pkg" && mkdir "$T/pkg" && tar -xzf "$KPKG" -C "$T/pkg"
if (cd "$T/pkg" && STOREFRONT_KOREADER_DIR=/nonexistent sh install.sh 2>/dev/null); then
  [ -d /mnt/us/koreader/plugins ] || fail "install succeeded without KOReader"
fi
echo "All checks passed."
