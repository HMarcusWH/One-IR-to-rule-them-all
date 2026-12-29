"""Exhaustive shared layouts, 4x3 repeated-label subgrids. Inputs in 0.0001 dB."""
import numpy as np
from pathlib import Path
from fractions import Fraction as F
import csv,json,itertools
root=Path(__file__).parent.resolve()
mic=['Beta58','E906','SM7B','X1A']
cab=['Marshall','Peavey']
idx=np.array([[331,334,332,335,337,336,338,340,339,341,343,342],
              [344,347,345,348,350,349,351,353,352,354,356,355]])
T=np.array(json.loads((root/'audit/features.json').read_text()),dtype=np.int64)
A=np.array([[int(k==j) for k in range(4)]+[int(w==b)for w in (1,2)] for j in range(4)for b in range(3)],dtype=np.int64)
X=T[idx-1]
def connected(keep):
    edges=[{i//3,4+i%3} for i in keep]
    seen={0}
    for _ in range(7):
        for e in edges:
            if e&seen:seen.update(e)
    return len(seen)==7
def evalset(keep,X=X):
    M=A[list(keep)];H=M.T@M
    den=int(round(np.linalg.det(H)))
    V=np.rint(np.linalg.inv(H)*den).astype(np.int64)
    assert den>0 and np.array_equal(V@H,den*np.eye(6,dtype=np.int64))
    W=A@V@M.T
    assert np.array_equal(W@M,A*den)
    Y=W@X[:,keep]
    Y[:,keep]=X[:,keep]*den
    D=Y-X*den
    assert int(np.max(abs(D)))**2*X.shape[-1] < 2**63
    err=(D**2).sum(2)
    return [F(int(z),den**2) for z in err.max(1)],err**.5/((10000*X.shape[-1]**.5)*den),Y/den/10000,H,V,M,den
def save(f,rows):
    with (root/f).open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def run():
    report=[];grids=[];cases=[]
    for n in range(6,13):
        scores={}
        for keep in itertools.combinations(range(12),n):
            if connected(keep):
                scores[keep]=evalset(keep)[0]
        mm=min(scores,key=lambda k:max(scores[k]))
        pick=[min(scores,key=lambda k:scores[k][b]) for b in [0,1]]
        fmt=lambda v:float(v)**.5/50000
        report.append(dict(captures_per_cab=n,connected_designs=len(scores),best_shared_worst_db=fmt(max(scores[mm])),
            shared_positions=' '.join(map(str,mm)),Marshall_chosen_Peavey_error=fmt(scores[pick[0]][1]),
            Peavey_chosen_Marshall_error=fmt(scores[pick[1]][0])))
        print(report[-1])
        if n==7:
            for tag,keep in [('joint',mm),('Marshall',pick[0]),('Peavey',pick[1])]:
                _,err,Y,H,V,M,den=evalset(keep)
                grid={name:{mi:Y[b,3*j:3*j+3].tolist() for j,mi in enumerate(mic)} for b,name in enumerate(cab)}
                for b,name in enumerate(cab):
                    for j in range(12):
                        grids.append(dict(selection=tag,cab=name,mic=mic[j//3],position=(j%3)/2,id=idx[b,j],
                                        measured=int(j in keep),error_db=err[b,j]))
                if tag=='joint':
                    (root/'models/grid.json').write_text(json.dumps(grid))
                    for b,name in enumerate(cab):
                        for c in range(25):
                            y=X[b,list(keep),c]
                            g=M.T@y
                            pts=[str(F(int(x),den)) for x in V@g]
                            cases.append(dict(h=H.tolist(),g=g.tolist(),x=pts))
    assert sum(r['connected_designs'] for r in report)==1795
    save('designs.csv',report);save('grid_errors.csv',grids)
    (root/'audit/fits.json').write_text(json.dumps(cases))
if __name__=='__main__':run()
