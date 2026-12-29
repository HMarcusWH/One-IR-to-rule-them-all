"""Read local or archived WAVs without extracting paths. No dependence on study IDs."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path, PurePosixPath
import csv
import warnings
import wave
import zipfile

import numpy as np


def decode(data):
    from scipy.io import wavfile

    with warnings.catch_warnings():
        # Some IRs include ancillary WAV metadata that SciPy does not decode.
        warnings.filterwarnings("ignore", r"Chunk \(non-data\) not understood, skipping it\.",
                                category=wavfile.WavFileWarning)
        rate, pcm = wavfile.read(BytesIO(data))
    if pcm.ndim == 1:
        pcm = pcm[:, None]
    if pcm.ndim != 2 or pcm.shape[1] not in (1, 2) or not len(pcm):
        raise ValueError("Expected a nonempty mono or stereo WAV")
    if pcm.dtype.kind == "i":
        x = pcm.astype(float) / 2**(8*pcm.dtype.itemsize - 1)
    elif pcm.dtype.kind == "u" and pcm.dtype.itemsize == 1:
        x = (pcm.astype(float)-128)/128
    elif pcm.dtype.kind == "f":
        x = pcm.astype(float)
    else:
        raise ValueError("Unsupported WAV encoding")
    if not np.isfinite(x).all() or not np.any(x):
        raise ValueError("Non-finite or silent input")
    return int(rate), x


def encode(rate, x):
    """24-bit PCM. Refuse clipping so evaluation and use share the same gain."""
    if not np.isfinite(x).all() or np.max(np.abs(x)) > 1:
        raise ValueError("Output would clip. Lower both inputs or specify --gain.")
    q = np.clip(np.rint(x * 2**23), -2**23, 2**23-1).astype("<i4")
    buf = BytesIO()
    with wave.open(buf, "wb") as w:
        w.setparams((x.shape[1], 3, rate, 0, "NONE", "not compressed"))
        w.writeframes(q.ravel().view(np.uint8).reshape(-1, 4)[:, :3].tobytes())
    return buf.getvalue()


def profile(rate, x, bands):
    if bands not in (25, 50, 100, 200, 400):
        raise ValueError("Expected 25, 50, 100, 200 or 400 bands")
    edges = 1000 * 2.**((-15.5 + np.arange(bands+1) * (25/bands))/3)
    if rate / 2 <= edges[-1]:
        raise ValueError("Input sample rate cannot cover the full analysis passband")
    n = 1 << (max(65536, len(x), rate) - 1).bit_length()
    while rate/n > np.diff(edges).min():
        n *= 2
    f = np.fft.rfftfreq(n, 1/rate)
    ix = np.searchsorted(f, edges)
    power = (abs(np.fft.rfft(x, n=n, axis=0))**2).mean(axis=1)
    p = np.add.reduceat(power[:ix[-1]], ix[:-1]) / np.diff(ix)
    if np.any(p <= 0) or not np.isfinite(p).all():
        raise ValueError("Nonpositive or unrepresentable power in a band")
    db = 10*np.log10(p)
    return np.rint((db-db.mean())*10000)/10000


class Pack:
    """A read-only directory, single WAV or ZIP, keyed by relative POSIX name."""
    def __init__(self, path):
        self.path = Path(path).resolve(strict=True)
        self.archive = None
        if self.path.is_dir():
            names = [p.relative_to(self.path).as_posix() for p in self.path.rglob("*")
                     if p.is_file() and p.resolve().is_relative_to(self.path)]
        elif self.path.suffix.lower() == ".wav":
            names = [self.path.name]
        else:
            self.archive = zipfile.ZipFile(self.path)
            names = [i.filename for i in self.archive.infolist() if not i.is_dir()]
        self.names = sorted(n for n in names if n.lower().endswith(".wav")
                            and "__MACOSX" not in PurePosixPath(n).parts
                            and not PurePosixPath(n).name.startswith("._"))
        if not self.names or len(set(self.names)) != len(self.names):
            self.close()
            raise ValueError("Pack needs uniquely named WAV entries")
        for n in self.names:
            if PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts or "\\" in n:
                self.close()
                raise ValueError(f"Invalid relative name {n!r}")

    def close(self):
        if self.archive:
            self.archive.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def read(self, name):
        if name not in self.names:
            raise ValueError(f"Unknown WAV in pack: {name!r}")
        if self.archive:
            return self.archive.read(name)
        path = self.path / name if self.path.is_dir() else self.path
        return path.read_bytes()


def index_pack(source, out):
    """Write all bands and an editable slot sheet. Never infer physical geometry from a name."""
    rows, profiles = [], {25: [], 100: []}
    with Pack(source) as pack:
        for i, name in enumerate(pack.names):
            data = pack.read(name)
            try:
                rate, x = decode(data)
                curves = {n: profile(rate, x, n) for n in profiles}
            except (ValueError, EOFError) as error:
                raise ValueError(f"{name}: {error}") from error
            for n in profiles:
                profiles[n].append(curves[n])
            rows.append(dict(index=i, file=name, rate=rate, channels=x.shape[1],
                             frames=len(x), sha256=sha256(data).hexdigest(),
                             mic="", position="", order=""))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    with (out / "inventory.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    np.savez_compressed(out / "profiles.npz", db25=profiles[25], db100=profiles[100])
    return len(rows)
