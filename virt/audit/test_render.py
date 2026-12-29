"""Use an independent NumPy measurement of 92 mock-DOM exports from the actual HTML code."""
import os,sys,subprocess,tempfile,base64,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from generate import shape,rms,decode24,np
with tempfile.TemporaryDirectory() as d:
    name=Path(d)/'outputs.json'
    subprocess.run(['node',Path(__file__).with_name('test_ui.cjs'),name],check=True)
    data=json.loads(name.read_text())
    assert len(data)==92
    for bands in [25,100]:
        deltas=[]
        for r in data:
            t=np.array(r['target'])
            if len(t)!=bands:continue
            w=decode24(base64.b64decode(r['pcm']))
            assert len(w)==(8192 if bands==25 else 16384)
            deltas.append(rms(shape(w,100//bands)-t))
        print(len(deltas),'exports at',bands,'bands, maximum synthesis error',max(deltas))
        assert max(deltas)<0.002
