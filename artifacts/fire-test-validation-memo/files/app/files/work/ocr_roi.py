from PIL import Image, ImageDraw, ImageFont
import numpy as np, pickle, sys
cands=pickle.load(open("work/comps.pkl","rb"))
def render_char(ch, bold=False, size=48):
    path="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    f=ImageFont.truetype(path, size)
    im=Image.new("L",(140,140),255)
    d=ImageDraw.Draw(im); d.text((10,10),ch,font=f,fill=0)
    a=np.array(im)<160
    ys,xs=np.where(a)
    return a[ys.min():ys.max()+1, xs.min():xs.max()+1] if len(ys) else None
charset=[chr(c) for c in range(32,127)]+["°","×","—","–","·","±","≤","≥"]
templates=[]
for bold in (False,True):
    for ch in charset:
        bm=render_char(ch,bold)
        if bm is not None: templates.append((ch,bm))
def resize_bm(bm,h,w):
    return np.array(Image.fromarray((255-bm.astype(np.uint8)*255)).resize((w,h), Image.LANCZOS))<160
def match(comp, rot=False):
    miny,maxy,minx,maxx,pts=comp
    h=maxy-miny+1; w=maxx-minx+1
    bm=np.zeros((h,w),bool)
    for y,x in pts: bm[y-miny,x-minx]=True
    if rot: bm=np.rot90(bm)  # try CCW?
    hh,ww=bm.shape
    best=[]
    for ch,tbm in templates:
        th,tw=tbm.shape
        if tw/th/(ww/hh)>1.7 or (ww/hh)/(tw/th)>1.7: continue
        rbm=resize_bm(tbm,hh,ww)
        inter=np.logical_and(bm,rbm).sum(); union=np.logical_or(bm,rbm).sum()
        best.append((inter/union,ch))
    best.sort(reverse=True)
    return best[:2]

sel=[]
for c in cands:
    miny,maxy,minx,maxx,pts=c
    h=maxy-miny+1; w=maxx-minx+1; dens=len(pts)/(h*w)
    if h>=6 and dens>=0.12 and w<=40:
        sel.append(c)

def ocr_pool(pool, label):
    # cluster by ycenter tight 6px, then split by x gaps >40
    pool=sorted(pool, key=lambda c: ((c[0]+c[1])/2, c[2]))
    lines=[]
    for c in pool:
        yc=(c[0]+c[1])/2
        found=None
        for L in lines:
            if abs(yc-L['yc'])<6:
                found=L; break
        if found is None:
            lines.append({'yc':yc,'comps':[c]})
        else:
            found['comps'].append(c)
            # update yc as median-ish mean
            found['yc']=sum((x[0]+x[1])/2 for x in found['comps'])/len(found['comps'])
    print(f"\n##### {label} lines={len(lines)} #####")
    for L in sorted(lines, key=lambda x:x['yc']):
        comps=sorted(L['comps'], key=lambda c:c[2])
        # split by x gap >45
        segments=[]; cur=[comps[0]]
        for c in comps[1:]:
            if c[2]-cur[-1][3]>45:
                segments.append(cur); cur=[c]
            else: cur.append(c)
        segments.append(cur)
        for seg in segments:
            if len(seg)<2: continue
            text=""; prevx=None; ious=[]
            for c in seg:
                miny,maxy,minx,maxx,pts=c; h=maxy-miny+1
                best=match(c); iou,ch=best[0]
                if prevx is not None and minx-prevx>max(5,0.45*h): text+=" "
                text+=ch; ious.append(round(float(iou),2)); prevx=maxx
            avg=sum(ious)/len(ious)
            y0=min(c[0] for c in seg); y1=max(c[1] for c in seg); x0=min(c[2] for c in seg); x1=max(c[3] for c in seg)
            print(f"y{y0}-{y1} x{x0}-{x1} n={len(seg)} avg={avg:.2f} :: {text}")

# ROIs
rois=[
 ("TOP header", 0,130,0,1600),
 ("DETAIL A label+annotations",130,260,0,1600),
 ("DETAIL A wall labels",260,760,0,1600),
 ("DETAIL B left",840,1750,0,780),
 ("DETAIL B right notes",840,1750,780,1600),
 ("BOTTOM title block",1750,2000,0,1600),
]
for label,y0,y1,x0,x1 in rois:
    pool=[c for c in sel if y0<=c[0]<=y1 and x0<=c[2]<=x1]
    ocr_pool(pool,label)
