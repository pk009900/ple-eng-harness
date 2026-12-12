"""Data hall hall_seed000_d000 - IFC4 model built with ifcopenshell (millimetres).

Geometry extracted from sheets A-101, A-301, A-601, A-602, M-101, E-101, F-101
(decoded from PNG with zlib/numpy; values baked below as literals - this script
reads no PNGs at run time).

Coordinate system: origin at the south-west corner of the hall interior
(finished-floor datum = top of access floor, Z=0), X east (0..27000),
Y north (0..21000), Z up.  Hall interior 27000 x 21000 mm, ceiling 4500 mm.

Racks: 600 (X) x 1200 (Y) x 2000 (H) mm, six rows at Y = 16800, 13800, 11400,
8400, 6000, 3000 (pitches 3000/2400 => cold aisles 1800 wide, hot aisles 1200).
Row A (16800) faces SOUTH, B (13800) NORTH, C (11400) SOUTH, D (8400) NORTH,
E (6000) SOUTH, F (3000) NORTH.  128 cabinets (22/22/18/22/22/22).

CRAHs: 4 perimeter units on the south wall + 18 in-row units (X-symbols on
M-101/A-101 occupying cabinet slots).  PDUs: 6 units in the east margin, one
per row.  Columns: west-wall line + north-east pair (symbols on A-101).
Containment: roofs (+side panels) over the three cold aisles Y=15300/9900/4500.
Sprinklers: F-101 grid, heads at Z=4200..4350, pipe at Z=4350..4500 (touching slab underside).

Overhead services (centreline Z): telecom tray 2700 (cold-aisle mains +
west spine, entry west wall), power busway 3170 (hot-aisle mains + risers,
entry east wall), chilled-water pipe 3550 (south main along CRAHs + risers,
entry south wall).  Tray-busway Z gap = 320 mm; all routes clear of
containment roof (2500), cabinets (top 2000) and sprinklers (>=460 mm).
"""
import os
import sys
import uuid

import ifcopenshell
import ifcopenshell.util.element

OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else "/filesystem/dc_model__hall_seed000_d000__mep_routing/output/model.ifc"

HALL_ID = "hall_seed000_d000"
ROOM_X = 27000.0
ROOM_Y = 21000.0
CEILING = 4500.0

CAB_W, CAB_D, CAB_H = 600.0, 1200.0, 2000.0
ROWS = [  # (row_id, centre Y, facing, cabinet centre X list)
    ("A", 16800.0, "SOUTH", [2100, 2700, 3300, 3900, 5100, 5700, 6300, 6900, 7500, 8100,
                              11700, 12300, 12900, 13500, 14100, 14700, 15300, 15900,
                              18300, 18900, 19500, 20100]),
    ("B", 13800.0, "NORTH", [2100, 2700, 3300, 3900, 5100, 5700, 6300, 6900, 7500, 8100, 8700,
                              11700, 12300, 12900, 13500, 14100, 14700, 16500, 17100, 17700,
                              18300, 18900]),
    ("C", 11400.0, "SOUTH", [2100, 2700, 3300, 3900, 5100, 5700, 6300, 6900, 7500,
                              11700, 12300, 12900, 13500, 14100, 14700, 15300, 18300, 18900]),
    ("D", 8400.0, "NORTH", [2100, 2700, 3300, 4500, 5100, 5700, 6300, 6900, 7500, 8100, 8700,
                             11700, 12300, 12900, 13500, 14100, 15900, 16500, 17100, 17700,
                             18300, 18900]),
    ("E", 6000.0, "SOUTH", [2100, 2700, 3300, 3900, 5100, 5700, 6300, 6900, 7500, 8100,
                             11700, 12300, 12900, 13500, 14100, 14700, 15300, 17100, 17700,
                             18300, 18900, 19500]),
    ("F", 3000.0, "NORTH", [2100, 2700, 3300, 3900, 5100, 5700, 6300, 6900, 7500, 8100, 8700,
                             11700, 12300, 12900, 13500, 14100, 14700, 16500, 17100, 17700,
                             18300, 18900]),
]

