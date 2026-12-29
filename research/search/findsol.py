import itertools
from cut import *
import sys
import time, json
e=float(sys.argv[1]);timer=time.time()
a=np.load('redo'+str(e)+'.npz')
A=a['A'];K=set(a['K'].tolist())
F=set(np.where(d>e)[0].tolist());U=set(range(368))-F
cols=[0]*368;sets=[];qs=[]
def ins(b):
 if b in qs:return
 m=len(sets);sets.append(b);qs.append(b)
 for i in b:cols[i]|=1<<m
for row in A:
 ins(tuple(np.flatnonzero(row).tolist()))
def check(k):
 global steps
 steps+=1
 if time.time()-timer>140:raise TimeoutError
 misses=0
 for t in priorities:
  if t in k:continue
  b,v=add(t,k,e,True)
  if b:
   ins(b);counts[t]+=1
   more.append((b,t,v))
   misses+=1
   if misses>=5:break
 if not misses:
  print('SUCCESS',e,len(k),sorted(k),flush=True);json.dump(sorted(k),open('found'+str(e)+'.json','w'));sys.exit(0)
 if steps%50==0:
  priorities.sort(key=lambda i:-counts[i])
  print('steps',steps,len(sets),round(time.time()-timer,3),flush=True)
def branch(k,m,slots,forbid):
 global nodes
 nodes+=1
 if nodes%10000==0 and time.time()-timer>140:raise TimeoutError
 m|=((1<<len(sets))-1)^((1<<int(length))-1)
 for i in k:m &=~cols[i]
 if not m:
  check(k)
  if slots:branch(k,0,slots,forbid)
  return
 if slots==0:return
 ix=(m&-m).bit_length()-1
 choices=sorted([(j,(m&cols[j]).bit_count()) for j in sets[ix] if j not in forbid],key=lambda v:-v[1])
 for j,q in choices:
  if slots==1 and q<m.bit_count():return
  branch(k|{j},m&~cols[j],slots-1,forbid)
  forbid=forbid|{j}
more=[]; steps=0;nodes=0;counts=[0]*368;priorities=sorted(U,key=lambda x:-d[x])
try:
 for rem in range(1,len(K-F)+1):
  print('rem',rem,steps,nodes,flush=True)
  for R in itertools.combinations(sorted(K-F),rem):
   length=len(sets)
   branch(K-set(R),(1<<length)-1,rem-1,K)
except TimeoutError:print('time')
finally:
 if more:np.savez('extra'+str(e)+'.npz',t=np.array([v[1] for v in more]),v=np.stack([v[2]for v in more]))
