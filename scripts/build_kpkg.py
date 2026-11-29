#!/usr/bin/env python3
"""Repackage an upstream Storefront release as a KPM package.

    python3 scripts/build_kpkg.py 26.11.20              # downloads the release zip
    python3 scripts/build_kpkg.py 26.11.20 --zip x.zip  # uses a local zip

Writes dist/storefront_<version>.kpkg and adds (or refreshes) its artifact in
kpm/repo.json. The artifact URL points at a release of this repo tagged
v<version>, so publish the .kpkg there before pushing repo.json.
"""
import argparse
import io
import json
import re
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KPM = ROOT / 'kpm'
REPO = KPM / 'repo.json'
PKG_ID = 'storefront'
PLUGIN = 'storefront.koplugin'
UPSTREAM_ZIP = ('https://github.com/ultimatejimmy/storefront.koplugin'
                '/releases/download/{tag}/storefront.koplugin.zip')
# Pure Lua, so it runs wherever KOReader does.
PLATFORMS = ['kindle', 'kindle5', 'kindlepw2', 'kindlehf']


def parse_version(tag):
    """'26.11.24-beta' -> [26, 11, 24]. KPM versions are three ints."""
    m = re.match(r'^v?(\d+)\.(\d+)\.(\d+)(?:[-+].*)?$', tag)
    if not m:
        sys.exit(f'error: cannot turn tag {tag!r} into a KPM version')
    return [int(n) for n in m.groups()]


def artifact_url(repo_slug, version):
    v = '.'.join(map(str, version))
    return f'https://github.com/{repo_slug}/releases/download/v{v}/{PKG_ID}_{v}.kpkg'


def fetch_zip(tag, path):
    if path:
        return Path(path).read_bytes()
    url = UPSTREAM_ZIP.format(tag=tag)
    print(f'Downloading {url}')
    with urllib.request.urlopen(url) as r:
        return r.read()


def add(tar, name, data, mode):
    info = tarfile.TarInfo(name)
    info.size = len(data)
    info.mode = mode
    tar.addfile(info, io.BytesIO(data))


def build(tag, zip_bytes, manifest, out):
    zf = zipfile.ZipFile(io.BytesIO(zip_bytes))
    names = [n for n in zf.namelist() if n.startswith(PLUGIN + '/')]
    meta = f'{PLUGIN}/_meta.lua'
    if meta not in names:
        sys.exit(f'error: {meta} not in the release zip, upstream layout changed?')
    meta_version = re.search(r'version\s*=\s*"([^"]+)"', zf.read(meta).decode())
    if meta_version and parse_version(meta_version.group(1)) != manifest['version']:
        print(f'warning: _meta.lua says {meta_version.group(1)}, tag says {tag}')

    out.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out, 'w:gz', compresslevel=9) as tar:
        # KPM reads manifest.json from the archive root, so no ./ prefix anywhere.
        add(tar, 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), 0o644)
        for hook in ('install.sh', 'uninstall.sh'):
            add(tar, hook, (KPM / hook).read_bytes().replace(b'\r\n', b'\n'), 0o755)
        for name in sorted(names):
            zi = zf.getinfo(name)
            if zi.is_dir():
                info = tarfile.TarInfo(name.rstrip('/'))
                info.type = tarfile.DIRTYPE
                info.mode = 0o755
                tar.addfile(info)
            else:
                add(tar, name, zf.read(name), 0o644)
    print(f'Wrote {out} ({out.stat().st_size // 1024} KiB)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tag', help='upstream release tag, e.g. 26.11.20')
    ap.add_argument('--zip', help='local storefront.koplugin.zip instead of downloading')
    ap.add_argument('--repo', default='AxBolduc/storefront-kpm',
                    help='GitHub repo hosting the .kpkg releases')
    ap.add_argument('--out', default=str(ROOT / 'dist'))
    args = ap.parse_args()

    version = parse_version(args.tag)
    repo = json.loads(REPO.read_text())
    pkg = repo['packages'][PKG_ID]
    manifest = {
        'manifest_version': 2,
        'id': PKG_ID,
        'name': pkg['name'],
        'author': pkg['author'],
        'description': pkg['description'],
        'version': version,
        'dependencies': [],
        'supported_platforms': PLATFORMS,
    }
    v = '.'.join(map(str, version))
    build(args.tag, fetch_zip(args.tag, args.zip), manifest,
          Path(args.out) / f'{PKG_ID}_{v}.kpkg')

    artifacts = [a for a in pkg['artifacts'] if a['version'] != version]
    artifacts.append({'url': artifact_url(args.repo, version), 'version': version,
                      'dependencies': [], 'supported_platforms': PLATFORMS})
    pkg['artifacts'] = sorted(artifacts, key=lambda a: a['version'])
    REPO.write_text(json.dumps(repo, indent=2) + '\n')
    print(f'Updated {REPO.relative_to(ROOT)} with {v}')


if __name__ == '__main__':
    main()