CRAH_PERIMETER = [(1147.0, 450.0), (9555.0, 450.0), (17391.0, 450.0), (25802.0, 450.0)]  # 1200x900x2100
CRAH_INROW = [  # (x, row Y) - M-101 X-symbols, snapped to cabinet slots
    (4500.0, 16800.0), (9300.0, 16800.0), (17700.0, 16800.0),
    (4500.0, 13800.0), (9500.0, 13800.0), (15900.0, 13800.0),
    (4500.0, 11400.0), (9700.0, 11400.0), (16500.0, 11400.0),
    (3900.0, 8400.0), (9300.0, 8400.0), (14900.0, 8400.0),
    (4500.0, 6000.0), (9700.0, 6000.0), (16500.0, 6000.0),
    (4500.0, 3000.0), (9500.0, 3000.0), (15900.0, 3000.0),
]  # 600x1200x2000

PDUS = [(22513.0, 16800.0), (21525.0, 13800.0), (22058.0, 11400.0),
        (21525.0, 8400.0), (22058.0, 6000.0), (21525.0, 3000.0)]  # 1000x900x2000

COLUMNS = [(532.0, 16800.0), (532.0, 13800.0), (532.0, 11400.0), (532.0, 8400.0),
           (532.0, 6000.0), (532.0, 3000.0), (21800.0, 18000.0), (24000.0, 18000.0)]  # 700x700x4500

SPRINKLER_MAIN_X = [1500.0, 4500.0, 7500.0, 10500.0, 13500.0, 16500.0, 19500.0, 22500.0, 25500.0]
SPRINKLER_MAIN_Y = [1500.0, 4500.0, 7500.0, 10500.0, 13500.0, 16500.0, 19500.0]
SPRINKLER_HOT_X = [2250.0, 4700.0, 7200.0, 9650.0, 11900.0, 14350.0, 16850.0, 19300.0]
SPRINKLER_HOT_Y = [7200.0, 12600.0]
SPRINKLER_XY = ([(x, y) for y in SPRINKLER_MAIN_Y for x in SPRINKLER_MAIN_X]
                + [(x, y) for y in SPRINKLER_HOT_Y for x in SPRINKLER_HOT_X])

# --- overhead service routes: (x1, y1, x2, y2) centreline segments, mm ---
TRAY_SEGS = [(0.0, 9900.0, 1050.0, 9900.0),
             (1200.0, 4500.0, 1200.0, 15300.0),
             (1350.0, 15300.0, 20400.0, 15300.0),
             (1350.0, 9900.0, 20400.0, 9900.0),
             (1350.0, 4500.0, 20400.0, 4500.0)]
BUSWAY_SEGS = ([(24150.0, 7200.0, 27000.0, 7200.0),
                (24000.0, 7200.0, 24000.0, 12600.0),
                (1800.0, 12600.0, 23850.0, 12600.0),
                (1800.0, 7200.0, 23850.0, 7200.0)]
               + [(x, y1, x, y2) for x in (3600.0, 7600.0, 11600.0, 15600.0, 19600.0)
                  for (y1, y2) in [(3000.0, 7050.0), (7350.0, 12450.0), (12750.0, 16800.0)]])
CHW_SEGS = [(1200.0, 0.0, 1200.0, 765.0),
            (1200.0, 900.0, 25800.0, 900.0)] + \
           [(x, 1035.0, x, 16800.0) for x in (3000.0, 7000.0, 11000.0, 15000.0, 19000.0)]
SPR_PIPE_SEGS = ([(1500.0, y, 25500.0, y) for y in SPRINKLER_MAIN_Y]
                 + [(2250.0, y, 19300.0, y) for y in SPRINKLER_HOT_Y]
                 + [(x, y1, x, y2) for x in (1500.0, 25500.0)
                    for (y1, y2) in [(1575.0, 4425.0), (4575.0, 7425.0), (7575.0, 10425.0),
                                     (10575.0, 13425.0), (13675.0, 16425.0), (16675.0, 19425.0)]])

