"""Build the single-file offline app from its template, DSP and checked-in models."""
import argparse
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIRT = HERE.parent / "virt"


def build():
    def model(name):
        return json.loads((VIRT / "models" / name).read_text(encoding="utf-8"))

    with (VIRT / "inventory.csv").open(encoding="utf-8") as f:
        names = [row["filename"][:-4] for row in csv.DictReader(f)]
    blob = dict(
        fine={cab: model(cab + "_11.json")[1]["session"] for cab in ("Marshall", "Peavey")},
        grid=model("grid.json"),
        names=names,
        models={int(p.stem[-3:]): model(p.name) for p in sorted((VIRT / "models").glob("tone*.json"))},
    )
    template = (HERE / "form.html").read_text(encoding="utf-8")
    dsp = (HERE / "dsp.js").read_text(encoding="utf-8")
    data = json.dumps(blob, separators=(",", ":")).replace("</", "<\\/")
    return template.replace("/*DSP*/", dsp).replace("/*DATA*/", data).encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="New HTML file. Omit to compare against the release.")
    args = parser.parse_args()
    data = build()
    if args.out:
        with args.out.open("xb") as f:
            f.write(data)
        print("Wrote", args.out)
    elif data == (VIRT / "Soundwoofer-IR-Lab.html").read_bytes():
        print("Offline HTML rebuild matches byte for byte.")
    else:
        raise SystemExit("The generated lab differs from the checked-in HTML.")
