"""Rebuild the proof inputs from the uploaded pack. Test positions using filename geometry only."""
import sys, csv, json, itertools
from collections import defaultdict
from pathlib import Path
import numpy as np
from audit.prepare import load
root=Path(__file__).parent.resolve()
N=65536
edges=1000*2.**((-15.5+np.arange(101)/4)/3)
ix=np.searchsorted(np.fft.rfftfreq(N,1/44100),edges)
def db(h,step=4):
    a=ix[::step];p=np.abs(np.fft.rfft(h.reshape(-1,2),n=N,axis=0)/2**23)**2
    v=10*np.log10(np.add.reduceat(p[:a[-1]].mean(axis=1),a[:-1])/np.diff(a))
    return v-v.mean()
def rms(v):return np.sqrt(np.mean(v**2))
def nrmse(x,y):return np.linalg.norm(x-y)/np.linalg.norm(y)
def write(name,data):
    with open(root/name,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=data[0].keys());w.writeheader();w.writerows(data)
def run(archive):
    X,meta=load(archive)
    gold=json.loads((root/'audit/gram.json').read_text())
    assert np.array_equal(X@X.T,np.array(gold,dtype=np.int64))
    T=np.array([db(x)for x in X])
    assert np.array_equal(np.rint(T*10000),np.array(json.loads((root/'audit/features.json').read_text())))
    assert all(row['wav_sha256']==src['wav_sha256'] for row,src in zip(meta,csv.DictReader((root/'inventory.csv').open(encoding='utf8'))))
    # Rank by modular elimination. A nonzero determinant mod 65537 proves full real rank.
    A=(X@X.T)%65537;det=1
    for i in range(len(X)):
        j=i+int(np.flatnonzero(A[i:,i])[0])
        if i!=j:A[[i,j]]=A[[j,i]];det=-det
        v=int(A[i,i]);det=det*v%65537
        A[i+1:,i:]=(A[i+1:,i:]-(A[i+1:,i]*pow(v,-1,65537)%65537)[:,None]*A[i,i:])%65537
    assert det==7187
    print('PCM, 25-band signatures and rank 368 agree with the measurement set.')
    groups=defaultdict(list)
    for r in meta:
        p=r['position_label'].split()
        groups[r['group'],r['mic'],p[0],tuple(p[4:])].append((r['id']-1,np.array(list(map(int,p[1:4])))))
    rows=[]
    for key,v in groups.items():
        for (i,u),(t,x),(j,y) in itertools.permutations(v,3):
            if i>=j or (y==u).all():continue
            w=((x-u)@(y-u))/((y-u)@(y-u))
            if not (0<w<1 and np.all(np.cross(x-u,y-u)==0)):continue
            z=(1-w)*X[i]+w*X[j]
            shape=(1-w)*T[i]+w*T[j]
            nearest=i if w<=.5 else j
            # This fit uses the answer and is an optimistic bound, not a prediction.
            delta=X[j]-X[i]
            q=np.clip(((X[t]-X[i])@delta)/(delta@delta),0,1)
            rows.append(dict(group=key[0],mic=key[1],start=i+1,held_out=t+1,end=j+1,weight_end=w,
              nearest_id=nearest+1,nearest_wave=nrmse(X[nearest],X[t]),predicted_wave=nrmse(z,X[t]),
              oracle_wave=nrmse(X[i]+q*delta,X[t]),nearest_db=rms(T[nearest]-T[t]),linear_wave_db=rms(db(z)-T[t]),
              predicted_tone_db=rms(shape-T[t]),mean_of_endpoint_db_errors=(rms(T[i]-T[t])+rms(T[j]-T[t]))/2,
              oracle_tone_db=rms(T[i]+np.clip(((T[t]-T[i])@(T[j]-T[i]))/sum((T[j]-T[i])**2),0,1)*(T[j]-T[i])-T[t])))
    assert len(rows)==10
    write('position_tests.csv',rows)
    for k in list(rows[0])[7:]:print(k,np.round(np.median([r[k]for r in rows]),5))
if __name__=='__main__':run(sys.argv[1])
