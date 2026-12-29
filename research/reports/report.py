from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.utils import simpleSplit
import math, csv, os
from pathlib import Path
from summary import *
for name,s in [('R','400Regular'),('B','700Bold')]:
 pdfmetrics.registerFont(TTFont(name,os.path.join(os.environ['DM_SANS_DIR'], 'DMSans_'+s+'.ttf')))
ink='#102E39'; teal='#006B5B'; pale='#E0F3EB'; light='#F2F6F6'; muted='#425C66'; line='#CCDAD9'; orange='#AE471A'; white='#FFFFFF'; pale2='#A8EBDA'
W,H=595,842
path='output/Soundwoofer-RE2-results.pdf'
c=canvas.Canvas(path,pagesize=(W,H))
c.setTitle('Soundwoofer Early Access Pack | RE2 measurements and blend recipes')
c.setAuthor('Marcus Hermansson')
base='https://github.com/HMarcusWH/Riemann-Encabulator-2'
sha='4dddfd116173ccdc715a0820f0dfdc2fdd284492'
url=base+'/blob/'+sha+'/companions/proof-runtime/'
def rect(x,y,w,h,clr,rad=0):
 c.setFillColor(HexColor(clr));c.roundRect(x,H-y-h,w,h,rad,fill=1,stroke=0)
def rule(x,y,r,z,col=line,lw=.6):
 c.setLineWidth(lw);c.setStrokeColor(HexColor(col));c.line(x,H-y,r,H-z)
def t(x,y,v,size=11,font='R',col=ink,right=False,action='',limit=None):
 w=pdfmetrics.stringWidth(v,font,size)
 if right:x-=w
 if (x+w>559 or x<34 or (limit and x+w>limit)):print('overflow',x,y,x+w,v)
 c.setFont(font,size);c.setFillColor(HexColor(col));c.drawString(x,H-y,v)
 if action:
  c.linkURL(action,(x,H-y-3,x+w,H-y+size),relative=0,thickness=0)
  rule(x,y+2,x+w,y+2,col,.5)
def p(y,words,w=511,x=42,size=11,lead=15,col=muted,font='R',bottom=None):
 for s in simpleSplit(words,font,size,w):
  t(x,y,s,size,font,col);y+=lead
 if bottom and y-lead>bottom: print('overlap',y-lead,bottom,words)
 return y
def h(y,s):t(42,y,s,17,'B')
def start(i,label,title):
 rect(0,0,W,7,teal)
 t(42,38,'SOUNDWOOFER   /   EARLY ACCESS PACK',9.4,'B',teal)
 t(553,38,label.upper()+'    /    0'+str(i),9.4,'B',muted,True)
 rule(42,51,553,51)
 t(42,92,title,28,'B')
 rule(42,796,553,796)
 t(42,815,'Marcus Hermansson   /   29 December 2026',9,'R',muted)
 t(553,815,'Riemann Encabulator 2   /   4dddfd116173',9,'B',teal,True,base+'/tree/'+sha)
def table(y,xs,items,emph=None,ht=27):
 for i,vals in enumerate(items):
  top=y+ht*i
  if i==0:rect(42,top,511,ht,ink)
  elif i==emph:rect(42,top,511,ht,pale)
  elif i%2==1:rect(42,top,511,ht,light)
  for n,s in enumerate(vals):
   t(xs[n],top+ht/2+3.6,s,9.5 if i==0 else 10.6,'B' if i in (0,emph) else 'R',white if not i else teal if i==emph else ink,right=n>0)
def card(y,title,words,height=86):
 rect(42,y,511,height,pale,7);t(56,y+22,title,12,'B',teal)
 p(y+40,words,480,56,10.5,14,ink,bottom=y+height-10)
