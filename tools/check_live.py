"""Replay all studio decisions from partial directories. Requires the original private ZIP."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT/"benchmarks"
PACK = "8c674f057d0b25db90bb71682a90366ef5947c851d36472810c2c65980e4486a"


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def cli(*args):
    cmd = [sys.executable, "-m", "capture", *args]
    job = subprocess.run(cmd, check=False, capture_output=True, cwd=ROOT, text=True)
    if job.returncode:
        raise RuntimeError(job.stderr)
    return json.loads(job.stdout)


def outputs(folder):
    return {f.name:f.read_bytes() for f in folder.iterdir() if f.name != "decision.json"}


def check(case, archive, tmp):
    target = case["target"]
    ref = case["reference"]
    sheet = TABLES/f"slots/{target}.csv"
    rows = read(sheet)
    original = [row["file"] for row in rows]
    wav = tmp/"target"
    wav.mkdir()
    for i, row in enumerate(rows):
        row.update(file=f"{i:02}.wav", order="")
    opts = ["--bands", case["bands"]]
    if ref:
        directory = tmp/"ref"
        directory.mkdir()
        reference = read(TABLES/f"slots/{ref}.csv")
        for i, row in enumerate(reference):
            data = archive.read(row["file"])
            row["file"] = f"{i:02}.wav"
            (directory/row["file"]).write_bytes(data)
        prior = tmp/"prior.csv"
        write(prior, reference)
        opts += ["--reference", prior, "--reference-source", directory]

    cfg = tmp/"live.csv"
    order = []
    log = [row for row in read(TABLES/"trajectory.csv")
           if all(row[k] == case[k] for k in ("bands", "policy", "target"))]
    assert len(log) == int(case["recordings"])+1
    # The studio process gets a directory with only requested recordings and no ZIP path.
    for j in range(len(rows)+1):
        assert len(list(wav.iterdir())) == j
        write(cfg, rows)
        step = cli("plan", cfg, "--source", wav, *opts, "--out", tmp/f"step{j}")
        assert step["recordings"] == j
        expected = log[j]
        assert int(expected["n"]) == j and expected["status"] == step["status"]
        for field, column in [("risk_estimate_db","risk_db"), ("guard_error_db","guard_error_db")]:
            value = step[field]
            assert expected[column] == ("" if value is None else f"{value:.6f}")
        if step["next_slot"] is None:
            assert not expected["next_index"]
            break
        mic, position = step["next_slot"]
        i, = [i for i,r in enumerate(rows) if r["mic"]==mic and r["position"]==position]
        assert i == int(expected["next_index"])
        assert step["next_file"] == rows[i]["file"] and step["next_order"] == j+1
        order.append(i)
        with (wav/rows[i]["file"]).open("xb") as dest:
            dest.write(archive.read(original[i]))
        rows[i]["order"] = str(j+1)
    assert j == int(case["recordings"])
    assert step["status"] == ("complete" if j==len(rows) else "provisional_stop")
    assert order == list(map(int, case["order"].split()))

    # Only now run the complete archive simulator and compare the predictions byte for byte.
    sim = cli("simulate", sheet, "--source", archive.filename, *opts, "--out", tmp/"sim")
    scores = sim.pop("evaluation")
    assert step == sim
    if j<len(rows):
        scored = cli("score", tmp/f"step{j}"/"model.json", sheet, "--source", archive.filename)
        frozen = scored["evaluation"]
        assert frozen["worst_db"] == scores["worst_db"]
        assert frozen["remaining"] == scores["remaining"]
        assert abs(frozen["worst_exported_db"]-float(case["worst_exported_db"])) <= .00000051
        assert abs(scores["worst_db"] - float(case["worst_db"])) <= .00000051
    else:
        assert scores["worst_db"] is None
    predicted = outputs(tmp/f"step{j}")
    assert predicted == outputs(tmp/"sim")
    assert sum(name.endswith(".wav") for name in predicted) == len(rows)-j
    print(target, case["bands"], case["policy"], j, "readings, identical predictions", flush=True)
    return j+1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    args = parser.parse_args()
    if not __debug__ or sha256(args.pack.read_bytes()).hexdigest() != PACK:
        raise ValueError("Use the original Soundwoofer ZIP and enable Python assertions")
    cases = read(TABLES/"adaptive.csv")
    total = 0
    with zipfile.ZipFile(args.pack.resolve()) as archive:
        for case in cases:
            with tempfile.TemporaryDirectory() as td:
                total += check(case, archive, Path(td))
    assert len(cases)==8 and total==90
    print(f"Matched {total} live decisions in {len(cases)} sessions.")


if __name__ == "__main__":
    main()
