#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Package the DM32 flasher and Web CPS launch pages for static HTTPS hosting."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from package_cps import BASE, ROOT, URL, write_static_file


def package(manifest, output, source, source_patch, asset_root):
    if Path(source).exists():
        source = str(Path(source).resolve())
    with TemporaryDirectory() as tmp:
        tree = Path(tmp)
        for command in (
            ("git", "init", "-q"),
            ("git", "fetch", "-q", "--depth=1", source, BASE),
            ("git", "checkout", "-q", "--detach", "FETCH_HEAD"),
            (sys.executable, "tools/set_firmware.py", str(manifest.resolve())),
        ):
            subprocess.run(command, cwd=tree, check=True)

        app = tree / "static/js/flasher/app.js"
        text = app.read_text()
        text, count = re.subn(
            r'^const SYNCED_RELEASE_ROOT = .*?;\n', '', text, count=1, flags=re.M)
        if count != 1 or "const roots = [ROOT, SYNCED_RELEASE_ROOT];" not in text:
            raise ValueError("Pinned flasher release loader changed")
        text = text.replace("const roots = [ROOT, SYNCED_RELEASE_ROOT];", "const roots = [ROOT];")
        text = text.replace('fresh || releaseRoot === SYNCED_RELEASE_ROOT', 'fresh')
        app.write_text(text)
        if source_patch:
            (tree / "firmware/dm32" / source_patch.name).write_bytes(source_patch.read_bytes())

        app_version = sha256(app.read_bytes()).hexdigest()[:12]
        for language, relative_root in (("", "../"), ("en/", "../../")):
            page = tree / f"{language}flash/index.html"
            html = page.read_text()
            html = re.sub(r'<link[^>]*rel="manifest"[^>]*>\s*', '', html)
            html = re.sub(
                r'<script[^>]*src="[^"]*/(?:pwa|kofi-supporters|visit-counter)\.js[^"]*"[^>]*></script>',
                '', html,
            )
            html = re.sub(r'(/js/flasher/app\.js)\?v=[^"]+', rf'\1?v={app_version}', html)
            for lang in ("", "en/"):
                html = html.replace(relative_root + lang + "codeplug/index.html", f"/dm32/{lang}codeplug/index.html")
                html = html.replace(relative_root + lang + "index.html", f"/dm32/{lang}codeplug/index.html")
            page.write_text(html)

        paths = ["LICENSE", "NOTICE", "flash/index.html", "en/flash/index.html"]
        for folder in ("static", "data", "firmware"):
            paths.extend(path.relative_to(tree).as_posix() for path in sorted((tree / folder).rglob("*")) if path.is_file())
        output.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(output, "w") as archive:
            for name in paths:
                write_static_file(archive, f"{asset_root.strip('/')}/{name}", (tree / name).read_bytes())
            for language, relative_root in (("", "../"), ("en/", "../../")):
                page = f"{language}flash/index.html"
                html = (tree / page).read_text()
                # Serve the page from the CPS navigation path while loading the
                # flasher's own assets and release catalog from its private path.
                html = html.replace(relative_root, asset_root)
                write_static_file(archive, f"dm32/{page}", html.encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="DM32 firmware manifest with its BIN beside it")
    parser.add_argument("--out", type=Path, default=ROOT / "dist/dm32-web-flasher-hosting.zip")
    parser.add_argument("--source", default=URL, help="pinned flasher Git repository or local mirror")
    parser.add_argument("--source-patch", type=Path, help="corresponding firmware source patch to host with the BIN")
    parser.add_argument("--asset-root", default="/dm32/dm32-flasher/", help="absolute URL path for flasher assets")
    args = parser.parse_args()
    if not re.fullmatch(r"/[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*/", args.asset_root):
        parser.error("--asset-root must be an absolute URL path ending in a slash")
    package(args.manifest, args.out, args.source, args.source_patch, args.asset_root)
