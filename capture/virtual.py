"""Continuously interpolate one microphone path from a saved session, without source WAVs."""
import json
import numpy as np
from virt.generate import synth


def make_model(planner, measured, decision):
    rows = [dict(mic=m, position=p, measured=i in measured, curve_db=q.tolist())
            for i, ((m, p), q) in enumerate(zip(planner.slots, decision.profiles, strict=True))]
    return dict(schema="one-ir/grid-v1", bands=planner.bands, status=decision.status,
                tolerance_db=planner.tolerance, slots=rows)


def load_model(data):
    model = json.loads(data)
    if not isinstance(model, dict) or model.get("schema") != "one-ir/grid-v1":
        raise ValueError("Expected a grid saved by the capture planner (model.json)")
    bands = model.get("bands")
    rows = model.get("slots")
    states = ("measure", "guard", "provisional_stop", "complete")
    if (type(bands) is not int or bands not in (25, 100) or model.get("status") not in states
            or not isinstance(rows, list) or not rows):
        raise ValueError("Invalid grid header or missing slots in model.json")
    tol = model.get("tolerance_db", 2.)
    if type(tol) not in (int, float) or not np.isfinite(tol) or tol <= 0:
        raise ValueError("Invalid tolerance in model.json")
    seen = set()
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError(f"Invalid grid row {i}")
        slot = (row.get("mic"), row.get("position"))
        curve = row.get("curve_db")
        if (not all(isinstance(s, str) and s.strip() for s in slot) or slot in seen
                or type(row.get("measured")) is not bool
                or not isinstance(curve, list) or len(curve) != bands
                or any(type(v) not in (int, float) or not np.isfinite(v) for v in curve)):
            raise ValueError(f"Invalid slot or tone profile in model row {i}")
        seen.add(slot)
    if all(r["measured"] for r in rows) != (model["status"] == "complete"):
        raise ValueError("Measured slot flags disagree with the model status")
    return model


def synthesize(y):
    delta, data = synth(y, **({} if len(y) == 25 else dict(length=16384, steps=24)))
    if data is None or not np.isfinite(delta):
        raise ValueError("The requested tone cannot be represented as a finite filter")
    return delta, data


def path_curve(model, mic, path, position, coordinates=None, interpolation="linear"):
    if model["schema"]!="one-ir/grid-v1" or model["bands"] not in (25,100):
        raise ValueError("Unsupported grid format")
    labels = [r for r in model["slots"] if r["mic"]==mic]
    rows = {r["position"]:r["curve_db"] for r in labels}
    if (len(labels)!=len(rows) or len(path)<2 or len(set(path))!=len(path)
            or any(p not in rows for p in path)):
        raise ValueError("Provide at least two unique position labels for the requested mic")
    t = np.linspace(0,1,len(path)) if coordinates is None else np.asarray(coordinates,float)
    if (t.shape!=(len(path),) or not np.isfinite(t).all() or np.any(np.diff(t)<=0)
            or not t[0]<=position<=t[-1]):
        raise ValueError("Supply increasing coordinates and a position inside their range")
    y = np.array([rows[p] for p in path],float)
    if y.shape!=(len(path),model["bands"]) or not np.isfinite(y).all():
        raise ValueError("Malformed tone profiles")
    if interpolation == "quadratic":
        from .geometry import polynomial
        return polynomial(y, t, position)[0]
    if interpolation != "linear":
        raise ValueError("Unsupported interpolation method")
    j = min(len(t)-1, np.searchsorted(t,position,side="right"))
    fraction = (position-t[j-1])/(t[j]-t[j-1])
    return (1-fraction)*y[j-1] + fraction*y[j]


def export(args):
    model = load_model(args.model.read_bytes())
    y = path_curve(model, args.mic, args.path, args.position, args.coordinates,
                   getattr(args, "interpolation", "linear"))
    delta, data = synthesize(y)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("xb") as f:
        f.write(data)
    print(f"Rendered {len(y)} bands, {float(delta):.6f} dB RMS from requested model. "
          "This measures synthesis only.")
