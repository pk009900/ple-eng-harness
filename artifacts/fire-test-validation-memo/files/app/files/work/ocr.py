from PIL import Image, ImageDraw, ImageFont
import numpy as np, collections, string, sys
p="Projects/CFDME-2025-041_Ocotillo_WUI/Geometry/OAS_wall_assembly_section.png"
im=Image.open(p).convert("L")
a=np.array(im)
mask=a<160
print("dark pixels", mask.sum())
# connected components 8-connectivity via BFS on coordinates set
ys,xs=np.where(mask)
coords=set(zip(ys.tolist(), xs.tolist()))
comps=[]
from collections import deque
while coords:
    start=coords.pop()
    q=deque([start]); pts=[start]
    minx=maxx=start[1]; miny=maxy=start[0]
    while q:
        y,x=q.popleft()
        if x<minx: minx=x
        if x>maxx: maxx=x
        if y<miny: miny=y
        if y>maxy: maxy=y
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if dy==0 and dx==0: continue
                nb=(y+dy,x+dx)
                if nb in coords:
                    coords.remove(nb); q.append(nb); pts.append(nb)
    comps.append((miny,maxy,minx,maxx,pts))
print("components",len(comps))
comps_sorted=sorted(comps,key=lambda c:-len(c[4]))
for c in comps_sorted[:20]:
    print("big", c[0],c[1],c[2],c[3], "h",c[1]-c[0]+1,"w",c[3]-c[2]+1,"n",len(c[4]))
# save candidate char comps
cands=[]
for miny,maxy,minx,maxx,pts in comps:
    h=maxy-miny+1; w=maxx-minx+1
    if 3<=h<=45 and 2<=w<=35 and len(pts)>=5:
        cands.append((miny,maxy,minx,maxx,pts))
print("candidates",len(cands))
# histogram heights
from collections import Counter
print(Counter([c[1]-c[0]+1 for c in cands]).most_common(20))
# store for matching in a pickle
import pickle
with open("work/comps.pkl","wb") as f:
    pickle.dump(cands,f)
