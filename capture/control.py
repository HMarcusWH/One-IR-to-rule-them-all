"""Post hoc control. Plan with the complete reference alone, then fit target prefixes."""
import argparse
import csv
from io import StringIO
from pathlib import Path
import numpy as np
from virt.generate import synth, shape, decode24
from virt.design import cab, idx
from .planner import Planner, acquire, fit, rms
from .replay import SLOTS, LIMIT, OUT, dataset, formatted, read_csv


def schedule(slots, reference, tolerance=LIMIT):
    p = Planner(slots, reference.shape[1], tolerance, reference)
    # No target argument. Replay the reference as the sole input for every decision.
    observed, _ = acquire(p, reference.__getitem__)
    return tuple(observed)


def evaluate(k, target, order):
    """Report every identifiable prefix with residual degrees of freedom."""
    bands = target.shape[1]
    planner = Planner(SLOTS, bands)
    for n in range(len(planner.seed), len(order)+1):
        ids = order[:n]
        missing = sorted(set(range(len(SLOTS)))-set(ids))
        y = target[list(ids)]
        q, _ = fit(planner.X, ids, y)
        answers, exported = [], []
        for j in missing:
            _, wav = synth(q[j], **({} if bands==25 else dict(length=16384,steps=24)))
            answers.append(rms(q[j]-target[j]))
            exported.append(rms(shape(decode24(wav),100//bands)-target[j]))
        yield dict(bands=bands, reference=cab[1-k], target=cab[k], n=n,
                   reference_stop=len(order), hidden=len(missing),
                   worst_db=max(answers,default=None), worst_exported_db=max(exported,default=None),
                   within_limit=sum(x<=LIMIT for x in answers),
                   order=" ".join(map(str,ids)), pack_ids=" ".join(str(idx[k,i]) for i in ids))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,help="Write a new file instead of verifying")
    args = parser.parse_args()
    published = read_csv(OUT/"adaptive.csv")
    rows = []
    for bands, grids in dataset(None)[0].items():
        for k in range(2):
            order = schedule(SLOTS, grids[1-k])
            live, = [r for r in published if r["target"]==cab[k] and r["policy"]=="transfer"
                     and int(r["bands"])==bands]
            equal = tuple(map(int,live["order"].split())) == order
            for row in evaluate(k, grids[k], order):
                rows.append(dict(**row, same_complete_order_as_live=equal))
            print(bands, cab[k], "same order and count as transfer:", equal)
    buf = StringIO()
    out = csv.DictWriter(buf, fieldnames=rows[0], lineterminator="\n")
    out.writeheader()
    out.writerows({k:formatted(v) for k,v in row.items()} for row in rows)
    if args.out:
        with args.out.open("x", encoding="utf-8", newline="") as stream:
            stream.write(buf.getvalue())
    elif (OUT/"reference_control.csv").read_text(encoding="utf-8") != buf.getvalue():
        raise ValueError("Reference-only control changed")


if __name__ == "__main__":
    main()