TRAY_Z, BUSWAY_Z, CHW_Z = 2700.0, 3170.0, 3550.0          # centreline elevations
TRAY_W, TRAY_D = 300.0, 150.0
BUSWAY_W, BUSWAY_D = 300.0, 150.0
CHW_OD = 270.0                                            # 219 pipe + 2x25.4 insulation

_nc = [0]


def guid():
    _nc[0] += 1
    return ifcopenshell.guid.compress(str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{HALL_ID}-{_nc[0]}")))


def main():
    f = ifcopenshell.file(schema="IFC4")
    now = 1735689600  # deterministic timestamp
    person = f.create_entity("IfcPerson", FamilyName="Engineer", GivenName="Principal", MiddleNames=None)
    org = f.create_entity("IfcOrganization", Name="DC Design", Description=None, Roles=None, Addresses=None)
    app = f.create_entity("IfcApplication", ApplicationDeveloper=org, Version="1.0", ApplicationFullName="DC Model", ApplicationIdentifier="dc_model")
    po = f.create_entity("IfcPersonAndOrganization", ThePerson=person, TheOrganization=org, Roles=None)
    oh = f.create_entity("IfcOwnerHistory", OwningUser=po, OwningApplication=app, State=None, ChangeAction=None, LastModifiedDate=None, LastModifyingUser=None, LastModifyingApplication=None, CreationDate=now)

    def lst(v):
        return f.create_entity("IfcCartesianPoint", list(v))

    def dir3(v):
        return f.create_entity("IfcDirection", list(v))

    def axis2(loc=(0.0, 0.0, 0.0), ref=(1.0, 0.0, 0.0)):
        return f.create_entity("IfcAxis2Placement3D", lst(loc), dir3((0.0, 0.0, 1.0)), dir3(ref))

    axis = axis2()
    ctx = f.create_entity("IfcGeometricRepresentationContext", None, "Model", 3, 1e-3, axis, None)
    sub = ctx
    units = f.create_entity("IfcUnitAssignment", [
        f.create_entity("IfcSIUnit", None, "LENGTHUNIT", "MILLI", "METRE"),
        f.create_entity("IfcSIUnit", None, "AREAUNIT", "MILLI", "METRE"),
        f.create_entity("IfcSIUnit", None, "VOLUMEUNIT", "MILLI", "METRE"),
        f.create_entity("IfcSIUnit", None, "PLANEANGLEUNIT", None, "RADIAN"),
    ])
    project = f.create_entity("IfcProject", guid(), oh, HALL_ID, None,
                              "Data hall hall_seed000_d000 (sheets A-101 A-301 A-601 A-602 M-101 E-101 F-101)",
                              None, None, [sub], units)

    site_pl = f.create_entity("IfcLocalPlacement", None, axis2())
    site = f.create_entity("IfcSite", GlobalId=guid(), OwnerHistory=oh, Name="Site", Description="Data hall site", ObjectType=None, ObjectPlacement=site_pl, Representation=None, LongName=None, CompositionType="ELEMENT", RefLatitude=None, RefLongitude=None, RefElevation=None, LandTitleNumber=None, SiteAddress=None)
    bld_pl = f.create_entity("IfcLocalPlacement", site_pl, axis2())
    building = f.create_entity("IfcBuilding", GlobalId=guid(), OwnerHistory=oh, Name="Building", Description="Data hall", ObjectType=None, ObjectPlacement=bld_pl, Representation=None, LongName=None, CompositionType="ELEMENT", BuildingAddress=None, ElevationOfRefHeight=None, ElevationOfTerrain=None)
    storey_pl = f.create_entity("IfcLocalPlacement", bld_pl, axis2())
    storey = f.create_entity("IfcBuildingStorey", GlobalId=guid(), OwnerHistory=oh, Name="Level 1", Description="Data hall floor", ObjectType=None, ObjectPlacement=storey_pl, Representation=None, LongName=None, CompositionType="ELEMENT", Elevation=CEILING)
    f.create_entity("IfcRelAggregates", guid(), oh, None, None, project, [site])
    f.create_entity("IfcRelAggregates", guid(), oh, None, None, site, [building])
    f.create_entity("IfcRelAggregates", guid(), oh, None, None, building, [storey])

    elements = []

    def pset(el, name, props):
        plist = []
        for k, v in props:
            if isinstance(v, bool):
                t = f.create_entity("IfcBoolean", v)
            elif isinstance(v, int):
                t = f.create_entity("IfcInteger", v)
            elif isinstance(v, float):
                t = f.create_entity("IfcReal", v)
            else:
                t = f.create_entity("IfcLabel", str(v))
            plist.append(f.create_entity("IfcPropertySingleValue", k, None, t, None))
        ps = f.create_entity("IfcPropertySet", guid(), oh, name, None, plist)
        f.create_entity("IfcRelDefinesByProperties", guid(), oh, None, None, [el], ps)
        return ps

    def box(cls_name, name, obj_type, predefined, cx, cy, zbase, xdim, ydim, zheight,
            rot_deg=0.0, extra_psets=()):
        import math
        th = math.radians(rot_deg)
        ref = (math.cos(th), math.sin(th), 0.0)
        pl = f.create_entity("IfcLocalPlacement", storey_pl, axis2((cx, cy, zbase), ref))
        prof_pos = f.create_entity("IfcAxis2Placement2D", f.create_entity("IfcCartesianPoint", [0.0, 0.0]), f.create_entity("IfcDirection", [1.0, 0.0]))
        profile = f.create_entity("IfcRectangleProfileDef", ProfileType="AREA", ProfileName=None, Position=prof_pos, XDim=xdim, YDim=ydim)
        pos = f.create_entity("IfcCartesianPoint", [0.0, 0.0, 0.0])
        solid = f.create_entity("IfcExtrudedAreaSolid", profile, f.create_entity("IfcAxis2Placement3D", pos, dir3((0.0, 0.0, 1.0)), dir3((1.0, 0.0, 0.0))), dir3((0.0, 0.0, 1.0)), zheight)
        rep = f.create_entity("IfcShapeRepresentation", sub, "Body", "SweptSolid", [solid])
        prod_rep = f.create_entity("IfcProductDefinitionShape", Name=None, Description=None, Representations=[rep])
        kw = dict(GlobalId=guid(), OwnerHistory=oh, Name=name, Description=None, ObjectType=obj_type, ObjectPlacement=pl, Representation=prod_rep, PredefinedType=predefined)
        try:
            el = f.create_entity(cls_name, **kw)
        except ValueError:
            kw.pop("PredefinedType")
            el = f.create_entity(cls_name, **kw)
        elements.append(el)
        pset(el, "Pset_DCM_Common", [("Element_Type", obj_type), ("Hall_Id", HALL_ID)])
        for pname, props in extra_psets:
            pset(el, pname, props)
        return el

    # --- structure: walls, roof, access floor ---
    box("IfcWall", "Wall-South", "Wall", "STANDARD", 13500.0, -150.0, 0.0, 27300.0, 300.0, CEILING)
    box("IfcWall", "Wall-North", "Wall", "STANDARD", 13500.0, 21150.0, 0.0, 27300.0, 300.0, CEILING)
    box("IfcWall", "Wall-West", "Wall", "STANDARD", -150.0, 10500.0, 0.0, 300.0, 21000.0, CEILING)
    box("IfcWall", "Wall-East", "Wall", "STANDARD", 27150.0, 10500.0, 0.0, 300.0, 21000.0, CEILING)
    box("IfcSlab", "Roof Slab", "Roof", "ROOF", 13500.0, 10500.0, CEILING, 27300.0, 21300.0, 200.0)
    box("IfcSlab", "Access Floor", "Access Floor", "FLOOR", 13500.0, 10500.0, -300.0, ROOM_X, ROOM_Y, 300.0,
        extra_psets=[("Pset_DCM_AccessFloor", [("Panel_Size_X_Mm", 600), ("Panel_Size_Y_Mm", 600),
                                                ("Panel_Count_X", 45), ("Panel_Count_Y", 35),
                                                ("Floor_Height_Mm", 300)])])

    # --- columns ---
    for i, (cx, cy) in enumerate(COLUMNS, 1):
        box("IfcColumn", f"Column-{i:02d}", "Column", "COLUMN", cx, cy, 0.0, 700.0, 700.0, CEILING,
            extra_psets=[("Pset_DCM_Column", [("Size_X_Mm", 700), ("Size_Y_Mm", 700), ("Height_Mm", 4500)])])

    # --- PDUs (east margin, one per row) ---
    for i, (cx, cy) in enumerate(PDUS, 1):
        box("IfcUnitaryEquipment", f"PDU-{i}", "PDU", "USERDEFINED", cx, cy, 0.0, 1000.0, 900.0, 2000.0,
            extra_psets=[("Pset_DCM_PDU", [("Width_Mm", 1000), ("Depth_Mm", 900), ("Height_Mm", 2000),
                                            ("Dedicated_Space_Mm", 1800)])])

    # --- CRAHs ---
    for i, (cx, cy) in enumerate(CRAH_PERIMETER, 1):
        box("IfcUnitaryEquipment", f"CRAH-{i}", "CRAH", "USERDEFINED", cx, cy, 0.0, 1200.0, 900.0, 2100.0,
            extra_psets=[("Pset_DCM_CRAH", [("Width_Mm", 1200), ("Depth_Mm", 900), ("Height_Mm", 2100),
                                             ("Type", "PERIMETER")])])
    for i, (cx, cy) in enumerate(CRAH_INROW, 1):
        box("IfcUnitaryEquipment", f"CRAH-R{i:02d}", "CRAH", "USERDEFINED", cx, cy, 0.0, 600.0, 1200.0, 2000.0,
            extra_psets=[("Pset_DCM_CRAH", [("Width_Mm", 600), ("Depth_Mm", 1200), ("Height_Mm", 2000),
                                             ("Type", "IN-ROW")])])

    # --- racks ---
    for row_id, ry, facing, xs in ROWS:
        rot = 180.0 if facing == "SOUTH" else 0.0
        for j, cx in enumerate(xs, 1):
            box("IfcFurniture", f"Rack-{row_id}{j:02d}", "Rack", "USERDEFINED",
                float(cx), ry, 0.0, CAB_W, CAB_D, CAB_H, rot_deg=rot,
                extra_psets=[("Pset_DCM_Rack", [("Row_Id", row_id), ("Facing", facing),
                                                  ("Width_Mm", 600), ("Depth_Mm", 1200), ("Height_Mm", 2000),
                                                  ("U_Height", 44)])])

    # --- cold-aisle containment (roofs + side panels) ---
    for k, yc in enumerate([15300.0, 9900.0, 4500.0], 1):
        box("IfcBuildingElementProxy", f"Containment-CA{k} Roof", "Containment", "USERDEFINED",
            11100.0, yc, 2450.0, 18600.0, 1800.0, 50.0,
            extra_psets=[("Pset_DCM_Containment", [("Aisle_Id", f"CA-{k}"), ("Aisle_Width_Mm", 1800),
                                                    ("Enclosure_Type", "Cold Aisle Containment"),
                                                    ("Length_Mm", 18600), ("Roof_Elevation_Mm", 2450)])])
        for side, py in (("S", yc - 925.0), ("N", yc + 925.0)):
            box("IfcBuildingElementProxy", f"Containment-CA{k} Panel-{side}", "Containment", "USERDEFINED",
                11100.0, py, 2000.0, 18600.0, 50.0, 450.0,
                extra_psets=[("Pset_DCM_Containment", [("Aisle_Id", f"CA-{k}"), ("Aisle_Width_Mm", 1800),
                                                        ("Enclosure_Type", "Cold Aisle Containment"),
                                                        ("Length_Mm", 18600), ("Roof_Elevation_Mm", 2450)])])

    # --- overhead services ---
    def seg(cls_name, name, obj_type, predefined, segs, zc, width, depth, pset_name, pset_props):
        for i, (x1, y1, x2, y2) in enumerate(segs, 1):
            length = abs(x2 - x1) + abs(y2 - y1)
            if y1 == y2:
                cx, cy, rot = (x1 + x2) / 2.0, y1, 0.0
            else:
                cx, cy, rot = x1, (y1 + y2) / 2.0, 90.0
            box(cls_name, f"{name}-{i:02d}", obj_type, predefined, cx, cy, zc - depth / 2.0,
                length, width, depth, rot_deg=rot,
                extra_psets=[(pset_name, pset_props + [("Segment_Length_Mm", int(length)), ("Elevation_Mm", int(zc))])])

    seg("IfcCableCarrierSegment", "Telecom Cable Tray", "Telecom Cable Tray", "CABLETRAYSEGMENT",
        TRAY_SEGS, TRAY_Z, TRAY_W, TRAY_D, "Pset_DCM_CableTray",
        [("Width_Mm", 300), ("Depth_Mm", 150), ("Entry_Point", "WEST WALL")])
    seg("IfcCableCarrierSegment", "Power Busway", "Power Busway", "USERDEFINED",
        BUSWAY_SEGS, BUSWAY_Z, BUSWAY_W, BUSWAY_D, "Pset_DCM_Busway",
        [("Width_Mm", 300), ("Depth_Mm", 150), ("Entry_Point", "EAST WALL")])
    seg("IfcPipeSegment", "Chilled Water Pipe", "Chilled Water Pipe", "USERDEFINED",
        CHW_SEGS, CHW_Z, CHW_OD, CHW_OD, "Pset_DCM_ChilledWaterPipe",
        [("Pipe_Outside_Diameter_Mm", 219), ("Insulation_Thickness_Mm", 25.4),
         ("Outside_Diameter_With_Insulation_Mm", 270), ("Entry_Point", "SOUTH WALL")])
    seg("IfcPipeSegment", "Sprinkler Pipe", "Sprinkler Pipe", "USERDEFINED",
        SPR_PIPE_SEGS, 4425.0, 150.0, 150.0, "Pset_DCM_SprinklerPipe",
        [("Pipe_Outside_Diameter_Mm", 150)])

    # --- sprinkler heads ---
    for i, (cx, cy) in enumerate(SPRINKLER_XY, 1):
        box("IfcFlowTerminal", f"Sprinkler-{i:03d}", "Sprinkler", "USERDEFINED",
            cx, cy, 4200.0, 200.0, 200.0, 150.0,
            extra_psets=[("Pset_DCM_Sprinkler", [("Elevation_Mm", 4250), ("Clearance_Below_Mm", 460)])])

    f.create_entity("IfcRelContainedInSpatialStructure", guid(), oh, None, None, elements, storey)

    parent = os.path.dirname(os.path.abspath(OUT_PATH))
    if parent:
        os.makedirs(parent, exist_ok=True)
    try:
        f.header.file_name.time_stamp = "2025-01-01T00:00:00"
    except Exception:
        pass
    f.write(OUT_PATH)
    print(f"wrote {OUT_PATH}: {len(elements)} elements, {len(ROWS)} rack rows, "
          f"{sum(len(r[3]) for r in ROWS)} racks")


if __name__ == "__main__":
    main()
