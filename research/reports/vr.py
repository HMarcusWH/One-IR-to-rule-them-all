from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.utils import simpleSplit
import math, csv, os
from pathlib import Path
for name,s in [('R','400Regular'),('B','700Bold')]:
 pdfmetrics.registerFont(TTFont(name,os.path.join(os.environ['DM_SANS_DIR'], 'DMSans_'+s+'.ttf')))
ink='#102E39'; teal='#006B5B'; pale='#E0F3EB'; light='#F2F6F6'; muted='#425C66'; line='#CCDAD9'; orange='#AE471A'; white='#FFFFFF'; pale2='#A8EBDA'
W,H=595,842
path='output/Soundwoofer-Virtual-IRs.pdf'
c=canvas.Canvas(path,pagesize=(W,H))
c.setTitle('Soundwoofer Early Access Pack | Minimum recordings for virtual IRs')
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
start(1,'Findings','How many recordings do we need?')
p(122,'With four microphones, seven captures per cabinet met our 2 dB target in 25 bands. Preserving finer detail took eleven in 100 bands. The existing pack can also power a continuous tone control using 80 stored profiles.',bottom=159)
rect(42,169,511,84,ink,7)
for x,v,cap,sub in [(57,'7 of 12','Physical captures','25 bands, two grids'),(226,'80 of 368','Stored tone profiles','2 dB RMS tolerance'),(397,'354 of 368','Stored waveforms','20% relative error')]:
 t(x,201,v,21,'B',white);t(x,221,cap,10,'B',pale2);t(x,237,sub,9,'R',white)
h(287,'How many original tone profiles must we retain?')
p(309,'We represented each IR by 25 frequency bands, removed overall level, then allowed any nonnegative blend of those dB curves with weights totaling one. The error limit applies to every such blend, including every original profile.',bottom=350)
entries=list(csv.DictReader(open('virt/palette_counts.csv')))
t(42,378,'Allowed RMS error',9.4,'B',muted);t(553,378,'Minimum original profiles',9.4,'B',muted,True)
for j,r in enumerate(entries):
 y=400+18*j;v=int(r['demonstrated']);e=float(r['limit_db'])
 color=teal if e in (2,3) else '#81ABA4'
 t(42,y,f'{e:g} dB',10.3,'B' if e in (2,3) else 'R')
 rect(141,y-8,342,8,light,2);rect(141,y-8,342*v/368,8,color,2)
 t(553,y,str(v),10.4,'B',ink,True)
p(627,'Each count has a working reconstruction and a matching lower bound. The proof uses the measured curves rounded to 0.0001 dB. It applies before rendering. Physical microphone movement can follow a different path.',size=10.4,lead=14,bottom=664)
card(683,'Why 35 profiles do not mean 35 physical captures','The 35-profile model meets a 3 dB limit. It learned the recipe for every label from all 368 existing WAVs. A smaller playback library still depends on those measurements. The separate recording test on page 2 predicts missing positions.',94)
c.showPage()
start(2,'Capture plan','Seven captures per cabinet')
p(121,'Two Växhuset Session sets share a pattern of four mics at three positions. We tested all 1,795 connected layouts of the 12 slots. The smallest shared layout to keep both grids within 2 dB RMS in 25 bands used seven captures. The best six-capture layout reached 2.45 dB.',bottom=169)
h(198,'Which positions to record')
t(42,221,'Marshall MF280B, speaker B    /    Peavey EX412 (Slant), speaker D',10.5,'B',muted)
for i,(title,start0,mid,end) in enumerate([('Microphone','Start (0, 0)','Middle (5, 5)','End (10, 10)'),('Beta 58   ·   z = 0','331 / 344','Predict','332 / 345'),('E906   ·   z = 1','335 / 348','Predict','Predict'),('SM7B   ·   z = 0','Predict','340 / 353','339 / 352'),('X1A   ·   z = 1','341 / 354','343 / 356','Predict')]):
 top=236+30*i
 rect(42,top,511,30,ink if not i else (light if i%2 else white))
 for j,s in enumerate([title,start0,mid,end]):
  x=[53,220,331,445][j]
  t(x,top+19,s,10,'B' if not i or j==0 or s!='Predict' else 'R',white if not i else (ink if j==0 else (muted if s=='Predict' else teal)))
