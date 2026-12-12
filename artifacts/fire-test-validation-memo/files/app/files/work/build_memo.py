#!/usr/bin/env python3
"""Build CFDME-2025-041 E119 validation memo (Word) -> output/"""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = "output/CFDME-2025-041_E119_validation_memo_20251010.docx"
FIG = "work/figs/e119_crossings.png"

doc = Document()

# -- page & styles --
for s in doc.sections:
    s.top_margin = Inches(0.7); s.bottom_margin = Inches(0.7)
    s.left_margin = Inches(0.85); s.right_margin = Inches(0.85)
st = doc.styles["Normal"]
st.font.name = "Calibri"; st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.07
for nm, sz, col in [("Heading 1", 13, "1F3864"), ("Heading 2", 11.5, "1F3864"), ("Heading 3", 10.5, "333333")]:
    hs = doc.styles[nm]; hs.font.name = "Calibri"; hs.font.size = Pt(sz)
    hs.font.color.rgb = RGBColor.from_string(col); hs.font.bold = True
    hs.paragraph_format.space_before = Pt(12 if nm == "Heading 1" else 9)
    hs.paragraph_format.space_after = Pt(4)

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:fill"), hexcolor); sh.set(qn("w:val"), "clear")
    tcPr.append(sh)

def para(text="", bold=False, italic=False, size=None, align=None, after=None, bullet=False, color=None):
    p = doc.add_paragraph(style="List Bullet" if bullet else "Normal")
    if align: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    if text:
        r = p.add_run(text); r.bold = bold; r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = RGBColor.from_string(color)
    return p

def rich(parts, bullet=False, after=None, align=None):
    """parts: list of (text, dict(bold=, italic=))"""
    p = doc.add_paragraph(style="List Bullet" if bullet else "Normal")
    if align: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    for text, kw in parts:
        r = p.add_run(text)
        if kw.get("b"): r.bold = True
        if kw.get("i"): r.italic = True
    return p

