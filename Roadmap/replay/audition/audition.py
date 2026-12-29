"""Exploratory listening-choice simulation, using known spectra as proxy preferences."""
import json
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from scipy.spatial.distance import cdist
from capture.audio import profile
from capture.library_study import wav_bank, families

def select(D, comparison):
    # All rows of D are in the allowed library. Retain the winner of each pair.
    n=len(D)
    current=int(D.mean(axis=0).argmin())
    options=list(range(n))
    options.remove(current)
    weights=np.ones(n)/n
    choices=[current]
    for _ in range(8):
        predicted_gap=D[:,current,None]-D[:,options]
        # Score a challenger by its expected reduction in distance, given earlier answers.
        q=int(np.argmax(weights @ np.maximum(predicted_gap,0.)))
        new=options.pop(q)
        choices.append(new)
        vote=comparison(current,new)
        weights *= np.where((predicted_gap[:,q]>0)==vote,.9,.1)
        weights /= weights.sum()
        if vote:
            current=new
    assert len(set(choices))==9 and current in choices
    return current,choices

def fixed(D):
    # Greedy representative set chosen on the same permitted library.
    nearest=np.full(len(D),np.inf)
    picks=[]
    for _ in range(9):
        cost=np.minimum(nearest[:,None],D).mean(axis=0)
        cost[picks]=np.inf
        pick=int(np.argmin(cost))
        picks.append(pick)
        nearest=np.minimum(nearest,D[:,pick])
    return picks

def run(pack):
    wavs=wav_bank(pack)
    M=np.stack([profile(44100,wavs[j],100) for j in range(1,369)])
    G=families()
    assert len(set(G))==31
    results=[]
    for name in sorted(set(G)):
        allowed=np.flatnonzero(G!=name)
        D=cdist(M[allowed],M[allowed])/10
        picks=fixed(D)
        for t in np.flatnonzero(G==name):
            e=cdist(M[[t]],M[allowed])[0]/10
            win,ids=select(D,lambda i,j:bool(e[j]<e[i]))
            assert e[win]==min(e[ids])
            assert t not in allowed and not np.any(G[allowed]==G[t])
            results.append(dict(id=int(t+1),family=name,adaptive=float(e[win]),fixed=float(min(e[picks])),
                                best_available=float(min(e)),choices=(allowed[ids]+1).tolist(),
                                selected=int(allowed[win]+1)))
    assert len(results)==len(M)
    for k in ('adaptive','fixed','best_available'):
        a=np.array([r[k] for r in results])
        print(k,'median,mean,p90,max',np.median(a),np.mean(a),np.percentile(a,90),a.max())
    print('wins/ties/losses vs fixed',np.unique([np.sign(r['adaptive']-r['fixed']) for r in results],return_counts=True))
    print('within 0.5 of achievable',sum(r['adaptive']<=r['best_available']+.5 for r in results),sum(r['fixed']<=r['best_available']+.5 for r in results))
    print('median excess',np.median([r['adaptive']-r['best_available'] for r in results]),np.median([r['fixed']-r['best_available'] for r in results]))
    errs=[]
    for x in wavs.values():
        mono=resample_poly(x[:,0],160,147)
        mono=np.rint(mono*(30000/np.max(np.abs(mono))))[:,None]/32768
        errs.append(np.linalg.norm(profile(48000,mono,100)-profile(48000,mono[:2048],100))/10)
    print('generic 2048 hard cut vs full mono PCM16 48 kHz median, p90, max, >2',np.median(errs),np.percentile(errs,90),max(errs),sum(z>2 for z in errs))
    return dict(rows=results,shortening_db=errs)
if __name__=='__main__':
    import sys
    p=Path(sys.argv[1])
    summary=run(p)
    if len(sys.argv)>2:
        with Path(sys.argv[2]).open('x') as out:
            json.dump(summary,out,indent=2)
