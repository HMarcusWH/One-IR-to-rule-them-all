"""Build the portable capture replay and the README diagram from published study inputs."""
import argparse
import json
from pathlib import Path

import numpy as np

from capture.planner import Planner, acquire, rms
from capture.replay import LIMIT, OUT, ROOT, SLOTS, cab, dataset, idx, mic, read_csv

HERE = Path(__file__).resolve().parent


def payload():
    """Bind each frame to an observed-only decision and check it against the release CSV."""
    curves, _ = dataset(None)
    cases = read_csv(OUT/"adaptive.csv")
    log = read_csv(OUT/"trajectory.csv")
    result = {"slots": SLOTS, "ids": idx.tolist(), "cabs": cab, "limit": LIMIT,
              "grids": {b: a.tolist() for b, a in curves.items()}, "runs": {}}
    seen = 0
    for case in cases:
        k = cab.index(case["target"])
        b = int(case["bands"])
        ref = curves[b][1-k] if case["policy"] == "transfer" else None
        target = curves[b][k]
        obs, path = acquire(Planner(SLOTS, b, LIMIT, ref), target.__getitem__)
        if list(obs) != list(map(int, case["order"].split())):
            raise ValueError(f"Capture order changed for {case['target']}")
        rows = [r for r in log if all(case[f] == r[f] for f in ("target", "policy", "bands"))]
        frames = []
        for (ids, decision), row in zip(path, rows, strict=True):
            # Score after the entire acquisition. No target values are sent back to the planner.
            hidden = {j: np.round(decision.profiles[j], 9).tolist() for j in decision.risk}
            errors = {j: round(float(rms(decision.profiles[j]-target[j])), 6) for j in hidden}
            worst = max(errors.values(), default=None)
            nxt = decision.next_id
            if (int(row["n"]) != len(ids) or decision.status != row["status"]
                    or row["next_index"] != (str(nxt) if nxt is not None else "")
                    or row["posthoc_worst_db"] != (f"{worst:.6f}" if hidden else "")):
                raise ValueError(f"Trajectory changed at {row}")
            frames.append(dict(status=decision.status, next=nxt, risk=decision.risk,
                               predictions=hidden, errors=errors, worst=worst,
                               guard=round(decision.guard_error, 6)
                               if decision.guard_error is not None else None))
            seen += 1
        result["runs"][f"{k}-{case['policy']}-{b}"] = dict(order=list(obs), frames=frames)
    if len(result["runs"]) != 8 or seen != 90:
        raise ValueError("Expected 90 decisions over eight runs")
    return result


def graphic(data):
    """The numbers are recording order. An unrecorded cell carries its measured RMS error."""
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="366" viewBox="0 0 1040 366" role="img" aria-labelledby="title description">',
           '<title id="title">Two nine-recording cabinet sessions</title>',
           '<desc id="description">Gold cells are recordings eight and nine. Pale cells were withheld. All six errors were under the two dB limit.</desc>',
           '<rect width="1040" height="366" rx="18" fill="#112d37"/>',
           '<g font-family="DejaVu Sans, Arial, sans-serif">']
    def label(x, y, value, size=17, color="#f4faf8", weight=500, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" '
                   f'font-size="{size}" fill="{color}">{value}</text>')

    for k, name in enumerate(("Marshall MF280B", "Peavey EX412 (Slant)")):
        x = 33 + 515*k
        run = data["runs"][f"{k}-transfer-25"]
        label(x, 42, name, 22, weight=700)
        for i, pos in enumerate(("START", "MIDDLE", "END")):
            label(x+161+i*117, 78, pos, 14, "#afcbcc", 700, "middle")
        for i, m in enumerate(mic):
            y = 93 + 51*i
            label(x, y+28, m.replace("Beta58","Beta 58"), 17)
            for p in range(3):
                j = 3*i+p
                if j in run["order"]:
                    n = 1+run["order"].index(j)
                    value = f"{n:02d}"
                    bg, fg = ("#31535d", "#ffffff") if n<=7 else ("#ffca73", "#142e35")
                else:
                    value = f'{run["frames"][-1]["errors"][j]:.2f} dB'
                    bg, fg = "#bcecdf", "#08473f"
                left = x+106+117*p
                svg.append(f'<rect x="{left}" y="{y}" width="110" height="43" rx="6" fill="{bg}"/>')
                label(left+55, y+28, value, 17, fg, 700, "middle")
    for x, colour, desc in [(33,"#31535d","01–07   Initial recordings"),
                            (353,"#ffca73","08–09   Extra take and guard"),
                            (708,"#bcecdf","Withheld error at 25 bands")]:
        svg.append(f'<rect x="{x}" y="320" rx="4" width="17" height="17" fill="{colour}"/>')
        label(x+27,334,desc,16)
    return "\n".join(svg+['</g>', '</svg>', ''])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate both checked-in files")
    args = parser.parse_args()
    data = payload()
    encoded = json.dumps(data, separators=(",", ":"), allow_nan=False).replace("</", "<\\/")
    template = (HERE/"replay.template.html").read_text(encoding="utf-8")
    page = template.replace("/*DSP*/", (HERE/"dsp.js").read_text(encoding="utf-8"))
    files = {HERE/"Capture-Replay.html": page.replace("/*DATA*/", encoded),
             ROOT/"docs/capture-map.svg": graphic(data)}
    for path, content in files.items():
        if args.write:
            path.write_bytes(content.encode("utf-8"))
        elif path.read_text(encoding="utf-8") != content:
            raise SystemExit(f"{path.name} differs. Run python -m lab.replay --write to rebuild.")
    print("Capture map and offline replay verified against 90 decisions.")


if __name__ == "__main__":
    main()
