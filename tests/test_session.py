"""Public demo, frozen scoring and user-facing failures from a clean working directory."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from capture.audio import encode
from capture.virtual import load_model


def command(*args, ok=True):
    proc = subprocess.run([sys.executable, "-m", "capture", *args],
                          text=True, capture_output=True)
    if ok:
        if proc.returncode:
            raise AssertionError(proc.stderr)
        return json.loads(proc.stdout)
    assert proc.returncode == 2 and "Traceback" not in proc.stderr, proc.stderr
    return proc.stderr


class Session(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_demo_cold_transfer_and_full(self):
        for case, flags, n, outcome, expected in [
            ("marshall", [], 9, "pass", 1.648256),
            ("peavey", ["--cab", "Peavey"], 9, "pass", 1.460989),
            ("cold", ["--cold"], 8, "fail", 2.419839),
            ("full", ["--bands", "100"], 12, "full_grid", None),
        ]:
            with self.subTest(case=case):
                folder = self.root/case
                result = command("demo", *flags, "--out", folder)
                self.assertEqual(result, json.loads((folder/"decision.json").read_text()))
                self.assertEqual(result["recordings"], n)
                self.assertEqual(result["evaluation"]["outcome"], outcome)
                self.assertEqual(len(list(folder.glob("*.wav"))), 12-n)
                model = load_model((folder/"model.json").read_bytes())
                self.assertEqual(sum(r["measured"] for r in model["slots"]), n)
                worst = result["evaluation"]["worst_db"]
                if expected is not None:
                    self.assertAlmostEqual(worst, expected, places=6)
                else:
                    self.assertIsNone(worst)
                    message = command("score", folder/"model.json", "benchmarks/slots/template.csv",
                                      "--source", self.root, ok=False)
                    self.assertIn("no held-out slots", message)

    def test_score_only_reads_missing_slots_in_any_order(self):
        # The frozen model has no corresponding training files in the directory.
        folder = self.root/"session"
        command("demo", "--out", folder)
        model = folder/"model.json"
        original = model.read_bytes()
        rows = [r for r in load_model(original)["slots"] if not r["measured"]]
        sheet = self.root/"validation.csv"
        pulse = np.zeros((128, 1))
        pulse[32] = 0.5
        with sheet.open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["mic", "position", "file"])
            for i, row in enumerate(reversed(rows)):
                name = f"reference{i}.wav"
                (self.root/name).write_bytes(encode(48000, pulse))
                writer.writerow([row["mic"], row["position"], name])
        dest = self.root/"results/score.json"
        args = ("score", model, sheet, "--source", self.root)
        results = command(*args, "--out", dest)
        self.assertEqual(original, model.read_bytes())
        self.assertEqual(results["model_sha256"], sha256(original).hexdigest())
        self.assertEqual(json.loads(dest.read_bytes()), results)
        self.assertEqual(results["evaluation"]["outcome"], "fail")
        self.assertEqual(results["evaluation"]["remaining"], 3)
        self.assertGreater(results["evaluation"]["worst_exported_db"], 2)
        self.assertIn("already exists", command(*args, "--out", dest, ok=False))
        sheet.write_text("\n".join(sheet.read_text().splitlines()[:-1])+"\n")
        self.assertIn("every withheld", command(*args, ok=False))

    def test_old_model_and_invalid_inputs(self):
        source = self.root/"source.json"
        grid = dict(schema="one-ir/grid-v1", bands=25, status="complete",
                    slots=[dict(mic="A", position=p, measured=True, curve_db=[0]*25)
                           for p in ["top", "bottom"]])
        self.assertEqual(load_model(json.dumps(grid)), grid)
        source.write_text(json.dumps({**grid, "slots": [grid["slots"][0]]*2}))
        out = self.root/"invalid.wav"
        err = command("render", source, "--mic", "A", "--path", "top", "bottom",
                      "--position", "0.5", "--out", out, ok=False)
        self.assertIn("Invalid slot", err)
        self.assertFalse(out.exists())
        self.assertIn("not found", command("plan", self.root/"missing.csv", ok=False))
        self.assertIn("already exists", command("demo", "--out", self.root, ok=False))
        sheet = self.root/"slots.csv"
        sheet.write_text("mic,position,file,order\nA,top,a.wav,first\n")
        self.assertIn("row 2", command("plan", sheet, ok=False))

    def test_studio_cue(self):
        first = command("plan", "benchmarks/slots/template.csv")
        self.assertEqual(first["next_file"], "Beta58_000.wav")
        self.assertEqual(first["next_order"], 1)
        self.assertNotIn("evaluation", first)
