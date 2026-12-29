"""Replay the frozen Soundwoofer pilot. Use measured WAVs or the public, quantized curves."""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import subprocess

import numpy as np
from virt.design import cab, idx, mic, T
from virt.generate import synth, shape, decode24
from .audio import Pack, decode, profile
from .phase import interpolate
from .planner import Planner, acquire, rms

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "benchmarks"
SLOTS = [(m, p) for m in mic for p in ("start", "middle", "end")]
LIMIT = 2.0
PACK = "8c674f057d0b25db90bb71682a90366ef5947c851d36472810c2c65980e4486a"


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))


def phase_test(wavs):
    rows = []
    for r in read_csv(ROOT / "virt/position_tests.csv"):
        w = float(r["weight_end"])
        a, b = [wavs[int(r[key])] for key in ("start", "end")]
        y, delay = interpolate(a, b, w, 44100)
        raw = (1-w)*a + w*b
        t = wavs[int(r["held_out"])]
        row = {key: r[key] for key in ("group", "mic", "start", "held_out", "end", "weight_end")}
        row["lag_samples"] = delay
        for label, x in [("raw", raw), ("aligned", y)]:
            row[label+"_wave"] = np.linalg.norm(x-t)/np.linalg.norm(t)
            row[label+"_db25"] = rms(profile(44100, x, 25)-profile(44100, t, 25))
            row[label+"_db100"] = rms(profile(44100, x, 100)-profile(44100, t, 100))
        assert abs(row["raw_wave"]-float(r["predicted_wave"])) < 1e-8
        rows.append(row)
    assert len(rows) == 10
    for metric in ("wave", "db25", "db100"):
        x, y = [np.array([r[f"{key}_{metric}"] for r in rows]) for key in ("raw", "aligned")]
        print(f"{metric}: raw median {np.median(x):.6f}, aligned {np.median(y):.6f}, "
              f"aligned wins {sum(y<x)}/{len(y)}")
    return rows


def dataset(pack):
    grids = {25: T[idx-1]/10000, 100: np.array(json.loads(
        (ROOT/"virt/audit/grid100.json").read_text()))/10000}
    meta = read_csv(ROOT / "virt/inventory.csv")
    for k, name in enumerate(cab):
        rows = read_csv(OUT / f"slots/{name}.csv")
        assert [(r["mic"], r["position"]) for r in rows] == SLOTS
        assert [Path(r["file"]).name for r in rows] == [meta[j-1]["filename"] for j in idx[k]]
    if not pack:
        return grids, None
    if sha256(pack.read_bytes()).hexdigest() != PACK:
        raise ValueError("This benchmark requires the original Soundwoofer ZIP")
    wavs = {}
    with Pack(pack) as source:
        assert len(source.names) == len(meta) == 368
        names = {Path(p).name: p for p in source.names}
        for entry in meta:
            data = source.read(names[entry["filename"]])
            assert sha256(data).hexdigest() == entry["wav_sha256"]
            rate, x = decode(data)
            assert rate == 44100 and x.shape[1] == int(entry["channels"])
            wavs[int(entry["id"])] = np.broadcast_to(x, (len(x), 2))
    n = max(map(len, wavs.values()))
    wavs = {j: np.pad(x, ((0,n-len(x)), (0,0))) for j, x in wavs.items()}
    curves = np.array([profile(44100, wavs[j], 25) for j in range(1,369)])
    assert np.array_equal(curves, T/10000)
    raw = {25: curves[idx-1], 100: np.array([[profile(44100, wavs[j], 100)
                                             for j in row] for row in idx])}
    for b in grids:
        assert np.array_equal(raw[b], grids[b])
    print("All 368 WAV hashes and 25-band curves match. Both 100-band grids match.")
    return raw, phase_test(wavs)


def factorize(H):
    lower, diagonal = [], []
    for i, row in enumerate(H.tolist()):
        v = []
        for j in range(i):
            v.append((Fraction(row[j])-sum(x*y*z for x,y,z in zip(v,lower[j],diagonal)))
                     / diagonal[j])
        diagonal.append(Fraction(row[i])-sum(x*x*d for x,d in zip(v,diagonal)))
        lower.append(v+[Fraction(1)]+[Fraction(0)]*(len(H)-i-1))
    return dict(lower=[list(map(str,v)) for v in lower], diagonal=list(map(str,diagonal)))


