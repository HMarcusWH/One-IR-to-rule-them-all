"""Roadmap studies that run without original WAVs or a checkout of RE2."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
REPLAY = ROOT / "Roadmap" / "replay"


def run_script(folder, name):
    return subprocess.check_output(
        [sys.executable, "-B", REPLAY / folder / name],
        cwd=ROOT,
        env={**os.environ, "PYTHONPATH": str(ROOT), "OPENBLAS_NUM_THREADS": "1"},
        text=True,
    )


class RoadmapTests(unittest.TestCase):
    def test_published_results(self):
        for folder in ("audition", "planning"):
            with self.subTest(folder=folder):
                run_script(folder, "check.py")

    def test_public_layouts(self):
        path = REPLAY / "planning" / "results.json"
        expected = json.loads(path.read_text(encoding="utf-8"))
        # Re-rendering phase templates needs the original pack.
        del expected["phase_detail"]
        actual = json.loads(run_script("planning", "screen.py"))
        self.assertEqual(expected, actual)

    def test_partial_recovery(self):
        path = REPLAY / "planning" / "partial.json"
        actual = json.loads(run_script("planning", "partial.py"))
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), actual)

    def test_detail_sensitivity(self):
        path = REPLAY / "planning" / "perturb.json"
        actual = json.loads(run_script("planning", "perturb.py"))
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), actual)
