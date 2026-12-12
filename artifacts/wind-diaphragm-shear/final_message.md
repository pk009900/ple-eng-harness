Deliverable complete and verified on disk:

**`/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip`** (60K, exactly 5 files)

Contents:
1. **lateral_schedule.xlsx** — all 9 template worksheets completed (DeckZones 12, ChordSchedule 12, Piers 73 legs, ShearWalls 72, Diaphragm 216, Chords 144, Drift 24, Convergence 3, Cost 7), no blanks, headings unchanged.
2. **diaphragm_plan.dxf** — building-grid plan (ft) on the 7 required layers: L-shaped deck-zone boundaries with correct as-built areas, grid, chords/collectors, transverse (W01) and longitudinal (W03) unit shears at quarter stations, wall reactions, "ALL LOADS SHOWN ARE ASD" on its face.
3. **constraint_register.xlsx** — `Register` sheet, 93 rows, one clause per row, ≤8 numbers/row, governing documents only (no superseded Rev 0/Rev A or Hall B citations).
4. **calculations.pdf** — 5 pages, ASD on the face: wind pressures (V=115, Kzt=1.19, Ke=0.867, q_h=28.75 psf), parapet cantilever transfer incl. 36-ft screen wall, DIAPH-MT model with VE-1 reproduced (185.5 plf / 2.57 kips / 0.167 in vs 185.2 / 2.57 / 0.1669), reactions, shears, chord forces, drift, convergence, cost.
5. **design_basis.md** — exact Spec 01 33 00 value and governing-scenario tables, plus prose resolving all document conflicts (2024 rectangle vs as-built notch/well, 105→115 mph, Kzt 1.00→1.19, screen-wall 31→36 ft, field-cut opening in S14, Z22 G′×1.15, datum, superseded/other-building exclusions).

Design check summary (ASD, L2 mesh — VE-1 verified, equilibrium exact):
- 4 deck types only: D22-36/7-4 (incl. Z22, G′×1.15), D22-36/7-2 (Z43), D18-36/9-5 (Z41), D20-36/9-4 (Z42); worst zone utilisation 0.64
- Max deflection 0.433 in < 0.55 in; worst panel base utilisation 0.84 (E201, controlled by stiffened SE strip + PL12x1 on C-E2); chord utilisation ≤0.42
- 146 E1 embeds, 23 T1 tie-downs; L2→L3 convergence 0.2% (<5%)
- **Installed cost $267,113 < $310,000 cap**

All five files re-open cleanly from the zip (openpyxl/ezdxf/pymupdf verified).