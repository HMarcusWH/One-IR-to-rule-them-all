"""Replay the Soundwoofer studies offline. Leave the bundled source ZIP intact."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from capture.soundwoofer import BUNDLED_PACK, COUNT, PACK_SHA256, verify_pack
from tools.check import MANIFESTS

STAGES = ("checks", "capture", "live", "roadmap", "witnesses", "pilot")
ENV = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1",
           OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")


def run(*args, stdout=None):
    cmd = [sys.executable, *args]
    print("Running", *cmd, flush=True)
    subprocess.run(cmd, check=True, cwd=ROOT, env=ENV, stdout=stdout)


def pilot(pack, tmp, workers):
    # The historical runner writes next to its scripts. Start with no data or audio.
    source = ROOT / "pilot"
    shutil.copytree(source / "replay", tmp / "replay", ignore=shutil.ignore_patterns("__pycache__"))
    manifest = (source / "SHA256SUMS.txt").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != MANIFESTS["pilot"][0]:
        raise ValueError("Pilot manifest changed")
    run(tmp / "replay/run.py", source / "RE2", pack, str(workers))
    matched = 0
    for line in manifest.decode().splitlines():
        expected, name = line.split("  ", 1)
        if name.startswith(("IRs/", "data/")):
            if hashlib.sha256((tmp / name).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Pilot replay differs at {name}")
            matched += 1
    print(f"Matched {matched} regenerated pilot files against SHA256SUMS.txt.")


def compare_json(actual, expected, key):
    """Allow floating-point roundoff only. IDs, choices, counts and structure stay exact."""
    if type(actual) is type(expected):
        if isinstance(expected, dict) and actual.keys() == expected.keys():
            for name in expected:
                compare_json(actual[name], expected[name], f"{key}.{name}")
            return
        if isinstance(expected, list) and len(actual) == len(expected):
            for i, value in enumerate(expected):
                compare_json(actual[i], value, f"{key}[{i}]")
            return
        if isinstance(expected, float):
            if math.isclose(actual, expected, rel_tol=0, abs_tol=1e-9):
                return
        elif actual == expected:
            return
    raise ValueError(f"Roadmap replay differs at {key}")


def roadmap(pack, tmp):
    source = ROOT / "Roadmap/replay"
    for script, report in (("audition", "results"), ("lapses", "lapses"), ("screen", "results")):
        folder = source / ("planning" if script == "screen" else "audition")
        out = tmp / f"{script}.json"
        if script == "screen":
            with out.open("xb") as stream:
                run(folder / "screen.py", "--pack", pack, stdout=stream)
        else:
            run(folder / f"{script}.py", pack, out)
        saved = folder / f"{report}.json"
        compare_json(json.loads(out.read_bytes()), json.loads(saved.read_bytes()), str(saved))
        print("Matched", saved.relative_to(ROOT))


def checks(pack, tmp):
    run("tools/check_docs.py")
    run("-m", "unittest", "discover", "-s", "tests", "-v")
    subprocess.run(["node", "tests/abx.mjs"], check=True, cwd=ROOT, env=ENV)
    csv = tmp / "comparison.csv"
    run("benchmarks/compare_capture_plans.py", "--csv", csv)
    if csv.read_bytes() != (ROOT / "benchmarks/capture_plan_comparison.csv").read_bytes():
        raise ValueError("Fixed plan comparison differs")
    run("-m", "lab.replay")
    run("tools/check.py", "--pack", pack, "--ui")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", type=Path, default=BUNDLED_PACK, metavar="PATH",
                        help="Use a byte-identical copy of the bundled Soundwoofer ZIP")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--verify-only", action="store_true", help="Only check the ZIP, inventories and slots")
    group.add_argument("--only", nargs="+", choices=STAGES, help="Run selected stages after verification")
    parser.add_argument("--workers", type=int, default=3, help="Concurrent pilot pair searches")
    parser.add_argument("--re2", type=Path, metavar="DIR", help="Include native RE2 checks in the capture stage")
    parser.add_argument("--lean", type=Path, metavar="EXE", help="Add Lean 4.37.1 checks with --re2")
    parser.add_argument("--browser", action="store_true", help="Also test Chrome with Playwright")
    args = parser.parse_args()
    stages = args.only or STAGES
    if not __debug__ or os.getenv("PYTHONOPTIMIZE"):
        parser.error("Use Python with assertions enabled")
    if args.workers < 1:
        parser.error("--workers must be positive")
    if args.lean and not args.re2:
        parser.error("--lean requires --re2")
    if args.re2 and (args.verify_only or "capture" not in stages):
        parser.error("--re2 needs the capture stage")
    if args.browser and args.verify_only:
        parser.error("--browser cannot run with --verify-only")
    pack = args.pack.resolve()
    try:
        verify_pack(pack)
    except (OSError, ValueError) as error:
        parser.error(f"{error}. Restore data/soundwoofer/early-access.zip or use --pack PATH.")
    print(f"Verified {pack} ({PACK_SHA256}), {COUNT} WAVs, both inventories and both slot sheets.", flush=True)
    if args.verify_only:
        return
    native = ["--re2", args.re2.resolve(strict=True)] if args.re2 else []
    if args.lean:
        native += ["--lean", args.lean.resolve(strict=True)]
    with tempfile.TemporaryDirectory() as work:
        tmp = Path(work)
        tasks = {
            "checks": lambda: checks(pack, tmp),
            "capture": lambda: run("-m", "capture.study", "--pack", pack, *native),
            "live": lambda: run("tools/check_live.py", pack),
            "roadmap": lambda: roadmap(pack, tmp),
            "witnesses": lambda: run("research/rebuild.py"),
            "pilot": lambda: pilot(pack, tmp, args.workers),
        }
        for name in dict.fromkeys(stages):
            start = time.perf_counter()
            tasks[name]()
            print(f"Passed {name} in {time.perf_counter()-start:.1f} s", flush=True)
    if args.browser:
        run("tools/test_abx_browser.py")
        run("tools/test_replay_browser.py")
    print("Completed Soundwoofer stages:", ", ".join(stages))
    if not args.browser:
        print("Real browser tests omitted. Use --browser with Playwright and Chrome.")


if __name__ == "__main__":
    main()
