"""One mistaken vote per search, with all eight possible mistake positions."""
import sys
import json
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from capture.library_study import wav_bank, families
from capture.audio import profile
from audition import select, fixed

def noisy(e,lapse):
    calls=iter(range(8))
    def choice(i,j):
        return bool(e[j]<e[i])!=(next(calls)==lapse)
    return choice

def run(pack):
    wavs=wav_bank(pack)
    M=np.stack([profile(44100,wavs[j],100) for j in range(1,369)])
    G=families()
    results=[]
    for name in sorted(set(G)):
        allowed=np.flatnonzero(G!=name)
        D=cdist(M[allowed],M[allowed])/10
        picks=fixed(D)
        for t in np.flatnonzero(G==name):
            e=cdist(M[[t]],M[allowed])[0]/10
            for lapse in range(8):
                win,ids=select(D,noisy(e,lapse))
                compare=noisy(e,lapse)
                f=picks[0]
                for challenger in picks[1:]:
                    if compare(f,challenger):
                        f=challenger
                results.append(dict(id=int(t+1),mistake_at=lapse+1,adaptive=float(e[win]),fixed=float(e[f]),
                                    best_available=float(min(e)),best_auditioned=float(min(e[ids]))))
    assert len(results)==2944
    for i in [0,*range(1,9)]:
        rows=[r for r in results if i==0 or r['mistake_at']==i]
        x=np.array([[r[k] for k in ['adaptive','fixed','best_available','best_auditioned']]for r in rows])
        print(i, 'median', np.median(x,axis=0).round(3),'within .5', (x<=x[:,2:3]+.50).sum(0),'of',len(x))
    return results

if __name__=='__main__':
    rows=run(Path(sys.argv[1]))
    if len(sys.argv)>2:
        with Path(sys.argv[2]).open('x') as out:
            json.dump(rows,out,indent=2)
