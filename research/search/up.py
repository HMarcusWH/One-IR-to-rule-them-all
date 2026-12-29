import json,csv,os
root='virt/audit/'
p=json.load(open(root+'caps.json'))
with open('virt/palette_counts.csv') as f:r=list(csv.DictReader(f))
for k,it in zip(r,p):
 b='br'+str(float(k['limit_db'])).removesuffix('.0')+'.json'
 if not os.path.exists(b):continue
 it['branch']=json.load(open(b))
 it['lower']=max(it['lower'],len(it['branch']['forced'])+it['branch']['goal'])
 k['minimum_at_least']=it['lower']
 k['exact_minimum']=int(int(k['demonstrated'])==it['lower'])
json.dump(p,open(root+'caps.json','w'),separators=(',',':'))
with open('virt/palette_counts.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=r[0]);w.writeheader();w.writerows(r)
