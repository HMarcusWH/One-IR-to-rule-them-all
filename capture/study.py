"""One-command check of the reconstruction experiments and original reference runs."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import time

from .engine import ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--re2", type=Path, required=True)
    parser.add_argument("--pack", type=Path, help="Also remeasure the private Soundwoofer archive")
    parser.add_argument("--lean", type=Path, help="Check first-band handoffs with Lean 4.37.1")
    args = parser.parse_args()
    re2 = ["--re2", args.re2.resolve(strict=True)]
    pack = ["--pack", args.pack.resolve(strict=True)] if args.pack else []
    steps = [("replay",pack), ("control",[]), ("audit",re2+pack),
             ("frontier",re2+pack), ("detail",pack), ("library_study",re2+pack)]
    if pack:
        steps.append(("validation",pack))
    if args.lean:
        steps.append(("formal",re2+["--lean",args.lean.resolve(strict=True)]))
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", PYTHONUTF8="1")
    for name, options in steps:
        start = time.perf_counter()
        subprocess.run([sys.executable,"-m","capture."+name,*options],env=env,cwd=ROOT,check=True)
        print(f"Checked {name} in {time.perf_counter()-start:.2f} s",flush=True)
    if not pack:
        print("Private remeasurement, 100-band library and stereo validation omitted.")
    if not args.lean:
        print("Lean review omitted. Supply --lean to include it.")


if __name__ == "__main__":
    main()
