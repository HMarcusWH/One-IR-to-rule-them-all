"""Generate a virtual mono 24-bit / 44.1 kHz IR using saved profiles only. Requires NumPy."""
import argparse,json,io,wave
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
SR=44100;N=65536
edges=1000*2**((-15.5+np.arange(101)/4)/3)
freq=np.fft.rfftfreq(N,1/SR);ix=np.searchsorted(freq,edges)
freq_index=3*np.log2(np.maximum(freq,1)/1000)+15
def shape(h,step=4):
    a=ix[::step];p=abs(np.fft.rfft(h,n=N))**2
    v=10*np.log10(np.add.reduceat(p[:a[-1]],a[:-1])/np.diff(a))
    return v-v.mean()
def rms(x):return np.sqrt(np.mean(x*x))
def decode24(b):
    with wave.open(io.BytesIO(b),'rb') as f:
        assert (f.getsampwidth(),f.getnchannels(),f.getframerate())==(3,1,SR)
        v=np.frombuffer(f.readframes(f.getnframes()),dtype=np.uint8).reshape(-1,3).astype(np.int64)
    return ((v@np.array([1,256,65536])+8388608)%16777216-8388608)/8388608
def wav(h):
    x=np.rint(h*(.90*8388608/max(abs(h)))).astype('<i4')
    b=io.BytesIO()
    with wave.open(b,'wb') as f:
        f.setnchannels(1);f.setframerate(SR);f.setsampwidth(3)
        f.writeframes(x.view(np.uint8).reshape(-1,4)[:,:3].tobytes())
    return b.getvalue()
def synth(target,length=8192,steps=14):
    # Minimum-phase prototype via the real cepstrum. Truncation and rounding are checked after synthesis.
    if len(target) not in (25,100):raise ValueError('Expected 25 or 100 bands')
    centers=np.arange(25) if len(target)==25 else np.arange(100)/4-0.375
    target=target-target.mean()
    controls=target.copy()
    best=(np.inf,None)
    for it in range(steps):
        curve=np.interp(freq_index,centers,controls)
        curve-=np.maximum(0,(freq-9000)/(SR/2-9000))*50
        curve-=np.maximum(0,(27-freq)/27)*25
        ceps=np.fft.irfft(curve*(np.log(10)/20))
        ceps[1:N//2]*=2;ceps[N//2+1:]=0
        h=np.fft.irfft(np.exp(np.fft.rfft(ceps)))[:length].copy()
        h[-512:]*=(1+np.cos(np.linspace(0,np.pi,512)))/2
        w=wav(h)
        residual=target-shape(decode24(w),100//len(target))
        if rms(residual)<best[0]:best=(rms(residual),w)
        if best[0]<0.001:break
        controls+=np.clip(1.15*residual,-8,8)
    return best
def lookup(model,i):
    ws=model['recipes'][str(i)]
    return sum((q/model['den'])*np.asarray(model['anchors'][str(j)])/10000 for j,q in ws)
def knobs(arg):
    result=[]
    for part in arg.split(','):
        j,v=part.split(':')
        result.append((int(j),float(v)))
    if any(w<0 or not np.isfinite(w) for _,w in result) or not np.isclose(sum(w for _,w in result),1,atol=1e-10,rtol=0):
        raise ValueError('Weights must be nonnegative and total one')
    return result
def interpolate(grid,cab,mic,u):
    if not 0<=u<=1:raise ValueError('Position outside 0..1')
    three=np.array(grid[cab][mic])
    a=int(u>=.5)
    return three[a]*(1-(2*u-a))+three[a+1]*(2*u-a)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--out',required=True)
    a.add_argument('--limit',type=float,default=3.,help='palette in dB, see palette_counts.csv')
    g=a.add_mutually_exclusive_group(required=True)
    g.add_argument('--mix',help='reference IDs and weights, e.g. 33:0.6,167:0.4')
    g.add_argument('--cab',choices=['Marshall','Peavey'])
    a.add_argument('--mic',choices=['Beta58','E906','SM7B','X1A'],default='SM7B')
    a.add_argument('--position',type=float,default=.5,help='relative position on the measured track')
    args=a.parse_args()
    if args.mix:
        model=json.loads((root/'models'/f'tone_{round(100*args.limit):03d}.json').read_text())
        if args.limit!=model['limit_db']:raise ValueError('Unknown palette')
        y=sum(w*lookup(model,i)for i,w in knobs(args.mix))
    else:
        grid=json.loads((root/'models/grid.json').read_text())
        y=interpolate(grid,args.cab,args.mic,args.position)
    score,b=synth(y)
    with Path(args.out).open('xb') as f:f.write(b)
    print('Rendered vs requested modeled shape, 25-band RMS',round(score,6),'dB. The original waveform and phase are not preserved.')
