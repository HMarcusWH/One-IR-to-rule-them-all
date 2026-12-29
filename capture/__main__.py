"""Import an arbitrary IR pack, run an interactive capture plan, or blend timed impulses."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from .audio import Pack, decode, index_pack, profile
from .phase import render
from .planner import Planner, acquire, rms


def sheet(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or not set(("mic", "position", "file")) <= set(rows[0]):
        raise ValueError("CSV needs mic, position, file and optionally order")
    slots = [((r["mic"] or "").strip(), (r["position"] or "").strip()) for r in rows]
    if any(not m or not p for m, p in slots) or len(set(slots)) != len(slots):
        raise ValueError("Use unique, nonempty mic and position pairs for one cabinet")
    files = [r["file"] or "" for r in rows]
    if len(set(f for f in files if f)) != sum(bool(f) for f in files):
        raise ValueError("Every nonempty filename must identify a separate capture")
    return slots, rows


def reading(pack, row, bands):
    return profile(*decode(pack.read(row["file"])), bands)


def plan(args):
    slots, rows = sheet(args.sheet)
    ref = None
    if args.reference_source and not args.reference:
        raise ValueError("--reference-source needs --reference")
    if args.reference:
        refslots, refrows = sheet(args.reference)
        if set(slots) != set(refslots):
            raise ValueError("Calibration must have the same slots as the target")
        lookup = dict(zip(refslots, refrows))
        if not args.reference_source:
            raise ValueError("Provide --reference-source with --reference")
        if args.source and args.source.resolve() == args.reference_source.resolve():
            common = {r["file"] for r in rows} & {r["file"] for r in refrows}
            if any(common):
                raise ValueError("Reference and target point to the same WAV in this pack")
        with Pack(args.reference_source) as prior:
            ref = np.array([reading(prior, lookup[k], args.bands) for k in slots])
    planner = Planner(slots, args.bands, args.tolerance, ref)
    if args.simulate:
        if not args.source:
            raise ValueError("Simulation needs a complete target --source")
        with Pack(args.source) as pack:
            measured, steps = acquire(planner, lambda j: reading(pack, rows[j], args.bands))
            decision = steps[-1][1]
            # These evaluation-only reads are deliberately after the final decision.
            test = {i: float(rms(decision.profiles[i] - reading(pack, row, args.bands)))
                    for i, row in enumerate(rows) if i not in measured}
    else:
        chosen = sorted((int(row["order"]), i) for i, row in enumerate(rows)
                        if (row.get("order") or "").strip())
        if [k for k, _ in chosen] != list(range(1, len(chosen)+1)):
            raise ValueError("Order must be 1..n without gaps. Leave missing readings blank.")
        measured = {}
        if chosen:
            if not args.source:
                raise ValueError("Provide --source for the supplied measurements")
            with Pack(args.source) as pack:
                for _, i in chosen:
                    measured[i] = reading(pack, rows[i], args.bands)
        decision = planner.decide(measured)
        test = None
    result = dict(status=decision.status, bands=args.bands, tolerance_db=args.tolerance,
                  policy="transfer" if ref is not None else "cold", recordings=len(measured),
                  recorded=[slots[i] for i in measured],
                  next_slot=slots[decision.next_id] if decision.next_id is not None else None,
                  risk_estimate_db=decision.worst, guard_error_db=decision.guard_error,
                  note="Heuristic only. A complete grid has no withheld test positions.")
    if test is not None:
        result["evaluation"] = dict(remaining=len(test), worst_db=max(test.values(), default=None),
                                    errors=[dict(slot=slots[i], db=e) for i, e in test.items()])
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        (args.out/"decision.json").write_text(json.dumps(result, indent=2)+"\n")
        if decision.profiles is not None:
            from virt.generate import synth
            from .virtual import save_model
            save_model(args.out/"model.json",slots,measured,decision,args.bands)
            predictions = []
            for i, slot in enumerate(slots):
                if i in measured:
                    continue
                q = decision.profiles[i]
                error, data = synth(q, **({} if args.bands == 25 else dict(length=16384, steps=24)))
                name = f"predicted_{i+1:03d}.wav"
                (args.out/name).write_bytes(data)
                predictions.append(dict(slot=slot, file=name, curve_db=q.tolist(),
                                        synthesis_error_db=float(error), risk_db=decision.risk.get(i)))
            (args.out/"predictions.json").write_text(json.dumps(predictions, indent=2)+"\n")
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    index = sub.add_parser("import", help="Index a WAV, folder or ZIP. Geometry is user-supplied.")
    index.add_argument("source", type=Path)
    index.add_argument("out", type=Path)
    for action in ("plan", "simulate"):
        p = sub.add_parser(action, help="Suggest a slot from measurements" if action=="plan"
                           else "Replay a fully labeled pack with hidden responses")
        p.add_argument("sheet", type=Path)
        p.add_argument("--source", type=Path)
        p.add_argument("--reference", type=Path)
        p.add_argument("--reference-source", type=Path)
        p.add_argument("--bands", type=int, choices=[25, 100], default=25)
        p.add_argument("--tolerance", type=float, default=2)
        p.add_argument("--out", type=Path, help="New folder for decisions and predicted mono WAVs")
        p.set_defaults(simulate=action=="simulate")
    route = sub.add_parser("render", help="Render a continuous position from a saved model")
    route.add_argument("model", type=Path)
    route.add_argument("--out", type=Path, required=True)
    route.add_argument("--mic", required=True)
    route.add_argument("--path", nargs="+", default=["start","middle","end"])
    route.add_argument("--coordinates", type=float, nargs="+")
    route.add_argument("--position", type=float, required=True)
    phase = sub.add_parser("phase", help="Align two WAVs by a common fractional delay before blending")
    for arg in ("left", "right", "out"):
        phase.add_argument(arg, type=Path)
    phase.add_argument("--weight", type=float, default=.5, help="Fraction of the second input")
    phase.add_argument("--max-lag-ms", type=float, default=5)
    phase.add_argument("--gain", type=float, default=1)
    args = parser.parse_args()
    if args.action == "import":
        print(index_pack(args.source, args.out), "WAVs indexed")
    elif args.action == "render":
        from .virtual import export
        export(args)
    elif args.action == "phase":
        render(args.left, args.right, args.out, args.weight, args.max_lag_ms, args.gain)
    else:
        plan(args)


if __name__ == "__main__":
    main()
