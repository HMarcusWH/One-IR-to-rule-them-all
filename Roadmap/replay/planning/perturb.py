"""Finite conditional sensitivity for the fixed nine-take detail model, before phase or PCM."""
from fractions import Fraction as F
import json
from math import sqrt
import numpy as np
from capture.bounds import X, inverse
from capture.replay import cab, dataset
from capture.scales import detail_model, NINE, weights
from capture.transfer import GRID
from capture.planner import rms

def exact_layers(j):
    d,V,_ = inverse(NINE)
    w = [F(int(a),int(d)) for a in X[j] @ V @ X[list(NINE)].T]
    count = sum(GRID[j][0]==GRID[i][0] for i in NINE)
    b = [F(int(GRID[j][0]==GRID[i][0]),count) for i in NINE]
    A,B = weights(GRID,NINE)
    np.testing.assert_allclose(np.array([w,b],float),np.array([A[j],B[j]]),rtol=0,atol=1e-12)
    out = []
    for a,alpha,g in [(F(9,10),F(3,5),F(1)),(F(7,10),F(1,5),F(1)),(F(7,10),F(1,5),F(3,4))]:
        l = [a*x+(1-a)*y for x,y in zip(w,b,strict=True)]
        v = sum(x*x for x in l)
        # Observed and reference errors share one Euclidean radius. j is missing.
        scale = g*g*(v+alpha*alpha*(1+v))
        out.append((scale,l,alpha,g))
    return out

def attain(j, n, layer, coefficients):
    value, l, alpha, gain = coefficients
    # Zero-mean directions in the three mutually orthogonal band subspaces.
    p = np.zeros(n)
    width = n//(25*2**layer)
    p[:width] = 1.
    p[width:2*width] = -1.
    y = np.outer(np.array(l,float),p)
    r = np.zeros((12,n))
    r[j] = float(alpha)*p
    r[list(NINE)] = -float(alpha)*y
    v = detail_model(GRID,NINE,y,r)[j]
    observed = np.sum(v*v)/(np.sum(y*y)+np.sum(r*r))
    np.testing.assert_allclose(observed,float(value),atol=1e-12,rtol=0)

def replay():
    results = []
    for j in sorted(set(range(12))-set(NINE)):
        for n,grids in dataset(None)[0].items():
            coeff = exact_layers(j)[:1 if n==25 else 3]
            for k,c in enumerate(coeff):
                attain(j,n,k,c)
            amp = sqrt(float(max(v[0] for v in coeff)))
            scores = []
            for k, y in enumerate(grids):
                fitted = detail_model(GRID,NINE,y[list(NINE)],grids[1-k])
                scores.append(float(rms(fitted[j]-y[j])))
            results.append(dict(slot=j,bands=n,squared_joint_gains=[str(x[0]) for x in coeff],
                                peak_gain=round(amp,8),worst_clean_db=round(max(scores),8),
                                sufficient_radius_db=round((2-max(scores))/amp,8)))
    return results

if __name__=="__main__":
    print(json.dumps(replay(),indent=2))
