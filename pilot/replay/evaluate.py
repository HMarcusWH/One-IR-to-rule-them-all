"""Independent PCM check, diagnostic spectral comparison and export. The tone grid is numerical, not RE2."""
import sys,json,math,io,wave
from fractions import Fraction as F
import numpy as np
from prepare import DATA,ROOT,decode,load,csvout,digest
NFFT=65536
NB=25
CENTERS=1000*2.**(np.arange(-15,10)/3)
EDGES=1000*2.**((-15.5+np.arange(NB*4+1)/4)/3)
ix=np.searchsorted(np.fft.rfftfreq(NFFT,1/44100),EDGES)
def shape(p):
    db=10*np.log10(p)
    return db-db.mean(axis=-1,keepdims=True)
def freq(x):
    return np.fft.rfft(x.reshape(-1,2),n=NFFT,axis=0)[ix[0]:ix[-1]]/2**23
def bands(h,step):
    borders=ix[::step]-ix[0]
    return np.add.reduceat((abs(h)**2).mean(axis=1),borders[:-1])/np.diff(borders)
def spectra(x):
    h=freq(x)
    return shape(bands(h,4)),shape(bands(h,1))
def err(A,B):return np.sqrt(np.mean((A-B)**2,axis=-1))
def band_gram(X):
    # Real symmetric cross terms integrate the complex response of simultaneous signals.
    H=np.array([freq(x) for x in X])
    cross=[]
    for lo,hi in zip(ix[:-1:4],ix[4::4]):
        Z=H[:,lo-ix[0]:hi-ix[0]].reshape(len(X),-1)
        R=np.ascontiguousarray(Z.view(np.float64))
        cross.append(R@R.T/Z.shape[1])
    return np.stack(cross,axis=-1)
def grid(X,T):
    # Closest coarse spectrum, 5% grid over all distinct pairs not involving target.
    n=len(X)
    dist=err(T[:,None],T[None,:]); np.fill_diagonal(dist,np.inf)
    single=dist.argmin(axis=1)
    eq=np.zeros((n,3),int)
    pair=np.array([[k,k,0] for k in single])
    best=dist.min(axis=1)**2*NB
    beq=np.full(n,np.inf)
    G=band_gram(X)
    i,j=np.triu_indices(n,1)
    T2=(T*T).sum(axis=1)
    ii=np.arange(n)
    assert np.max(abs(shape(G[ii,ii])-T))<1e-8
    for start in range(0,len(i),4096):
        a,b=i[start:start+4096],j[start:start+4096]
        rows=np.arange(len(a))
        A,B,C=G[a,a],G[b,b],2*G[a,b]
        for k in range(1,20):
            y=shape((20-k)**2*A+k**2*B+(20-k)*k*C)
            cost=y@T.T
            cost*=-2;cost+=T2;cost+=(y*y).sum(axis=1,keepdims=True)
            cost[rows,a]=cost[rows,b]=np.inf
            sel=cost.argmin(axis=0)
            val=cost[sel,ii]
            mask=val<best
            best[mask]=val[mask]
            pair[mask]=np.column_stack((a[sel[mask]],b[sel[mask]],np.full(mask.sum(),k)))
            if k==10:
                m=val<beq;beq[m]=val[m]
                eq[m]=np.column_stack((a[sel[m]],b[sel[m]],np.full(m.sum(),10)))
    return single,eq,pair,np.sqrt(best/NB)
def mix(X,i,j,w):
    return X[i]*(1-float(w))+X[j]*float(w)
