#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify and publish a separate P25 Phase 2 image without changing its binary."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checksums(path):
    result = {}
    if not path.exists():
        return result
    for line in path.read_text(encoding="ascii").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64}) [ *]([^/\\]+)", line)
        if not match or match[2] in (".", "..") or match[2] in result:
            raise ValueError(f"invalid or duplicate checksum entry in {path}")
        result[match[2]] = match[1]
    return result


def publish(source, output, board, commit):
    if board not in ("dm32", "dm36") or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("expected a DM32/DM36 board and a full commit SHA")
    version = f"{commit[:8]}-p25p2"
    stem = f"rfoundry-{board}-{version}"
    binary_name, manifest_name = stem + ".bin", stem + ".json"
    binary = (source / binary_name).read_bytes()
    original = (source / manifest_name).read_bytes()
    sums = checksums(source / "SHA256SUMS")
    for name, data in ((binary_name, binary), (manifest_name, original)):
        if sums.get(name) != digest(data):
            raise ValueError(f"source checksum mismatch: {name}")
    manifest = json.loads(original)
    if (manifest.get("format") != "rfoundry-release/1" or manifest.get("board") != board
            or manifest.get("git_full") != commit or manifest.get("git") != commit[:8]
            or manifest.get("version") != version
            or manifest.get("variant") not in ("full", "p25-phase2")):
        raise ValueError("Phase 2 manifest board, commit, version or variant does not match")
    image = manifest.get("image", {})
    if (image.get("file") != binary_name or image.get("size") != len(binary)
            or image.get("sha256") != digest(binary)):
        raise ValueError("Phase 2 image metadata does not match the binary")
    if manifest.get("codec", {}).get("included") is not False:
        raise ValueError("Phase 2 release must not include a factory codec")
    enabled = [x for x in manifest.get("features", "").split(",") if x]
    disabled = [x for x in manifest.get("off", "").split(",") if x]
    required = {"DMR", "P25", "P25_TRUNK"}
    if not required <= set(enabled) or required & set(disabled):
        raise ValueError("Phase 2 release is missing required protocol features")
    if "DMR_REPLAY" in enabled or "DMR_REPLAY" not in disabled:
        raise ValueError("Phase 2 release must leave DMR replay disabled")
    if board == "dm36" and ("M17" in enabled or "M17" not in disabled):
        raise ValueError("DM36 Phase 2 release must leave M17 disabled to fit RAM")
    if board == "dm32" and ("M17" not in enabled or "M17" in disabled):
        raise ValueError("DM32 Phase 2 release must retain M17")
    manifest["variant"] = "p25-phase2"
    manifest["features"] = ",".join(dict.fromkeys([*enabled, "P25_PHASE2"]))
    manifest["off"] = ",".join(x for x in disabled if x != "P25_PHASE2")
    encoded = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    merged = checksums(output / "SHA256SUMS")
    merged[binary_name] = digest(binary)
    merged[manifest_name] = digest(encoded)
    output.mkdir(parents=True, exist_ok=True)
    (output / binary_name).write_bytes(binary)
    (output / manifest_name).write_bytes(encoded)
    (output / "SHA256SUMS").write_text(
        "".join(f"{sha}  {name}\n" for name, sha in sorted(merged.items())), encoding="ascii")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--board", choices=("dm32", "dm36"), required=True)
    parser.add_argument("--git", required=True)
    args = parser.parse_args()
    try:
        manifest = publish(args.source, args.out, args.board, args.git)
    except (OSError, ValueError, TypeError) as error:
        parser.exit(1, f"Phase 2 package refused: {error}\n")
    print(f"Published {manifest['image']['file']} as p25-phase2 (binary unchanged)")


if __name__ == "__main__":
    main()
