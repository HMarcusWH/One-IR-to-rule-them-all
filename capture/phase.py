"""Estimate a common inter-capture delay, align and interpolate in the time domain."""
import numpy as np
from .audio import decode, encode


def pad_pair(a, b):
    if a.shape[1] != b.shape[1]:
        raise ValueError("Channel counts differ. Use two mono or two stereo captures.")
    n = max(len(a), len(b))
    return tuple(np.pad(z, ((0, n - len(z)), (0, 0))) for z in (a, b))


def lag(a, b, limit):
    """A positive lag means B arrives later. Sum channel correlations before peak search."""
    from scipy.signal import correlate
    limit = min(int(limit), len(a)-1)
    if limit <= 0:
        return 0.
    c = sum(correlate(y, x, mode="full", method="fft") for x,y in zip(a.T, b.T))
    mid = len(a)-1
    v = np.abs(c[mid-limit:mid+limit+1])
    if not np.any(v):
        return 0.
    i = int(np.argmax(v))
    offset = 0.
    if 0 < i < len(v)-1:
        denom = 2*v[i] - v[i-1] - v[i+1]
        if denom > 0:
            offset = np.clip(.5*(v[i+1]-v[i-1])/denom, -.5, .5)
    return float(i - limit + offset)


def shift(x, delta):
    """Zero-extended fractional delay. Crop to the output window after the shift."""
    if not delta:
        return x.copy()
    guard = len(x) + int(np.ceil(abs(delta))) + 4
    n = 1 << (len(x)+2*guard-1).bit_length()
    a = np.pad(x, ((guard, n-len(x)-guard), (0, 0)))
    ramp = np.exp(-2j*np.pi*np.fft.rfftfreq(n)*delta)
    return np.fft.irfft(np.fft.rfft(a, axis=0)*ramp[:, None], n=n, axis=0)[guard:guard+len(x)]


def interpolate(a, b, weight, rate, max_lag_ms=5.0):
    """Shift each endpoint to the weighted arrival. Do not flip polarity or normalize."""
    if not 0 <= weight <= 1 or not np.isfinite(max_lag_ms) or max_lag_ms < 0:
        raise ValueError("Weight must be in [0,1] and delay limit finite and nonnegative")
    a, b = pad_pair(a, b)
    d = lag(a, b, round(rate * max_lag_ms / 1000))
    y = (1-weight)*shift(a, weight*d) + weight*shift(b, -(1-weight)*d)
    return y, d


def render(left, right, dest, weight, max_lag_ms, gain):
    if not np.isfinite(gain) or gain <= 0:
        raise ValueError("Gain must be positive and finite")
    sr, a = decode(left.read_bytes())
    sb, b = decode(right.read_bytes())
    if sr != sb:
        raise ValueError("Sample rates must match")
    y, d = interpolate(a, b, weight, sr, max_lag_ms)
    data = encode(sr, y * gain)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("xb") as f:
        f.write(data)
    print(f"Common delay B minus A {d:.5f} samples at {sr} Hz. Wrote {dest}.")
