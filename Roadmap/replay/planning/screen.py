"""One-IR fixed-formula development screen. No fitting or policy changes."""
import argparse
import json
from pathlib import Path

import numpy as np
from capture.audio import decode, profile
from capture.bounds import X, inverse
from capture.library_study import wav_bank
from capture.planner import rms
from capture.replay import cab, dataset, idx
from capture.resynthesis import anchor, match
from capture.scales import NINE, detail_model, models
from capture.transfer import GRID, TEN, predict
from capture.trials import SITES

FULL = (1 << len(GRID)) - 1
POLICIES = ("detail", "split", "quarter")

def mask(ids):
    return sum(1 << i for i in ids)

def slots(m):
    return tuple(i for i in range(len(GRID)) if m & (1 << i))

def drops(m):
    return [m ^ (1 << i) for i in slots(m)]

def predictions(ids, obs, ref):
    ans = models(GRID, ids, obs, ref)
    quarter = predict(X, ids, obs, ref, .25)[0]
    np.testing.assert_allclose(ans["quarter"], quarter, rtol=0, atol=1e-10)
    detail = detail_model(GRID, ids, obs, ref)
    result = [detail, ans["split"], quarter]
    for q in result:
        np.testing.assert_array_equal(q[list(ids)], obs)
    return np.array(result)

def screen(grids):
    # Scores are maxima over both resolutions, reference directions and hidden slots.
    # An empty collection of hidden slots has no score. The full grid is a baseline.
    scores = np.full((FULL+1,len(POLICIES),12), np.inf)
    connected = set()
    for m in range(FULL+1):
        ids = slots(m)
        if inverse(ids) is None:
            continue
        connected.add(m)
        scores[m] = 0.
        for grid in grids.values():
            for k, y in enumerate(grid):
                q = predictions(ids, y[list(ids)], grid[1-k])
                scores[m] = np.maximum(scores[m], rms(q-y))
    peaks = scores.max(axis=2)
    rows = []
    for n in range(13):
        all_masks = [m for m in range(FULL+1) if m.bit_count()==n]
        eligible = [m for m in all_masks if m in connected]
        resilient = [m for m in eligible if all(t in connected for t in drops(m))]
        passing = {key:[m for m in eligible if m!=FULL and peaks[m,j] <= 2.]
                   for j,key in enumerate(POLICIES)}
        survivors = {key:[m for m in resilient if all(peaks[t,j]<=2. for t in [m]+drops(m))]
                     for j,key in enumerate(POLICIES)}
        # Optimistic diagnostic. The same chosen formula per slot must cover both
        # resolutions and cabinets, but the choice has access to their errors.
        best = min(((float(scores[m].min(axis=0).max()),m) for m in eligible if m!=FULL),default=None)
        oracle = [m for m in resilient
                  if all(scores[t].min(axis=0).max()<=2. for t in [m]+drops(m))]
        rows.append(dict(takes=n, total=len(all_masks), connected=len(eligible),
                         connected_after_any_one_loss=len(resilient), passing_no_loss=passing,
                         passing_zero_or_one_loss=survivors, hindsight_per_slot_robust=oracle,
                         hindsight_per_slot_best_no_loss=None if best is None else
                         dict(mask=best[1],worst_db=round(best[0],6))))
    losses = []
    for j,key in enumerate(POLICIES):
        start = mask(TEN if key=="quarter" else NINE)
        cases = []
        for i,t in zip(slots(start),drops(start),strict=True):
            additions = [a for a in slots(FULL ^ t) if peaks[t | (1 << a),j] <= 2.]
            cases.append(dict(lost=i, connected=t in connected, worst_db=round(float(peaks[t,j]),6),
                              worst_slot=int(scores[t,j].argmax()), passing_single_additions=additions))
        losses.append(dict(model=key, mask=start, clean_db=round(float(peaks[start,j]),6), cases=cases))
    return dict(grid=GRID,cabinets=list(cab),layouts=rows,fixed=losses,
                full_grid_drop_by_slot={key:[round(float(peaks[t,j]),6) for t in drops(FULL)]
                                       for j,key in enumerate(POLICIES)})

def phase(grids, pack):
    # Read and check the archive for offline scoring. Never pass a withheld file to an estimator.
    wavs = wav_bank(pack)
    for bands, grid in grids.items():
        raw = np.array([[profile(44100,wavs[j],bands) for j in row] for row in idx])
        np.testing.assert_array_equal(grid,raw)
    cases = []
    for lost in (None, *NINE):
        ids = tuple(i for i in NINE if i != lost)
        rows = []
        for bands, grid in grids.items():
            for k, name in enumerate(cab):
                q = detail_model(GRID, ids,grid[k,list(ids)],grid[1-k])
                for i in slots(FULL ^ mask(ids)):
                    mic,pos = GRID[i]
                    track = {SITES[GRID[j][1]]:wavs[idx[k,j]] for j in ids if GRID[j][0]==mic}
                    base, _, _ = anchor(track,SITES[pos],44100)
                    _, wav = match(base,44100,q[i])
                    z = profile(*decode(wav),bands)
                    target = grid[k,i]
                    rows.append(dict(cabinet=name, bands=bands, slot=i,
                                     model_db=round(float(rms(q[i]-target)),6),
                                     phase_db=round(float(rms(z-target)),6)))
        cases.append(dict(lost=lost, max_model_db=max(r["model_db"] for r in rows),
                          max_phase_db=max(r["phase_db"] for r in rows), scores=rows))
    return cases

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack",type=Path,help="Also run the optional phase-template WAV check.")
    args=parser.parse_args()
    grids=dataset(None)[0]
    report=screen(grids)
    if args.pack:
        report["phase_detail"] = phase(grids,args.pack)
    print(json.dumps(report,indent=2,allow_nan=False))
