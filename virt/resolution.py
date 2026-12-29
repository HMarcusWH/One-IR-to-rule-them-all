"""Repeat the full capture design search after measuring the same span in narrower bands."""
import sys
import math
from design import root, X, idx, connected, evalset, itertools, json, np, save
from measure import db, load

def run(zfile=None):
    fine=np.array(json.loads((root/'audit/grid100.json').read_text()),dtype=np.int64)
    assert fine.shape==(2,12,100)
    if zfile:
        B,_=load(zfile)
        check=np.rint([[db(B[j-1],1)*1e4 for j in c] for c in idx]).astype(np.int64)
        assert np.array_equal(fine,check)
    report=[]
    for T in (X,fine):
        bands=T.shape[-1]
        lim2=bands*20000**2
        for n in range(6,13):
            scores={}
            for keep in itertools.combinations(range(12),n):
                if connected(keep):
                    scores[keep]=max(evalset(keep,T)[0])
            pick=min(scores,key=scores.get)
            show=lambda k:math.sqrt(float(scores[k]/bands))/10000
            passing=sum(s<=lim2 for s in scores.values())
            report.append(dict(bands=bands,recordings=n,connected=len(scores),shared_passing_2dB=passing,
                   best_worst_db=show(pick),slots=' '.join(map(str,pick)),
                   proposed_seven_db=show((0,2,3,7,8,9,10)) if n==7 else ''))
            print(bands,n,passing,round(show(pick),5),pick)
        assert min(r['recordings'] for r in report if r['bands']==bands and r['shared_passing_2dB'])=={25:7,100:11}[bands]
    save('resolution.csv',report)
if __name__=='__main__':run(*sys.argv[1:])
