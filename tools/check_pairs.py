"""Recompute all pair minima and LP certificates using only the archived integer Gram table."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1] / "pilot"


def run(first, last, expected, tmp):
    output = Path(tmp) / f"{first}.json"
    subprocess.run(["node", "replay/check.mjs", "RE2", str(first), str(last), str(output)],
                   check=True, cwd=ROOT)
    actual = json.loads(output.read_text())
    if actual != expected:
        raise ValueError(f"RE2 replay differs from saved certificates in {first}..{last}")
    return sum(row.get("checked", 0) for row in actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    saved = json.loads((ROOT / "data/certificates.json").read_text())
    groups = json.loads((ROOT / "data/exclusion_proofs.json").read_text())
    if (len(saved), len(groups)) != (368, 8):
        raise ValueError("Unexpected number of certificates")
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(args.workers) as pool:
        run("groups", 0, groups, tmp)
        jobs = [pool.submit(run, k+1, min(k+16, len(saved)), saved[k:k+16], tmp)
                for k in range(0, len(saved), 16)]
        count = 0
        for i, job in enumerate(jobs, 1):
            count += job.result()
            print(f"{i}/{len(jobs)} batches, {count:,} checked", flush=True)
        if count != 24715248:
            raise ValueError("Unexpected number of pair checks")
        print("All pairs, 368 single exclusions and 8 grouped exclusions match.")


if __name__ == "__main__":
    main()
