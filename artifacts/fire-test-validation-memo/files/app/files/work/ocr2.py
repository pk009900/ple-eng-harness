from PIL import Image, ImageDraw, ImageFont
import numpy as np, pickle, collections

cands=pickle.load(open("work/comps.pkl","rb"))

def render_char(ch, bold=False, size=48):
    path="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    f=ImageFont.truetype(path, size)
    im=Image.new("L",(120,120),255)
    d=ImageDraw.Draw(im); d.text((10,10),ch,font=f,fill=0)
    a=np.array(im)<160
    ys,xs=np.where(a)
    if len(ys)==0: return None
    return a[ys.min():ys.max()+1, xs.min():xs.max()+1]

charset=[]
for code in range(32,127):
    charset.append(chr(code))
charset+=["°","×","—","–","·","±","≤","≥","µ","Δ"]
templates=[]
for bold in (False,True):
    for ch in charset:
        bm=render_char(ch,bold)
        if bm is not None:
            templates.append((ch,bold,bm))

def resize_bm(bm,h,w):
    im=Image.fromarray((255-bm.astype(np.uint8)*255))
    im2=im.resize((w,h), Image.LANCZOS)
    return np.array(im2)<160

def match(comp):
    miny,maxy,minx,maxx,pts=comp
    h=maxy-miny+1; w=maxx-minx+1
    bm=np.zeros((h,w),bool)
    for y,x in pts: bm[y-miny,x-minx]=True
    best=[]
    for ch,bold,tbm in templates:
        th,tw=tbm.shape
        # aspect ratio penalty prefilter
        ar_comp=w/h; ar_t=tw/th
        if ar_t/ar_comp>1.6 or ar_comp/ar_t>1.6: 
            continue
        rbm=resize_bm(tbm,h,w)
        inter=np.logical_and(bm,rbm).sum()
        union=np.logical_or(bm,rbm).sum()
        iou=inter/union if union else 0
        best.append((iou,ch,bold))
    best.sort(reverse=True)
    return best[:3], bm

# test title region y 30-60
sel=[c for c in cands if 30<=c[0]<=60 and c[1]-c[0]+1>=8]
sel=sorted(sel,key=lambda c:c[2])
print("title comps",len(sel))
out=""
prevx=None
for c in sel:
    best,bm=match(c)
    ch=best[0][1] if best else '?'
    gap=c[2]-prevx if prevx is not None else 0
    if prevx is not None and gap>8:
        out+=" "
    out+=ch
    prevx=c[3]
    print(c[2],c[3],c[1]-c[0]+1,best)
print("LINE:",out)
