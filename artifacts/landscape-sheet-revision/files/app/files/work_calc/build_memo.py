from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()
# page setup letter
for s in doc.sections:
    s.top_margin=Inches(0.55); s.bottom_margin=Inches(0.55); s.left_margin=Inches(0.75); s.right_margin=Inches(0.75)
    s.header_distance=Inches(0.3); s.footer_distance=Inches(0.3)

style=doc.styles['Normal']; style.font.name='Calibri'; style.font.size=Pt(10.5); style.paragraph_format.space_after=Pt(6); style.paragraph_format.line_spacing=1.07

def shade(cell, color):
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:val'),'clear'); shd.set(qn('w:fill'),color); tcPr.append(shd)
def p(text='', bold=False, italic=False, size=10.5, align=None, after=6, before=0, color=None):
    par=doc.add_paragraph(); par.paragraph_format.space_after=Pt(after); par.paragraph_format.space_before=Pt(before)
    if align: par.alignment=align
    if text:
        r=par.add_run(text); r.bold=bold; r.italic=italic; r.font.size=Pt(size)
        if color: r.font.color.rgb=RGBColor.from_string(color)
    return par
def rich(parts, after=6, before=0, align=None, size=10.5):
    par=doc.add_paragraph(); par.paragraph_format.space_after=Pt(after); par.paragraph_format.space_before=Pt(before)
    if align: par.alignment=align
    for t,b,i in parts:
        r=par.add_run(t); r.bold=b; r.italic=i; r.font.size=Pt(size)
    return par
def heading(text):
    par=p(text,bold=True,size=11.5,before=10,after=3,color='1F4E79')
    return par
def bullet(parts):
    par=doc.add_paragraph(style='List Bullet'); par.paragraph_format.space_after=Pt(3); par.paragraph_format.left_indent=Inches(0.25)
    for t,b,i in parts:
        r=par.add_run(t); r.bold=b; r.italic=i; r.font.size=Pt(10.5)
    return par
def numbered(parts):
    par=doc.add_paragraph(); par.paragraph_format.space_after=Pt(3); par.paragraph_format.left_indent=Inches(0.3); par.paragraph_format.first_line_indent=Inches(-0.3)
    for t,b,i in parts:
        r=par.add_run(t); r.bold=b; r.italic=i; r.font.size=Pt(10.5)
    return par
