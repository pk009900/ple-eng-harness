import math
# --- Frontage / count (Method 1: county 4160/20; Method 2: per frontage) ---
front={'Windmill Ln. north frontage (Phase 3 extension)':2560,
       'Phase 3 interior collector (both sides)':1180,
       'Rainbow Blvd. entry frontage (east side)':420}
tot=sum(front.values())
print('Frontage total',tot)
for k,v in front.items(): print(f' {k}: {v} lf /20 = {v/20} -> ceil {math.ceil(v/20)}')
print('Method1 aggregate 4160/20 =',tot/20)
print('Method2 sum ceil =',sum(math.ceil(v/20) for v in front.values()))
print('Yeoman stated required 208; shown 58; deficit',208-58)
print('Shown per frontage: 34+16+8=',34+16+8)
print('Required per frontage: 128+59+21=',128+59+21)
print('Addl per frontage: Windmill',128-34,'Collector',59-16,'Rainbow',21-8)
print('Avg spacing shown',4160/58,'lf/tree; required spacing 20.0')
print('Shown is %.1f%% of required'%(58/208*100))

# --- Irrigation (worksheet rates: turf 5.5 ft/yr, drip 1.0, trees 2000 gal/tree/yr) ---
# existing areas from worksheet/tabulation
turf_sf=18400; drip_sf=22200
gal_per_cf=325851/43560
turf_cf=turf_sf*5.5; drip_cf=drip_sf*1.0
print('\nTurf cf',turf_cf,'ac-ft',turf_cf/43560,'gal',turf_cf*gal_per_cf)
print('Drip cf',drip_cf,'ac-ft',drip_cf/43560,'gal',drip_cf*gal_per_cf)
for label, street in [('current',58),('revised',208)]:
    trees=street+6+10
    gal=trees*2000
    print(label,'total trees',trees,'tree gal',gal,'tree ac-ft',gal/325851)
    total_acft=turf_cf/43560+drip_cf/43560+gal/325851
    total_gal=(turf_cf+drip_cf)*gal_per_cf+gal
    print(label,'TOTAL ac-ft exact %.4f -> %.2f'%(total_acft,round(total_acft,2)),'gal %.0f'%total_gal,'check gal/325851 %.4f'%(total_gal/325851))
print('Delta trees gal',150*2000,'ac-ft',150*2000/325851)
# worksheet rounded-component method
print('Worksheet-style revised: landscape areas %.2f + trees %.2f = %.2f'%(round(turf_cf/43560+drip_cf/43560,2),round(448000/325851,2), round(turf_cf/43560+drip_cf/43560,2)+round(448000/325851,2)))
print('Exact-sum rounding revised total %.2f'%round(turf_cf/43560+drip_cf/43560+448000/325851,2))

# --- Cost (CC Uniform Unit Cost Schedule eff 1/1/2026, estimate Rev0 10/10/2026) ---
tree_price=485; emit_price=12.50
print('\nTree item 7.09 qty current 64 (58+6) extended',64*tree_price)
print('Revised qty',208+6,'extended',(208+6)*tree_price,'delta 150x485=',150*tree_price)
print('Emitter assemblies if 1/added tree 150x12.50=',150*emit_price)
base_exact=4856565.75+500000
print('Current exact total before ceiling',base_exact,'ceiling1000',math.ceil(base_exact/1000)*1000)
rev_exact=base_exact+150*tree_price
print('Revised exact (trees only)',rev_exact,'ceiling',math.ceil(rev_exact/1000)*1000)
rev2=rev_exact+150*emit_price
print('Revised exact (+emitters)',rev2,'ceiling',math.ceil(rev2/1000)*1000)
print('Delta vs $5,357,000 bond basis (trees only) ceiling diff',math.ceil(rev_exact/1000)*1000-5357000)

# --- Shade sanity (guidance streetscape defn; width scenarios) ---
print('\nShade scenarios (aggregate canopy, no overlap deduction):')
for w in (13,14,15,16):
    area=4160*w; need=0.30*area; per=need/208
    print(f' width {w}ft area {area:,}sf 30%={need:,.0f}sf per-tree {per:.0f}sf equiv dia {math.sqrt(4*per/math.pi):.1f}ft')
# planted strip area from tabulation
planted=(6850+6220)+(9120+4760)+1430
print('Tabulated streetscape planted+DG area',planted,'30pct per tree equiv dia %.1f ft'%(math.sqrt(4*(0.3*planted/208)/math.pi)))

# --- Tracker budget B-02..B-09 ---
vals=[58400,18700,14300,6500,4200,650,12000,2200]
print('\nB02-B09 subtotal',sum(vals),'10% contingency rounded -2dp',round(sum(vals)*0.1,-2),'total',sum(vals)+round(sum(vals)*0.1,-2))
