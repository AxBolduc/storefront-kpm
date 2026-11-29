#!/bin/sh
# KPM runs this from the unpacked package directory, after extraction.
# Moves the bundled plugin into KOReader's plugins folder.

PLUGIN=storefront.koplugin

pluginsDir()
{
  # STOREFRONT_KOREADER_DIR is only for testing off-device.
  for base in $STOREFRONT_KOREADER_DIR /mnt/us/koreader /mnt/base-us/koreader; do
    if [ -d "$base/plugins" ]; then
      echo "$base/plugins"
      return 0
    fi
  done
  return 1
}

if [ ! -f "./$PLUGIN/_meta.lua" ]; then
  echo "ERROR: $PLUGIN is missing from the package" >&2
  exit 1
fi

PLUGINS_DIR=$(pluginsDir) || {
  echo "ERROR: KOReader not found (no /mnt/us/koreader/plugins)." >&2
  echo "       Install KOReader first, e.g. 'kpm install koreader'." >&2
  exit 1
}

DEST="$PLUGINS_DIR/$PLUGIN"
# Staging name doesn't end in .koplugin, so KOReader never loads a half copy.
STAGE="$PLUGINS_DIR/.$PLUGIN.kpm-new"

echo " -> Installing Storefront into $DEST"
rm -rf "$STAGE"
if ! cp -r "./$PLUGIN" "$STAGE"; then
  rm -rf "$STAGE"
  echo "ERROR: failed to copy $PLUGIN to $PLUGINS_DIR" >&2
  exit 1
fi
rm -rf "$DEST"
mv "$STAGE" "$DEST" || exit 1
# The package copy is no longer needed, KPM removes the package folder on upgrade.
rm -rf "./$PLUGIN"

echo " -> Done. Restart KOReader to load Storefront."