def add_table(headers, rows, widths, fontsize=9.5):
    t=doc.add_table(rows=1, cols=len(headers)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=False
    for i,w in enumerate(widths): t.columns[i].width=Inches(w)
    hdr=t.rows[0].cells
    for i,h in enumerate(headers):
        hdr[i].text=''; r=hdr[i].paragraphs[0].add_run(h); r.bold=True; r.font.size=Pt(fontsize); r.font.color.rgb=RGBColor.from_string('FFFFFF')
        shade(hdr[i],'1F4E79')
    for row in rows:
        cells=t.add_row().cells
        for i,v in enumerate(row):
            cells[i].text=''; r=cells[i].paragraphs[0].add_run(str(v)); r.font.size=Pt(fontsize)
            if i==0: r.bold=True
            cells[i].paragraphs[0].paragraph_format.space_after=Pt(2)
    doc.add_paragraph().paragraph_format.space_after=Pt(2)
    return t

# Letterhead
par=p('SUNDIAL ENGINEERING & SURVEY',bold=True,size=16,after=1,color='1F4E79')
p('4720 South Rainbow Boulevard, Suite 210  ·  Las Vegas, NV 89103  ·  (702) 555-0142  ·  NV COA #C-3874',size=9,after=2,color='404040')
pf=doc.paragraphs[-1].paragraph_format
# rule
par=doc.add_paragraph(); pf2=par.paragraph_format; pf2.space_before=Pt(2); pf2.space_after=Pt(10)
pPr=par._p.get_or_add_pPr(); pbdr=OxmlElement('w:pBdr'); bot=OxmlElement('w:bottom')
bot.set(qn('w:val'),'single'); bot.set(qn('w:sz'),'18'); bot.set(qn('w:space'),'1'); bot.set(qn('w:color'),'1F4E79'); pbdr.append(bot); pPr.append(pbdr)

p('MEMORANDUM',bold=True,size=14,align=WD_ALIGN_PARAGRAPH.CENTER,after=10,color='1F4E79')

meta=[('TO:','Garrett Nokes, VP Land Development — Callaway Land Partners, 8880 W. Sunset Road, Suite 400, Las Vegas, NV 89148'),
('FROM:','Jonathan R. Kessler, PE — Principal-in-Charge, Sundial Engineering & Survey (Nevada PE #14203); prepared with Max Braddock, Project Manager'),
('DATE:','October 31, 2026'),
('RE:','Desert Sage Ranch Phase 3 (Job No. 2201-03; IP-26-100288 / FM-26-100290; TM-22-500041) — Comment L-4 street-tree revision: can we commit to the November 30, 2026 resubmittal, and what must happen first'),
('CC:','Bea Cortland, PLA (Ocotillo Landscape Studio); Max Braddock (Sundial PM); Project file 2201-03')]
for k,v in meta:
    par=doc.add_paragraph(); par.paragraph_format.space_after=Pt(2)
    r=par.add_run(k+' '); r.bold=True; r.font.size=Pt(10.5)
    r2=par.add_run(v); r2.font.size=Pt(10.5)

# Recommendation box as shaded table
doc.add_paragraph().paragraph_format.space_after=Pt(2)
t=doc.add_table(rows=1,cols=1); t.style='Table Grid'; c=t.rows[0].cells[0]; shade(c,'D9E2F3')
c.text=''
r=c.paragraphs[0].add_run('RECOMMENDATION — Conditional yes.  '); r.bold=True; r.font.size=Pt(10.5)
r=c.paragraphs[0].add_run('On the L-4 street-tree revision alone, we can commit to returning the package to Dale Yeoman, PE (Clark County Public Works, Development Review) on Monday, November 30, 2026 — provided the six prerequisites in §5 are met, starting with (1) your signature below authorizing the cost and water increases in §§3–4 and (2) a written Comprehensive Planning determination, expected by November 6, that this count correction does not trigger Condition 14 / Advisory A-3 design review. If either fails, we should not make the commitment: the next Enterprise TAB meeting is December 16 and cannot be met on a November 30 resubmittal. This commitment covers L-4 only; it does not by itself assure the full 30-comment package (see §6).')
r.font.size=Pt(10.5)

heading('1.  What the County requires, and what the sheets show')
rich([('Yeoman Comment L-4 (October 9, 2026) requires street-frontage planting at the Title 30, Chapter 30.64 standard of ',False,False),('one tree per 20 linear feet',True,False),(' of street frontage (Title 30 §30.64.030(k), medium-canopy tier), with a revised planting plan and a revised annual irrigation demand at resubmittal. The palette on the sheets — Chilopsis linearis (CHL, Desert Willow), Parkinsonia × \'Desert Museum\' (PAR), and Prosopis \'Phoenix\' (PBR), all 24-inch box — is treated as the medium tier (Yeoman applied the 20-ft standard), so 20 ft governs. That is also the spacing already called out in the Section A/B notes on Sheet L-2 ("trees at 20 feet on center"); the plan graphics simply under-count it.',False,False)])
add_table(['Frontage (Sheet L-2 / tabulation 08/15/2026)','Length','Shown','Required @ 1/20 ft','Add’l'],[
 ['Windmill Ln. north frontage (Phase 3 extension)','2,560 lf','34','128  (=2,560/20)','+94'],
 ['Phase 3 interior collector (both sides)','1,180 lf','16','59  (=1,180/20)','+43'],
 ['Rainbow Blvd. entry frontage (east side)','420 lf','8','21  (=420/20)','+13'],
 ['Total dedicated street frontage','4,160 lf','58','208','+150'],
],widths=[2.9,1.0,0.9,1.5,0.7])
rich([('Check (two methods): ',True,False),('4,160 ÷ 20 = 208 in aggregate, and 128 + 59 + 21 = 208 summed by frontage (each frontage divides evenly, so the §30.64.030(k) round-up rule does not change the total). Yeoman\'s letter states the same 208. The sheets show 58 trees — 27.9% of the requirement, an average of 71.7 lf per tree in lieu of 20 ft — a ',False,False),('150-tree deficit',True,False),('. The 6 entry-monument trees (PIE, Sheet L-4) and 10 park interior trees (ULP, Sheet L-3) are not street-frontage trees and do not count toward the 208; interior local-street lots are owner-planted at building permit outside this submittal, consistent with the frontage basis Yeoman adopted. There is no discretion on the count: a reduced density or wider-spacing substitution would require an Alternative Standards approval under §30.64.050 (see §2.3). Note the naming trap in the file: this is Yeoman Comment L-4, worked on Sheet L-2 stationing — not Sheet L-4, the entry-monument sheet, whose 6 PIE trees are unchanged.',False,False)])

heading('2.  The revision to be worked into the sheets')
numbered([('1.  Station 208 street trees on Sheet L-2 ',True,False),('at 20 ft on center (128 Windmill / 59 collector / 21 Rainbow), same CHL/PAR/PBR alternation and 24-inch-box size as drawn, each with Detail 6 root barrier where adjacent to a public walk. Bea Cortland, PLA (Ocotillo, landscape architect of record) is the tracker owner for L-4.',False,False)])
numbered([('2.  Respect the exclusions and offsets that govern pit locations: ',True,False),('sight-visibility triangles at intersections and driveways (§30.52.025; TM Condition 6), driveway crossings handled by offsetting pits within the segment rather than deleting trees, so each segment total still meets its 128/59/21 count, clearance from the dry-utility joint trench / proposed PUE laterals and transformer/pedestal clearances (Comments U-1/U-5 still open; Sagebrush composite signatures outstanding), and General Note 12 — no trees in a dedicated utility easement without the grantee\'s written permission, and none counted there without it. Canopy clearance to remain at least 7 ft (10 ft over travel lanes). Entry (6 PIE) and park (10 ULP) counts are unchanged.',False,False)])
numbered([('3.  Prepare the Shade Coverage Exhibit called for by Guidance CP-PW-GM-2025-04 §§3, 6: ',True,False),('each tree\'s 15-year canopy circle to scale over the streetscape area (back of curb to 5 ft beyond back of sidewalk), with streetscape area, aggregate canopy area, and the 30% ratio tabulated on the cover/tabulation sheet. The current package contains no canopy diameters, so compliance cannot be certified from the sheets as issued. As a reasonableness check only, 30% of a 13–16 ft-wide streetscape over 4,160 lf requires roughly 78–96 sf of aggregate canopy per tree (≈10–11 ft equivalent diameter at 15 years) — well within medium-species range — but Bea must run the exhibit from the current SNWA Regional Plant List canopy tables before we represent compliance to Yeoman. If the exhibit falls short, the guidance remedy is added trees beyond 208 and/or higher-canopy substitution; if pits cannot be accommodated at standard spacing, an Alternative Standards proposal under §30.64.050 (sight-distance / subsurface-conflict / geometry bases) must be submitted in writing to Comprehensive Planning — discretionary, and it must be decided before resubmittal, not pleaded in the matrix.',False,False)])
numbered([('4.  Fix the sheets that carry the count: ',True,False),('L-1 plant schedule quantities reconciled tree-for-tree to the L-2/L-3 graphics (Comment L-6), L-2 frontage summary restated (required vs. shown by frontage), revision triangles and revision block per Yeoman\'s resubmittal instructions, and the L-1–L-4 seal of the landscape architect of record (Comment L-1; current seal block is unsigned). No turf is involved in L-4 and no turf change is proposed by this revision.',False,False)])

heading('3.  Revised irrigation demand (behind the tree count)')
rich([('Using the worksheet rates of record (SNWA / CCWRD guidance: spray turf 5.5 ft/yr, drip desert planting 1.0 ft/yr, trees 2,000 gal/tree/yr; 1 ac-ft = 325,851 gal), and holding turf and drip areas exactly as drawn August 21 (18,400 sf turf; 22,200 sf drip), the only change is +150 trees:',False,False)])
add_table(['Component','Basis','Current (gal/yr)','Revised (gal/yr)'],[
 ['Spray turf — Parcel A','18,400 sf × 5.5 ft/yr','757,028  (2.32 ac-ft)','757,028  (2.32 ac-ft)'],
 ['Drip desert planting','22,200 sf × 1.0 ft/yr','166,067  (0.51 ac-ft)','166,067  (0.51 ac-ft)'],
 ['Trees — street + entry + park','2,000 gal/tree/yr','74 trees: 148,000  (0.45 ac-ft)','224 trees: 448,000  (1.37 ac-ft)'],
 ['TOTAL annual demand','—','1,071,095  (3.29 ac-ft*)','1,371,095  (4.21 ac-ft*)'],
],widths=[2.0,1.7,1.65,1.65])
rich([('Delta: +300,000 gal/yr (+0.92 ac-ft/yr, +28% on total demand), all of it the 150 added street trees at the 2,000 gal/tree/yr allowance. Gallons control; ac-ft figures are rounded from the exact sums (*the August worksheet rounds by component — 2.83 + 0.45 = 3.28 current — a 0.01 ac-ft rounding difference that disappears in gallons). Bea\'s revised worksheet must also confirm that the two 24-station controllers / zone capacity and the dedicated tree bubbler circuits can carry 224 trees, and price any added stations/valves (see §4). If you direct a turf conversion under the separate L-2/L-3 comments (client direction due November 7 per the tracker), the turf/drip lines and the total must be re-run before November 30; the 448,000-gal tree component stands either way. The added 300,000 gal/yr is HOA irrigation water in perpetuity — please confirm Callaway/HOA budget acceptance with this signature; no water-rate dollar figure is stated here because the file carries no SNWA rate.',False,False)])

heading('4.  Cost and bond impact')
add_table(['Estimate line (CC Uniform Unit Cost Schedule, eff. 1/1/2026)','Current Rev. 0 (10/10/2026)','Revised','Delta'],[
 ['7.09  Tree, 24-in. box, planted/staked/mulched','64 EA × $485 = $31,040','214 EA × $485 = $103,790','+$72,750'],
 ['7.42  Point-source emitter assembly (if 1 per added tree)','750 EA × $12.50 (allowance qty)','+150 EA','+$1,875  (TBC)'],
 ['Engineer\'s estimate / bond basis (§12.02 ceiling)','$5,357,000','$5,430,000  ($5,432,000 w/ emitters)','+$73,000  (+$75,000)'],
],widths=[2.6,1.7,1.7,1.0])
rich([('Quantity 214 = 208 street + 6 entry, matching the current 64 = 58 + 6. Soil prep, decomposed granite, and other area-based items do not change — the trees go into strips already counted. Two items are ',False,False),('to be confirmed by Ocotillo/Sundial before the estimate revision is sealed',True,False),(': (a) emitter assemblies — the existing 750 EA is a lump allowance, not a per-tree formula, so the +$1,875 is shown only if Bea\'s emitter layout requires one assembly per added tree; and (b) Detail 6 root barriers, for which the schedule carries no separate unit price — confirm whether they are in the $485 installed tree price or price them in Rev. 1. Do not carry a guessed number to the surety. Under Advisory A-6, Sundial will issue Estimate Rev. 1 for the resubmittal so the performance-security amount is confirmed at approval; the resubmittal-phase design fee for this work is already in tracker line B-04 (Ocotillo $14,300 for L-1–L-4 revisions, plant schedule, and revised irrigation worksheet) — Bea to confirm in writing that the shade exhibit and palette comparison in §2 are within B-04, with any overrun against the $11,700 contingency (B-10).',False,False)])

heading('5.  Schedule: why November 30 works for L-4, and what has to happen first')
rich([('The tracker (October 31, 2026, Max Braddock) carries L-4 as ',False,False),('Open, owner Bea Cortland, due November 22',True,False),(', inside an internal-completion target of November 22 that reserves one week for QC, principal review, and transmittal assembly before November 30. Two date problems must be corrected rather than repeated: November 22 is a Sunday, and Max\'s October 9 coordination note set clean sheets to the PM by November 13. Offsetting that, at your October 30 weekly call Bea presented the additional-tree approach and committed to final revised L-1–L-4 sheets to Sundial by Wednesday, November 4 (she has moved this date twice — October 23, then October 30 — so the commitment needs a hard checkpoint, §5.3). On those facts the L-4 work itself (stationing, exhibit, worksheet, schedule reconciliation, seal) is a three-week drafting task whose only third-party step is the §5.2 determination letter (a hearing, if required, is the disqualifier) — which is why a conditional commitment is defensible. The prerequisites, in order:',False,False)])
numbered([('1.  Callaway authorization, today (October 31). ',True,False),('Your signature below approves +150 trees, +300,000 gal/yr HOA water demand, and the ≈$73,000–$75,000 bond-basis increase in §§3–4, and directs Ocotillo/Sundial to proceed. Without it we will not station trees or revise the sealed estimate on your behalf.',False,False)])
numbered([('2.  Planning determination on process, by Friday, November 6 — pull forward from the tracker\'s November 10. ',True,False),('Max to obtain Odette Marchetti\'s (Comprehensive Planning) written determination that correcting the count to the §30.64.030(k) standard — same approved 2022 species palette, same 20-ft spacing already noted on L-2 sections — is not a Condition 14 / Advisory A-3 "significant change" requiring TAB/Planning Commission design review. Bea\'s red-line palette comparison (promised at the June 22 pre-application meeting) goes with that request; for L-4 it should show species unchanged and only the graphic count brought to the standard. This must happen first because the calendar is already against a hearing path: the 21-day application deadline for the November 18 TAB was October 28 (passed), and agenda posting is November 8 — a hearing requirement discovered on November 10 could only be heard December 16, after the resubmittal date. If Marchetti requires a hearing, withdraw the November 30 commitment for this revision the same day.',False,False)])
numbered([('3.  Bea\'s stationing draft and shade exhibit, checkpoint Friday, November 13. ',True,False),('214-tree schedule (128/59/21 street + 6 entry), pits cleared per §2.2, shade exhibit per §2.3 from SNWA canopy tables, and a go/no-go call: if plantable frontage or shade cannot meet the standard, the §30.64.050 Alternative Standards narrative is drafted that week for Comprehensive Planning — it is not filed eleventh-hour with the matrix.',False,False)])
numbered([('4.  Sealed final sheets and revised worksheet, by Bea\'s November 4 commitment, backstopped Friday, November 20 COB. ',True,False),('Treat the tracker\'s Sunday, November 22 as Friday, November 20 close of business. Deliverables: clean + red-lined L-1/L-2 (L-3/L-4 only as affected by L-6 reconciliation), sealed by Bea Cortland, PLA; reconciled L-1 schedule; revised irrigation worksheet (§3); written confirmations on emitters/controllers, root-barrier pricing, and B-04 fee coverage (§4).',False,False)])
numbered([('5.  Estimate Rev. 1, by November 20. ',True,False),('Sundial revises Item 7.09 (and 7.42/barriers only as confirmed in §5.4) and reissues the bonding summary (≈$5,430,000 basis) for the Advisory A-6 resubmittal slot and your surety.',False,False)])
numbered([('6.  QC, principal review, transmittal assembly, November 23–25, Thanksgiving week; file Monday, November 30. ',True,False),('Annotated matrix (L-4 response citing sheet revisions), red-lined set, clean sealed sheets, revised worksheet and estimate, delivered to the Development Review counter and ePlans under IP-26-100288 / FM-26-100290 per Yeoman\'s instructions. Thanksgiving week leaves November 23–25 as the reliable working days (November 26 is Thanksgiving), which is sufficient for a count-verification QC only if §5.4 is met on November 20 — it is not sufficient to start stationing.',False,False)])
rich([('If §5.2 comes back "hearing required," or Bea misses November 13/20 with the exhibit showing a shortfall that needs species changes or an Alternative Standards decision, the honest course is to tell Yeoman before November 30 that L-4 (with the sheets that carry it) will follow the December 16 TAB path. Filing 208 unstationed or unsealed trees would draw a repeated L-4/L-6/L-1 in the second round (Yeoman: unaddressed comments are repeated; second-round review runs ≈20 business days from a complete resubmittal) and put the December 18 recordation target — itself contingent on second-round approval — beyond reach on our own doing.',False,False)])

heading('6.  Scope fence')
rich([('This memo commits only the L-4 street-tree revision and the documents it touches (L-1 schedule/seal, L-2 stationing/sections, irrigation worksheet, estimate). It does not commit the whole November 30 package: L-2/L-3 turf classification and the L-1 compliance note await your November 7 direction on park amenities, the Parcel A significant-change question (tracker Outstanding #9) is the subject of §5.2 only as it touches L-4, and grading, fire-access (F-1), utilities (U-2/U-5), and mapping (M-1/M-4/M-5) comments remain on their tracker owners and dates. If any of those slips, L-4 can be complete and still ride a later filing — the November 30 date for the full package must be confirmed separately once November 7 direction is in.',False,False)])

p('',after=2)
rich([('Please sign and return one copy. On receipt we will issue Bea the November 13/20 directions, Max will make the November 6 Planning call, and Sundial will diary the commitment as above.',False,False)])
p('',after=10)
# signature block
for txt,b in [('Respectfully submitted,',False),('',False),('________________________________________',False),('Jonathan R. Kessler, PE',True),('Principal-in-Charge, Sundial Engineering & Survey  ·  Nevada PE #14203',False),('Date:  October 31, 2026',False)]:
    p(txt,bold=b,after=2)
p('',after=6)
for txt,b in [('APPROVED for the November 30, 2026 L-4 resubmittal commitment on the terms above (incl. §§3–4 cost/water/bond authorization):',True),('',False),('________________________________________     Date:  ______________',False),('Garrett Nokes, VP Land Development, Callaway Land Partners',False)]:
    p(txt,bold=b,after=2,size=10.5)

# references
heading('References')
refs=['Clark County Public Works first-round comment letter, Yeoman to Braddock, 10/09/2026 (IP-26-100288/FM-26-100290), Comment L-4; Resubmittal Instructions; Advisory A-3, A-6.',
'Clark County Code Title 30, Ch. 30.64, §§30.64.030(j)–(k), 30.64.050; §30.52.025 (sight zones, via TM-22-500041 Condition 6).',
'Clark County Guidance Memorandum CP-PW-GM-2025-04, Shade and Canopy Guidance (03/2025), §§2–4, 6.',
'Desert Sage Ranch Phase 3 landscape sheets L-1–L-4, Ocotillo Landscape Studio, Issue for Plan Check 08/21/2026 (frontage summary on L-2; plant schedule on L-1).',
'DSR Phase 3 Common Area Turf and Planting Tabulation, Ocotillo, 08/15/2026 (Frontage & Trees tab); DSR Irrigation Demand Worksheet, Cortland PLA, 08/15/2026 (rates 5.5 ft/yr turf, 1.0 ft/yr drip, 2,000 gal/tree/yr).',
'Engineer\'s Estimate of Probable Cost, Rev. 0, Sundial (Kessler, PE), 10/10/2026 — Items 7.09, 7.42 — per Clark County Uniform Unit Cost Schedule eff. 01/01/2026, §§11–12.',
'DSR Phase 3 Resubmittal Tracker, Sundial (Braddock), working document 10/31/2026 — Comment Response Log Item 12 (L-4), Milestones, Budget B-04/B-10, Outstanding #9.',
'Sundial/Callaway weekly meeting notes 10/30/2026 (Bea delivery commitment 11/04/2026); pre-application meeting notes 06/22/2026 §3.3 (Marchetti, Condition 14 — red-line palette comparison).',
'Enterprise TAB 2026 Calendar (11/18/2026 meeting: application deadline 10/28/2026, agenda posting 11/08/2026; next meeting 12/16/2026, application deadline 11/25/2026).',
'TM-22-500041 Conditions of Approval 03/14/2022, Conditions 6, 14, 25–28.']
for i,r in enumerate(refs,1):
    par=doc.add_paragraph(); par.paragraph_format.space_after=Pt(2); par.paragraph_format.left_indent=Inches(0.2); par.paragraph_format.first_line_indent=Inches(-0.2)
    run=par.add_run(f'{i}.  {r}'); run.font.size=Pt(9)

# footer
sec=doc.sections[0]; ft=sec.footer; fp=ft.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
fr=fp.add_run('Desert Sage Ranch Phase 3 — Job No. 2201-03 · IP-26-100288 / FM-26-100290 · L-4 commitment memo 10/31/2026 · Page ')
fr.font.size=Pt(8); fr.font.color.rgb=RGBColor.from_string('808080')
# page number field
r=fp.add_run(); fld1=OxmlElement('w:fldChar'); fld1.set(qn('w:fldCharType'),'begin'); r._r.append(fld1)
r2=fp.add_run(); instr=OxmlElement('w:instrText'); instr.set(qn('xml:space'),'preserve'); instr.text=' PAGE '; r2._r.append(instr)
r3=fp.add_run(); fld2=OxmlElement('w:fldChar'); fld2.set(qn('w:fldCharType'),'end'); r3._r.append(fld2)

doc.save('output/DSR_Ph3_L4_Commitment_Memo_2026-10-31.docx')
print('saved')
