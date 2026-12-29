"""Regression tests for the source archive and the clean-checkout replay."""
import argparse
import csv
from hashlib import sha256
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from capture import soundwoofer
from capture.soundwoofer import BUNDLED_PACK, ROOT, add_pack_argument, verify_pack
from tools.reproduce import compare_json


class SoundwooferTests(unittest.TestCase):
    def test_from_another_directory_without_dependencies(self):
        with tempfile.TemporaryDirectory() as folder:
            for override in ([], ["--pack", str(BUNDLED_PACK)]):
                result = subprocess.run(
                    [sys.executable, "-S", ROOT / "tools/reproduce.py", "--verify-only", *override],
                    cwd=folder, check=True, capture_output=True, text=True)
                self.assertIn("368 WAVs", result.stdout)
                self.assertIn(soundwoofer.PACK_SHA256, result.stdout)
            self.assertEqual(list(Path(folder).iterdir()), [])

    def test_pack_selection(self):
        parser = argparse.ArgumentParser()
        add_pack_argument(parser)
        self.assertIsNone(parser.parse_args([]).pack)
        self.assertEqual(parser.parse_args(["--pack"]).pack, BUNDLED_PACK)
        self.assertEqual(parser.parse_args(["--pack", "copy.zip"]).pack, Path("copy.zip"))

    def test_missing_and_modified_pack_do_not_fall_back(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "copy with spaces.zip"
            with self.assertRaises(FileNotFoundError):
                verify_pack(path)
            path.write_bytes(BUNDLED_PACK.read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verify_pack(path)

    def test_inventory_order_and_per_file_hashes(self):
        with soundwoofer.INVENTORY.open(encoding="utf-8", newline="") as src:
            rows = list(csv.DictReader(src))
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "inventory.csv"
            for field, value, error in (("id", "2", "Inventory mismatch"),
                                        ("filename", "wrong.wav", "Inventory mismatch"),
                                        ("wav_sha256", sha256(b"").hexdigest(), "WAV digest mismatch")):
                with self.subTest(field=field), patch.object(soundwoofer, "INVENTORY", target):
                    with target.open("w", encoding="utf-8", newline="") as dst:
                        writer = csv.DictWriter(dst, fieldnames=rows[0].keys())
                        writer.writeheader()
                        writer.writerows([dict(rows[0], **{field: value}), *rows[1:]])
                    with self.assertRaisesRegex(ValueError, error):
                        verify_pack(BUNDLED_PACK)

    def test_selected_steps_refuse_invalid_options(self):
        for args in (["--lean", "lean"], ["--workers", "0"], ["--verify-only", "--browser"],
                     ["--re2", "work/re2", "--only", "live"]):
            result = subprocess.run([sys.executable, ROOT / "tools/reproduce.py", *args],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 2, result.stderr)

    def test_roadmap_comparison(self):
        saved = {"choices": [1, 2], "db": 1.0}
        compare_json(dict(saved, db=1.0 + 1e-13), saved, "fixture")
        for changed in ({"choices": [1, 2]}, dict(saved, db=1.1), dict(saved, db=float("nan")),
                        dict(saved, choices=[1, 3]), dict(saved, choices=[True, 2])):
            with self.assertRaisesRegex(ValueError, "fixture"):
                compare_json(changed, saved, "fixture")
