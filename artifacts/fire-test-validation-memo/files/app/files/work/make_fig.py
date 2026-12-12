from PIL import Image, ImageDraw, ImageFont
import csv, io
W,H=1700,950
img=Image.new("RGB",(W,H),"white")
d=ImageDraw.Draw(img)
F="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(sz,b=False): return ImageFont.truetype(FB if b else F,sz)
lines=[l for l in open("Projects/CFDME-2025-041_Ocotillo_WUI/Validation/E119_companion_sim_results.csv") if not l.startswith("#")]
rows=list(csv.DictReader(io.StringIO(''.join(lines))))
ts=[float(r['time_min']) for r in rows]
avg=[float(r['T_unexposed_avg_C']) for r in rows]
mx=[float(r['T_unexposed_max_C']) for r in rows]
# plot area
x0,y0,x1,y1=190,90,1620,760
tmin,tmax=0,180
vmin,vmax=0,280
def X(t): return x0+(t-tmin)/(tmax-tmin)*(x1-x0)
def Y(v): return y1-(v-vmin)/(vmax-vmin)*(y1-y0)
# grid + axes
d.rectangle([x0,y0,x1,y1],outline="black",width=3)
for t in range(0,181,30):
    d.line([(X(t),y1),(X(t),y1+10)],fill="black",width=2)
    d.text((X(t)-18,y1+16),f"{t} min",font=font(22),fill="black")
for v in range(0,281,40):
    d.line([(x0-10,Y(v)),(x0,Y(v))],fill="black",width=2)
    d.text((x0-78,Y(v)-12),f"{v} °C",font=font(22),fill="black")
# limit lines
d.line([(x0,Y(202)),(x1,Y(202))],fill=(200,0,0),width=3)
d.text((x1-430,Y(202)-34),"single-point limit 202.0 °C (= 21.0 °C + 181 °C)",font=font(22,True),fill=(200,0,0))
d.line([(x0,Y(160)),(x1,Y(160))],fill=(0,90,180),width=3)
d.text((x1-430,Y(160)+10),"average limit 160.0 °C (= 21.0 °C + 139 °C)",font=font(22,True),fill=(0,90,180))
# test verticals
for t,lab,col in [(118,"test single-point\n118 min", (120,120,120)),(163,"test average\n163 min",(120,120,120))]:
    for yy in range(int(y0),int(y1),28):
        d.line([(X(t),yy),(X(t),min(yy+16,y1))],fill=col,width=3)
# curves
for series,col,wd in [(mx,(200,0,0),4),(avg,(0,90,180),4)]:
    pts=[(X(t),Y(v)) for t,v in zip(ts,series)]
    d.line(pts,fill=col,width=wd,joint="curve")
# crossing markers interpolated
for t,v,col in [(130.9375,202,(200,0,0)),(176.1,160,(0,90,180))]:
    cx,cy=X(t),Y(v); r=14
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=col,width=5)
    d.line([(cx-r,cy-r),(cx+r,cy+r)],fill=col,width=4)
    d.line([(cx-r,cy+r),(cx+r,cy-r)],fill=col,width=4)
d.text((X(130.9375)-330,Y(202)-95),"sim. single-point crossing\n130.94 min → 131 min",font=font(24,True),fill=(200,0,0))
d.text((X(176.1)-360,Y(160)-105),"sim. average crossing\n176.1 min → 176 min",font=font(24,True),fill=(0,90,180))
d.text((X(118)+12,120),"test\n118 min",font=font(22),fill=(90,90,90))
d.text((X(163)+12,120),"test\n163 min",font=font(22),fill=(90,90,90))
# titles / legend
d.text((x0,25),"Figure 1 — E119 companion simulation: unexposed-face temperatures vs. criteria",font=font(28,True),fill="black")
d.line([(x0+20,830),(x0+120,830)],fill=(200,0,0),width=5)
d.text((x0+140,812),"T_unexposed_max_C — maximum (single-point analog)",font=font(24),fill="black")
d.line([(x0+20,875),(x0+120,875)],fill=(0,90,180),width=5)
d.text((x0+140,857),"T_unexposed_avg_C — mean (nine-TC average analog)",font=font(24),fill="black")
d.text((x1-520,825),"Dashed verticals: certified test crossings (Red Butte RBFMT-25-0918)",font=font(22),fill=(90,90,90))
img.save("work/figs/e119_crossings.png")
print("saved")
