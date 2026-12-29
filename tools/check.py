"""Verify the archive, exact certificates and optional numerical replays without rewriting the checkout."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = {
    "pilot": ("0180be298246520a195d576fed712216bb4e3569ac9254ee92465c154d99e723", 765, 736),
    "virt": ("9b978c1c2a6959d6451cd3309830befc2f5402fae0b1148a08c5a60267403348", 1135, 1072),
}
PACK = "8c674f057d0b25db90bb71682a90366ef5947c851d36472810c2c65980e4486a"
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1",
           PYTHONUTF8="1", OMP_NUM_THREADS="1")


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(*cmd, cwd=ROOT, expected=None):
    cmd = [str(x) for x in cmd]
    print("Running", " ".join(cmd), flush=True)
    job = subprocess.run(cmd, check=True, cwd=cwd, env=ENV, text=True,
                         stdout=subprocess.PIPE if expected else None)
    if expected:
        print(job.stdout.strip())
        require(job.stdout.splitlines() == expected.read_text().splitlines(),
                f"Output differs from {expected}")


def verify_files():
    for section, (sha, count, audio) in MANIFESTS.items():
        folder = ROOT / section
        listing = folder / "SHA256SUMS.txt"
        require(digest(listing) == sha, f"Manifest changed in {section}")
        files = set()
        wavs = set()
        for row in listing.read_text(encoding="utf-8").splitlines():
            h, name = row.split("  ", 1)
            p = folder / name
            require(p.is_file() and p.resolve().is_relative_to(folder) and p not in files, name)
            require(digest(p) == h, f"Digest mismatch in {p}")
            files.add(p)
            if p.suffix != ".wav":
                continue
            wavs.add(p)
            frames = 16384 if p.parent.name == "positions_100bands" else 8192
            fmt = (2, 3, 44100, 6302) if section == "pilot" else (1, 3, 44100, frames)
            with wave.open(str(p), "rb") as wav:
                require(wav.getparams()[:4] == fmt, f"WAV format mismatch in {p}")
                require(len(wav.readframes(fmt[3])) == fmt[0]*fmt[1]*fmt[3], f"Truncated {p}")
        require(len(files) == count and len(wavs) == audio, f"Counts differ in {section}")
        print(f"{section} verified {count} files including {audio} derived WAVs")
    tables = []
    for path in ["pilot/data/inventory.csv", "virt/inventory.csv"]:
        with (ROOT / path).open(encoding="utf-8") as f:
            tables.append([(r["id"], r["wav_sha256"]) for r in csv.DictReader(f)])
    require(tables[0] == tables[1] and len(tables[0]) == 368, "Input inventories disagree")
    require((ROOT / "pilot/data/gram.json").read_bytes() == (ROOT / "virt/audit/gram.json").read_bytes(),
            "Gram matrices disagree")


def numerical(pack=None):
    with tempfile.TemporaryDirectory() as work:
        tmp = Path(work) / "virt"
        shutil.copytree(ROOT / "virt", tmp, ignore=shutil.ignore_patterns("examples", "__pycache__"))
        generated = ["audit/fits.json", "models/grid.json", "grid_errors.csv", "designs.csv",
                     "resolution.csv", "wave_recipes.csv", "anchor_list.csv"]
        if pack:
            generated += ["position_tests.csv", "render_checks.csv", "session_checks.csv",
                          "models/Marshall_11.json", "models/Peavey_11.json"]
        for name in generated:
            (tmp / name).unlink()
        if pack:
            run(sys.executable, "measure.py", pack, cwd=tmp)
        run(sys.executable, "design.py", cwd=tmp)
        run(sys.executable, "resolution.py", *([pack] if pack else []), cwd=tmp)
        run(sys.executable, "compile_lists.py", cwd=tmp)
        if pack:
            run(sys.executable, "validate.py", pack, cwd=tmp)
            run(sys.executable, "check_sessions.py", pack, cwd=tmp)
            generated.extend(p.relative_to(ROOT / "virt") for p in (ROOT / "virt/examples").rglob("*.wav"))
        for name in generated:
            require(digest(tmp / name) == digest(ROOT / "virt" / name),
                    f"Replay differs from reference at {name}. Check the documented toolchain and platform.")
        print(f"Matched {len(generated)} regenerated files.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--numeric", action="store_true", help="Repeat the two layout searches with NumPy")
    parser.add_argument("--ui", action="store_true", help="Remeasure 92 simulated browser downloads with NumPy")
    parser.add_argument("--pack", type=Path, help="Recompute measurements and all 1,072 virtual exports")
    args = parser.parse_args()
    require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "Use Python with assertions enabled")
    require(shutil.which("node"), "Install Node.js 24 and ensure node is on PATH")
    if args.pack:
        args.pack = args.pack.resolve()
        require(args.pack.is_file() and digest(args.pack) == PACK, "The original archive SHA-256 must match")
    run(sys.executable, "tools/unpack.py")
    verify_files()
    run(sys.executable, "lab/build.py")
    run("node", "tools/test_index.cjs")
    run("node", "../../tools/soundwoofer-demo.mjs", cwd=ROOT / "virt/RE2")
    run(sys.executable, "tools/verify_ir_limits.py")
    run(sys.executable, "virt/audit/finite.py", expected=ROOT / "virt/audit/finite_results.txt")
    run(sys.executable, "virt/audit/check.py", expected=ROOT / "virt/audit/results.txt")
    if args.numeric or args.pack:
        numerical(args.pack)
    if args.ui:
        run(sys.executable, "virt/audit/test_render.py")
    print("All requested checks passed.")


if __name__ == "__main__":
    main()