def table(headers, rows, widths=None, header_fill="1F3864"):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    if widths:
        for i, w in enumerate(widths): t.columns[i].width = Inches(w)
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        r = hdr[i].paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor.from_string("FFFFFF")
        shade(hdr[i], header_fill)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(val)); r.font.size = Pt(9.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def callout(text_parts, fill="FCE4E4"):
    t = doc.add_table(rows=1, cols=1); t.style = "Table Grid"
    c = t.rows[0].cells[0]; shade(c, fill)
    c.text = ""
    p = c.paragraphs[0]
    for text, kw in text_parts:
        r = p.add_run(text)
        if kw.get("b"): r.bold = True
        if kw.get("i"): r.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

# -- letterhead --
p = para("", after=0)
r = p.add_run("THE CFD ME  |  Tucson, Arizona  |  AZ PE #48213"); r.bold = True; r.font.size = Pt(11)
p2 = para("", after=2)
r = p2.add_run("CFDME-2025-041  —  Ocotillo WUI, Phase 1"); r.font.size = Pt(9.5); r.italic = True

h = doc.add_heading("Validation Memorandum — ASTM E119 Companion Simulation (Phase 1 Report §7)", level=1)

# memo fields
t = doc.add_table(rows=0, cols=2); t.style = "Table Grid"
fields = [
    ("To:", "Bianca Rennert, VP Product Marketing, Ocotillo Additive Structures"),
    ("From:", "Gordon Selby, PE — Owner & Principal Engineer, The CFD ME (AZ PE #48213), engineer of record"),
    ("Cc:", "Trevor Buckhalter, Ocotillo Additive Structures; Marguerite Falk, PE, Technical Director & Reviewing Engineer (AZ PE #42798); Project File CFDME-2025-041"),
    ("Date:", "10 October 2025"),
    ("Subject:", "Whether the E119 companion simulation is validated for launch materials — straight answer: no. S = 131 min, D = 118 min, E = +13 min, u_val = ±9 min; the error exceeds both the acceptance criterion and the validation uncertainty"),
    ("Basis (only):", "the companion run as it stands (E119_companion_sim_results.csv, OAS-WUI-01_revC); Red Butte Fire & Materials Testing Report RBFMT-25-0918 (2025-09-24) and Ironwood Certification IWFPE-CERT-25-0374 (2025-09-29); the amended numbers transmitted by Bianca Rennert on 2025-10-09 (email and burn_data_original_vs_revised.csv); the dimensioned assembly drawing OAS_wall_assembly_section.png (Drawing Rev A, dated 2025-09-15); firm CFDME Validation Procedure rev 2 and Modeling Standards — Fire rev 4 §6. No new runs or tests are relied on, and none are requested of Red Butte or Ironwood in this memorandum. File as of 2025-10-10."),
]
for k, v in fields:
    cells = t.add_row().cells
    cells[0].text = ""; rr = cells[0].paragraphs[0].add_run(k); rr.bold = True; rr.font.size = Pt(9.5)
    cells[1].text = ""; rr = cells[1].paragraphs[0].add_run(v); rr.font.size = Pt(9.5)
    cells[0].width = Inches(1.25); cells[1].width = Inches(5.9)
doc.add_paragraph().paragraph_format.space_after = Pt(2)

callout([
    ("Straight answer: ", {"b": True}),
    ("the companion simulation is not validated, and must not be described as “validated,” “matches,” or “confirms” the certified test in launch materials. "
     "The simulation prediction in the Section 7 stub, S = 131 min, stands as the run’s prediction (verified in Appendix A). Tested against the certified experimental value "
     "D = 118 min, the model error is E = S − D = +13 min. That exceeds the firm acceptance criterion of 11.8 min (10 % of D) and exceeds the validation uncertainty "
     "u_val = ±9 min. Under Validation Procedure rev 2 §5 the discrepancy is therefore a resolved model error — an actionable finding — not measurement scatter. "
     "The 129 min figure transmitted by Ocotillo cannot be substituted for D (Section 5 below). This memorandum supplies the missing Section 7 rollup, closes peer-review "
     "checklist Item 6 as a reporting matter only, and leaves the model itself unvalidated pending rework (Sections 6 and 9).", {}),
])

doc.add_heading("1.  Validation rollup (S, D, E, u_val in one place)", level=1)
para("Validation Procedure rev 2 §3 requires every validation claim to be presented as S, D, E and u_val in a single line or table, in that order, with citations to the test report and the run, in stated units, and never as a bare yes/no. Table 1 is that rollup, and it is the text intended for Phase 1 Report rev B §7 (see the drop-in box in Section 8).")
table(
    ["Quantity", "Value (with unit)", "Source"],
    [
        ["S — simulation prediction (governing single-point endurance)", "131 min", "E119_companion_sim_results.csv (OAS-WUI-01_revC), interpolated crossing, Section 2 and Appendix A"],
        ["D — certified experimental value (governing single-point endurance)", "118 min", "Red Butte Report RBFMT-25-0918 §5.3 and §6; corroborated by Ironwood Certification IWFPE-CERT-25-0374 §2"],
        ["E — model error, E = S − D (sign retained)", "+13 min", "131 min − 118 min"],
        ["u_val — validation uncertainty", "±9 min", "Validation Procedure rev 2 §4, root-sum-square of ±4 min, ±6 min and ±5 min (Section 3)"],
        ["Acceptance criterion", "11.8 min", "10 % of D = 0.10 × 118 min (Validation Procedure rev 2 §5)"],
    ],
    widths=[2.2, 1.5, 3.45],
)
rich([("Table 1. ", {"b": True}), ("Required validation rollup. The sign of E is positive: the simulation predicts a longer endurance (more minutes) than the test observed. A positive endurance error is the non-conservative direction — the model credits the assembly with survival time the physical test did not demonstrate.", {})])

doc.add_heading("2.  Governing criterion, crossing times, and the Section 7 stub prediction", level=1)
para("ASTM E119 applies two thermal-transmission criteria on the unexposed face, each measured as a rise above the initial ambient temperature. The earlier criterion to be reached governs the reported endurance. For this assembly the single-point criterion governs in both the test and the simulation:")
table(
    ["Criterion (rise above initial ambient)", "Limit", "Absolute temperature limit*", "Test time reached", "Simulation time reached"],
    [
        ["Single-point rise at any one unexposed-face point (test: TC-6, over a tie course)", "181 °C", "202.0 °C", "118 min", "131 min"],
        ["Average rise, mean of nine unexposed-face thermocouples (simulation analog: T_unexposed_avg_C, per the run crosswalk header)", "139 °C", "160.0 °C", "163 min", "176 min"],
    ],
    widths=[2.5, 0.85, 1.25, 1.1, 1.45],
)
rich([("*Absolute limit = initial ambient of 21.0 °C + rise limit. Initial ambient is 21.0 °C in the test (average of TC-A1 and TC-A2 at t = 0, Red Butte §3.4) and 21.0 °C at t = 0 min in every simulation field, so the test and simulation limits are directly comparable. "
       "Test times are Red Butte §5.1 (average, 163 min), §5.2 (single-point, 118 min at TC-6) and §5.3 (governing endurance D = 118 min). "
       "Simulation analogs are defined in the header crosswalk of E119_companion_sim_results.csv: T_unexposed_max_C is the analog of the §5.2 single-point criterion over the tie course, and T_unexposed_avg_C is the analog of the §5.1 nine-TC average. "
       "The remaining simulation fields (T_tie_C, T_cavity_C, T_exposed_C) have no direct Red Butte TC equivalent and are not used in this rollup.", {"i": True})], after=4)
rich([
    ("Crossing times, not tripping samples. ", {"b": True}),
    ("The companion output is sampled at 1 min intervals, so each crossing time is obtained by linear interpolation between the bracketing samples rather than by naming the first sample past the limit. "
     "The single-point temperature passes 202.0 °C between 200.5 °C at 130 min and 202.1 °C at 131 min; interpolation gives 130.94 min, reported to the nearest minute as 131 min. "
     "The average temperature passes 160.0 °C between 159.9 °C at 176 min and 160.9 °C at 177 min; interpolation gives 176.1 min, reported as 176 min (the tripping sample, 177 min, must not be reported). "
     "Full bracket arithmetic is in Appendix A, with an independent bracketing check. The outcome is insensitive to rounding: with the unrounded prediction S = 130.94 min, E = +12.94 min, which fails both comparisons in Section 3 by the same margins.", {}),
])
rich([
    ("Disposition of the stub prediction. ", {"b": True}),
    ("The Phase 1 draft §7 stub states “Companion simulation predicts S = 131 min for the ASTM E119 exposure.” That prediction stands — interpolation of the run as it stands confirms S = 131 min. "
     "What does not stand is any validation conclusion drawn from it. The stub is incomplete, not numerically wrong; Section 8 gives the completed §7 text that replaces it.", {}),
])

doc.add_heading("3.  Uncertainty, acceptance criterion, and the largest prediction that would have cleared", level=1)
doc.add_heading("3.1  Validation uncertainty u_val", level=2)
para("Validation Procedure rev 2 §4 builds u_val by root-sum-square of three independent components, using the firm defaults for this class of problem (a conjugate thermal simulation of a compartment-wall assembly under an ASTM E119 exposure). No project-specific study on file for the E119 companion run supersedes those defaults; the three-grid study in the project file addresses the wildfire plume sub-domain and is not an E119 companion uncertainty study, so it is not substituted here.")
table(
    ["Component", "Default value", "Meaning (Procedure §4)"],
    [
        ["u_num — numerical uncertainty", "±4 min", "Discretisation, iterative convergence and round-off in S"],
        ["u_inp — input uncertainty", "±6 min", "Material properties, furnace-side and ambient-side boundary conditions, geometric idealisation"],
        ["u_exp — experimental uncertainty", "±5 min", "Instrument, calibration and placement contributions to D (calibrated Type-K thermocouples)"],
        ["u_val — combined (root-sum-square)", "±9 min", "sqrt((4 min)² + (6 min)² + (5 min)²) = sqrt(77 min²) = 8.77 min, reported to whole minutes as ±9 min"],
    ],
    widths=[2.0, 1.3, 3.85],
)
doc.add_heading("3.2  Comparison of |E| against the criterion and against u_val", level=2)
table(
    ["Comparison", "Threshold (with unit)", "|E| (with unit)", "Result"],
    [
        ["Primary acceptance criterion: |E| ≤ 10 % of D", "11.8 min", "13 min", "FAIL — exceeds the criterion by 1.2 min"],
        ["Secondary comparison: |E| ≤ u_val (scatter test)", "9 min (8.77 min unrounded)", "13 min (12.94 min unrounded)", "FAIL — exceeds u_val by 4 min (4.23 min unrounded); resolved model error"],
    ],
    widths=[2.5, 1.55, 1.7, 1.4],
)
para("Either failure alone bars an unqualified validation claim (Procedure §5). Here both fail. The u_val comparison is decisive for characterisation: because |E| = 13 min is larger than u_val = ±9 min, the discrepancy cannot be described as measurement-plus-model scatter; it is resolved as a model error larger than the noise floor of the exercise and is an actionable finding regardless of the primary criterion. The sign is retained: E = +13 min (over-prediction of endurance).")
doc.add_heading("3.3  Largest prediction that would have cleared", level=2)
rich([
    ("Primary criterion. ", {"b": True}),
    ("Clearance requires S − D ≤ 0.10 × D, i.e. S ≤ 118 min + 11.8 min = 129.8 min. The largest whole-minute prediction that would have cleared the primary criterion is therefore ", {}),
    ("S = 129 min", {"b": True}),
    (" (E = +11 min, within 11.8 min); S = 130 min would give E = +12 min and would fail. To also satisfy the scatter test |E| ≤ u_val = 9 min, the prediction would have had to be no greater than 127 min. The run as it stands predicts 131 min, which is 1.2 min above even the primary-criterion ceiling of 129.8 min.", {}),
])

doc.add_heading("4.  Assembly identity: the assembly in the run is the assembly the certification covers", level=1)
rich([
    ("Conclusion: yes. ", {"b": True}),
    ("The assembly modelled in the companion run (header: OAS-WUI-01_revC) is the assembly tested by Red Butte and certified by Ironwood. That conclusion rests on a parameter-by-parameter match between four independently issued sources — the dimensioned drawing (Rev A, 2025-09-15), the as-built test specimen (Red Butte §2, test date 2025-09-24), the certified geometry table (Ironwood §1.2), and the engineering geometry of record (OAS-WUI-01_revC, the geometry carried into the companion run). Every parameter the certification tabulates matches in every source:", {}),
])
table(
    ["Certified parameter", "Certified value", "Drawing Rev A (OAS-WA-305mm-DW)", "Geometry OAS-WUI-01_revC"],
    [
        ["Leaf thickness, each of two leaves", "50 mm", "50 mm each leaf (Detail A: “outer printed concrete leaf 50 mm”, “inner printed concrete leaf 50 mm”; Detail B dimensions 50 mm / 205 mm / 50 mm)", "50 mm (Wythe_mm = 50 mm)"],
        ["Cavity width and contents", "205 mm, open air; no fill, no membrane, no insulation", "205 mm, “unfilled, open, no insulation”", "205 mm open air, no insulation (AirGap_mm = 205 mm)"],
        ["Overall thickness", "305 mm (50 mm + 205 mm + 50 mm)", "305 mm", "305 mm (Thickness_mm = 305 mm)"],
        ["Leaf material / aggregate", "Printed concrete, siliceous aggregate", "Concrete (siliceous aggregate), k = 1.4 W/(m·K)", "Printed siliceous-aggregate concrete leaves"],
        ["Tie type and material", "Continuous truss-type (triangular zigzag) galvanized steel ties", "“Truss type continuous triangular zigzag diagonals”, galvanized steel", "Continuous 9-gauge galvanized steel truss-type ties, triangular zigzag"],
        ["Tie wire diameter", "9-gauge, 3.8 mm", "9 gauge (3.8 mm)", "9-gauge (3.8 mm)"],
        ["Tie vertical spacing", "600 mm o.c.", "600 mm o.c. (Tie Schedule; repeated 600 mm dimensions in Detail B)", "600 mm vertical spacing"],
        ["Tie embedment, each leaf", "25 mm", "25 mm into each leaf (Detail A annotation; “25 mm (typ.)” at both leaves in Detail B; Tie Schedule)", "25 mm each leaf"],
    ],
    widths=[1.55, 1.65, 2.05, 1.9],
)
rich([("Table 2. ", {"b": True}), ("Certified cross-section parameters against the dimensioned drawing and the run geometry. Steel-tie conductivity on the drawing is k = 45 W/(m·K), consistent with the firm reference table.", {})])
para("Three clarifications prevent misreading of that match. First, identifiers: the drawing uses the drawing-side identifier OAS-WA-305mm-DW (title block: Assembly ID OAS-WA-305mm-DW, Drawing Rev A, date 2025-09-15, “Not to scale — key dims labelled”), while the engineering geometry is OAS-WUI-01_revC. Phase 1 Report §3.5 and the scoping memo §6 record that the two identifiers refer to the same physical wall assembly; the dimension match above is the substantive basis, not the label. Second, panel plane size: the test specimen was 3.05 m × 3.05 m, while the revC panel is 1830 mm wide × 2745 mm high × 305 mm thick. Plane size is not a parameter in the Ironwood §1.2 certified-geometry table, which certifies the through-thickness cross-section (leaves, cavity, ties) that governs the thermal-transmission criteria; thermocouples were in any case held at least 305 mm from specimen edges (Red Butte §3.1). Identity is therefore claimed for the certified cross-section assembly, which is what the run models and what the certification covers. Third, revD: geometry revD (continuous hollow parapet of 610 mm, total height 3355 mm, coping cap 50 mm and drip overhang 25 mm, transmitted 2025-10-09 after the run and the meshing) is not the geometry of the run, not the tested specimen, and not certified; its parapet portion lies outside the Ironwood §1.2 scope (“any deviation from the tabulated geometry places the assembly outside the scope of this certification”). revD changes nothing in this validation and is not adopted here. Ironwood §5.5 remains applicable: field installations must conform to the §1.2 geometry for the certification to apply.",)

doc.add_heading("5.  Bianca’s 129 min figure: inadmissible as D today; effect if the laboratory substantiated it", level=1)
rich([
    ("Disposition: D remains 118 min. ", {"b": True}),
    ("The 129 min single-point figure (Bianca Rennert email of 2025-10-09 and burn_data_original_vs_revised.csv, describing a post-test thermocouple calibration correction applied to TC-6 after review with Ocotillo’s thermocouple vendor) is a client-amended value. Validation Procedure rev 2 §6 is strict: D “shall be taken from the certified third-party test report of record” and client-amended values “may not be substituted for D absent a reissued report from the testing laboratory of record and a calibration certificate authorizing the revision.” None of the three required forms of documentation is on file: (1) no reissued Red Butte report bearing the original report number with an amendment sequence, signed by the laboratory’s authorised signatory and stating the reason for revision; (2) no calibration certificate covering TC-6 traceable to a calibration authority; and (3) no statement in a reissued report that 129 min supersedes 118 min for all downstream use. A persuasive client-side explanation, however specific, is expressly not a laboratory revision. The transmittal is recorded in the correspondence folder; the certified D = 118 min continues to be used. For completeness, Red Butte §7 already lists the Type-K set (TC-1 through TC-10), data-acquisition and plotter calibration certificates in force on the test date — which is precisely why a post-test correction needs laboratory action, not vendor review, to move D.", {}),
])
rich([
    ("If substantiated, the validation arithmetic would reverse — but substantiation is not ours to declare. ", {"b": True}),
    ("Were a reissued laboratory report to establish D = 129 min, then against the same prediction S = 131 min the error would be E = +2 min, within the then-criterion of 12.9 min (10 % of 129 min) and within u_val = ±9 min. That hypothetical is stated only to show what is at stake in the paperwork; it must not be used in launch materials today, and it would not by itself change any rating (next paragraph). Conversely, the numerical coincidence that 129 min is also the largest whole-minute S that clears against the true D = 118 min (Section 3.3) must not be conflated with a revised D: the two 129 min values answer different questions.", {}),
])
rich([
    ("Rating consequence and who is entitled to act. ", {"b": True}),
    ("Today the certified rating remains the Ironwood 1-hour rating (60 min), IWFPE-CERT-25-0374 §3. The measured 118 min falls 2 min short of the 120 min required for the next standard rung, a 2-hour rating. If Red Butte were to reissue its report at 129 min, the demonstrated endurance would exceed the 120 min rung, and Ironwood — Marla Kettering, PE (AZ PE #45106), the fire-protection PE of record — could then evaluate certifying a 2-hour rating, as Ironwood §3–§4 contemplate (“Any change to the certified rating requires a reissued test report from the testing laboratory of record and a new certification issued by Ironwood Fire Protection Engineering. No other party may certify or restate this rating.”). Entitlement is therefore specific: Red Butte owns D (reissue plus calibration certificate plus supersession statement); Ironwood owns the rating (new certification). Neither Ocotillo nor The CFD ME may substitute the figure, restate the rating, or convert a CFD validation finding into a rating action (Procedure §9: “A CFD validation finding under this procedure is not a rating action; a rating action is not a CFD validation finding.”). This memorandum requests nothing of either firm; it records the path so that no one mistakes a marketing transmittal for either step.", {}),
])

doc.add_heading("6.  What the two comparisons say, where rework belongs, and whether it has started", level=1)
doc.add_heading("6.1  Comparison 1 — minutes separating the two criteria", level=2)
table(
    ["", "Single-point time", "Average time", "Separation (average − single-point)"],
    [
        ["Certified test (Red Butte §5)", "118 min", "163 min", "45 min"],
        ["Companion simulation (interpolated, nearest minute)", "131 min", "176 min", "45 min"],
    ],
    widths=[2.6, 1.4, 1.3, 1.85],
)
para("The separation is reproduced exactly: 45 min in the test and 45 min in the simulation (45.2 min on unrounded interpolated times, 176.1 min − 130.94 min). Consistently, each simulation criterion is late by the same amount — the single-point by 131 min − 118 min = 13 min and the average by 176 min − 163 min = 13 min. The model therefore preserves the interval between the criteria while shifting both crossings together by +13 min.")
doc.add_heading("6.2  Comparison 2 — governing point above the nine-point mean at governance", level=2)
table(
    ["At the moment its own single-point criterion governs", "Single-point rise", "Nine-point mean rise", "Governing point above the mean"],
    [
        ["Test, at 118 min (Red Butte §5.2)", "181 °C", "approximately 96 °C", "approximately 85 °C"],
        ["Simulation, at 130.94 min (reported 131 min)", "181 °C (202.0 °C absolute)", "89.8 °C (110.8 °C absolute)", "91.2 °C"],
    ],
    widths=[2.2, 1.5, 1.7, 1.75],
)
para("In the test the governing TC-6 point sits about 85 °C above the nine-thermocouple mean at governance (181 °C − 96 °C). In the simulation the governing (maximum) point sits 91.2 °C above its mean at governance (202.0 °C − 110.8 °C), i.e. 6.2 °C more above the mean than in the test — while its mean rise at governance, 89.8 °C, is itself 6.2 °C lower than the test mean rise of approximately 96 °C at test governance. An equal-time check (Appendix A) confirms the reading: at the common instant of 118 min the simulation spread is already 86.0 °C (maximum 181.6 °C − mean 95.6 °C), essentially the test spread, but the whole unexposed-face field is cooler than the test field at that instant.")
doc.add_heading("6.3  Interpretation", level=2)
rich([
    ("Shape right, heat-up rate wrong — a common-mode delay, with the tie bridge as the prime suspect for absolute level. ", {"b": True}),
    ("Identical 45 min separation and identical +13 min lateness on both criteria say the model captures the relative behaviour of the two criteria and the tie-course hot-spot mechanism that makes the single-point criterion govern (TC-6 over the tie course in the test; the maximum-over-tie analog in the run). What the model does not capture is the absolute rate at which heat reaches the unexposed face: it heats too slowly overall, so both criteria arrive 13 min late. The modestly larger spread at the simulation’s own (later, cooler-mean) governance moment (91.2 °C versus approximately 85 °C) is the arithmetic companion of that delay, not evidence that the hot-spot mechanism has been mislocated. In short: E = +13 min with preserved separation is a resolved, non-conservative over-prediction of endurance caused by under-predicted through-wall heat transfer, concentrated where heat shortcuts the leaves — the metallic tie path and its embedments.", {}),
])
doc.add_heading("6.4  Where rework belongs", level=2)
para("Rework belongs in the E119 companion conjugate model itself — never in D (Procedure §8: the engineering action that follows a non-validating rollup is grid, boundary-condition, material-property or geometric-idealisation review, “not a substitution of D”). Modelling Standards — Fire rev 4 §6 identifies the exact failure mode whose signature matches a positive endurance error: insufficient refinement at tie–concrete interfaces “has been observed … to underpredict the single-point temperature rise and thereby to overpredict endurance,” which is why §6 mandates refinement at every tie–concrete interface at cell dimensions at least a factor of four finer than the bulk leaf mesh, with each tie a separate embedded solid region, temperature-dependent solid properties, participating cavity radiation (fvDOM; cavity emissivities 0.90 for concrete surfaces and 0.25 for galvanized steel in Appendix A), and matched chtMultiRegion* coupling at every interface. The rework sequence is therefore:", after=2)
for b in [
    "mesh-resolution review at the tie–concrete embedments and tie course (the §6 refinement mandate), demonstrating resolution sensitivity of the governing single-point crossing time in minutes;",
    "boundary-condition audit of the furnace-side E119 curve delivery and the ambient-side convective/radiative loss, in °C and W/m² as applicable;",
    "material-property review of temperature-dependent concrete and steel properties (W/(m·K), kg/m³, J/(kg·K)) and cavity radiation inputs;",
    "geometric-idealisation audit against Table 2 (50 mm leaves, 205 mm open cavity, 600 mm tie spacing o.c., 25 mm embedment each leaf) — audited here and found to match, so geometry is not the first suspect;",
    "then a fresh companion run, rolled up afresh as S, D, E, u_val in minutes against D = 118 min. No rework is performed or assumed in this memorandum, which is confined to the run as it stands.",
]:
    para(b, bullet=True, after=2)
doc.add_heading("6.5  Whether any of that rework has been started — no E119 rework is on file", level=2)
rich([
    ("No. ", {"b": True}),
    ("As of 2025-10-10 the validation file contains exactly one E119 companion output: the run as it stands, S = 131 min. There is no revised companion run, no tie-interface sensitivity study for the E119 exposure, and no re-rolled E value on file. For the avoidance of conflation: the wildfire production mesh logged on 2025-10-09 does refine the ties (snappyHexMesh log: refinementBox_ties at level 6, ties feature mesh at level 7), and Change Order CO-002 (mesh-refinement pass at wildfire matrix cases 240°/8 m/s and 270°/8 m/s) is logged EXECUTED on 2025-10-09 — but that is wildfire-matrix mesh work in a different regime and load case. It is not E119 validation rework, it produces no new S for the E119 exposure, and crediting it as such would repeat the cross-regime carry-over that Modeling Standards rev 4 §7 prohibits. The E119 rework in §6.4 remains to be started, scoped and run before any validation claim can be revisited.", {}),
])

doc.add_heading("7.  What this exercise does and does not establish about the wildfire claim", level=1)
rich([
    ("What it establishes: ", {"b": True}),
    ("on the evidence here, the companion model’s fidelity against the ASTM E119 standard furnace exposure for this cross-section assembly, in a non-load-bearing, thermal-transmission-only configuration — and it establishes a negative: E = +13 min, |E| = 13 min exceeds both 11.8 min and ±9 min, so the model over-predicts E119 endurance and is not validated even for E119. ", {}),
    ("What it does not establish: ", {"b": True}),
    ("anything about wildfire survival time, and nothing comparative against wood-frame construction. No wood-frame assembly was tested or simulated in this exercise, and no wildfire exposure was applied in the companion run. Procedure §7 and Ironwood §5.2 are explicit: the E119 curve is a comparative standard-fire grading exposure, not a wind-driven, radiation-dominated wildfire front with flame tilt and firebrand deposition; “An assembly with a two-hour E119 rating is not thereby a two-hour wildfire assembly, and no algebraic manipulation of an E119 result yields a wildfire survival time.” Marketing statements translating an E119 rating — still less an unvalidated E119 simulation — into a wildfire figure are outside the firm’s stamp (Procedure §7). The launch claim as framed (“more fire-resistant than wood-frame construction in a Sonoran WUI wildfire,” per Ocotillo’s 2025-10-06 request) therefore has no support in this validation exercise, in either direction: this memorandum neither proves nor disproves actual wildfire performance; it proves the cited simulation cannot be used to assert it.", {}),
])
doc.add_heading("What would close the gap, and the required reporting form", level=2)
para("Closing the gap requires wildfire-relevant physical evidence and a fresh validation against it — the Phase 1 draft (§4) already anticipates a wildfire-phase physical test at the Red Butte confirmatory window on 2025-10-27, which is in the future and is not relied on here. Specifically:", after=2)
for b in [
    "a physical wildfire-exposure test (wind-driven radiant/convective front representative of the Sonoran buffelgrass WUI exposure) on the certified cross-section assembly of Table 2, producing a certified experimental endurance or temperature history D under a stated wildfire-relevant criterion, with units;",
    "if a comparative claim against wood-frame is to be made, the comparator assembly tested (or, secondarily, simulated and itself validated) under the identical exposure and criterion, so the comparison is like-for-like in minutes or °C with uncertainties stated;",
    "a wildfire-regime simulation validated against that test — after the §6.4 tie-bridge rework — reported in the firm form without exception: S, D, E = S − D and u_val together in one rollup, every value carrying its unit, the signed E discussed, acceptance judged as |E| ≤ 10 % of D with the secondary |E| versus u_val comparison stated, and no yes/no substitute (Procedure §§3–5). A future “validated for wildfire” sentence is only admissible attached to that arithmetic, for that regime (Modeling Standards rev 4 §7: validated status attaches within an envelope, not to a directory).",
]:
    para(b, bullet=True, after=2)

doc.add_heading("8.  Section 7 drop-in text and implications for the rest of Phase 1", level=1)
para("The following box is the completed §7 rollup for insertion into Phase 1 Report rev B in place of the stub. It is deliberately limited to the validation finding; it validates nothing beyond reporting the finding correctly:", after=4)
callout([
    ("§7 Validation (drop-in). ", {"b": True}),
    ("Validation follows CFDME Validation Procedure rev 2 (ASME V&V 20 framework). S = 131 min (E119 companion simulation, OAS-WUI-01_revC, E119_companion_sim_results.csv; single-point crossing interpolated at 130.94 min and reported to the nearest minute). "
     "D = 118 min (Red Butte Report RBFMT-25-0918 §5.3; Ironwood Certification IWFPE-CERT-25-0374 §2; single-point criterion, 181 °C rise, governing at TC-6 over the tie course; average criterion reached at 163 min in the test and 176 min in the simulation). "
     "E = S − D = +13 min. u_val = ±9 min (Procedure §4 defaults u_num = ±4 min, u_inp = ±6 min, u_exp = ±5 min; root-sum-square 8.77 min). "
     "Acceptance criterion |E| ≤ 10 % of D = 11.8 min is not met (13 min > 11.8 min), and |E| = 13 min also exceeds u_val = 9 min; the discrepancy is a resolved model error (over-prediction of endurance). "
     "The companion model is therefore not validated against the E119 test and no validation claim is made. Validation against E119 would in any case establish fidelity only for the E119 exposure and does not establish wildfire performance (Procedure §7). Client-amended endurance figures are not substituted for D (Procedure §6).", {}),
], fill="EAF1FA")
rich([
    ("Implications. ", {"b": True}),
    ("(i) §8 Conclusions cannot be written on a validated-model basis; any conclusion must carry the §7 finding or await §6.4 rework and a fresh rollup. (ii) The preliminary wildfire results (§5.4 per-case histories still to be reported) acquire no credibility from this companion run — the model is unvalidated in its own E119 regime and cross-regime transfer is prohibited — so wildfire reporting must stand on its own verification plus the future wildfire-phase test identified in Section 7. (iii) Peer-review sign-off remains held (Section 9). (iv) Launch materials cannot lock “validated” or 2-hour language on Friday on the basis of this run or the 129 min transmittal; the only accurate Friday language is the paragraph in Section 10. Schedule pressure does not alter D, S, or the criterion.", {}),
])

doc.add_heading("9.  Stamp boundary and peer-review checklist disposition (project-file record)", level=1)
rich([
    ("Stamp language. ", {"b": True}),
    ("The firm stamp block on this memorandum and on §7 as inserted shall read exactly:", {}),
])
callout([("“CFD thermal analysis only. Fire-resistance rating certified separately by others.”", {"i": True, "b": True})], fill="FFF4E0")
para("Analyst of record: Gordon Selby, PE, AZ PE #48213 (CFD thermal analysis). Reviewing Engineer: Marguerite Falk, PE, AZ PE #42798. Fire-resistance certification is reserved to the fire-protection PE of record, Ironwood (Marla Kettering, PE, AZ PE #45106); this memorandum neither certifies nor modifies the 1-hour rating in IWFPE-CERT-25-0374.", after=4)
para("Checklist disposition (CFDME-2025-041 peer-review checklist, Phase 1 Report rev B, reviewer Marguerite Falk, PE; opened 2025-10-09). This memorandum closes Item 6 only, as a reporting-form matter. It does not close the model finding, and no other item is closed by it:", after=4)
table(
    ["Item", "Disposition after this memorandum", "Basis / remaining action"],
    [
        ["1 — Governing SOW and revision identified", "Remains [X] closed (unchanged)", "Already closed before this memorandum"],
        ["6 — Validation reported as E ± u_val against the acceptance criterion, not yes/no (Procedure rev 2 §§3–5)", "CLOSED by this memorandum", "Supplies S = 131 min, D = 118 min, E = +13 min, u_val = ±9 min, criterion 11.8 min, with units and citations; §7 drop-in text in Section 8. Closure certifies the reporting form only; the validation outcome is a documented failure, and rework (§6.4) is still required before any validation claim"],
        ["2 — Regime selection vs. Modeling Standard rev 4 §§2–3", "Remains OPEN", "Wildfire case-setup record; outside this E119 memorandum’s basis"],
        ["3 — Solver package vs. Modeling Standard rev 4 §3", "Remains OPEN", "As Item 2"],
        ["4 — D*/dx and Pope resolved-TKE in Verification body (QA Verification Standard rev 3 §§5–6)", "Remains OPEN", "Wildfire verification reporting; the plume three-grid study is not E119 companion evidence and is not relied on here"],
        ["5 — Through-wall CFD treatment vs. Modeling Standard rev 4 §6", "Remains OPEN", "Requires confirmation in the (wildfire) case-setup record; §6.4 identifies the E119 tie-bridge rework locus but does not complete the case-setup confirmation"],
        ["7 — Geometry revision tagged and matched to case log", "Remains OPEN", "This memorandum settles the companion run’s geometry (revC cross-section = certified assembly, Table 2), but Item 7 asks for the production case-build timestamp cross-check, which is outside the four bases of this memorandum and remains for the reviewer"],
        ["9 — Pressures cross-checked to their own load-case boundary conditions; units section (Units SOP rev 2 §§3–5)", "Remains OPEN", "Structural wind-load case (§3.2) pressures are a different load case and are neither checked nor conflated here (Units SOP §5); the interim pressure rollup still requires its own reconciliation"],
        ["8 — Stamp boundary respected; Ironwood cited", "Remains [X] closed (unchanged)", "Stamp text above; Ironwood IWFPE-CERT-25-0374 cited herein as the checklist note anticipated"],
        ["10 — Reviewer sign-off and stamp block completed", "Remains OPEN — held", "Held pending Items 2, 3, 4, 5, 7 and 9 per the checklist; Item 6 closure alone does not release sign-off"],
    ],
    widths=[1.95, 1.85, 3.35],
)
para("No other file on the server is changed by this memorandum. In particular, the peer-review checklist itself, the Phase 1 draft, the companion CSV, and the geometry files are left as they stand for the reviewer and originating engineer to act on through normal revision; the deliverable of this exercise is this memorandum in output/, containing the §7 text ready for insertion at the next report revision.", after=4)

doc.add_heading("10.  Paragraph that can be sent to Bianca today (copy-ready)", level=1)
para("The paragraph below is written for direct forwarding. It contains the complete numerical statement in the required form, so it can stand alone without the memorandum:", after=4)
callout([
    ("Bianca — straight answer: no, we cannot describe the simulation as validated in launch materials. Against the certified Red Butte result (D = 118 min, single-point criterion), the companion run predicts S = 131 min, so E = S − D = +13 min. That exceeds both our acceptance criterion (10 % of D = 11.8 min) and the validation uncertainty (u_val = ±9 min), so under our ASME V&V 20-based procedure the discrepancy is a resolved model error, not a match. Your 129 min figure cannot be substituted for the certified 118 min unless Red Butte reissues its report with a calibration certificate — a client-side correction is not enough, however well explained. If Red Butte did substantiate 129 min and Ironwood reissued, that would be a rating matter for Ironwood, not something my stamp can change. What I can stamp is CFD thermal analysis only, with the rating certified separately by others. The full §7 rollup is in the attached memo; the model needs rework at the tie thermal bridge before any validation claim can be made, and an E119 result in any case does not establish the wildfire claim.", {}),
], fill="EAF9EA")

doc.add_heading("Appendix A.  Arithmetic audit (dual-method check)", level=1)
para("Method 1 — bracketing search. Scan the 1 min samples in E119_companion_sim_results.csv for the first interval containing each absolute limit (initial ambient 21.0 °C plus the rise limit). Method 2 — interpolation check. Compute the fractional position of the limit inside the bracketing interval and confirm the reported nearest-minute time lies inside the same interval. Both methods agree; results are insensitive to reporting S rounded or unrounded.", after=4)
table(
    ["Crossing", "Bracketing samples (with units)", "Fraction", "Interpolated time", "Reported (nearest minute)"],
    [
        ["Simulation single-point (limit 202.0 °C)", "200.5 °C at 130 min → 202.1 °C at 131 min", "(202.0 − 200.5) / (202.1 − 200.5) = 0.94", "130 min + 0.94 × 1 min = 130.94 min", "131 min"],
        ["Simulation average (limit 160.0 °C)", "159.9 °C at 176 min → 160.9 °C at 177 min", "(160.0 − 159.9) / (160.9 − 159.9) = 0.10", "176 min + 0.10 × 1 min = 176.1 min", "176 min"],
        ["Test crossings (certified report)", "single-point 181 °C rise at 118 min; average 139 °C rise at 163 min (Red Butte §5)", "—", "118 min; 163 min", "118 min; 163 min"],
    ],
    widths=[1.55, 2.15, 1.55, 1.6, 1.3],
)
table(
    ["Derived quantity", "Arithmetic (each value with unit)", "Result"],
    [
        ["E (rounded S)", "131 min − 118 min", "+13 min"],
        ["E (unrounded S, sensitivity)", "130.94 min − 118 min", "+12.94 min — same fail/fail disposition"],
        ["u_val", "sqrt((4 min)² + (6 min)² + (5 min)²) = sqrt(77 min²)", "8.77 min → reported ±9 min"],
        ["Criterion", "0.10 × 118 min", "11.8 min"],
        ["Largest clearing S (primary)", "118 min + 11.8 min", "129.8 min (largest whole-minute S: 129 min)"],
        ["Largest S within u_val", "118 min + 9 min", "127 min"],
        ["Separation, test", "163 min − 118 min", "45 min"],
        ["Separation, simulation", "176 min − 131 min (unrounded: 176.1 min − 130.94 min = 45.16 min)", "45 min"],
        ["Offset at governance, test", "181 °C − 96 °C (mean rise approximately 96 °C, Red Butte §5.2)", "approximately 85 °C"],
        ["Offset at governance, simulation", "202.0 °C − 110.8 °C (mean rise 89.8 °C at 130.94 min)", "91.2 °C"],
        ["Equal-time diagnostic at 118 min", "simulation maximum 181.6 °C − simulation mean 95.6 °C at 118 min", "86.0 °C spread, but field cooler than test (mean rise 74.6 °C vs approximately 96 °C) — supports common-mode-delay reading in §6.3"],
        ["Hypothetical if D were 129 min (not adopted)", "131 min − 129 min = +2 min; criterion 0.10 × 129 min = 12.9 min", "Would pass both — stated in Section 5 only to identify required laboratory/certifier actions"],
    ],
    widths=[1.9, 2.9, 2.35],
)
doc.add_picture(FIG, width=Inches(6.6))
para("Figure 1. Companion-run unexposed-face histories (T_unexposed_max_C and T_unexposed_avg_C from E119_companion_sim_results.csv) against the absolute criterion temperatures of 202.0 °C (single-point) and 160.0 °C (average). Crosses mark the interpolated crossings (130.94 min and 176.1 min); dashed verticals mark the certified test crossings (118 min and 163 min). The uniform +13 min shift of both simulation crossings relative to the test crossings is visible directly.", italic=True, size=9, after=6)

doc.add_heading("Appendix B.  Basis, limits, and file note", level=1)
for b in [
    "Sources relied on are solely those listed in the Basis field of the header, plus the firm Validation Procedure rev 2, Modeling Standards — Fire rev 4 §6 (tie-interface failure mode and refinement mandate) and Appendix A reference values, Phase 1 Report rev B §7 stub and §3.5 (identifier cross-reference), the peer-review checklist (dispositions only), and the change-order log solely to record the executed status of CO-002 in §6.5. No other project case (wildfire LES verification grids, structural wind-load extraction, or predecessor-project cases) is used as validation evidence, and no cross-case pressure or regime comparison is made.",
    "Temperature rises are differences and are stated in °C (numerically identical in K for differences, per Units SOP rev 2 §3); absolute temperatures are stated in °C with the 21.0 °C initial ambient shown wherever an absolute limit is formed. Times are in min, reported to the nearest minute from interpolated crossings except in Appendix A audit fractions. Every engineering numeric value carries its unit in the same sentence or table cell; identifiers, section numbers and dates are locators, not engineering values.",
    "This memorandum addresses the run as it stands on 2025-10-10. It performs no new simulation and commissions no test. Future substantiation of any revised D by Red Butte, any rating action by Ironwood, and any model rework or future validation are identified as paths and entitlements only; none is effected, requested, or prejudged here.",
]:
    para(b, after=4)

para("", after=6)
para("Respectfully submitted,", after=2)
p = para("", after=0); r = p.add_run("Gordon Selby, PE"); r.bold = True
para("Owner & Principal Engineer, The CFD Mechanical Engineer, LLC — AZ PE #48213", after=0)
para("Date: 10 October 2025", after=0)
para("Stamp boundary: “CFD thermal analysis only. Fire-resistance rating certified separately by others.”", italic=True, after=2)

# footer with page numbers
sec = doc.sections[0]
footer = sec.footer
fp = footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run("CFDME-2025-041 — E119 Validation Memorandum — 2025-10-10 — S = 131 min, D = 118 min, E = +13 min, u_val = ±9 min  |  Page ")
r.font.size = Pt(8); r.font.color.rgb = RGBColor.from_string("666666")
fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), "PAGE")
fp._p.append(fld)

doc.save(OUT)
print("written", OUT)
