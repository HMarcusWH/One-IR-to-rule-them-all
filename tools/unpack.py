"""Restore the six audio collections, checking every WAV against the original manifests."""
import argparse
from hashlib import sha256
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
COLLECTIONS = {
    "pilot-wave": ("pilot/IRs/Wave", 368),
    "pilot-tone": ("pilot/IRs/Tone", 368),
    "palette-80": ("virt/examples/palette_200", 368),
    "palette-35": ("virt/examples/palette_300", 368),
    "positions-7": ("virt/examples/positions", 168),
    "positions-11": ("virt/examples/positions_100bands", 168),
}


def restore(name):
    folder, number = COLLECTIONS[name]
    section = folder.split("/")[0]
    expected = {}
    manifest = ROOT / section / "SHA256SUMS.txt"
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, rel = line.split("  ", 1)
        key = section + "/" + rel
        if key.startswith(folder + "/") and key.endswith(".wav"):
            expected[key] = digest
    if len(expected) != number:
        raise SystemExit(f"Unexpected manifest count in {folder}")
    created = 0
    with zipfile.ZipFile(ROOT / "audio" / (name + ".zip")) as z:
        if len(z.infolist()) != number or set(z.namelist()) != set(expected):
            raise SystemExit(f"Archive file list mismatch in {name}")
        for key, digest in expected.items():
            dest = ROOT / key
            if (not dest.resolve().is_relative_to(ROOT)
                    or dest.parent != ROOT / folder or z.getinfo(key).file_size > 65536):
                raise SystemExit(f"Unexpected entry {key}")
            data = z.read(key)
            if sha256(data).hexdigest() != digest:
                raise SystemExit(f"Invalid digest for {key}")
            if dest.exists():
                if dest.read_bytes() != data:
                    raise SystemExit(f"Local file differs. Move it before restoring {key}")
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as f:
                f.write(data)
            created += 1
    print(f"{name} verified {number} WAVs, unpacked {created}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=COLLECTIONS, help="Expand a single audio collection")
    args = parser.parse_args()
    for name in [args.only] if args.only else COLLECTIONS:
        restore(name)


if __name__ == "__main__":
    main()
