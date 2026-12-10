# SPDX-License-Identifier: GPL-3.0-or-later
import hashlib
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

spec = importlib.util.spec_from_file_location(
    "package_p25_phase2", Path(__file__).parents[1] / "tools/package_p25_phase2.py")
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)


class Phase2Packaging(unittest.TestCase):
    commit = "12345678" + "0" * 32

    def fixture(self, root, board):
        source = root / "source"
        source.mkdir()
        version = self.commit[:8] + "-p25p2"
        stem = f"rfoundry-{board}-{version}"
        binary = b"test image: separate Phase 2 build"
        manifest = {
            "format": "rfoundry-release/1", "board": board, "git": self.commit[:8],
            "git_full": self.commit, "version": version, "variant": "full",
            "image": {"file": stem + ".bin", "size": len(binary),
                      "sha256": hashlib.sha256(binary).hexdigest()},
            "codec": {"included": False},
            "features": "DMR,P25,P25_TRUNK" + (",M17" if board == "dm32" else ""),
            "off": "DMR_REPLAY,P25_PHASE2" + (",M17" if board == "dm36" else ""),
        }
        (source / (stem + ".bin")).write_bytes(binary)
        self.write_manifest(source, stem, manifest)
        return source, stem, binary, manifest

    def write_manifest(self, source, stem, manifest):
        (source / (stem + ".json")).write_text(json.dumps(manifest))
        (source / "SHA256SUMS").write_text("".join(
            f"{hashlib.sha256((source / (stem + ext)).read_bytes()).hexdigest()}  {stem + ext}\n"
            for ext in (".bin", ".json")))

    def test_publish_preserves_standard_image_and_binary_and_is_idempotent(self):
        for board in ("dm32", "dm36"):
            with self.subTest(board=board), TemporaryDirectory() as tmp:
                root = Path(tmp)
                source, stem, binary, _ = self.fixture(root, board)
                output = root / "release"
                output.mkdir()
                standard = b"keep the original full firmware"
                (output / "standard.bin").write_bytes(standard)
                (output / "SHA256SUMS").write_text(
                    f"{hashlib.sha256(standard).hexdigest()}  standard.bin\n")
                package.publish(source, output, board, self.commit)
                before = {p.name: p.read_bytes() for p in output.iterdir()}
                package.publish(source, output, board, self.commit)
                self.assertEqual(before, {p.name: p.read_bytes() for p in output.iterdir()})
                self.assertEqual((output / (stem + ".bin")).read_bytes(), binary)
                self.assertEqual((output / "standard.bin").read_bytes(), standard)
                manifest = json.loads((output / (stem + ".json")).read_bytes())
                self.assertEqual(manifest["variant"], "p25-phase2")
                self.assertIn("P25_PHASE2", manifest["features"].split(","))
                self.assertNotIn("P25_PHASE2", manifest["off"].split(","))
                for name, sha in package.checksums(output / "SHA256SUMS").items():
                    self.assertEqual(hashlib.sha256((output / name).read_bytes()).hexdigest(), sha)

    def test_normalize_in_place_can_be_repeated(self):
        with TemporaryDirectory() as tmp:
            source, _, _, _ = self.fixture(Path(tmp), "dm36")
            package.publish(source, source, "dm36", self.commit)
            package.publish(source, source, "dm36", self.commit)

    def test_corruption_and_mislabelled_images_fail_before_writing(self):
        changes = (
            lambda m: m.update(board="dm32"),
            lambda m: m.update(git_full="f" * 40),
            lambda m: m.update(version="standard"),
            lambda m: m["codec"].update(included=True),
            lambda m: m["image"].update(file="../outside.bin"),
            lambda m: m["image"].update(sha256="0" * 64),
            lambda m: m.update(features="DMR,P25"),
            lambda m: m.update(features=m["features"] + ",M17"),
            lambda m: m.update(features=m["features"] + ",DMR_REPLAY"),
        )
        for change in changes:
            with self.subTest(change=change), TemporaryDirectory() as tmp:
                root = Path(tmp)
                source, stem, _, manifest = self.fixture(root, "dm36")
                change(manifest)
                self.write_manifest(source, stem, manifest)
                with self.assertRaises(ValueError):
                    package.publish(source, root / "release", "dm36", self.commit)
                self.assertFalse((root / "release").exists())
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, stem, _, _ = self.fixture(root, "dm36")
            (source / (stem + ".bin")).write_bytes(b"corrupted")
            with self.assertRaisesRegex(ValueError, "checksum"):
                package.publish(source, root / "release", "dm36", self.commit)
            self.assertFalse((root / "release").exists())


if __name__ == "__main__":
    unittest.main()
