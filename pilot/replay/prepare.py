"""Read the supplied ZIP without expanding paths. Generate the exact Gram table and hull candidates."""
import csv, io, json, os, re, sys, wave, zipfile, hashlib
from pathlib import Path
import numpy as np
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
DATA.mkdir(exist_ok=True)
SHA='8c674f057d0b25db90bb71682a90366ef5947c851d36472810c2c65980e4486a'
DEN=10**14
def digest(b):return hashlib.sha256(b).hexdigest()
def decode(b):
    with wave.open(io.BytesIO(b),'rb') as f:
        n=f.getnframes(); ch=f.getnchannels()
        assert f.getframerate()==44100 and f.getsampwidth()==3 and ch in (1,2)
        p=np.frombuffer(f.readframes(n),dtype=np.uint8).reshape(n,ch,3).astype(np.int64)
        return (p@np.array([1,256,65536]) + 8388608)%16777216 - 8388608

def load(zfile):
    assert digest(Path(zfile).read_bytes())==SHA, 'This replay is specific to the original ZIP.'
    mics=r' (B5 Left|B5 Right|BD300|D11L HL|D6|Gemini 5|NT1-A|SE4400a|SM57|X1A|Beta 58|Seiren Pro L|Seiren Pro R|Beta91A|MT184S|MT84|E906|SM7B) '
    meta=[]; X=[]
    with zipfile.ZipFile(zfile) as z:
        for i,p in enumerate(z.namelist(),1):
            b=z.read(p); name=Path(p).name
            family,mic,loc=re.split(mics,name[:-4])
            a=decode(b); n,ch=a.shape
            corr=float(np.corrcoef(a.T)[0,1]) if ch==2 else ''
            twin=bool(np.all(a[:,0]==a[:,-1])) if ch==2 else ''
            x=np.zeros((6302,2),np.int64); x[:n]=a
            X.append(x.ravel())
            meta.append(dict(id=i,filename=name,group=family,mic=mic,position_label=loc,
                frames=n,channels=ch,rate_hz=44100,bits=24,lr_correlation=corr,identical_channels=twin,
                peak_pcm=int(abs(a).max()),wav_sha256=digest(b),analysis_pcm_sha256=digest(x.astype('<i8').tobytes())))
    assert len(X)==368 and len({m['analysis_pcm_sha256'] for m in meta})==368
    X=np.stack(X)
    assert X.shape[1]*(2**23)**2 < 2**63
    return X,meta
def csvout(file,rows):
    with (DATA/file).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def propose(t,g):
    # Active-set projection on the simplex. Only the subsequently checked bound is used as evidence.
    b=g[:,t]; v=g.diagonal()-2*b; v[t]=np.inf
    ids=[int(np.argmin(v))]; a=np.ones(1)
    for it in range(500):
        u=g[:,ids]@a-b; u[t]=np.inf
        if min(u)>=a@u[ids]-1e-13:
            vals=np.rint(a*DEN).astype(np.int64)
            vals[vals.argmax()]+=DEN-vals.sum()
            assert min(vals)>0 and t not in ids
            return [[k+1,int(h)] for k,h in sorted(zip(ids,vals))]
        k=int(np.argmin(u))
        assert k not in ids
        ids.append(k); a=np.r_[a,0.]
        while True:
            M=np.ones((len(ids)+1,len(ids)+1)); M[-1,-1]=0; M[:-1,:-1]=g[np.ix_(ids,ids)]
            w=np.linalg.solve(M,np.r_[b[ids],1.])[:-1]
            if np.min(w)>0:a=w;break
            ix=np.flatnonzero(w<=0)
            j=ix[np.argmin(a[ix]/(a[ix]-w[ix]))]
            a+=a[j]/(a[j]-w[j])*(w-a);a=np.delete(a,j);ids.pop(j)
    raise RuntimeError(t)
if __name__=='__main__':
    X,m=load(sys.argv[1]); csvout('inventory.csv',m)
    G=X@X.T
    assert np.all(G==G.T)
    with (DATA/'gram.json').open('w') as f:json.dump(G.astype(str).tolist(),f,separators=(',',':'))
    g=G/G.max()
    with (DATA/'proposals.json').open('w') as f:
        json.dump({'den':DEN,'rows':[propose(t,g) for t in range(len(G))]},f,separators=(',',':'))
    print('Decoded',len(X),'distinct IRs.',Counter((r['channels'],r['frames']) for r in m))