def export(X,i,j,w,filename):
    # Exact nearest 24-bit sample, halfway ties towards +infinity.
    p,q=w.numerator,w.denominator
    samples=(X[i].astype(object)*(q-p)+X[j].astype(object)*p)
    pcm=np.asarray((samples*2+q)//(2*q),dtype=np.int64)
    assert np.max(pcm)<2**23 and np.min(pcm)>=-2**23
    raw=pcm.astype('<i4').view(np.uint8).reshape(-1,4)[:,:3].tobytes()
    out=io.BytesIO()
    with wave.open(out,'wb') as f:
        f.setnchannels(2);f.setsampwidth(3);f.setframerate(44100);f.writeframes(raw)
    path=ROOT/'IRs'/filename;path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(out.getvalue()); b=path.read_bytes()
    actual=decode(b).ravel()
    assert np.array_equal(actual,pcm)
    assert np.max(np.abs(actual-mix(X,i,j,w)))<=0.50000001
    return actual,digest(b)
def nrmse(y,x):
    return float(np.linalg.norm(y.astype(float)-x)/np.linalg.norm(x))
def median(y):return float(np.median(y))
def evaluate(zfile):
    X,meta=load(zfile)
    cert=json.loads((DATA/'certificates.json').read_text())
    props=json.loads((DATA/'proposals.json').read_text())
    # Independent check that the source WAVs reproduce the entire proof problem.
    G=X@X.T
    assert np.array_equal(G,np.array(json.loads((DATA/'gram.json').read_text()),dtype=np.int64))
    assert len(X)==len(cert)
    T,U=map(np.stack,zip(*(spectra(x) for x in X)))
    ts,te,tp,tbest=grid(X,T)
    rows=[]; plot=[]; exports=[]
    for t,(r,x) in enumerate(zip(cert,X)):
        assert r['target']==t+1 and r['checked']==67161
        energy=int(x@x);assert energy==int(r['energy'])
        a,b=[i-1 for i in r['pair']]
        c,d=[i-1 for i in r['equal']]
        s=r['single']-1
        w=F(r['weightB'])
        assert t not in [a,b,c,d,s] and 0<=w<=1
        my=mix(X,a,b,w);eq=mix(X,c,d,F(1,2));base=X[s]
        # Verify exact objective also in PCM coordinates, independently of the Gram search.
        u=X[a]-x;v=X[b]-X[a]
        assert F(int(u@u))+2*w*int(u@v)+w*w*int(v@v)==F(r['pairSSE'])
        assert int((base-x)@(base-x))==F(r['singleSSE'])
        dd=X[c]+X[d]-2*x;assert F(int(dd@dd),4)==F(r['equalSSE'])
        e1,ee,ep=[math.sqrt(F(r[k+'SSE'])/energy) for k in ('single','equal','pair')]
        h=r['hull'];hl,hu=[math.sqrt(F(h[k+'SSE'])/energy) for k in ('lower','upper')]
        assert 0<hl<=hu<=ep+1e-10
        weights=props['rows'][t]
        many=sum(X[i-1]*(q/props['den']) for i,q in weights)
        assert abs(nrmse(many,x)-hu)<1e-12
        i,j,k=map(int,tp[t]);l,m,_=map(int,te[t])
        assert t not in [ts[t],i,j,l,m]
        path1=f'Wave/{t+1:03d}_A{a+1:03d}_B{b+1:03d}.wav'
        path2=f'Tone/{t+1:03d}_A{i+1:03d}_B{j+1:03d}.wav'
        wave_pcm,whash=export(X,a,b,w,path1)
        tone_pcm,thash=export(X,i,j,F(k,20),path2)
        exports.extend([dict(id=t+1,mode='Wave',file=path1,sha256=whash),dict(id=t+1,mode='Tone',file=path2,sha256=thash)])
        o=dict(id=t+1,target=meta[t]['filename'],group=meta[t]['group'],single=s+1,equal_A=c+1,equal_B=d+1,
               wave_A=a+1,wave_B=b+1,wave_B_exact=str(w),wave_A_pct=100*float(1-w),wave_B_pct=100*float(w),
               wave_file=path1,single_nrmse=e1,equal_nrmse=ee,wave_nrmse=ep,minus_single_pct=100*(1-ep/e1),
               minus_equal_pct=100*(1-ep/ee),hull_lower_nrmse=hl,hull_upper_nrmse=hu,hull_ingredients=len(weights),
               wave_export_nrmse=nrmse(wave_pcm,x),tone_single=int(ts[t]+1),tone_equal_A=l+1,tone_equal_B=m+1,
               tone_A=i+1,tone_B=j+1,tone_A_pct=100-5*k,tone_B_pct=5*k,tone_file=path2,tone_export_nrmse=nrmse(tone_pcm,x))
        curves=dict(target=T[t])
        for key,y in [('single',base),('equal',eq),('wave',my),('hull',many),('tone_single',X[ts[t]]),
                      ('tone_equal',mix(X,l,m,F(1,2))),('tone',mix(X,i,j,F(k,20))),('wave_export',wave_pcm),
                      ('tone_export',tone_pcm)]:
            coarse,fine=spectra(y)
            o[key+'_db25']=float(err(coarse,T[t]))
            o[key+'_db100']=float(err(fine,U[t]))
            curves[key]=coarse
        assert abs(o['tone_db25']-tbest[t])<1e-7
        rows.append(o)
        for ii,hz in enumerate(CENTERS):plot.append(dict(id=t+1,center_hz=hz,**{k:y[ii] for k,y in curves.items()}))
    csvout('matches.csv',rows)
    csvout('spectra_db.csv',plot)
    csvout('exports.csv',exports)
    print('Checked all exports against exact PCM rounding.')
    for k in ('single_nrmse','equal_nrmse','wave_nrmse','hull_upper_nrmse','minus_single_pct','minus_equal_pct','single_db25','wave_db25','tone_single_db25','tone_equal_db25','tone_db25','tone_single_db100','tone_db100'):
        print(k,median([r[k] for r in rows]))
if __name__=='__main__':evaluate(sys.argv[1])
