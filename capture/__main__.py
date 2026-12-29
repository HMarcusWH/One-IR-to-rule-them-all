"""Plan, render and validate guitar and bass cabinet impulse responses."""
import argparse
import csv
from pathlib import Path
import wave
import zipfile


def parser():
    cli = argparse.ArgumentParser(
        prog="python -m capture", description=__doc__,
        epilog="Try python -m capture demo --out work/demo. See docs/PLANNER.md for a studio session.")
    sub = cli.add_subparsers(dest="action", required=True, metavar="COMMAND")

    def command(name, description):
        return sub.add_parser(name, help=description, description=description)

    def resolution(p):
        p.add_argument("--bands", type=int, choices=[25, 100], default=25,
                       help="Number of level-normalized frequency bands (default 25)")

    def policy(p):
        p.add_argument("--policy", choices=["classic", "ten", "split", "detail", "ambiguity"], default="classic",
                       help="Classic, fixed ten, fixed multiscale nine or active query")
        p.add_argument("--re2", type=Path, help="Verify ambiguity decisions with a pinned checkout")
        p.add_argument("--alpha", type=float, help="ten correction in [0,1], default 0.25")

    demo = command("demo", "Replay a Soundwoofer session using public curves and export filters")
    demo.add_argument("--cab", choices=["Marshall", "Peavey"], default="Marshall",
                      help="Target cabinet (default Marshall)")
    demo.add_argument("--cold", action="store_true", help="Omit the other cabinet as a reference")
    resolution(demo)
    policy(demo)
    demo.add_argument("--out", type=Path, required=True, help="New session directory")

    index = command("import", "Index a WAV, folder or ZIP without guessing mic positions")
    index.add_argument("source", type=Path)
    index.add_argument("out", type=Path, help="New directory for inventory.csv and profiles.npz")

    for action in ("plan", "simulate"):
        p = command(action, "Suggest the next recording from a partially filled sheet" if action=="plan"
                    else "Replay a complete grid and evaluate after the planner stops")
        p.add_argument("sheet", type=Path, help="CSV with mic, position, file and optional order")
        p.add_argument("--source", type=Path, required=action=="simulate",
                       help="Target WAV directory or ZIP matching the sheet")
        p.add_argument("--reference", type=Path, help="Complete calibration CSV with matching slots")
        p.add_argument("--reference-source", type=Path, help="Calibration WAV directory or ZIP")
        resolution(p)
        policy(p)
        p.add_argument("--tolerance", type=float, default=2., help="Per-slot RMS limit in dB (default 2)")
        p.add_argument("--out", type=Path, help="New directory for the decision, model and predictions")

    score = command("score", "Compare a frozen model with later recordings without refitting")
    score.add_argument("model", type=Path, help="Session model.json")
    score.add_argument("sheet", type=Path, help="Full grid or just the withheld rows, including filenames")
    score.add_argument("--source", type=Path, required=True, help="Directory or ZIP of withheld WAVs")
    score.add_argument("--tolerance", type=float, help="Override the saved tolerance (older models use 2 dB)")
    score.add_argument("--out", type=Path, help="New JSON report file")

    route = command("render", "Export one virtual mic position from a saved model")
    route.add_argument("model", type=Path, help="Session model.json")
    route.add_argument("--out", type=Path, required=True, help="New mono 24-bit / 44.1 kHz WAV")
    route.add_argument("--mic", required=True, help="Exact microphone label from the model")
    route.add_argument("--path", nargs="+", default=["start", "middle", "end"],
                       help="Ordered positions (default start middle end)")
    route.add_argument("--coordinates", type=float, nargs="+", help="Path coordinates (default evenly spaced on 0..1)")
    route.add_argument("--position", type=float, required=True, help="Point inside the coordinate range")

    route.add_argument("--interpolation", choices=["linear", "quadratic"], default="linear")
    bank = command("dictionary", "Compress profiles.npz from capture import")
    bank.add_argument("profiles", type=Path)
    resolution(bank)
    bank.add_argument("--method", choices=["auto", "basis"], default="auto")
    bank.add_argument("--rank", type=int)
    bank.add_argument("--tolerance", type=float, default=2.)
    bank.add_argument("--out", type=Path, required=True)
    blend = command("blend", "Mix normalized profiles from a tone dictionary into one WAV")
    blend.add_argument("dictionary", type=Path)
    blend.add_argument("--indices", nargs="+", type=int, required=True)
    blend.add_argument("--weights", nargs="+", type=float, required=True)
    blend.add_argument("--out", type=Path, required=True)

    freeze = command("freeze", "Bind a stopped model and measured-phase exports before scoring")
    freeze.add_argument("model", type=Path)
    validate = command("validate", "Check a frozen trial against withheld WAVs without refitting")
    validate.add_argument("folder", type=Path)
    validate.add_argument("--seal", required=True)
    for p in (freeze, validate):
        p.add_argument("sheet", type=Path)
        p.add_argument("--source", type=Path, required=True)
        p.add_argument("--out", type=Path, required=p is freeze)
    abx = command("abx", "Check completed private logs from the listening app")
    abx.add_argument("logs", nargs="+", type=Path)
    abx.add_argument("--out", type=Path)

    phase = command("phase", "Align two WAVs by a common fractional delay before blending")
    for arg in ("left", "right", "out"):
        phase.add_argument(arg, type=Path)
    phase.add_argument("--weight", type=float, default=.5, help="Second input share in 0..1 (default 0.5)")
    phase.add_argument("--max-lag-ms", type=float, default=5, help="Delay search in ms (0 disables alignment)")
    phase.add_argument("--gain", type=float, default=1, help="Linear gain (default 1)")
    return cli


def run(args):
    if args.out and args.out.exists():
        raise FileExistsError(f"{args.out} already exists. Choose a new output path.")
    if args.action == "import":
        from .audio import index_pack
        print(index_pack(args.source, args.out), "WAVs indexed")
    elif args.action in ("dictionary", "blend"):
        from .dictionary import run as dictionary_run
        dictionary_run(args)
    elif args.action == "render":
        from .virtual import export
        export(args)
    elif args.action in ("freeze", "validate", "abx"):
        from .trials import run as trial
        trial(args)
    elif args.action == "phase":
        from .phase import render
        render(args.left, args.right, args.out, args.weight, args.max_lag_ms, args.gain)
    else:
        from .session import demo, plan, score
        {"plan": plan, "simulate": plan, "score": score, "demo": demo}[args.action](args)


def main():
    cli = parser()
    args = cli.parse_args()
    try:
        run(args)
    except ModuleNotFoundError as e:
        if e.name not in {"numpy", "scipy"}:
            raise
        cli.error(f"Missing {e.name}. Run python -m pip install -r capture/requirements.txt")
    except FileNotFoundError as e:
        cli.error(f"File or directory not found: {e.filename}")
    except (ValueError, OSError, EOFError, wave.Error, csv.Error, zipfile.BadZipFile) as e:
        cli.error(str(e) or "The input is empty or incomplete")


if __name__ == "__main__":
    main()
