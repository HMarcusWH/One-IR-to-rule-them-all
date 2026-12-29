"""Studio file formats and evaluation. Historical decisions stay in planner.py."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import tempfile

import numpy as np

from .audio import Pack, decode, profile
from .planner import Planner, acquire, rms
from .virtual import load_model, make_model, synthesize


def sheet(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        keys = reader.fieldnames or []
        if not {"mic", "position", "file"} <= set(keys) or len(keys) != len(set(keys)):
            raise ValueError(f"{path}: use unique headers including mic, position, file and optionally order")
        rows = list(reader)
    if not rows:
        raise ValueError(f"{path}: the slot sheet has no rows")
    slots, files = [], set()
    for i, row in enumerate(rows, 2):
        slot = tuple((row[k] or "").strip() for k in ("mic", "position"))
        if None in row or not all(slot) or slot in slots:
            raise ValueError(f"{path}, row {i}: expected a unique microphone and position pair")
        slots.append(slot)
        name = row["file"] or ""
        if name in files:
            raise ValueError(f"{path}, row {i}: duplicate capture filename {name!r}")
        if name:
            files.add(name)
    return slots, rows


def reading(pack, row, bands):
    label = f"{row['mic']} / {row['position']}"
    if not row["file"]:
        raise ValueError(f"{label}: add a WAV filename in the file column")
    try:
        return profile(*decode(pack.read(row["file"])), bands)
    except (ValueError, EOFError) as error:
        raise ValueError(f"{label}, {row['file']}: {error}") from error


def calibration(args, slots, rows):
    if bool(args.reference_source) != bool(args.reference):
        raise ValueError("Supply both --reference and --reference-source for transfer")
    if not args.reference:
        return None
    refslots, refrows = sheet(args.reference)
    if set(slots) != set(refslots):
        raise ValueError("Calibration must have the same slots as the target")
    if args.source and args.source.resolve() == args.reference_source.resolve():
        common = {r["file"] for r in rows} & {r["file"] for r in refrows}
        if any(common):
            raise ValueError("Reference and target point to the same WAV in this pack")
    lookup = dict(zip(refslots, refrows))
    with Pack(args.reference_source) as prior:
        return np.array([reading(prior, lookup[k], args.bands) for k in slots])


def live(args, planner, rows):
    chosen = []
    for i, row in enumerate(rows):
        value = (row.get("order") or "").strip()
        if value:
            if not value.isdecimal():
                raise ValueError(f"CSV row {i+2}: enter a whole number in order or leave it blank")
            chosen.append((int(value), i))
    chosen.sort()
    if [k for k, _ in chosen] != list(range(1, len(chosen)+1)):
        raise ValueError("Order must be 1..n without gaps. Leave missing readings blank.")
    measured = {}
    if chosen:
        if not args.source:
            raise ValueError("Provide --source for the supplied measurements")
        with Pack(args.source) as pack:
            for _, i in chosen:
                measured[i] = reading(pack, rows[i], planner.bands)
    return measured, planner.decide(measured)


def evaluate(slots, profiles, measured, read, tolerance, *, render=False):
    """Call read only on the unmeasured rows of an already frozen model."""
    from virt.generate import decode24, shape

    errors = []
    for i, slot in enumerate(slots):
        if i in measured:
            continue
        target = read(i)
        error = dict(slot=slot, db=float(rms(profiles[i]-target)))
        if render:
            _, wav = synthesize(profiles[i])
            realized = shape(decode24(wav), 100//len(target))
            error["exported_wav_db"] = float(rms(realized-target))
        errors.append(error)
    worst = max((e["db"] for e in errors), default=None)
    outcome = "full_grid" if not errors else ("pass" if worst <= tolerance else "fail")
    report = dict(remaining=len(errors), worst_db=worst, outcome=outcome, errors=errors)
    if render:
        report["worst_exported_db"] = max((e["exported_wav_db"] for e in errors), default=None)
    return report


def json_text(data):
    return json.dumps(data, indent=2, allow_nan=False)+"\n"


def write_session(folder, planner, measured, decision, report):
    # Prepare the complete export next to the destination before exposing a session.
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
        staged = Path(tmp)/"session"
        staged.mkdir()
        (staged/"decision.json").write_text(json_text(report), encoding="utf-8")
        if decision.profiles is not None:
            model = make_model(planner, measured, decision)
            (staged/"model.json").write_text(json_text(model), encoding="utf-8")
            predictions = []
            for i, slot in enumerate(planner.slots):
                if i in measured:
                    continue
                q = decision.profiles[i]
                error, data = synthesize(q)
                name = f"predicted_{i+1:03d}.wav"
                (staged/name).write_bytes(data)
                predictions.append(dict(slot=slot, file=name, curve_db=q.tolist(),
                                        synthesis_error_db=float(error), risk_db=decision.risk[i]))
            (staged/"predictions.json").write_text(json_text(predictions), encoding="utf-8")
        if folder.exists():
            raise FileExistsError(f"Choose a new output directory. {folder} already exists")
        staged.rename(folder)


def finish(planner, measured, decision, out, evaluation=None, rows=None, study=None):
    j = decision.next_id
    result = dict(status=decision.status, bands=planner.bands, tolerance_db=planner.tolerance,
                  policy="transfer" if planner.reference is not None else "cold",
                  recordings=len(measured), recorded=[planner.slots[i] for i in measured],
                  next_slot=planner.slots[j] if j is not None else None,
                  risk_estimate_db=decision.worst, guard_error_db=decision.guard_error,
                  note="Heuristic only. A complete grid has no withheld test positions.")
    if hasattr(planner, "policy"):
        result.update(policy=planner.policy, note=planner.note)
        if hasattr(planner, "alpha"):
            result["alpha"] = planner.alpha
    if hasattr(planner, "queries"):
        result["queries"] = planner.queries
    if study is not None:
        result["study"] = study
    if j is not None and rows is not None:
        result.update(next_file=rows[j]["file"], next_order=len(measured)+1)
    if evaluation is not None:
        result["evaluation"] = evaluation
    if out:
        write_session(out, planner, measured, decision, result)
    print(json_text(result), end="")


def make_planner(args, slots, tolerance, reference):
    policy = getattr(args, "policy", "classic")
    if getattr(args, "re2", None) and policy != "ambiguity":
        raise ValueError("--re2 for session planning needs --policy ambiguity")
    if policy == "ten":
        from .transfer import Transfer
        return Transfer(slots, args.bands, tolerance, reference,
                        .25 if args.alpha is None else args.alpha)
    if getattr(args, "alpha", None) is not None:
        raise ValueError("--alpha needs --policy ten")
    if policy in ("split", "detail"):
        from .scales import Detail, Split
        cls = Detail if policy == "detail" else Split
        return cls(slots, args.bands, tolerance, reference)
    if policy == "ambiguity":
        from .ambiguity import Ambiguity
        from .engine import Engine
        return Ambiguity(slots, args.bands, tolerance, reference, Engine(args.re2) if args.re2 else None)
    return Planner(slots, args.bands, tolerance, reference)


def plan(args):
    slots, rows = sheet(args.sheet)
    planner = make_planner(args, slots, args.tolerance, calibration(args, slots, rows))
    if args.action == "plan":
        measured, decision = live(args, planner, rows)
        finish(planner, measured, decision, args.out, rows=rows)
        return
    with Pack(args.source) as pack:
        def read(j):
            return reading(pack, rows[j], planner.bands)

        measured, steps = acquire(planner, read)
        decision = steps[-1][1]
        test = evaluate(slots, decision.profiles, measured, read, planner.tolerance)
    finish(planner, measured, decision, args.out, test)


def demo(args):
    """Use public curves through the same masked acquisition and export path as simulate."""
    from .replay import LIMIT, SLOTS, cab, dataset

    grids = dataset(None)[0][args.bands]
    k = cab.index(args.cab)
    prior = None if args.cold else grids[1-k]
    planner = make_planner(args, SLOTS, LIMIT, prior)
    read = grids[k].__getitem__
    measured, steps = acquire(planner, read)
    decision = steps[-1][1]
    test = evaluate(SLOTS, decision.profiles, measured, read, planner.tolerance)
    study = dict(target=args.cab, reference=None if args.cold else cab[1-k],
                 inputs="Public tone profiles. No source WAVs required.")
    finish(planner, measured, decision, args.out, test, study=study)


def score(args):
    """Score only the held-out slots. No planner, calibration data or fitting step."""
    data = args.model.read_bytes()
    model = load_model(data)
    labels, rows = sheet(args.sheet)
    lookup = dict(zip(labels, rows))
    slots = [(r["mic"], r["position"]) for r in model["slots"]]
    measured = {i for i, row in enumerate(model["slots"]) if row["measured"]}
    missing = {s for i, s in enumerate(slots) if i not in measured}
    if not missing:
        raise ValueError("The model has a complete grid. There are no held-out slots to score.")
    if not missing <= set(labels) <= set(slots):
        raise ValueError("Provide every withheld mic and position and no unrelated slots")
    tolerance = args.tolerance if args.tolerance is not None else model.get("tolerance_db", 2.0)
    if not np.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("Use a positive finite tolerance")
    profiles = np.array([r["curve_db"] for r in model["slots"]])
    with Pack(args.source) as pack:
        report = evaluate(slots, profiles, measured,
                          lambda i: reading(pack, lookup[slots[i]], model["bands"]),
                          tolerance, render=True)
    result = dict(model_sha256=sha256(data).hexdigest(), status=model["status"],
                  bands=model["bands"], tolerance_db=tolerance, evaluation=report)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf-8") as dest:
            dest.write(json_text(result))
    print(json_text(result), end="")
