"""Offline regression tests for editing Flight 16 without rewriting the Studio assets."""
import csv
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import studio


class StudioTests(unittest.TestCase):
    # Deliberately include a non-script object with an opaque payload.
    place = b"""<roblox version="4">
<Item class="LocalScript" referent="root"><Properties><string name="Name">Pilot</string>
<ProtectedString name="Source">return true</ProtectedString></Properties></Item>
<Item class="MeshPart" referent="part"><Properties><BinaryString name="Data">AAEC</BinaryString></Properties></Item>
<Item class="ModuleScript" referent="cfg"><Properties><string name="Name">Settings</string>
<ProtectedString name="Source">return 24</ProtectedString></Properties></Item>
</roblox>"""
    scripts = {"Pilot.client.luau": "return true", "Settings.luau": "return 24"}

    def test_unchanged_file_has_identical_bytes(self):
        self.assertEqual(studio.sync(self.place, self.scripts), (self.place, []))

    def test_only_edited_source_changes(self):
        scripts = {**self.scripts, "Settings.luau": 'return "A & B < C > D"\n-- Satellite × 24'}
        data, changed = studio.sync(self.place, scripts)
        self.assertEqual(changed, ["Settings.luau"])
        self.assertEqual(studio.index(data)["Settings.luau"][0], scripts["Settings.luau"])
        self.assertEqual(studio.FIELDS.sub(b"", data), studio.FIELDS.sub(b"", self.place))

    def test_missing_or_extra_source_is_rejected(self):
        for scripts in ({}, {**self.scripts, "Dupe.luau": "return false"}):
            with self.assertRaisesRegex(SystemExit, "Source file set differs"):
                studio.sync(self.place, scripts)

    def test_lfs_pointer_diagnostic(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Flight16.rbxlx"
            path.write_bytes(b"version https://git-lfs.github.com/spec/v1\n")
            with self.assertRaisesRegex(SystemExit, "git lfs pull"):
                studio.read_blob(path)

    def test_unindexed_and_mismatched_files(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(studio, "OUTPUTS", Path(tmp)):
            folder = Path(tmp)
            f = folder / "place.rbxlx"
            f.write_bytes(self.place)
            with (folder / "File_index.csv").open("w", newline="", encoding="utf-8") as fp:
                writer = csv.writer(fp)
                writer.writerow(["Relative file", "Bytes", "SHA-256"])
                writer.writerow([f.name, len(self.place), hashlib.sha256(self.place).hexdigest()])
            (folder / "place.rbxlx.lock").touch()
            studio.verify()
            f.write_bytes(self.place.replace(b"24", b"25"))
            with self.assertRaisesRegex(SystemExit, "Changed file"):
                studio.verify()
            (folder / "extra.fbx").touch()
            with self.assertRaisesRegex(SystemExit, "Unindexed"):
                studio.verify()


if __name__ == "__main__":
    unittest.main()
