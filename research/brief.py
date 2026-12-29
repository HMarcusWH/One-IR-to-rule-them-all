"""Build the printable study from the checked CSVs. Requires ReportLab and DM Sans."""
from pathlib import Path
import csv
import os

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
FONT = Path(os.environ.get("DM_SANS", "/usr/share/fonts/truetype/artifacts/dm-sans"))
for face, style in [("R","400Regular"),("B","700Bold")]:
    pdfmetrics.registerFont(TTFont(face, FONT/f"DMSans_{style}.ttf"))
W,H = A4
L,R = 43,W-43
D = R-L
C = canvas.Canvas(str(ROOT/"research/Soundwoofer-Capture-Study.pdf"),pagesize=A4,invariant=True)
C.setTitle("How many cabinet IRs do we need?")
C.setAuthor("Marcus Hermansson")
C.setSubject("A sequential capture test on two Soundwoofer grids")
GH = "https://github.com/HMarcusWH/One-IR-to-rule-them-all"
INK = "#122C36"
DIM = "#435F67"
TEAL = "#006C66"
PALE = "#DFF3ED"
GOLD = "#FFC563"
RUST = "#A83B23"
BG = "#F5F7F5"
WHITE = "#FFFFFF"
LINE = "#CBD9D7"
CAB = ["Marshall","Peavey"]


