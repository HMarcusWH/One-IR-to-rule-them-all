"""Soundwoofer archive replay. Physically separate recorded files and withheld files."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

from .soundwoofer import BUNDLED_PACK, add_pack_argument
from .audio import Pack, decode, profile
from .audit import compare
from .engine import ROOT
from .library_study import wav_bank
from .phase import interpolate
from .planner import rms
from .replay import OUT, cab, idx, read_csv
from .resynthesis import anchor, match, metrics
from .scales import NINE, detail_model, models
from .transfer import GRID, TEN
from .trials import SITES, freeze, validate


def sweep(wavs):
    """Use the frozen two-scale coefficients without retuning at finer bandwidths."""
    result = []
    for bands in (25,50,100,200,400):
        grid = np.array([[profile(44100,wavs[j],bands) for j in row] for row in idx])
        for k, name in enumerate(cab):
            q = models(GRID,NINE,grid[k,list(NINE)],grid[1-k])
            q["detail"] = detail_model(GRID,NINE,grid[k,list(NINE)],grid[1-k])
            result.append(dict(bands=bands, cabinet=name, **{
                key: round(float(rms(curves-grid[k]).max()),6) for key,curves in q.items()}))
    return result


def rounded(x):
    return {k: round(float(v),6) for k,v in x.items()}


def other_tracks(wavs):
    """Two independent track labels outside the four-mic development grids."""
    results = []
    for row in read_csv(ROOT/"virt/position_tests.csv"):
        key = int(row["held_out"])
        if key in idx:
            continue
        a, b = [wavs[int(row[j])] for j in ("start","end")]
        weight = float(row["weight_end"])
        aligned, _ = interpolate(a,b,weight,44100)
        curve = (1-weight)*profile(44100,a,100)+weight*profile(44100,b,100)
        _, audio = match(aligned,44100,curve)
        predicted = decode(audio)[1]
        actual = wavs[key]
        results.append(dict(group=row["group"], mic=row["mic"], held_out=key,
                            aligned=rounded(metrics(aligned,actual,44100)),
                            phase=rounded(metrics(predicted,actual,44100))))
    return results


def run_trial(pack, wavs, k, bands, policy):
    ids = TEN if policy == "ten" else NINE
    refrows = read_csv(OUT/"slots"/(cab[1-k]+".csv"))
    rows = read_csv(OUT/"slots"/(cab[k]+".csv"))
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        observed, missing = folder/"observed", folder/"missing"
        observed.mkdir()
        missing.mkdir()
        reference = folder/"reference"
        reference.mkdir()
        ref = folder/"reference.csv"
        with Pack(pack) as source, ref.open("w", newline="", encoding="utf-8") as file:
            csv_out = csv.DictWriter(file, fieldnames=["mic","position","file","order"])
            csv_out.writeheader()
            for i,row in enumerate(refrows):
                raw = source.read(row["file"])
                row["file"] = f"ref{i}.wav"
                (reference/row["file"]).write_bytes(raw)
                csv_out.writerow(row)
        sheet = folder/"session.csv"
        with Pack(pack) as source, sheet.open("w", newline="", encoding="utf-8") as file:
            csv_out = csv.DictWriter(file, fieldnames=["mic","position","file","order"])
            csv_out.writeheader()
            for i,row in enumerate(rows):
                raw = source.read(row["file"])
                row["file"] = f"{i}.wav"
                row["order"] = ids.index(i)+1 if i in ids else ""
                ((observed if i in ids else missing)/row["file"]).write_bytes(raw)
                csv_out.writerow(row)
        live = folder/"live"
        call = [sys.executable,"-m","capture","plan",sheet,"--source",observed,
                "--reference",ref,"--reference-source",reference,"--policy",policy,
                "--bands",str(bands),"--out",live]
        decision = json.loads(subprocess.check_output(call))
        if decision["recordings"] != len(ids) or decision["status"] != "provisional_stop":
            raise ValueError("Unexpected live decision")
        frozen = folder/"frozen"
        seal = freeze(live/"model.json", sheet, observed, frozen)
        evaluation = validate(frozen,seal,sheet,missing)
        curves = json.loads((frozen/"model.json").read_bytes())["slots"]
        results = []
        for err in evaluation["errors"]:
            mic,pos = err["slot"]
            i = GRID.index((mic,pos))
            track = {SITES[GRID[j][1]]:wavs[idx[k,j]] for j in ids if GRID[j][0]==mic}
            x, _, _ = anchor(track,SITES[pos],44100)
            target = np.array(curves[i]["curve_db"])
            _, control = match(x,44100,target,causal=False)
            actual = wavs[idx[k,i]]
            results.append(dict(slot=[mic,pos], pack_id=int(idx[k,i]),
                                model_db=round(err["model_db"],6), minimum_db=round(err["minimum_db"],6),
                                phase=rounded(err["phase"]), anchor=rounded(metrics(x,actual,44100)),
                                cropped=rounded(metrics(decode(control)[1],actual,44100))))
        return dict(cabinet=cab[k], bands=bands, policy=policy, takes=len(ids),
                    passed=evaluation["passed"], worst=rounded(evaluation["worst"]), scores=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_pack_argument(parser, default=BUNDLED_PACK)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    wavs = wav_bank(args.pack)
    trials = [run_trial(args.pack,wavs,k,b,policy)
              for k in range(2) for b in (25,100) for policy in ("ten","split","detail")]
    data = dict(trials=trials, resolution=sweep(wavs), external_tracks=other_tracks(wavs),
                independent_full_grids=0, human_sessions=0)
    compare(data, "phase_validation.json", args.out)


if __name__ == "__main__":
    main()
