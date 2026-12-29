"""Read the supplied ZIP without expanding paths. Decode 24-bit PCM for the independent source-data check."""
import csv, io, json, os, re, sys, wave, zipfile, hashlib
from pathlib import Path
import numpy as np
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'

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
