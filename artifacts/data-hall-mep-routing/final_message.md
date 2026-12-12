Deliverables complete and verified on disk:

**Files**
- `output/solution.py` (18 KB) — self-contained, deterministic script (stdlib + `ifcopenshell` only, no PNG reading at runtime; all drawing values baked as literals with provenance comments)
- `output/model.ifc` (476 KB) — IFC4 model it generates (313 products, 310 contained elements); byte-identical across runs (md5 `ac0be84f…`)

**Model** (`hall_seed000_d000`, 27000×21000 mm, ceiling 4500, origin SW interior corner, Z=0 top of access floor)
- 128 racks (`IfcFurniture`/`USERDEFINED`/`"Rack"`, 600×1200×2000, `Pset_DCM_Rack`) in 6 rows A–F (22/22/18/22/22/22) at Y=16800/13800/11400/8400/6000/3000, facing alternating SOUTH/NORTH with correct 180°/0° placement rotation about footprint centre; 18 in-row slots modelled as CRAHs
- 22 CRAHs (`IfcUnitaryEquipment`: 4 perimeter south wall + 18 in-row), 6 east-margin PDUs, 8 columns (700×700×4500), walls, roof slab, 600×600 raised access floor, 3 cold-aisle containments (roof + side panels, `IfcBuildingElementProxy`)
- 79 sprinkler heads (`IfcFlowTerminal`, Z 4200–4350) on trimmed pipe grid at ceiling
- Overhead routes: telecom tray (69.0 m, Z2700, WEST WALL entry), power busway (118.4 m, Z3170, EAST WALL), chilled-water pipe Ø270 incl. 25.4 insulation (104.2 m, Z3550, SOUTH WALL) — segments trimmed at junctions so the networks connect with zero volumetric overlap

**Verification (independent re-read of the IFC)**
- `ifcopenshell.validate`: clean (no EXPRESS errors); all 310 products tessellate
- Row service coverage: 100 % for all three services in every row (≥80 % required)
- Tray–busway separation: 320 mm vertical (≥300 required); headroom ≥2625 mm (≥2600)
- Sprinkler clearance: 1425 / 955 / 515 mm for tray/busway/CHW (≥460 required)
- CHW within 1700 mm of every CRAH (≤2500); ≥2100 mm from every PDU (≥1800 dedicated space)
- All-pairs clash check (>2 mm depth): **0 clashes**