def table(name):
    with (ROOT/f"benchmarks/{name}.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


decisions = {r["target"]:r for r in table("adaptive") if r["bands"]=="25" and r["policy"]=="transfer"}
controls = {(r["target"],int(r["n"])):r for r in table("reference_control") if r["bands"]=="25"}
held = {(r["target"],int(r["index"])):r for r in table("held_out") if r["policy"]=="transfer"}


def rect(x,y,w,h,fill,r=0):
    C.setFillColor(HexColor(fill))
    C.roundRect(x,H-y-h,w,h,r,stroke=0,fill=1)


def text(x,y,s,size=11,face="R",color=INK,align="left"):
    C.setFillColor(HexColor(color))
    C.setFont(face,size)
    fn = {"left":C.drawString, "center":C.drawCentredString,"right":C.drawRightString}[align]
    fn(x,H-y,s)


def para(x,y,s,width=D,size=11,leading=16,color=INK,face="R"):
    line = ""
    for word in s.split():
        trial = (line+" "+word).strip()
        if pdfmetrics.stringWidth(trial,face,size)>width:
            text(x,y,line,size,face,color)
            line = ""
            y += leading
        line = (line+" "+word).strip()
    if line:
        text(x,y,line,size,face,color)
    return y


def link(x,y,label,path=None,size=10):
    text(x,y,label,size,"B",TEAL)
    w = pdfmetrics.stringWidth(label,"B",size)
    rect(x,y+2,w,.7,TEAL)
    C.linkURL(GH+("/blob/main/"+path if path else ""),(x,H-y-5,x+w,H-y+size+1),relative=0)


def page(n,slug):
    rect(0,0,W,H,WHITE)
    rect(L,29,18,3,TEAL)
    rect(L+2,24,2,13,TEAL)
    rect(L+8,19,2,23,TEAL)
    rect(L+14,26,2,9,TEAL)
    text(L+27,34,"ONE IR    /    RESEARCH NOTE",9,"B",TEAL)
    text(R,34,slug,9,"B",DIM,"right")
    rect(L,49,D,.7,LINE)
    rect(L,787,D,.7,LINE)
    link(L,806,"One-IR-to-rule-them-all",size=9)
    text(L+126,806,"Marcus Hermansson     /     29 December 2026",9,"R",DIM)
    text(R,806,f"0{n}   /   04",9,"B",TEAL,"right")


def title(y,s):
    text(L,y,s,27,"B")


def line(x1,y1,x2,y2,col,weight=1):
    C.setStrokeColor(HexColor(col))
    C.setLineWidth(weight)
    C.line(x1,H-y1,x2,H-y2)


def grid(y,cols,rows,step=31):
    for i,(label,x) in enumerate(cols):
        text(x,y,label,9,"B",DIM,"right" if i else "left")
    rect(L,y+9,D,.8,LINE)
    for k,row in enumerate(rows):
        yy=y+(k+1)*step
        if k%2==0:
            rect(L,yy-step+10,D,step,BG)
        for i,(label,(_,x)) in enumerate(zip(row,cols)):
            text(x,yy,label,10.3,"B" if i else "R",INK,"right" if i else "left")
    rect(L,yy+10,D,.8,LINE)


page(1,"SOUNDWOOFER   /   EARLY ACCESS PACK")
title(93,"How many cabinet IRs do we need?")
para(L,123,"The planner stopped at nine of twelve positions on both guitar cabinets. It used the other cabinet as a fully recorded reference. All six hidden responses passed the 25-band tone test.",size=12.5,leading=18,color=DIM)
rect(L,184,D,100,INK,9)
for i,(value,label,sub) in enumerate([("9 / 12","Target recordings","3 positions predicted"),
                                     ("21 / 24","First two cabinets","Includes 12 for calibration"),
                                     ("12 / 12","At 100 bands","No positions left to test")]):
    x=L+16+i*169
    if i: rect(x-12,203,.7,62,"#43606B")
    text(x,223,value,25,"B",GOLD if i==0 else WHITE)
    text(x,246,label,11,"B",WHITE)
    text(x,263,sub,9,"R","#BFD3D3")
text(L,326,"Worst error across the positions still hidden",15,"B")
text(L,347,"Root mean square (RMS) across 25 bands, scored after the session. Lower is better.",10,"R",DIM)
X=[L+76,L+246,L+416]
Y=lambda db: 539-(db-1.2)*109
for t in (1.25,1.5,1.75,2,2.25,2.5):
    is_limit = t==2
    yy=Y(t)
    line(L+46,yy,R-14,yy,RUST if is_limit else LINE,1 if is_limit else .5)
    text(L+34,yy+3,f"{t:.2f}",9,"B" if is_limit else "R",RUST if is_limit else DIM,"right")
text(L+46,370,"RMS dB",8.5,"B",DIM)
text(R-14,Y(2)-5,"2 dB limit",9,"B",RUST,"right")
for k,name in enumerate(CAB):
    col=[TEAL,INK][k]
    vals=[float(controls[name,n]["worst_db"]) for n in (7,8,9)]
    for j in range(2):
        line(X[j],Y(vals[j]),X[j+1],Y(vals[j+1]),col,2)
    for j,v in enumerate(vals):
        x,y=X[j],Y(v)
        if k: rect(x-3.5,y-3.5,7,7,col)
        else:
            C.setFillColor(HexColor(col))
            C.circle(x,H-y,4,fill=1,stroke=0)
        text(x+(14 if k==0 and j==1 else 0),y+(-10 if k==0 and j!=1 else 16 if k else 14),
             f"{v:.2f}",10,"B",col,"center")
for x,label in zip(X,["7   /   Initial fit","8   /   Additional take","9   /   Guard"]):
    text(x,555,label,10,"B",DIM,"center")
C.setFillColor(HexColor(TEAL))
C.circle(L+128,H-579,3.8,stroke=0,fill=1)
text(L+138,583,"Marshall MF280B",10,"B",TEAL)
rect(L+263,576,7,7,INK)
text(L+278,583,"Peavey EX412 (Slant)",10,"B")
rect(L,608,D,112,PALE,8)
text(L+16,634,"Eight was enough in hindsight",14,"B",TEAL)
para(L+16,657,"At eight, the worst errors were 1.936 and 1.545 dB. The planner still requested a ninth check. Replaying only the reference gave exactly the same order. A preplanned eight-slot schedule deserves a trial on a new cabinet.",D-32,11,16)
para(L,746,"Only 24 of 368 files formed matching grids. The threshold concerns normalized tone. No human listening result or independent bass-cabinet replication is available.",D,10,14,DIM)
C.showPage()

page(2,"CAPTURE SHEET   /   25 BANDS")
title(92,"Which positions did it request?")
para(L,121,"Read the numbers in order. Each row is a microphone on one speaker. The three columns follow the start, middle and end labels from the pack. Shaded omissions show their measured prediction errors.",D,11.5,16,DIM)
for ci,name in enumerate(CAB):
    top=187+ci*224
    text(L,top,["Marshall MF280B   /   Speaker B","Peavey EX412 (Slant)   /   Speaker D"][ci],14,"B")
    text(R,top,"Reference   /   "+CAB[1-ci],9.5,"B",TEAL,"right")
    order=list(map(int,decisions[name]["order"].split()))
    for j,label in enumerate(["START","MIDDLE","END"]):
        text(L+177+128*j,top+24,label,8.5,"B",DIM,"center")
    for m,label in enumerate(["Beta 58","E906","SM7B","X1A"]):
        yy=top+33+36*m
        text(L+3,yy+21,label,11,"B")
        for p in range(3):
            i=m*3+p
            x=L+116+128*p
            if i in order:
                n=order.index(i)+1
                bg,fg=(INK,WHITE) if n<=7 else (GOLD,INK) if n==8 else (TEAL,WHITE)
                entry=f"{n:02d}"
            else:
                bg,fg=PALE,TEAL
                entry=f'{float(held[name,i]["error_db"]):.2f} dB'
            rect(x,yy,122,31,bg,4)
            text(x+61,yy+20,entry,11,"B",fg,"center")
    text(L,top+192,"Recorded pack IDs     "+decisions[name]["pack_ids"].replace(" ","   "),9.2,"R",DIM)
for x,col,label in [(L,INK,"Initial seven"),(L+115,GOLD,"Eighth"),(L+206,TEAL,"Guard"),(L+298,PALE,"Predicted, scored later")]:
    rect(x,628,13,12,col,2)
    text(x+21,638,label,9.3,"B",DIM)
rect(L,661,D,.7,LINE)
text(L,687,"Why keep a separate calibration cabinet?",14,"B")
para(L,708,"Without one, the planner stopped at eight on both grids. The Marshall guard passed at 1.47 dB, yet SM7B at the end of the track missed at 2.42 dB. One successful guard cannot rule out a local error.",D,11,16)
link(L,767,"See the decision log","benchmarks/trajectory.csv")
link(L+154,767,"Inspect every omitted slot","benchmarks/held_out.csv")
C.showPage()

page(3,"METHODS   /   CHECKS AND CONTROLS")
title(92,"Where the savings come from")
para(L,120,"A simple model estimates a tone curve for each mic and a position effect shared across mics. Each band is fitted separately. A common shift in level disappears. Absolute delay, phase and stereo differences do not enter this score.",D,11.5,16,DIM)
text(L,191,"Best layout after seeing both grids",14,"B")
grid(216,[("Prediction method",L+6),("25 bands",L+302),("100 bands",R-9)],
     [("Nearest position on the same mic","12 of 12","12 of 12"),
      ("Interpolate within the same mic","11 of 12","12 of 12"),
      ("Mic plus common position effect","7 of 12","11 of 12")])
para(L,345,"The table gives each method its own best common layout. Twelve means no reduction met the 2 dB test. Only five of 612 connected seven-slot layouts passed at 25 bands. That selection used the answers.",D,10.8,15,DIM)
text(L,416,"What the sequential test adds",14,"B")
para(L,439,"The planner takes seven readings, estimates residual variation and ranks missing cells using prediction weights and calibration errors. When every score is at most 2 dB, it measures the riskiest cell as a guard, refits and checks again.",D,11,16)
para(L,502,"RE2 checked 2,250 exact least-squares fits, 30 positive definite matrices and 30 score maxima. These checks cover arithmetic on supplied values. A score can still underestimate the error at an unrecorded position.",D,11,16)
text(L,570,"Does aligning arrival times help?",14,"B")
grid(593,[("Median over ten paths",L+6),("Raw blend",L+258),("Aligned",L+363),("Aligned wins",R-9)],
     [("25-band error","2.268 dB","1.986 dB","8 of 10"),
      ("100-band error","3.077 dB","2.543 dB","7 of 10"),
      ("Waveform error","57.7%","51.5%","4 of 10")],step=28)
para(L,716,"This separate test used two endpoints on the same mic and a common fractional delay. Only five aligned examples passed at 25 bands. The nine-recording planner never used this method.",D,10.6,15,DIM)
link(L,769,"Compare all 50 cases","benchmarks/capture_plan_comparison.csv")
link(L+154,769,"Inspect the timing study","benchmarks/phase.csv")
C.showPage()

page(4,"FIELD PROTOCOL   /   INDEPENDENT VALIDATION")
title(92,"What to record next")
para(L,122,"Choose a new guitar cabinet and a new bass cabinet. Budget for the full grid on each. A validation session needs the omitted measurements to find out which ones a future session could safely skip.",D,11.7,17,DIM)
steps=[
("Freeze the plan before recording","Choose one complete reference and a fixed software revision. Compare its first eight requests, the live guarded policy, a cold session and the historical seven. Record any changes to the order."),
("Measure beyond the grid","Mark the path in millimetres. Log the cabinet, speaker, orientation, distance, level, room and signal chain. Repeat selected takes after moving the mic. Add 25% and 75% positions to test actual movement."),
("Lock predictions before scoring","Save the first stop and all synthetic filters. Reveal the remaining measurements only afterwards. Count failures as well as successes. Report 25-band and 100-band error separately for each cabinet."),
("Listen under blind labels","Use the same dry guitar or bass take with a physical IR and its prediction. The offline ABX tool matches RMS level and randomizes the hidden choice for 16 trials. Report every session. A low score cannot establish equivalence.")]
for i,(h,s) in enumerate(steps):
    y=207+i*102
    rect(L,y-18,29,28,PALE,5)
    text(L+14.5,y+1,str(i+1),12,"B",TEAL,"center")
    text(L+43,y+1,h,13,"B")
    para(L+43,y+23,s,D-46,10.8,15)
rect(L,611,D,121,BG,8)
text(L+15,637,"Run the study or review the evidence",13,"B")
for x,y,label,path in [(L+15,664,"Studio guide","docs/PLANNER.md"),(L+15,688,"ABX listening protocol","docs/LISTENING.md"),
        (L+15,712,"Methods and results","research/PAPER.md"),(L+260,664,"Source and data terms","DATA_LICENSE.md"),
        (L+260,688,"Related work","PRIOR_ART.md"),(L+260,712,"Reproducibility checks","docs/REPRODUCE.md")]:
    link(x,y,label,path)
para(L,757,"Independent research using the Soundwoofer Early Access Pack. Software is licensed under Apache 2.0. Separate terms apply to the source material and derived data.",D,9.4,13,DIM)
C.save()