start(1,'Results','What can a cabinet blend replace?')
p(121,'We held out each of the 368 captures and tried to reconstruct it using the other 367. The library is hard to shrink while preserving the waveform. For players looking for a similar tonal balance, a two-source blend is a useful starting point.',bottom=157)
rect(42,174,511,78,ink,7)
for x,v,cap in [(57,'24,715,248','pair fits checked by RE2'),(246,'366 / 368','IRs needed at 10% error'),(414,'1.60 dB','median Tone error')]:
 t(x,209,v,22,'B',white);t(x,231,cap,9.3,'R',pale2)
h(286,'Two ways to find a match')
p(307,'Wave minimizes sample error with the original level and timing intact. Tone matches the shape of the frequency response after removing an overall level difference. Each column selects its own sources. Lower is better within a column.',bottom=341)
table(357,[54,380,541],[['Search across the remaining IRs','Waveform error','25-band error'],['Best single IR','54.72%','2.36 dB'],['Best equal blend of two IRs','46.99%','1.83 dB'],['Best weighted blend of two IRs','44.93%','1.60 dB']],3)
p(485,'Medians across 368 targets before export. RE2 checked continuous Wave weights. A separate numerical search tested Tone weights in 5% steps.',size=10,lead=14,bottom=509)
h(539,'Why the search needs two modes')
p(561,'Only 23 targets picked the same pair in both modes. On 96 targets, the Wave blend fit the samples better than the closest single IR by waveform but matched the 25-band shape less closely. Offer both recipes and let players switch at matched playback levels.',bottom=602)
p(626,'On a finer 100-band check, Tone beat the single selected by the 25-band search for 341 targets and lost for 27. The median fell from 3.44 to 2.83 dB. This checks the same recordings at a finer resolution. Listening preference remains untested.',bottom=669)
card(693,'Open index.html after extracting the results ZIP','Search for 033 (Ashdown) or 167 (Marshall). Load the Wave and Tone WAVs into a convolution loader, then compare them with the original capture on the same dry performance. The ZIP includes both recipes for every target.',88)
c.showPage()
start(2,'Audition guide','Two blends to try first')
p(120,'The charts show each blend’s level-adjusted response minus the target in 25 bands. Zero means the band matches. Curve colors correspond to the IR folders. Numbers refer to the original ZIP order.',bottom=151)
curves=get('spectra_db')
def section(y,idx,title,a,b,bass):
 r=rows[idx-1]
 t(42,y,title,15,'B')
 t(553,y,'IR '+str(idx).zfill(3),11,'B',teal,True)
 t(42,y+19,r['target'],9.6,'R',muted)
 for k,(mode,color,rec) in enumerate([('Wave',orange,a),('Tone',teal,b)]):
  yy=y+47+k*21
  t(42,yy,mode,10.8,'B',color)
  t(88,yy,rec,10.3,'R',ink,limit=431)
  t(553,yy,f"{float(r[mode.lower()+'_export_nrmse'])*100:.2f}%  /  {float(r[mode.lower()+'_export_db25']):.2f} dB",10,'B',color,True)
 g=curves[(idx-1)*25:idx*25]
 mid=y+137;left=73;right=534
 for val in [-3,0,3]:
  yy=mid-val*14
  rule(left,yy,right,yy,muted if val==0 else line,.7)
  t(64,yy+3,('+' if val>0 else '')+str(val),8.8,'R',muted,True)
 t(42,mid-52,'dB',8.5,'B',muted)
 for k in range(0,25,3):
  x=left+(right-left)*k/24
  t(x-9,mid+59,['31','63','125','250','500','1k','2k','4k','8k Hz'][k//3],8.4,'R',muted)
 for mode,color in [('wave_export',orange),('tone_export',teal)]:
  pts=[(left+(right-left)*j/24,mid-(float(v[mode])-float(v['target']))*14) for j,v in enumerate(g)]
  if mode=='wave_export':c.setDash(4,2)
  for pt,pt2 in zip(pts,pts[1:]):rule(*pt,*pt2,color,1.65)
  c.setDash()
  for x0,y0 in pts:
   c.setFillColor(HexColor(color));c.circle(x0,H-y0,1.7,fill=1,stroke=0)
 note='The closest single by tone scored 3.07 dB. Mixing the Ashdown with a Line 6 Spider III cut the error to 0.71 dB. The Wave recipe used a Vox T25 instead.' if bass else 'Both recipes start with the same Rocksta 1960VB capture. The Wave blend uses a second SM57. The Tone blend uses an X1A and puts more weight on the first mic.'
 p(y+220,note,size=10.6,lead=14,bottom=y+250)
section(186,33,'Bass   /   Ashdown MAG 410 T Deep','58.35% #034 Ashdown SM57 + 41.65% #321 Vox T25 SM57','60% #034 Ashdown SM57 + 40% #157 Line 6 Spider III SM57',True)
rule(42,446,553,446)
section(475,167,'Guitar   /   Marshall 1960VB','61.37% #243 1960VB SM57 + 38.63% #258 MF280B SM57','85% #243 1960VB SM57 + 15% #341 MF280B X1A',False)
p(750,'Scores show waveform error / 25-band error for the exported WAV. Gains are linear and rounded here. Use the supplied files or the exact weights in data/matches.csv. Keep original input levels and timing.',size=10,lead=14,bottom=779)
c.showPage()
start(3,'Proof and scope','The minimum library size')
p(120,'A retained set must reproduce every omitted IR directly from retained originals. The blend can use as many sources as needed. Gains must be nonnegative and sum to one. No delay, EQ, polarity change or gain correction is allowed.',bottom=159)
table(177,[54,231,344,447,541],[['Error limit','Individually required','Disjoint pairs¹','Keep at least','Achieved'],['10%','364','2','366','366'],['20%','342','6','348','348']],1,28)
p(281,'¹ Each disjoint pair requires at least one member in addition to the individually required IRs. The example sets achieved worst replacement errors of 7.44% and 19.78%, respectively.',size=10,lead=14,bottom=307)
h(333,'Why four close matches save only two slots')
p(355,'At 10%, only #009, #010, #225 and #226 can individually be replaced. Remove both Ampeg SM57s in the first pair and #009 has at least 18.10% error. Remove both Fender Seiren Pro captures in the second and #225 has at least 67.34% error. Keep #010 and #226 alongside the 364 required files.',bottom=398)
p(426,'At 20%, the construction omits 20 files and uses 4 to 30 sources per replacement. This result bounds library size under the stated model. It does not justify deleting originals or predict audible equivalence.',bottom=463)
h(497,'How to audit the run')
p(519,'Input   /   368 distinct 24-bit WAVs at 44.1 kHz. We preserved both channels of 334 stereo files, duplicated 34 mono files to stereo and appended zeros to 6,302 frames. Wave error is the Euclidean norm of the residual divided by the target norm.',size=10.4,lead=14,bottom=558)
p(576,'Wave   /   The adapter generated exact quadratic problems from integer PCM dot products. RE2 checked each optimum. For larger blends, RE2 solved linear projection problems. A norm bound plus feasible recipes brackets each minimum. The adapter checks subset counts and constructions.',size=10.4,lead=14,bottom=616)
p(635,'Tone   /   A separate FFT search mixes the complex responses before calculating band power. It minimizes RMS differences in mean-centered decibels across 25 one-third-octave bands centered from 31.25 Hz to 8 kHz. RE2 certification covers the Wave analysis only.',size=10.4,lead=14,bottom=673)
rect(42,687,511,94,light,6)
t(55,707,'Pinned RE2 source files',10.7,'B',ink)
for x,label,ref in [(55,'Quadratic checker','domains/certificates.mjs#L118'),(187,'LP planner','domains/linear-program.mjs#L71'),(282,'LP checker','domains/certificates.mjs#L14'),(383,'Exact arithmetic','exact.mjs#L1')]:
 t(x,727,label,10,'B',teal,action=url+ref)
p(748,'The results ZIP includes the adapter, proof data, 736 verified WAV exports and replay instructions. A second run reproduced all numerical files and WAVs byte for byte.',w=481,x=55,size=9.8,lead=13,bottom=771)
c.showPage();c.save()