p(406,'IDs are Marshall / Peavey in archive order. Coordinates are filename labels. We excluded the 45° variants and kept each mic’s third coordinate fixed. No calibrated distances or repeatability measurements came with the pack.',size=10.4,lead=14,bottom=443)
h(480,'How well did it transfer?')
p(503,'The model estimates one tonal contribution per microphone and one per track position, independently in each band. It keeps the seven measured curves and predicts the five missing curves. The slider interpolates adjacent curves.',bottom=545)
table(561,[54,380,541],[['How the 7 slots were chosen','Tested on','Worst error'],['Shared layout fitted to both grids','Both cabinets','1.71 dB'],['Marshall grid only','Peavey','1.71 dB'],['Peavey grid only','Marshall','2.52 dB']],2,25)
card(683,'What to test in the next session','Freeze this seven-slot plan. Record all 12 slots on a new cabinet plus intermediate points. Score each omitted position. We chose this layout after examining both grids. Its accuracy on new gear remains unknown.',94)
c.showPage()
start(3,'Resolution','What if we want finer detail?')
p(122,'We divided each of the 25 bands into four narrower bands, refit the model and searched the same 1,795 layouts again. At the same 2 dB RMS limit, the minimum rose from seven captures to eleven. Both results use the worst withheld position across both cabinets.',bottom=170)
h(207,'Best shared layout at each recording budget')
p(228,'Each point uses the best layout at that resolution. Recording all twelve eliminates prediction.',size=10.4,bottom=247)
rows=list(csv.DictReader(open('virt/resolution.csv')))
def xx(n):return 90+(n-6)*70
def yy(e):return 445-46*e
for i in [0,1,2,3,4]:
 rule(86,yy(i),518,yy(i),teal if i==2 else line,1 if i==2 else .5)
 t(77,yy(i)+3.5,str(i)+' dB',9,'R',muted,True)
for n in range(6,13):t(xx(n)+4,461,str(n),9.5,'B',muted,True)
for b,col in [(100,orange),(25,teal)]:
 series=[(int(r['recordings']),float(r['best_worst_db']))for r in rows if int(r['bands'])==b]
 for (a,v),(d,q) in zip(series,series[1:]):rule(xx(a),yy(v),xx(d),yy(q),col,2)
 for a,v in series:
  c.setFillColor(HexColor(col));c.circle(xx(a),H-yy(v),3.7,stroke=0,fill=1)
t(124,yy(3.21),'100 bands',10,'B',orange)
t(98,yy(1.37),'25 bands',10,'B',teal)
t(158,yy(1.71)+16,'1.71',9.5,'B',teal)
t(458,yy(1.83)+5,'1.83',9.5,'B',orange)
t(214,483,'Physical captures per cabinet',10,'B',muted)
h(522,'Choose the plan before recording')
p(546,'Only five of 612 seven-capture layouts passed the 25-band test. The recommended seven reached 2.97 dB when refit in 100 bands. Even the best ten-capture design missed the finer target at 2.06 dB.',size=10.7,lead=14.5,bottom=587)
p(602,'The only eleven-capture layout to pass at 100 bands leaves out Beta 58 at the start. All five successful seven-capture layouts include that slot. For a first trial, record all twelve once and evaluate the two fixed plans separately.',size=10.7,lead=14.5,bottom=644)
card(667,'What the generated WAVs achieved','The seven-capture exports reached 1.71 dB across ten withheld positions in 25 bands. The eleven-capture exports reached 1.83 dB across two withheld positions in 100 bands. We removed the unused files and reproduced all 336 position exports byte for byte. Listening tests remain open.',107)
c.showPage()
start(4,'Validation','What the guarantees cover')
h(127,'Tone and phase tell different stories')
p(150,'Each tone profile uses mean-centered band power in dB. Centers range from 31.25 Hz to 8 kHz. A convex blend of these profiles describes a continuous tonal range. A separate filter designer synthesizes a mono response using a minimum-phase prototype.',bottom=194)
table(208,[53,330,439,541],[['WAV check vs original','Median, 25 bands','Max, 25','Max, 100'],['80 profiles   /   368 exports','1.09 dB','1.9949 dB','4.17 dB'],['35 profiles   /   368 exports','1.69 dB','2.9996 dB','4.73 dB']],1,28)
p(312,'The finer test splits each original band into four. It reveals detail the model can miss. The exports do not reproduce the original phase, stereo image or room reflections.',size=10.3,lead=14,bottom=354)
h(384,'Predicting a recorded mic position')
p(407,'Ten matching cabinet and microphone tracks had an interior capture on a straight line between two others. Using only the two endpoints and the position label, tone interpolation had a median error of 1.99 dB and a worst error of 3.14 dB. Mixing the WAVs directly gave a median of 2.27 dB. Six of ten tonal predictions met 2 dB.',bottom=462)
h(498,'Preserving complete waveforms')
p(522,'For stereo waveform blends we fixed timing and used a single nonnegative recipe per omitted file. Gains sum to one. Retained originals stay unchanged. Because signals can cancel, passing at the original files alone does not ensure accuracy between them.',bottom=565)
table(579,[54,383,541],[['Relative waveform error limit','Original files only','Every mix'],['10%','366','366'],['20%','348','354']],2,26)
p(677,'All 368 are required for exact waveform recovery by fixed linear mixing. The pack cannot establish a count for arbitrary unseen cabinets, microphone polar patterns or rooms.',size=10.4,lead=14,bottom=713)
rect(42,721,511,58,light,6)
t(55,742,'RE2 source and audit',11,'B',ink)
for x,label,ref in [(55,'Projection LPs','domains/linear-program.mjs#L71'),(164,'Exact checks','domains/certificates.mjs#L14'),(277,'Positive matrices','ldl-verifier.mjs'),(402,'Quadratic fits','domains/certificates.mjs#L118')]:
 t(x,762,label,10,'B',teal,action=url+ref)
c.showPage();c.save()