def certificates(checks, X, observed, ids, step):
    """Form exact normal equations for each decision, independent of the float solver."""
    X = X.astype(np.int64)
    M = X[list(ids)]
    H = M.T @ M
    den = int(round(np.linalg.det(H)))
    V = np.rint(np.linalg.inv(H)*den).astype(np.int64)
    assert den > 0 and np.array_equal(V@H, den*np.eye(len(H),dtype=np.int64))
    g = M.T @ np.rint(10000*np.array([observed[j] for j in ids])).astype(np.int64)
    pts = V @ g
    q = X @ pts / den / 10000
    missing = list(step.risk)
    np.testing.assert_allclose(q[missing], step.profiles[missing], atol=1e-10, rtol=0)
    factor = factorize(H)
    checks["ldl"].append((H.tolist(), factor))
    for grad, pt in zip(g.T, pts.T):
        checks["fits"].append(dict(h=H.tolist(), g=grad.tolist(),
                                  x=[str(Fraction(int(x), den)) for x in pt], factor=factor))
    # RE2 minimizes over the simplex. Negating the supplied scores checks their maximum.
    candidate = step.next_id if step.next_id is not None else Planner.largest(step.risk)
    coeff = {j: str(-round(v*1e9)) for j,v in step.risk.items()}
    checks["lp"].append((list(coeff.values()), coeff[candidate]))


def fold(k, grids, transfer, tables, checks):
    y = grids[k]
    bands = y.shape[1]
    reference = grids[1-k] if transfer else None
    planner = Planner(SLOTS, bands, LIMIT, reference)
    observed, trace = acquire(planner, lambda j: y[j])
    # Repeat with no access to anything except the read log, before scoring any omissions.
    _, again = acquire(planner, observed.__getitem__)
    assert len(trace) == len(again)
    for (ids, d), (ids2, d2) in zip(trace, again):
        assert (ids,d.status,d.next_id,d.risk,d.guard_error) == (
            ids2,d2.status,d2.next_id,d2.risk,d2.guard_error)
        np.testing.assert_array_equal(d.profiles, d2.profiles)
    common = dict(bands=bands, policy="transfer" if transfer else "cold",
                  target=cab[k], reference=cab[1-k] if transfer else "")
    first = None
    for ids, d in trace:
        errors = {}
        if d.risk:
            certificates(checks, planner.X, observed, ids, d)
            errors = {i: rms(d.profiles[i]-y[i]) for i in d.risk}
            if first is None and max(errors.values()) <= LIMIT:
                first = len(ids)
        tables["trajectory"].append(dict(**common, n=len(ids), status=d.status,
            next_index=d.next_id, next_pack_id=idx[k,d.next_id] if d.next_id is not None else None,
            risk_db=d.worst, guard_error_db=d.guard_error,
            posthoc_worst_db=max(errors.values(),default=None)))
    # Only the final decision is used to make deliverable WAVs. Re-measure after quantization.
    rendered = []
    for i, err in errors.items():
        fit, data = synth(d.profiles[i], **({} if bands==25 else dict(length=16384, steps=24)))
        actual = rms(shape(decode24(data),100//bands)-y[i])
        rendered.append(actual)
        tables["held_out"].append(dict(**common, index=i, pack_id=idx[k,i], mic=SLOTS[i][0],
            position=SLOTS[i][1], estimated_db=d.risk[i], error_db=err,
            synthesis_db=fit, exported_wav_db=actual))
    worst = max(errors.values(), default=None)
    row = dict(**common, recordings=len(ids), hidden=len(errors), first_passing_prefix=first,
               guard_db=d.guard_error, worst_db=worst,
               median_db=np.median(list(errors.values())) if errors else None,
               worst_exported_db=max(rendered, default=None),
               outcome=("full_grid" if not errors else "pass" if worst <= LIMIT else "false_stop"),
               order=" ".join(map(str,ids)), pack_ids=" ".join(str(idx[k,i]) for i in ids))
    tables["adaptive"].append(row)
    print(bands, common["policy"], cab[k], len(ids), row["outcome"], formatted(worst))


def formatted(x):
    return f"{x:.6f}" if isinstance(x, (float,np.floating)) else x


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", type=Path, help="Verify source audio and run the ten phase cases too")
    parser.add_argument("--out", type=Path, help="Write to a NEW directory instead of checking tracked CSVs")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    grids, phase = dataset(args.pack)
    checks = dict(lp=[], ldl=[], fits=[])
    tables = dict(adaptive=[], trajectory=[], held_out=[])
    for curves in grids.values():
        for transfer in (False, True):
            for k in range(2):
                fold(k, curves, transfer, tables, checks)
    assert (len(checks["lp"]), len(checks["fits"])) == (30, 2250)
    subprocess.run(["node", ROOT/"virt/audit/re2.mjs"], input=json.dumps(checks),
                   check=True, text=True)
    if phase:
        tables["phase"] = phase
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
    for name, rows in tables.items():
        buf = StringIO()
        out = csv.DictWriter(buf, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows({k:formatted(v) for k,v in row.items()} for row in rows)
        path = (args.out or OUT)/f"{name}.csv"
        if args.out:
            path.write_bytes(buf.getvalue().encode("utf-8"))
        elif path.read_text(encoding="utf-8") != buf.getvalue():
            raise ValueError(f"{path.name} differs from replay")
    print("Wrote" if args.out else "Matched", ", ".join(tables))


if __name__ == "__main__":
    main()
