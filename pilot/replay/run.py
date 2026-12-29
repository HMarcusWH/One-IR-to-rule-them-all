"""Run from any directory with Python 3, NumPy, Node 24, a RE2 checkout and the original archive."""
from pathlib import Path
import tempfile,json,os,subprocess,sys,concurrent.futures as cf,time
here=Path(__file__).resolve().parent
data=here.parent/'data'
def run(*args):
    subprocess.run(args,check=True)
if __name__=='__main__':
    os.environ['OPENBLAS_NUM_THREADS']='1'
    repo,zfile=sys.argv[1:3]
    jobs=int(sys.argv[3]) if len(sys.argv)>3 else 4
    start=time.time()
    run(sys.executable,here/'prepare.py',zfile)
    with tempfile.TemporaryDirectory() as td:
        def check(first):
            last=min(first+7,368)
            file=Path(td)/str(first)
            run('node',here/'check.mjs',repo,str(first),str(last),file)
            res=json.loads(file.read_text())
            print('RE2 passed',first,'to',last,round(time.time()-start,1),'sec',flush=True)
            return res
        with cf.ThreadPoolExecutor(jobs) as executor:
            out=[r for part in executor.map(check,range(1,369,8)) for r in part]
    assert [r['target'] for r in out]==list(range(1,369))
    print(sum(r['checked'] for r in out),'exact pair optima checked plus',len(out),'support bounds')
    (data/'certificates.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    run(sys.executable,here/'evaluate.py',zfile)
    run(sys.executable,here/'subsets.py',repo,zfile)
