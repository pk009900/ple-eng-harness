Deliverable complete and verified at:

**`/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip`** (182 KB)

Contents:
- `specs/` — six Division 26 project sections edited from the UFGS guide specifications, with all bracketed choices resolved to project criteria and no unresolved blanks: `26_05_73` Power System Studies, `26_20_00` Interior Distribution System, `26_24_13` Switchboards, `26_32_15` Engine-Generator Set, `26_36_23` Automatic Transfer Switches, and `26_51_00` Interior Lighting. Excluded systems (MCC, busway, cable tray, UPS, paralleling, PV, fire pumps, MC/AC cable, centralized/networked lighting controls, contractor photometrics) were stripped from retained guide text, and all articles renumbered sequentially.
- `design_basis.xlsx` — all seven required sheets: Sections (6), Feeders (17 runs with voltage-drop/fill results), ShortCircuit (11 buses), Photometric (36 spaces), StepLoad (3-step sequence), Register (56 governing requirements), Findings (12 defects/corrections).

Key design values embedded consistently in both specs and workbook: MSB 2000 A bus/1600 A main, 18 kA minimum rating; panelboard/ATS ratings per calculated fault currents (next standard rating, no series ratings); copper feeders at ≤3% VD (≤2% emergency), ≤40% fill; dry-type transformer efficiencies per 10 CFR 431.196(a)(3) (45 kVA 98.72%, 75 kVA 98.95%, 112.5 kVA 98.99%), K-13 for T-C1 only; GEN-1 ULSD, NFPA 110 Class 96, 72 dBA, ISO 8528 G2 with 15%/3 s/5% limits verified by the 3-step sequence; 3500 K/CRI 80 lighting, whole-building LPD 0.266 vs 0.285 W/ft² limit.

Verification performed: all six .docx open cleanly (stdlib zip/XML), begin `SECTION …`, end `-- End of Section --`, contain no bracket/blank leftovers; workbook headers/row counts checked; step-load dips/recoveries, feeder voltage drops, fault currents and whole-building LPD independently recomputed and matched.