"""Preserve a measured phase template while fitting the predicted magnitude."""
import numpy as np

from .audio import decode, encode, profile
from .phase import interpolate, lag, pad_pair
from .planner import rms


def anchor(track, position, rate):
    """Align bracketing captures, or use the nearest endpoint for extrapolation."""
    if not track or not np.isfinite(position):
        raise ValueError("A same-mic phase anchor is required")
    lo = max((x for x in track if x <= position), default=min(track))
    hi = min((x for x in track if x >= position), default=max(track))
    if lo == hi:
        return track[lo], [lo], 0.
    y, delay = interpolate(track[lo], track[hi], (position-lo)/(hi-lo), rate)
    if not np.any(y):
        raise ValueError("Phase anchors cancelled")
    return y, [lo, hi], delay


def match(x, rate, target, iterations=16, causal=True):
    """Use one correction for both channels. Remeasure after cropping and PCM."""
    target = np.asarray(target, float)
    if target.shape not in ((25,), (100,)) or not np.isfinite(target).all() or iterations < 1:
        raise ValueError("Expected a finite tone curve and positive iteration count")
    bands = len(target)
    target = target-target.mean()
    # Leave room for causal filter decay or both tails of the zero-phase control.
    n = 1 << (max(65536, 3*len(x), rate)-1).bit_length()
    f = np.fft.rfftfreq(n, 1/rate)
    ticks = (3*np.log2(np.maximum(1., f)/1000)+15.5)*(bands/25)-.5
    scale = np.zeros(bands)
    spectrum = np.fft.rfft(x, n=n, axis=0)
    best = None
    for _ in range(iterations):
        gain = 10**(np.interp(ticks, np.arange(bands), scale)/20)
        length = len(x)
        if causal:
            cep = np.fft.irfft(np.log(gain), n=n)
            cep[1:n//2] *= 2
            cep[n//2+1:] = 0
            gain = np.exp(np.fft.rfft(cep))
            length = min(n, len(x)+16384)
        y = np.fft.irfft(spectrum*gain[:,None], n=n, axis=0)[:length]
        # Keep the template energy unless doing so would overload a channel.
        if not np.any(y):
            raise ValueError("Silent phase template")
        y *= min(np.linalg.norm(x)/np.linalg.norm(y), .98/np.abs(y).max())
        data = encode(rate, y)
        residual = target-profile(*decode(data), bands)
        error = float(rms(residual))
        if best is None or error < best[0]:
            best = error, data
        if error < .005:
            break
        scale = np.clip(scale+np.clip(1.15*residual, -8, 8), -36, 36)
    return best


def metrics(x, actual, rate):
    x, actual = pad_pair(x, actual)
    return dict(relative_wave=float(np.linalg.norm(x-actual)/np.linalg.norm(actual)),
                abs_lag_samples=abs(lag(x,actual,round(rate*.005))),
                **{f"db{b}": float(rms(profile(rate,x,b)-profile(rate,actual,b))) for b in (25,100)})
