from PIL import Image, ImageDraw, ImageFont
import numpy as np, pickle, collections, sys
cands=pickle.load(open("work/comps.pkl","rb"))
def render_char(ch, bold=False, size=48):
    path="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    f=ImageFont.truetype(path, size)
    im=Image.new("L",(140,140),255)
    d=ImageDraw.Draw(im); d.text((10,10),ch,font=f,fill=0)
    a=np.array(im)<160
    ys,xs=np.where(a)
    if len(ys)==0: return None
    return a[ys.min():ys.max()+1, xs.min():xs.max()+1]
charset=[chr(c) for c in range(32,127)]+["°","×","—","–","·","±","≤","≥","µ","Δ","’"]
templates=[]
for bold in (False,True):
    for ch in charset:
        bm=render_char(ch,bold)
        if bm is not None: templates.append((ch,bold,bm))
def resize_bm(bm,h,w):
    im=Image.fromarray((255-bm.astype(np.uint8)*255)).resize((w,h), Image.LANCZOS)
    return np.array(im)<160
cache={}
def match(comp):
    miny,maxy,minx,maxx,pts=comp
    h=maxy-miny+1; w=maxx-minx+1
    bm=np.zeros((h,w),bool)
    for y,x in pts: bm[y-miny,x-minx]=True
    best=[]
    for ch,bold,tbm in templates:
        th,tw=tbm.shape
        ar_c=w/h; ar_t=tw/th
        if ar_t/ar_c>1.7 or ar_c/ar_t>1.7: continue
        rbm=resize_bm(tbm,h,w)
        inter=np.logical_and(bm,rbm).sum(); union=np.logical_or(bm,rbm).sum()
        best.append((inter/union,ch))
    best.sort(reverse=True)
    return best[:2]

# filter candidates likely text: h>=7, density 0.15-0.85, w<=35
sel=[]
for c in cands:
    miny,maxy,minx,maxx,pts=c
    h=maxy-miny+1; w=maxx-minx+1
    dens=len(pts)/(h*w)
    if h>=7 and dens>=0.12:
        sel.append(c)
print("sel",len(sel), file=sys.stderr)
# line clustering by ycenter
sel=sorted(sel, key=lambda c: ((c[0]+c[1])/2, c[2]))
lines=[]
for c in sel:
    yc=(c[0]+c[1])/2; h=c[1]-c[0]+1
    placed=False
    for L in lines:
        # if yc within [Lmin-2, Lmax+2] or close
        if L['min']-3 <= yc <= L['max']+3:
            L['comps'].append(c); L['min']=min(L['min'],c[0]); L['max']=max(L['max'],c[1]); placed=True; break
    if not placed:
        lines.append({'min':c[0],'max':c[1],'comps':[c]})
lines=sorted(lines, key=lambda L: L['min'])
with open("work/drawing_ocr.txt","w") as out:
    for L in lines:
        if len(L['comps'])<2: continue
        comps=sorted(L['comps'], key=lambda c:c[2])
        # skip lines that are probably hatch geometry: many comps evenly spaced? still output, we'll review
        text=""; details=[]
        prevx=None; prevh=None
        for c in comps:
            miny,maxy,minx,maxx,pts=c
            h=maxy-miny+1
            best=match(c)
            if not best: continue
            iou,ch=best[0]
            if prevx is not None:
                gap=minx-prevx
                # threshold adaptive ~0.45*h
                if gap> max(6,0.5*h):
                    text+=" "
                elif gap>3:
                    # possible space in small font? keep none, note?
                    pass
            text+=ch
            details.append((minx,maxx,miny,maxy,round(float(iou),2),ch,best[1][1] if len(best)>1 else ''))
            prevx=maxx
        # average iou
        avg=sum(d[4] for d in details)/max(len(details),1)
        out.write(f"\nLINE y={L['min']}-{L['max']} n={len(comps)} avgIoU={avg:.2f}\n{text}\n")
        #print
        print(f"y={L['min']}-{L['max']} n={len(comps)} avg={avg:.2f} :: {text}")
