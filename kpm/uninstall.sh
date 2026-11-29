#!/bin/sh
# KPM runs "uninstall.sh upgrade" before installing a newer version. install.sh
# replaces the plugin then, so keep it in place to avoid a window without it.
[ "$1" = upgrade ] && exit 0

for base in $STOREFRONT_KOREADER_DIR /mnt/us/koreader /mnt/base-us/koreader; do
  if [ -d "$base/plugins/storefront.koplugin" ]; then
    echo " -> Removing $base/plugins/storefront.koplugin"
    rm -rf "$base/plugins/storefront.koplugin" "$base/plugins/.storefront.koplugin.kpm-new"
  fi
done
# Storefront's settings (settings/Storefront*.lua) and cache are left alone.
exit 0
