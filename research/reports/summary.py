import csv,numpy as np,collections,json,math
from fractions import Fraction as F
def get(name):return list(csv.DictReader(open('pilot/data/'+name+'.csv')))
rows=get('matches');m=get('inventory')
def ar(key):return np.array([float(r[key]) for r in rows])
def detail(r):
 print(r['id'],r['target'],', '.join(k+'='+str(round(float(r[k]),3)) for k in ['single_nrmse','wave_nrmse','hull_upper_nrmse','wave_db25','tone_single_db25','tone_db25','tone_db100']))
 for k in ['wave_A','wave_B','tone_A','tone_B']:print(' ',k,r[k],m[int(r[k])-1]['filename'],str(round(float(r[k+'_pct']),2)))
if __name__=='__main__':
 for k in ('single_nrmse','equal_nrmse','wave_nrmse','wave_export_nrmse','tone_export_nrmse','hull_lower_nrmse','hull_upper_nrmse','single_db25','equal_db25','wave_db25','hull_db25','tone_single_db25','tone_equal_db25','tone_db25','single_db100','equal_db100','wave_db100','tone_single_db100','tone_equal_db100','tone_db100'):
  print(k, np.round(np.percentile(ar(k),[0,25,50,75,100]),5))
 for a,b in [('wave_nrmse','single_nrmse'), ('wave_nrmse','equal_nrmse'),('wave_db25','single_db25'),('wave_db25','tone_single_db25'),('tone_db25','tone_single_db25'),('tone_db25','tone_equal_db25'),('tone_db100','tone_single_db100'),('tone_db100','tone_equal_db100'),('tone_db25','wave_db25'),('tone_db100','wave_db100')]:
  print(a,b,'win/tie/loss:',sum(ar(a)<ar(b)-1e-8),sum(abs(ar(a)-ar(b))<1e-8),sum(ar(a)>ar(b)+1e-8))
 print('wave worse 25 but better pcm',np.where(ar('wave_db25')>ar('single_db25'))[0]+1)
 print('tone<1',sum(ar('tone_db25')<1),'tone<2',sum(ar('tone_db25')<2))
 print('tone single endpoints',sum(ar('tone_A')==ar('tone_B')))
 print('max wave & tone export gap',max(abs(ar('wave_export_nrmse')-ar('wave_nrmse'))),max(abs(ar('wave_export_db25')-ar('wave_db25'))),max(abs(ar('tone_export_db25')-ar('tone_db25'))))
 print('same pair',sum((ar('tone_A')==ar('wave_A'))&(ar('tone_B')==ar('wave_B'))))
 print('cross-group Wave',sum(m[int(r['wave_A'])-1]['group']!=m[int(r['wave_B'])-1]['group'] for r in rows))
 print('cross-group Tone',sum(m[int(r['tone_A'])-1]['group']!=m[int(r['tone_B'])-1]['group'] for r in rows))
 print('families',len(set(r['group'] for r in rows)))
 for i in [*np.where(ar('hull_upper_nrmse')<.10)[0]+1,222,267,262]:
  detail(rows[i-1])
 print('Id, target, tone single, tone equal, tone, wave_db, tone100, wave%, tone A, tone B, tone A pct')
 for i,r in enumerate(rows):
  if i<12 or i in range(158,170) or i in range(233,245) or i in range(261,273) or float(r['tone_db25'])<.8:
   print(i+1,r['target'][:-4],*(round(float(r[k]),2) for k in ['tone_single_db25','tone_equal_db25','tone_db25','wave_db25','tone_db100','wave_nrmse','tone_A','tone_B','tone_A_pct']))
