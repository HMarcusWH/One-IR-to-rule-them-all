"""Continuously interpolate one microphone path from a saved session, without source WAVs."""
import json
import numpy as np
from virt.generate import synth


def save_model(destination, slots, measured, decision, bands):
    rows = [dict(mic=m, position=p, measured=i in measured, curve_db=q.tolist())
            for i, ((m,p),q) in enumerate(zip(slots,decision.profiles,strict=True))]
    model = dict(schema="one-ir/grid-v1", bands=bands, status=decision.status, slots=rows)
    destination.write_text(json.dumps(model,indent=2)+"\n",encoding="utf-8")


def path_curve(model, mic, path, position, coordinates=None):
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
    j = min(len(t)-1, np.searchsorted(t,position,side="right"))
    fraction = (position-t[j-1])/(t[j]-t[j-1])
    return (1-fraction)*y[j-1] + fraction*y[j]


def export(args):
    model = json.loads(args.model.read_text(encoding="utf-8"))
    y = path_curve(model, args.mic, args.path, args.position, args.coordinates)
    delta, data = synth(y, **({} if len(y)==25 else dict(length=16384,steps=24)))
    with args.out.open("xb") as f:
        f.write(data)
    print(f"Rendered {len(y)} bands, {float(delta):.6f} dB RMS from requested model. "
          "This measures synthesis only.")
