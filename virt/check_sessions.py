"""Replay each fixed plan using only the required measurements, then score the other slots."""
from pathlib import Path
import tempfile, sys, zipfile, shutil
import numpy as np
from design import root, idx, save
from session import run, KEEP, SLOTS, stem
from audit.prepare import SHA, digest

def main(archive):
    assert digest(Path(archive).read_bytes())==SHA
    table=[]
    fine=root/'examples'/'positions_100bands'
    fine.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as work, zipfile.ZipFile(archive) as Z:
        for j,c in enumerate(['Marshall','Peavey']):
            inp=Path(work)/c
            inp.mkdir()
            for i,q in enumerate(idx[j]):
                (inp/(stem(*SLOTS[i])+'.wav')).write_bytes(Z.read(Z.namelist()[q-1]))
            for plan in [7,11]:
                out=Path(work)/(c+str(plan))
                name='model25_db' if plan==7 else 'model100_db'
                field='export25_db' if plan==7 else 'export100_db'
                rows=run(inp,out,plan)
                assert len(rows)==84
                covered=[r for r in rows if r['role']=='withheld']
                assert len(covered)==12-plan
                assert max(r[name] for r in covered)<2 and max(r[field] for r in covered)<2
                sparse=Path(work)/(c+str(plan)+'_only')
                sparse.mkdir()
                for ix in KEEP[plan]:
                    f=stem(*SLOTS[ix])+'.wav'
                    shutil.copyfile(inp/f,sparse/f)
                out2=Path(work)/(c+str(plan)+'_sparse')
                run(sparse,out2,plan)
                assert (out/'profiles.json').read_bytes()==(out2/'profiles.json').read_bytes()
                if plan==11:shutil.copyfile(out/'profiles.json',root/'models'/(c+'_11.json'))
                for r in rows:
                    b=(out/r['file']).read_bytes()
                    assert b==(out2/r['file']).read_bytes()
                    if plan==7:
                        assert (root/'examples'/'positions'/(c+'_'+r['file'])).read_bytes()==b
                    else:
                        (fine/(c+'_'+r['file'])).write_bytes(b)
                    table.append(dict(cab=c,plan=plan,**r))
                print(c,plan,'all 84 outputs identical with optional inputs removed',flush=True)
    save('session_checks.csv',table)
    for p in (7,11):
        xs=[r for r in table if r['plan']==p]
        print('Maximum synthesis error for plan',p,max(r['synthesis_db'] for r in xs))
if __name__=='__main__':main(sys.argv[1])
