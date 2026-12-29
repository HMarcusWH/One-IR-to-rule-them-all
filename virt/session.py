"""Apply a fixed capture plan to a new cabinet. Only preselected inputs enter the fit."""
import argparse, csv, json, wave
from pathlib import Path
import numpy as np
from audit.prepare import decode
from measure import db
from generate import interpolate, synth, shape, decode24, rms

MICS=['Beta58','E906','SM7B','X1A']
SLOTS=[(m,p) for m in MICS for p in (0,50,100)]
KEEP={7:[0,2,3,7,8,9,10],11:list(range(1,12))}
A=np.asarray([[int(m==k) for k in MICS]+[int(p==50),int(p==100)] for m,p in SLOTS])
def stem(m,p):return f'{m}_{p:03d}'
def extract(path):
    with wave.open(str(path),'rb') as f:
        if f.getframerate()!=44100 or f.getsampwidth()!=3 or f.getnchannels() not in (1,2) or not 1<=f.getnframes()<=65536:
            raise ValueError(f'{path} must be a 24-bit PCM WAV at 44100 Hz with 1 or 2 channels, up to 65536 frames.')
    a=decode(path.read_bytes())
    if a.shape[1]==1:a=np.repeat(a,2,axis=1)
    if not np.any(a):raise ValueError(f'Silent input: {path}')
    out=[db(a,4),db(a,1)]
    if not all(np.isfinite(v).all() for v in out):raise ValueError(f'Zero power in one or more bands: {path}')
    return out

def run(inputs,out,plan=7):
    keep=KEEP[plan]
    src=lambda m,p: inputs/(stem(m,p)+'.wav')
    missing=[src(*SLOTS[i]).name for i in keep if not src(*SLOTS[i]).is_file()]
    if missing:raise ValueError('Missing capture files: '+', '.join(missing))
    captured={SLOTS[i]:extract(src(*SLOTS[i])) for i in keep}
    # Derive profiles before looking at any withheld responses.
    curves=[]
    for j in (0,1):
        T=np.rint(np.array([captured[SLOTS[i]][j] for i in keep])*1e4)/1e4
        Y=A@np.linalg.lstsq(A[keep],T,rcond=None)[0]
        Y[keep]=T
        curves.append({'session':{m:Y[3*i:3*i+3].tolist() for i,m in enumerate(MICS)}})
    out.mkdir(parents=True,exist_ok=False)
    (out/'profiles.json').write_text(json.dumps(curves,indent=2))
    rows=[]
    for m in MICS:
        for p in range(0,101,5):
            y,u=[interpolate(c,'session',m,p/100) for c in curves]
            delta,b=synth(y) if plan==7 else synth(u,length=16384,steps=24)
            name=stem(m,p)+'.wav'
            (out/name).write_bytes(b)
            r=dict(file=name,role='unmeasured',model25_db='',model100_db='',export25_db='',export100_db='',synthesis_bands=25 if plan==7 else 100,synthesis_db=delta)
            if src(m,p).is_file():
                if (m,p) in captured:
                    r['role']='fit'
                    a,c=captured[m,p]
                else:
                    r['role']='withheld' if (m,p) in SLOTS else 'intermediate'
                    a,c=extract(src(m,p))
                v=decode24(b)
                r.update(model25_db=rms(y-a),model100_db=rms(u-c),export25_db=rms(shape(v)-a),export100_db=rms(shape(v,1)-c))
            rows.append(r)
    with (out/'scores.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print(f'{plan} fixed inputs. Wrote {len(rows)} synthetic IRs. The WAV renderer follows the {25 if plan==7 else 100}-band model.')
    for role in ['withheld','intermediate']:
        tests=[r for r in rows if r['role']==role]
        print(len(tests),role,'reference measurements.')
        if tests:
            for field in ['model25_db','model100_db','export25_db','export100_db']:
                worst=max(tests,key=lambda r:r[field])
                print(field,round(worst[field],5),'worst at',worst['file'])
    return rows

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('inputs',type=Path,help='Folder of named 44.1 kHz 24-bit PCM WAV captures')
    a.add_argument('out',type=Path,help='New folder for results')
    a.add_argument('--plan',type=int,choices=[7,11],default=7)
    opt=a.parse_args()
    run(opt.inputs,opt.out,opt.plan)
