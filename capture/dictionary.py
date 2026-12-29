"""Portable, bounded-error storage of normalized dB curves. No source audio required."""
from io import BytesIO

import numpy as np

from .planner import rms
from .virtual import synthesize


def quantize(y):
    y = np.asarray(y, dtype=float)
    if (y.ndim != 2 or not len(y) or y.shape[1] not in (25,100)
            or not np.isfinite(y).all() or np.max(np.abs(y)) > 1000):
        raise ValueError("Expected finite 25- or 100-band profiles within ±1000 dB")
    return np.rint(y*10000).astype("<i4")


def basis(y):
    center = y.mean(0)
    _, vectors = np.linalg.eigh((y-center).T @ (y-center))
    # Resolve eigenvector sign ambiguity for reproducible archive sizes.
    pivots = np.abs(vectors).argmax(axis=0)
    vectors *= np.sign(vectors[pivots, np.arange(len(center))])
    return center, vectors[:, ::-1]


def reconstruct_basis(table):
    """Integer coefficients in units of 0.0001 dB, with exact exceptional rows."""
    mean, atoms, codes, index, extra = (table[k] for k in ("mean","atoms","codes","index","extra"))
    if (mean.ndim != 1 or len(mean) not in (25,100) or codes.ndim != 2 or not len(codes)
            or not 1 <= codes.shape[1] <= len(mean) or atoms.shape != (codes.shape[1], len(mean))
            or index.ndim != 1 or extra.shape != (len(index), len(mean))
            or any(t.dtype != "<i4" for t in (mean,atoms,index,extra)) or codes.dtype != "i1"
            or np.any(index < 0) or np.any(index >= len(codes)) or np.any(np.diff(index) <= 0)):
        raise ValueError("Malformed tone dictionary")
    q = mean+codes.astype(np.int64) @ atoms
    q[index] = extra
    if np.max(np.abs(q)) > 10000000:
        raise ValueError("Invalid reconstructed profile")
    return q


def reconstruct(table):
    if set(table) == {"step", "profiles"}:
        step, q = table["step"], table["profiles"]
        if (step.dtype != "<i4" or step.shape != (1,) or not 1 <= step[0] <= 32500000
                or q.dtype != "i1" or q.ndim != 2 or not len(q) or q.shape[1] not in (25,100)):
            raise ValueError("Malformed scalar codebook")
        values = q.astype(np.int64)*int(step[0])
        if np.max(np.abs(values)) > 10000000:
            raise ValueError("Invalid scalar profile")
        return values
    if set(table) == {"profiles"}:
        y = table["profiles"]
        if y.dtype != "<i4" or not np.array_equal(quantize(y/10000), y):
            raise ValueError("Malformed raw profile table")
        return y
    if set(table) != {"mean","atoms","codes","index","extra"}:
        raise ValueError("Expected a tone dictionary")
    return reconstruct_basis(table)


def choose(y, tolerance=2., rank=None, method="auto"):
    table = pack(y, tolerance, rank)
    if method == "basis":
        return table
    if rank is not None:
        raise ValueError("Explicit rank requires --method basis")
    target = quantize(y)
    candidates = [table, dict(profiles=target)]
    minimum = max(1, int(np.ceil(np.max(np.abs(target))/127)))
    for scale in (0, 1, 2, 2.5, 2.75, 3, 3.25):
        step = max(minimum, round(scale*tolerance*10000))
        q = np.rint(target/step).astype("i1")
        restored = q.astype(np.int64)*step
        if (np.max(np.abs(restored)) <= 10000000
                and np.max(rms((restored-target)/10000)) <= tolerance):
            candidates.append(dict(step=np.array([step], dtype="<i4"), profiles=q))
    return min(candidates, key=lambda x: len(archive(x)))


def pack(y, tolerance=2., rank=None):
    """Choose the smallest payload of the tested ranks including the cost of exceptions."""
    if not np.isfinite(tolerance) or not 0 <= tolerance <= 1000:
        raise ValueError("Use a nonnegative tolerance up to 1000 dB")
    target = quantize(y)
    center, V = basis(target.astype(float))
    mean = np.rint(center).astype("<i4")
    scores = (target-mean) @ V
    steps = np.maximum(1., np.abs(scores).max(0)/127)
    atoms = np.rint(steps[:,None]*V.T).astype("<i4")
    codes = np.rint(scores/steps).clip(-127,127).astype("i1")
    n, b = target.shape
    if rank is not None and not 1 <= rank <= b:
        raise ValueError("Rank outside profile dimension")
    best, cost = None, None
    work = np.broadcast_to(mean, (n,b)).astype(np.int64)
    for k in range(1, b+1):
        work += codes[:,k-1,None].astype(np.int64)*atoms[k-1]
        if rank is not None and k != rank:
            continue
        error = ((target-work)**2).sum(1)
        ix = np.flatnonzero(error > b*(10000*tolerance)**2).astype("<i4")
        size = mean.nbytes+atoms[:k].nbytes+n*k+len(ix)*(4+4*b)
        if cost is None or size < cost:
            cost = size
            best = dict(mean=mean, atoms=atoms[:k], codes=codes[:,:k], index=ix, extra=target[ix])
    if np.max(rms((reconstruct(best)-target)/10000)) > tolerance+1e-12:
        raise ArithmeticError("Decoded dictionary exceeds the requested tolerance")
    return best


def archive(table):
    out = BytesIO()
    np.savez_compressed(out, **table)
    return out.getvalue()


def read(data):
    with np.load(BytesIO(data), allow_pickle=False) as doc:
        return reconstruct(doc)/10000


def summary(y, table):
    target = quantize(y)
    data = archive(table)
    q = read(data)
    err = rms(q-target/10000)
    return dict(rows=len(y), bands=target.shape[1], method="basis" if "atoms" in table else ("scalar" if "step" in table else "raw"),
                rank=len(table.get("atoms", [])), step=int(table.get("step",[0])[0]),
                exceptions=len(table.get("index", [])), worst_db=round(float(err.max()), 6),
                median_db=round(float(np.median(err)), 6),
                raw_bytes=target.nbytes, payload_bytes=sum(t.nbytes for t in table.values()),
                raw_npz_bytes=len(archive(dict(profiles=target))), dictionary_npz_bytes=len(data))


def blend(curves, indices, weights):
    w = np.asarray(weights, float)
    if (not indices or len(indices) != len(w) or not np.isfinite(w).all() or np.any(w < 0)
            or not np.isclose(w.sum(), 1, atol=1e-10, rtol=0)
            or min(indices) < 0 or max(indices) >= len(curves)):
        raise ValueError("Supply zero-based indices and nonnegative weights summing to one")
    return w @ curves[indices]


def run(args):
    if args.action == "dictionary":
        with np.load(args.profiles, allow_pickle=False) as doc:
            key = "db"+str(args.bands)
            if key not in doc:
                raise ValueError(f"Missing profile array {key}")
            y = doc[key]
        table = choose(y, args.tolerance, args.rank, args.method)
        data = archive(table)
        print(summary(y, table))
    else:
        curves = read(args.dictionary.read_bytes())
        q = blend(curves, args.indices, args.weights)
        error, data = synthesize(q)
        print(f"Filter synthesis RMS {error:.6f} dB")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("xb") as file:
        file.write(data)
