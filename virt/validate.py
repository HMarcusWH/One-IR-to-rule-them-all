"""Re-render every 35/80-anchor recipe and the 4-mic grids, then read the 24-bit files back."""
from generate import *
from measure import load,db,write
import csv,sys
def main(zfile):
    X,meta=load(zfile)
    T=np.array([db(x)for x in X]); U=np.array([db(x,1) for x in X])
    out=[]
    def render(group,stem,t,y,save):
        delta,b=synth(y)
        path=root/'examples'/group/(stem+'.wav')
        if save:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b);b=path.read_bytes()
        z=decode24(b);r=shape(z)
        out.append(dict(model=group,example=stem,target_id=t,render_db25=delta,
             target_db25=rms(T[t-1]-r) if t else '',target_db100=rms(U[t-1]-shape(z,1)) if t else '',file=path.relative_to(root) if save else ''))
    for num in ['200','300']:
        mod=json.loads((root/'models'/('tone_'+num+'.json')).read_text())
        for i in range(1,369):
            render('palette_'+num,'%03d'%i,i,lookup(mod,i),True)
        rows=out[-368:]
        print(num,[(k,np.round(np.percentile([r[k]for r in rows],[50,100]),5))for k in ['render_db25','target_db25','target_db100']],flush=True)
    grid=json.loads((root/'models/grid.json').read_text())
    ids={(r['cab'],r['mic'],float(r['position'])):int(r['id'])for r in csv.DictReader(open(root/'grid_errors.csv'))if r['selection']=='joint'}
    for c in grid:
        for mic in grid[c]:
            for i in range(21):
                u=i/20
                render('positions',f'{c}_{mic}_{i*5:03d}',ids.get((c,mic,u),0),interpolate(grid,c,mic,u),True)
    y=out[-168:]
    print('grid',np.max([r['target_db25'] for r in y if r['target_id']]),np.max([r['render_db25'] for r in y]))
    rng=np.random.default_rng(2160)
    for i in range(80):
        a,b=rng.choice(np.arange(1,369),size=2,replace=False);w=rng.random()
        render('blend',f'{a:03d}_{b:03d}_{w:.5f}',0,lookup(mod,a)*(1-w)+lookup(mod,b)*w,False)
    print('blends',max(r['render_db25'] for r in out[-80:]))
    write('render_checks.csv',out)
if __name__=='__main__':main(sys.argv[1])
