import csv, io, math, json
p="Projects/CFDME-2025-041_Ocotillo_WUI/Validation/E119_companion_sim_results.csv"
lines=[l for l in open(p) if not l.startswith("#")]
rows=list(csv.DictReader(io.StringIO(''.join(lines))))
for r in rows:
    for k in r: r[k]=float(r[k])
def cross(col,lim):
    for a,b in zip(rows,rows[1:]):
        if a[col]<lim<=b[col]:
            f=(lim-a[col])/(b[col]-a[col]); t=a['time_min']+f*(b['time_min']-a['time_min'])
            return t,f,a,b,{k:a[k]+f*(b[k]-a[k]) for k in a}
T0=21.0
out={}
for name,col,rise in [("single","T_unexposed_max_C",181.0),("average","T_unexposed_avg_C",139.0)]:
    lim=T0+rise; t,f,a,b,interp=cross(col,lim)
    out[name]={"limit_abs_C":lim,"t_interp_min":t,"t_nearest_min":round(t),"frac":f,"bracket_lo":a,"bracket_hi":b,"interp":interp}
    print(name, "lim",lim,"t",t,"nearest",round(t),"frac",f)
    print(" lo",a); print(" hi",b); print(" interp",interp)
u=math.sqrt(4**2+6**2+5**2)
print("u_val unrounded min",u,"reported",round(u))
print("D=118 E_roundedS",round(out['single']['t_interp_min'])-118,"E_exact_min",out['single']['t_interp_min']-118)
print("crit min",0.10*118,"Smax_exact min",118*1.1,"Smax_wholewithin_uval min",118+9)
print("sep test min",163-118,"sep sim nearest min",out['average']['t_nearest_min']-out['single']['t_nearest_min'],"sep exact",out['average']['t_interp_min']-out['single']['t_interp_min'])
print("test offset C",181-96,"sim offset interp C",out['single']['interp']['T_unexposed_max_C']-out['single']['interp']['T_unexposed_avg_C'])
print("sim at 118min test governance:")
a=[r for r in rows if r['time_min']==118][0]; print(a, "diff C",a['T_unexposed_max_C']-a['T_unexposed_avg_C'])
json.dump(out,open("work/figs/crossings.json","w"),indent=2)
