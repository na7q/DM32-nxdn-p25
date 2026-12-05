#!/usr/bin/env python3
"""Attach committed DM32 patches or the full source snapshot to a firmware ZIP."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def attach(firmware_zip, output, full_source=False):
    if firmware_zip.resolve() == output.resolve():
        raise ValueError("Choose a separate output file to preserve the firmware ZIP.")

    with zipfile.ZipFile(firmware_zip) as release:
        manifest_name, = [name for name in release.namelist() if name.endswith(".json")]
        manifest = json.loads(release.read(manifest_name))
        version, commit = manifest["version"], manifest["git_full"]
        if manifest["board"] != "dm32" or not re.fullmatch("[0-9a-f]{40}", commit):
            raise ValueError("Expected a DM32 manifest with a full Git commit ID.")
        if not re.fullmatch("[a-z0-9]{1,6}", version):
            raise ValueError("Expected a release version matching the firmware build tag.")
        image = manifest["image"]
        image_bytes = release.read(image["file"])
        if len(image_bytes) != image["size"] or hashlib.sha256(image_bytes).hexdigest() != image["sha256"]:
            raise ValueError("The firmware image does not match the manifest.")
        if not full_source:
            patches = git("archive", "--format=zip", commit, "integration/current")
            with zipfile.ZipFile(io.BytesIO(patches)) as snapshot:
                names = [name for name in snapshot.namelist() if name.endswith(".patch")]
                if not names:
                    raise ValueError("The release commit has no integration patches.")
                with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
                    for name in release.namelist():
                        bundle.writestr(name, release.read(name))
                    for name in names:
                        bundle.writestr(name, snapshot.read(name))
            return
        epoch = git("show", "-s", "--format=%ct", commit).decode().strip()
        source = git("archive", "--format=zip", "--prefix=source/", commit)
        with zipfile.ZipFile(io.BytesIO(source)) as snapshot:
            builder = snapshot.read("source/tools/build_current.py").decode()
            upstream = re.search(r"^UPSTREAM = '([^']+)'", builder, re.M)[1]
            pin = re.search(r"^PIN = '([0-9a-f]{40})'", builder, re.M)[1]
            guide = f"""# Rebuild the DM32 {version} firmware

The ZIP root contains the original firmware BIN, release manifest and SHA256SUMS.
Flash the root-level BIN. The source folder is for rebuilding or editing.

The source snapshot is fork commit `{commit}`.
The build starts from RadioFoundry commit `{pin}` at
{upstream}.

From a Linux shell, including WSL on Windows, install Git, Python 3, GNU Make,
a native C compiler and the C-SKY ELF toolchain. The packaged release used
{manifest["toolchain"]}. From inside the extracted source folder, run the
command below with your own installed toolchain prefix. The build fetches the
pinned RadioFoundry revision and its FreeRTOS submodule.

```sh
python3 tools/build_current.py --variant full --tree build/current \\
  --cross /path/to/toolchain/bin/csky-elf- \\
  --source-version {commit} --source-date-epoch {epoch} \\
  --build-tag {version}
```

The output is `build/current/build/dm32/rfoundry_dm32.bin`. The release
manifest records the original BIN's SHA-256. The package excludes the stock
vocoder codec.

The individual patches are in `integration/current/`. The build script is
the authoritative application order and also copies source overlays from this
snapshot. Edit the patch or overlay in the extracted source folder. The builder
resets its generated tree on each run. For an edited build, use a different
short build tag so you can identify it on the radio.
"""
            with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
                for name in release.namelist():
                    bundle.writestr(name, release.read(name))
                for member in snapshot.infolist():
                    bundle.writestr(member, snapshot.read(member))
                bundle.writestr("source/REBUILD.md", guide)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("firmware_zip", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--full-source", action="store_true", help="attach the entire source snapshot and rebuild guide")
    args = parser.parse_args()
    attach(args.firmware_zip, args.output, args.full_source)


if __name__ == "__main__":
    main()
