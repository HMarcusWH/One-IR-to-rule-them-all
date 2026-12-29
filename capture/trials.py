"""Separate pre-score phase rendering from subsequent validation and ABX analysis."""
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import tempfile

import numpy as np

from .audio import Pack, decode, profile
from .planner import rms
from .resynthesis import anchor, match, metrics
from .session import json_text, sheet
from .virtual import load_model, synthesize

SITES = {"start": 0, "middle": .5, "end": 1}


def digest(data):
    return sha256(data).hexdigest()


def freeze(model_path, path, source, out):
    """Only physically measured entries can become phase anchors."""
    data = model_path.read_bytes()
    model = load_model(data)
    if model["status"] != "provisional_stop":
        raise ValueError("Freeze at a provisional stop with hidden positions")
    slots = [(q["mic"], q["position"]) for q in model["slots"]]
    labels, rows = sheet(path)
    lookup = dict(zip(labels, rows))
    measured = {s for s,q in zip(slots,model["slots"]) if q["measured"]}
    if not measured <= set(labels) <= set(slots) or any(p not in SITES for m,p in slots):
        raise ValueError("Use measured rows matching start, middle and end labels")
    tracks, hashes, rate = {}, [], None
    with Pack(source) as pack:
        for (m,p), q in zip(slots,model["slots"]):
            if not q["measured"]:
                continue
            raw = pack.read(lookup[m,p]["file"])
            sr, x = decode(raw)
            if rate is not None and sr != rate:
                raise ValueError("Use one common sample rate")
            rate = sr
            if not np.array_equal(profile(rate,x,model["bands"]), q["curve_db"]):
                raise ValueError(f"Measured profile changed at {m} {p}")
            hashes.append(digest(raw))
            tracks.setdefault(m,{})[SITES[p]] = x
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp)/"frozen"
        stage.mkdir()
        (stage/"model.json").write_bytes(data)
        renderings = []
        for i, ((m,p), q) in enumerate(zip(slots,model["slots"])):
            if q["measured"]:
                continue
            y, sources, delay = anchor(tracks.get(m,{}), SITES[p], rate)
            curve = np.array(q["curve_db"])
            error, wav = match(y, rate, curve)
            _, minimum = synthesize(curve)
            files = {}
            for role, audio in [("phase",wav), ("minimum",minimum)]:
                name = f"{role}_{i+1:03d}.wav"
                (stage/name).write_bytes(audio)
                files[role] = digest(audio)
            renderings.append(dict(index=i, anchors=sources, delay=delay, fit_db=error, files=files))
        manifest = json_text(dict(schema="one-ir/trial-v1", model=digest(data), measured=hashes,
                                  rate=rate, renderings=renderings)).encode()
        (stage/"manifest.json").write_bytes(manifest)
        if out.exists():
            raise FileExistsError("Use a new freeze directory")
        stage.rename(out)
    return digest(manifest)


def validate(folder, seal, path, source):
    manifest = (folder/"manifest.json").read_bytes()
    if digest(manifest) != seal:
        raise ValueError("Frozen manifest differs from the saved seal")
    info = json.loads(manifest)
    data = (folder/"model.json").read_bytes()
    if info["schema"] != "one-ir/trial-v1" or digest(data) != info["model"]:
        raise ValueError("Mismatch in frozen model")
    model = load_model(data)
    slots = [(q["mic"], q["position"]) for q in model["slots"]]
    labels, rows = sheet(path)
    lookup = dict(zip(labels,rows))
    missing = [i for i,q in enumerate(model["slots"]) if not q["measured"]]
    if (not {slots[i] for i in missing} <= set(labels) <= set(slots)
            or [r["index"] for r in info["renderings"]] != missing or not missing):
        raise ValueError("Expected every held-out slot")
    prepared = {}
    for r in info["renderings"]:
        i = r["index"]
        for role in ("phase","minimum"):
            raw = (folder/f"{role}_{i+1:03d}.wav").read_bytes()
            if digest(raw) != r["files"][role]:
                raise ValueError("Frozen WAV changed")
            prepared[i,role] = decode(raw)
    # No held-out WAV is opened until all frozen predictions have been checked.
    errors = []
    b = model["bands"]
    with Pack(source) as archive:
        for i in missing:
            raw = archive.read(lookup[slots[i]]["file"])
            if digest(raw) in info["measured"]:
                raise ValueError("Held-out WAV duplicates a measurement")
            sr, actual = decode(raw)
            rate, x = prepared[i,"phase"]
            if sr != rate or sr != info["rate"]:
                raise ValueError("Held-out sample rate mismatch")
            y = profile(sr, actual, b)
            curve = model["slots"][i]["curve_db"]
            err = metrics(x,actual,rate)
            errors.append(dict(slot=slots[i], measured_sha256=digest(raw),
                               model_db=float(rms(y-curve)), phase_db=err[f"db{b}"],
                               minimum_db=float(rms(y-profile(*prepared[i,"minimum"],b))),
                               phase=err))
    peaks = {k:max(row[k] for row in errors) for k in ("model_db","phase_db","minimum_db")}
    return dict(seal=seal, bands=b, held_out=len(errors), errors=errors, worst=peaks,
                passed={k:v<=model["tolerance_db"] for k,v in peaks.items()})


def abx(logs):
    """Recompute all scores. Never generate votes or infer listener identity."""
    results, seen = [], set()
    for path in logs:
        entry = json.loads(path.read_bytes())
        key = digest(json.dumps(entry, sort_keys=True).encode())
        if key in seen:
            raise ValueError("Duplicate listening log")
        seen.add(key)
        trials = entry.get("trials", [])
        if len(trials) != 16:
            raise ValueError("Expected a completed 16-trial ABX log")
        score = 0
        for i, t in enumerate(trials, 1):
            if (t.get("trial") != i or t.get("answer") not in ("A","B") or t.get("choice") not in ("A","B")
                    or t.get("correct") is not (t["choice"] == t["answer"])):
                raise ValueError("Invalid trial sequence or vote")
            score += t["correct"]
        p = sum(comb(16,i) for i in range(score,17))/65536
        if entry.get("correct") != score or entry.get("pOneSided") != p:
            raise ValueError("Inconsistent ABX score")
        results.append(dict(log_sha256=key, correct=score, p=p, bonferroni=min(1.,len(logs)*p)))
    return dict(sessions=results, interpretation="Discrimination only. No equivalence conclusion.")


def run(args):
    if args.action == "freeze":
        seal = freeze(args.model,args.sheet,args.source,args.out)
        print(f"Save this seal before collecting the withheld recordings. {seal}")
        return
    if args.action == "validate":
        result = validate(args.folder,args.seal,args.sheet,args.source)
    else:
        result = abx(args.logs)
    text = json_text(result)
    if args.out:
        args.out.parent.mkdir(parents=True,exist_ok=True)
        with args.out.open("x", encoding="utf-8") as file:
            file.write(text)
    print(text, end="")
