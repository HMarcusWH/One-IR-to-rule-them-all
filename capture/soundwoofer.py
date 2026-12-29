"""Pinned research inputs. The general capture CLI never selects these implicitly."""
import csv
import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BUNDLED_PACK = ROOT / "data/soundwoofer/early-access.zip"
PACK_SHA256 = "8c674f057d0b25db90bb71682a90366ef5947c851d36472810c2c65980e4486a"
INVENTORY = ROOT / "virt/inventory.csv"
COUNT = 368


def add_pack_argument(parser, *, default=None):
    parser.add_argument("--pack", type=Path, nargs="?", const=BUNDLED_PACK, default=default,
                        metavar="ZIP", help="Remeasure the bundled Soundwoofer inputs or "
                        "supply another copy of the exact ZIP")


def measurements(path):
    """Yield the original inventory rows and verified WAV bytes in one-based study order."""
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != PACK_SHA256:
            raise ValueError(f"{path}: expected Soundwoofer ZIP SHA-256 {PACK_SHA256}, got {actual}")
        with INVENTORY.open(encoding="utf-8", newline="") as src:
            rows = list(csv.DictReader(src))
        with zipfile.ZipFile(stream) as archive:
            members = archive.infolist()
            if len(rows) != COUNT or len(members) != COUNT:
                raise ValueError(f"Expected {COUNT} measurements in both inventory and ZIP")
            for number, (row, member) in enumerate(zip(rows, members, strict=True), 1):
                name = row["filename"]
                if row["id"] != str(number) or Path(member.filename).name != name:
                    raise ValueError(f"Inventory mismatch at ID {number}: {member.filename}")
                data = archive.read(member)
                if hashlib.sha256(data).hexdigest() != row["wav_sha256"]:
                    raise ValueError(f"WAV digest mismatch at ID {number}: {name}")
                yield row, data


def verify_pack(path):
    """Standard-library check that also catches stale slot paths before a long replay."""
    names = {row["filename"] for row, _ in measurements(path)}
    if len(names) != COUNT:
        raise ValueError("Duplicate Soundwoofer filename")
    if INVENTORY.read_bytes() != (ROOT / "pilot/data/inventory.csv").read_bytes():
        raise ValueError("Pilot and virtual inventories differ")
    with zipfile.ZipFile(path) as archive:
        paths = set(archive.namelist())
    for cabinet in ("Marshall", "Peavey"):
        with (ROOT / f"benchmarks/slots/{cabinet}.csv").open(encoding="utf-8", newline="") as src:
            slots = {r["file"] for r in csv.DictReader(src)}
        if len(slots) != 12 or not slots <= paths:
            raise ValueError(f"{cabinet} slot sheet does not match the Soundwoofer ZIP")
