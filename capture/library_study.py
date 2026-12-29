"""Measure profile storage, grouped basis transfer and three-site geometry."""
import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np

from .audio import Pack, decode, profile
from .audit import compare
from .dictionary import archive, basis, choose, pack, summary
from .engine import Engine, PIN, ROOT
from .geometry import jets, spatial_report
from .planner import rms
from .replay import PACK, T, cab, dataset, read_csv


def wav_bank(path):
    if sha256(path.read_bytes()).hexdigest() != PACK:
        raise ValueError("Expected the original Soundwoofer ZIP")
    rows = read_csv(ROOT/"virt/inventory.csv")
    wavs = {}
    with Pack(path) as source:
        names = {Path(p).name: p for p in source.names}
        if len(names) != len(source.names) or len(names) != len(rows):
            raise ValueError("Source inventory differs")
        for r in rows:
            data = source.read(names[r["filename"]])
            if sha256(data).hexdigest() != r["wav_sha256"]:
                raise ValueError("Source hash mismatch")
            rate, x = decode(data)
            if rate != 44100:
                raise ValueError("Expected 44.1 kHz")
            wavs[int(r["id"])] = x
    return wavs


def families():
    groups = []
    for r in read_csv(ROOT/"virt/inventory.csv"):
        key = r["group"]
        for prefix in ("Växhuset Session ", "Rocksta Reactions ", "Frances Bloom "):
            key = key.removeprefix(prefix)
        groups.append(key)
    return np.array(groups)


def holdout(y, labels):
    """Fit on other name families. Test rows supply their own projection coefficients."""
    error = np.empty(len(y))
    rows = []
    for label in sorted(set(labels)):
        test = labels == label
        center, vectors = basis(y[~test])
        rank = len(pack(y[~test])["atoms"])
        v = vectors[:, :rank]
        z = y[test]-center
        error[test] = rms(z-(z@v)@v.T)
        rows.append(dict(group=label, rank=rank, n=int(test.sum()),
                         worst_db=round(float(error[test].max()),6), over_two=int(sum(error[test]>2))))
    return dict(groups=len(rows), over_two=int(sum(error>2)), worst_db=round(float(error.max()),6),
                median_db=round(float(np.median(error)),6), runs=rows)


def study(y):
    table = pack(y)
    # Stronger baseline than lossless int32. One byte per band with a shared scale.
    step = max(1, int(np.ceil(np.max(np.abs(y))*10000/127)))
    q = np.rint(y*10000/step).astype("i1")
    scalar = archive(dict(step=np.array([step],dtype="<i4"), profiles=q))
    return dict(dictionary=summary(y, table), auto=summary(y, choose(y)),
                scalar_npz_bytes=len(scalar),
                scalar_worst_db=round(float(rms(q.astype(float)*step/10000-y).max()),6),
                other_families=holdout(y, families()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--re2", type=Path, required=True)
    parser.add_argument("--pack", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use Python with assertions enabled")
    engine = Engine(args.re2)
    grids = dataset(None)[0]
    geometry = {name: spatial_report(engine, grid) for name, grid in zip(cab, grids[100], strict=True)}
    data = dict(re2=PIN, jets=jets(engine), geometry=geometry, library=study(T/10000))
    compare(data, "geometry_dictionary.json", args.out)
    if args.pack:
        wavs = wav_bank(args.pack)
        for n in (25,100):
            y = np.array([profile(44100, wavs[i], n) for i in range(1,369)])
            if n == 25:
                np.testing.assert_array_equal(y, T/10000)
            else:
                compare(study(y), "dictionary100.json", args.out)


if __name__ == "__main__":
    main()
