"""Write human-readable lookup tables from the verified models."""
from pathlib import Path
import json,csv
base=Path(__file__).parent.resolve()
names={int(r['id']):r['filename'] for r in csv.DictReader(open(base/'inventory.csv',encoding='utf-8'))}
def save(name,rows):
    with open(base/name,'w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerows(rows)
models=[json.loads(p.read_text())for p in sorted((base/'models').glob('tone_*.json'))]
save('anchor_list.csv',[['id','capture']+[str(m['limit_db'])+' dB' for m in models]]+[[i,name]+[int(str(i) in m['anchors'])for m in models]for i,name in names.items()])
wave=json.loads((base/'audit/wave.json').read_text())
save('wave_recipes.csv',[['limit_percent','replace_id','use_id','numerator','denominator']]+[
[c['limit'],i,k,q,wave['mass']] for c in wave['cases'] for i,w in zip(c['omitted'],c['recipes']) for k,q in w])
