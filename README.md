<img src="assets/icon.svg" width="64" height="64" alt="">

# Storefront KPM

[KPM](https://kindlemodding.org/kindle-dev/kpm/) repository for [Storefront](https://github.com/ultimatejimmy/storefront.koplugin), the KOReader plugin for browsing and installing community plugins, patches, fonts and screensavers.

This repo only repackages upstream releases. Report bugs in Storefront itself [upstream](https://github.com/ultimatejimmy/storefront.koplugin/issues).

## Install

Requires KOReader in `/mnt/us/koreader` (for example from `kpm install koreader`).

```bash
kpm add-repo https://raw.githubusercontent.com/AxBolduc/storefront-kpm/master/kpm/repo.json
kpm install storefront
```

Then restart KOReader. `kpm upgrade` picks up new releases. `kpm uninstall storefront` removes the plugin and leaves Storefront's settings and cache in place.

Storefront can also update itself from inside KOReader. If you do that, a later `kpm upgrade` replaces it with the version packaged here.

## How it works

`.github/workflows/sync.yml` runs every 6 hours. When upstream publishes a release that isn't packaged yet, the workflow:

1. downloads `storefront.koplugin.zip` from the upstream release,
2. builds `storefront_<version>.kpkg` with `scripts/build_kpkg.py` (gzip tar containing `manifest.json`, `install.sh`, `uninstall.sh` and `storefront.koplugin/`),
3. runs `scripts/test_install.sh` to simulate install, upgrade and uninstall against a fake KOReader tree,
4. publishes the package as release `v<version>` here, then commits the new artifact to `kpm/repo.json`.

Upstream tags like `26.11.24-beta` become KPM version `[26, 11, 24]`. By default only stable releases are packaged. Set the repository variable `INCLUDE_PRERELEASES` to `true` to include betas. To package a specific tag, run the workflow manually and enter the tag.

The hooks (`kpm/install.sh`, `kpm/uninstall.sh`) copy the plugin to `koreader/plugins/storefront.koplugin`. Upgrades swap the whole folder, so files dropped upstream don't linger.

## Local build

```bash
python3 scripts/build_kpkg.py 26.11.20
sh scripts/test_install.sh dist/storefront_26.11.20.kpkg
```

Note that this also adds the artifact to `kpm/repo.json`. Don't commit that until the matching release exists.
