"""Rebuild numerical witnesses from saved candidate sets in an isolated work directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")


def build(dest):
    if not __debug__:
        raise SystemExit("Run verification with Python assertions enabled")
    def execute(program, *args):
        print(f"Running {program}", *args, flush=True)
        subprocess.run([sys.executable, program, *args], cwd=dest, check=True)

    for name in ("search", "seeds"):
        shutil.copytree(HERE / name, dest, dirs_exist_ok=True)
    for name in ("data", "replay"):
        shutil.copytree(ROOT / "pilot" / name, dest / "pilot" / name)
    for name in ("audit", "RE2"):
        shutil.copytree(ROOT / "virt" / name, dest / "virt" / name)
    (dest / "virt" / "models").mkdir()
    # Do not let the verifier fall back to any of the archived proof outputs.
    for name in ("caps.json", "wave.json", "features.json"):
        (dest / "virt" / "audit" / name).unlink()
    G = np.array(json.loads((dest / "pilot/data/gram.json").read_text()), dtype=np.int64)
    np.save(dest / "G.npy", G)
    execute("wavebuild.py")
    execute("tone.py")
    execute("tonebuild.py")
    for e in ("1.75", "3.5", "4", "5"):
        branch = f"br{e}.json"
        execute("buildbr.py", e, branch)
        if not (dest / branch).exists():
            raise SystemExit(f"No matching branch proof at {e} dB")
    execute("up.py")
    execute("virt/audit/check.py")
    outputs = [Path("audit") / n for n in ("wave.json", "caps.json", "features.json")]
    outputs.extend(Path("models") / f.name for f in (ROOT / "virt/models").glob("tone_*.json"))
    outputs.append(Path("palette_counts.csv"))
    differences = []
    for rel in outputs:
        src = (ROOT / "virt" / rel).read_bytes()
        new = (dest / "virt" / rel).read_bytes()
        if hashlib.sha256(src).digest() != hashlib.sha256(new).digest():
            differences.append(str(rel))
    if differences:
        print("Proof checks passed. Different witness bytes in", *differences)
    else:
        print("All", len(outputs), "rebuilt tables, palettes and certificates match byte for byte.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Keep a new work directory for experimentation")
    args = parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        build(args.out.resolve())
    else:
        with tempfile.TemporaryDirectory() as work:
            build(Path(work))
