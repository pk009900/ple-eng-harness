"""Data hall hall_seed005_d100 -- overhead MEP routing model (IFC4).

Self-contained: builds the hall from values reconciled from the seven
drawing sheets (baked in as literals) and writes one IFC4 file to
sys.argv[1] (default output/model.ifc).

Conventions (task contract):
  * Project length unit = millimetre; 2D profile point coordinates in mm.
  * Placement translation coordinates (metres) in IfcCartesianPoint.
  * Every direction / tier change in a service run is a new segment.
Coordinates: origin at SW corner of the hall bounding box, finished
floor (top of access floor) = Z 0, +X east, +Y north.
"""
import sys
import math

import ifcopenshell

OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"

# ---------------------------------------------------------------- constants
ROOM_W = 27000.0            # east-west extent (mm)
ROOM_D = 24000.0            # south-north extent (mm)
NOTCH_WEST = 18600.0        # NE notch: X > this AND Y > NOTCH_SOUTH is outside
NOTCH_SOUTH = 15600.0
CEILING_Z = 4800.0          # structural soffit above finished floor
ACCESS_FLOOR_Z0 = -300.0    # plenum 300 mm below finished floor

CAB_W = 600.0
CAB_D = 1100.0
CAB_H = 2200.0
# Cabinet slot west-face X in mm, from M-101 pixel calibration
# (X = (px - 271) * 7200/189).
SLOT_X = [321, 337, 353, 368, 384, 400, 416, 431, 447, 464, 479, 494, 511,
          526, 542, 557, 573, 589, 605, 620, 636, 652, 668, 683, 699, 715,
          731, 746, 762, 778, 794, 809, 825, 841]
SLOT_X_MM = [1950.0 + 600.0 * i for i in range(len(SLOT_X))]
SLOT_INDEX = {px: i for i, px in enumerate(SLOT_X)}

# Rows: (south face Y, north face Y, facing)  facing +1 = front to north
ROWS = [
    (10900.0, 12000.0, +1),   # R1
    (7900.0, 9000.0, -1),     # R2
    (5500.0, 6600.0, +1),     # R3
    (2500.0, 3600.0, -1),     # R4
]
# Cabinet slots present per row (absent slots = in-row cooling units / gaps)
ROW_SLOTS = {
    1: [321, 337, 353, 368, 384, 416, 431, 447, 464, 479, 494, 511, 526, 542,
        605, 620, 636, 652, 668, 683, 699, 715, 762, 778, 794, 809, 825, 841],
    2: [321, 337, 353, 368, 400, 416, 431, 479, 494, 526, 542, 605, 652, 668,
        683, 699, 746, 762, 778, 794],
    3: [321, 337, 353, 368, 400, 416, 431, 479, 494, 511, 526, 542, 605, 620,
        668, 683, 699, 746, 762, 778, 794, 809],
    4: [321, 337, 353, 368, 400, 416, 431, 447, 464, 479, 494, 511, 526, 605,
        620, 636, 652, 668, 683, 699, 746, 762, 778, 794, 809, 825],
}

COL_SIZE = 650.0
COL_H = CEILING_Z
COL_GRID = [7050.0, 14250.0, 21450.0]     # 7200 mm grid, 150 mm offset

# In-row cooling units (green hatched squares on M-101): centre px
INROW_CRAH_PX = [
    (406, 479), (558, 479), (752, 479),    # R1
    (390, 556), (516, 556), (742, 556),    # R2
    (390, 621), (559, 621), (721, 621),    # R3
    (390, 698), (553, 698), (736, 698),    # R4
]
INROW_W, INROW_D, INROW_H = 600.0, 1100.0, 2200.0

# Perimeter (south wall) CRAHs: centre px, block W x D
SOUTH_CRAH_PX = [(303.5, 765), (524, 765), (728.5, 765), (949, 765)]
SOUTH_W, SOUTH_D, SOUTH_H = 1220.0, 950.0, 2500.0

# PDUs east of the rows (E-101, orange squares): centre mm
PDUS = [(24414.0, 11466.0), (22817.0, 8229.0), (23236.0, 6057.0), (23855.0, 2819.0)]
PDU_W, PDU_D, PDU_H = 800.0, 800.0, 2000.0

DEFLECTOR_Z = 4180.0        # underside of sprinkler deflector
DEFLECTOR_TOP_Z = 4200.0

# Sprinkler head centres, F-101 pixel centres (cx, cy); 104 heads total.
SPRINKLER_PX = [
    (304, 152), (370, 152), (436, 152), (501, 152), (566, 152), (632, 152), (727, 152),
    (304, 218), (370, 218), (436, 218), (501, 218), (566, 218), (632, 218), (727, 218),
    (304, 284), (370, 284), (436, 284), (501, 284), (566, 284), (632, 284), (727, 284),
    (304, 350), (370, 350), (436, 350), (501, 350), (566, 350), (632, 350), (727, 350),
    (764, 400), (895, 400), (960, 400),
    (304, 416), (370, 416), (436, 416), (501, 416), (566, 416), (632, 416), (698, 416), (830, 416),
    (304, 481), (370, 481), (436, 481), (501, 481), (566, 481), (632, 481), (698, 481),
    (764, 481), (830, 481), (894, 481), (960, 481),
    (304, 546), (370, 546), (436, 546), (501, 546), (566, 546), (632, 546), (698, 546),
    (764, 546), (830, 546), (894, 546), (960, 546),
    (332, 589), (384, 589), (436, 589), (478, 589), (558, 589), (620, 589),
    (666, 589), (714, 589), (762, 589), (810, 589),
    (304, 612), (370, 612), (436, 612), (501, 612), (566, 612), (632, 612), (698, 612),
    (764, 612), (830, 612), (894, 612), (960, 612),
    (304, 678), (370, 678), (436, 678), (501, 678), (566, 678), (632, 678), (698, 678),
    (764, 678), (830, 678), (894, 678), (960, 678),
    (304, 744), (370, 744), (436, 744), (501, 744), (566, 744), (632, 744), (698, 744),
    (764, 744), (830, 744), (894, 744), (960, 744),
]

# Containment roofs over cold aisles (plan rectangles, Z bottom..top)
ROOF_Z0, ROOF_Z1 = 2400.0, 2450.0
ROOFS = [
    (1950.0, 12000.0, 22350.0, 13600.0),                       # north cold aisle
    (1950.0, 6600.0, 6650.0, 7900.0),                          # mid cold aisle (split at columns)
    (7450.0, 6600.0, 13850.0, 7900.0),
    (14650.0, 6600.0, 21050.0, 7900.0),
    (21950.0, 6600.0, 22350.0, 7900.0),
    (1950.0, 1000.0, 22350.0, 2500.0),                         # south cold aisle
]

# ------------------------------------------------------------- routing tiers
TRAY_W, TRAY_H, TRAY_Z0 = 300.0, 100.0, 2650.0                 # top 2750
BUS_W, BUS_H, BUS_Z0 = 200.0, 150.0, 3070.0                    # top 3220 (gap 320)
PIPE_R = 76.4                                                  # DN100 + 25.4 insulation
PIPE_ZC = 3320.0                                               # top 3396.4
ENTRY_Y = 12700.0                                              # west wall entry zone

Y_HOT_N = 9950.0      # hot aisle between R1/R2 backs
Y_HOT_S = 4550.0      # hot aisle between R3/R4 backs
X_SPINE = 1500.0      # west spine
X_MAIN_E = 22350.0
Y_SOUTH_MAIN = 1000.0
X_SOUTH_MAIN_E = 26000.0

TRAY_SEGS = [
    (0.0, ENTRY_Y, X_SPINE, ENTRY_Y),
    (X_SPINE, ENTRY_Y, X_SPINE, Y_HOT_S),
    (X_SPINE, Y_HOT_N, X_MAIN_E, Y_HOT_N),
    (X_SPINE, Y_HOT_S, X_MAIN_E, Y_HOT_S),
]
BUS_SEGS = list(TRAY_SEGS)
CHW_SEGS = [
    (0.0, ENTRY_Y, X_SPINE, ENTRY_Y),
    (X_SPINE, ENTRY_Y, X_SPINE, Y_SOUTH_MAIN),
    (X_SPINE, Y_SOUTH_MAIN, X_SOUTH_MAIN_E, Y_SOUTH_MAIN),
    (X_SPINE, Y_HOT_N, X_MAIN_E, Y_HOT_N),
    (X_SPINE, Y_HOT_S, X_MAIN_E, Y_HOT_S),
]

INSULATION_MM = 25.4


def px_to_mm_x(px):
    return (px - 271) * 7200.0 / 189.0


def px_to_mm_y(py):
    return (777 - py) * 7200.0 / 189.0


def seg_len(s):
    return abs(s[2] - s[0]) + abs(s[3] - s[1])


def point_seg_dist(px, py, s):
    x1, y1, x2, y2 = s
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


# ------------------------------------------------------------------- IFC build
f = ifcopenshell.file(schema="IFC4")

person = f.createIfcPerson(FamilyName="Principal Physical Engineer")
org = f.createIfcOrganization(Name="DCM", Description="Data Centre MEP Routing", Roles=None, Addresses=None)
app = f.createIfcApplication(ApplicationDeveloper=org, Version="1.0", ApplicationFullName="solution.py", ApplicationIdentifier="solution.py")
po = f.createIfcPersonAndOrganization(ThePerson=person, TheOrganization=org, Roles=None)
owner = f.createIfcOwnerHistory(OwningUser=po, OwningApplication=app, State=None, ChangeAction=None, CreationDate=1700000000)

len_mm = f.createIfcSIUnit(Dimensions=None, UnitType="LENGTHUNIT", Prefix="MILLI", Name="METRE")
area_m2 = f.createIfcSIUnit(Dimensions=None, UnitType="AREAUNIT", Prefix=None, Name="SQUARE_METRE")
vol_m3 = f.createIfcSIUnit(Dimensions=None, UnitType="VOLUMEUNIT", Prefix=None, Name="CUBIC_METRE")
ang_rad = f.createIfcSIUnit(Dimensions=None, UnitType="PLANEANGLEUNIT", Prefix=None, Name="RADIAN")
units = f.createIfcUnitAssignment([len_mm, area_m2, vol_m3, ang_rad])

world_place = f.createIfcAxis2Placement3D(Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0)), Axis=None, RefDirection=None)
geom_ctx = f.createIfcGeometricRepresentationContext(ContextIdentifier="Model", ContextType="Model", CoordinateSpaceDimension=3, Precision=1.0e-5, WorldCoordinateSystem=world_place)
body_ctx = f.createIfcGeometricRepresentationSubContext(
    ContextIdentifier="Body", ContextType="Model", CoordinateSpaceDimension=None,
    Precision=None, WorldCoordinateSystem=None, ParentContext=geom_ctx,
    TargetScale=None, TargetView="MODEL_VIEW", UserDefinedTargetView=None)

project = f.createIfcProject(
    GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name="hall_seed005_d100",
    Description="Overhead MEP routing model", ObjectType=None,
    LongName="DC Hall seed005 d100", Phase=None,
    RepresentationContexts=[geom_ctx], UnitsInContext=units)

site = f.createIfcSite(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name="Site",
                       Description=None, ObjectType=None, LongName=None,
                       CompositionType="ELEMENT", RefLatitude=None, RefLongitude=None,
                       RefElevation=0.0, LandTitleNumber=None, SiteAddress=None)
building = f.createIfcBuilding(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name="Building",
                               Description=None, ObjectType=None, LongName=None,
                               CompositionType="ELEMENT", BuildingAddress=None)
storey = f.createIfcBuildingStorey(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name="Level 1",
                                   Description=None, ObjectType=None, LongName=None,
                                   CompositionType="ELEMENT", Elevation=0.0)
for prod, place in [(site, (0.0, 0.0, 0.0)), (building, (0.0, 0.0, 0.0)), (storey, (0.0, 0.0, 0.0))]:
    pl = f.createIfcLocalPlacement(PlacementRelTo=None, RelativePlacement=world_place)
    prod.ObjectPlacement = pl
    prod.Representation = None

f.createIfcRelAggregates(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name=None, Description=None,
                         RelatingObject=project, RelatedObjects=[site])
f.createIfcRelAggregates(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name=None, Description=None,
                         RelatingObject=site, RelatedObjects=[building])
f.createIfcRelAggregates(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name=None, Description=None,
                         RelatingObject=building, RelatedObjects=[storey])

all_products = []


def placement(x_mm, y_mm, z_mm, axis=None, ref=None):
    ax = f.createIfcDirection(axis) if axis else None
    rf = f.createIfcDirection(ref) if ref else None
    loc = f.createIfcCartesianPoint((x_mm / 1000.0, y_mm / 1000.0, z_mm / 1000.0))
    ax2 = f.createIfcAxis2Placement3D(loc, ax, rf)
    return f.createIfcLocalPlacement(PlacementRelTo=None, RelativePlacement=ax2)


def poly_profile(points_mm):
    pts = [f.createIfcCartesianPoint((float(x), float(y))) for x, y in points_mm]
    line = f.createIfcPolyline(Points=pts)
    return f.createIfcArbitraryClosedProfileDef("AREA", None, line)


def rect_profile(cx, cy, w, d):
    hw, hd = w / 2.0, d / 2.0
    return poly_profile([(cx - hw, cy - hd), (cx + hw, cy - hd),
                         (cx + hw, cy + hd), (cx - hw, cy + hd)])


def extrude(profile, depth_mm):
    pos = f.createIfcAxis2Placement3D(Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0)), Axis=None, RefDirection=None)
    direc = f.createIfcDirection((0.0, 0.0, 1.0))
    return f.createIfcExtrudedAreaSolid(profile, pos, direc, float(depth_mm))


def add_product(entity, solids, place):
    """Attach placement + swept-solid representation, register in storey."""
    entity.ObjectPlacement = place
    items = list(solids)
    shape = f.createIfcShapeRepresentation(body_ctx, "Body", "SweptSolid", items)
    entity.Representation = f.createIfcProductDefinitionShape(None, None, [shape])
    all_products.append(entity)
    return entity


def pset(entity, name, props):
    """props: list of (prop_name, ifc_type, value)."""
    plist = []
    for pname, ptype, val in props:
        if ptype == "REAL":
            v = f.createIfcReal(float(val))
        elif ptype == "INTEGER":
            v = f.createIfcInteger(int(val))
        elif ptype == "BOOLEAN":
            v = f.createIfcBoolean(bool(val))
        else:
            v = f.createIfcLabel(str(val))
        plist.append(f.createIfcPropertySingleValue(pname, None, v, None))
    ps = f.createIfcPropertySet(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name=name,
                                Description=None, HasProperties=plist)
    f.createIfcRelDefinesByProperties(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name=None,
                                      Description=None, RelatedObjects=[entity],
                                      RelatingPropertyDefinition=ps)
    return ps


def box_element(cls_name, name, predefined, objtype, cx, cy, z0, w, d, h, ref=(1.0, 0.0, 0.0)):
    solid = extrude(rect_profile(0.0, 0.0, w, d), h)
    place = placement(cx, cy, z0, axis=(0.0, 0.0, 1.0), ref=ref)
    kwargs = dict(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name=name, Description=None,
                  ObjectType=objtype, ObjectPlacement=None, Representation=None)
    if predefined is not None:
        kwargs["PredefinedType"] = predefined
    ent = getattr(f, "create" + cls_name)(**kwargs)
    return add_product(ent, [solid], place)


# --------------------------------------------------------------------- slabs
room_outline = [(0.0, 0.0), (ROOM_W, 0.0), (ROOM_W, NOTCH_SOUTH),
                (NOTCH_WEST, NOTCH_SOUTH), (NOTCH_WEST, ROOM_D), (0.0, ROOM_D),
                (0.0, 0.0)]

floor = f.createIfcSlab(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name="Access Floor",
                        Description="Raised access floor, finish level Z0",
                        ObjectType="AccessFloor", ObjectPlacement=None,
                        Representation=None, PredefinedType="FLOOR")
add_product(floor, [extrude(poly_profile(room_outline), 300.0)],
            placement(0.0, 0.0, ACCESS_FLOOR_Z0, axis=(0.0, 0.0, 1.0), ref=(1.0, 0.0, 0.0)))
pset(floor, "Pset_DCM_AccessFloor", [
    ("PlenumDepthMm", "REAL", 300.0),
    ("FinishedFloorElevationMm", "REAL", 0.0),
    ("UsableForServices", "BOOLEAN", True),
])

ceiling = f.createIfcSlab(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name="Ceiling",
                          Description="Structural soffit", ObjectType="Ceiling",
                          ObjectPlacement=None, Representation=None,
                          PredefinedType="NOTDEFINED")
add_product(ceiling, [extrude(poly_profile(room_outline), 200.0)],
            placement(0.0, 0.0, CEILING_Z, axis=(0.0, 0.0, 1.0), ref=(1.0, 0.0, 0.0)))

# ------------------------------------------------------------------ columns
for ci, gx in enumerate(COL_GRID, 1):
    for cj, gy in enumerate(COL_GRID, 1):
        if gx > NOTCH_WEST and gy > NOTCH_SOUTH:
            continue  # inside NE notch
        col = box_element("IfcColumn", "Column C%d-%d" % (ci, cj), "NOTDEFINED",
                          "Column", gx, gy, 0.0, COL_SIZE, COL_SIZE, COL_H)
        pset(col, "Pset_DCM_Column", [
            ("GridXMm", "REAL", gx), ("GridYMm", "REAL", gy),
            ("GridPitchMm", "INTEGER", 7200), ("GridOffsetMm", "INTEGER", 150),
            ("FullClearHeight", "BOOLEAN", True),
        ])

# ------------------------------------------------------------------ cabinets
for ridx, (ys, yn, facing) in enumerate(ROWS, 1):
    yc = (ys + yn) / 2.0
    ref = (1.0, 0.0, 0.0) if facing > 0 else (-1.0, 0.0, 0.0)
    for px in ROW_SLOTS[ridx]:
        cx = SLOT_X_MM[SLOT_INDEX[px]] + CAB_W / 2.0
        nm = "Rack R%d-%03d" % (ridx, SLOT_INDEX[px] + 1)
        rack = box_element("IfcFurniture", nm, "USERDEFINED", "Rack",
                           cx, yc, 0.0, CAB_W, CAB_D, CAB_H, ref=ref)
        pset(rack, "Pset_DCM_Rack", [
            ("RowId", "LABEL", "R%d" % ridx),
            ("Facing", "LABEL", "North" if facing > 0 else "South"),
            ("WidthMm", "REAL", CAB_W), ("DepthMm", "REAL", CAB_D),
            ("HeightMm", "REAL", CAB_H),
            ("OnTileGrid", "BOOLEAN", True),
        ])

# ------------------------------------------------------------- cooling units
crah_centres = []
INROW_CRAH_SLOTS = [
    (1, 400), (1, 557), (1, 746),
    (2, 384), (2, 511), (2, 731),
    (3, 384), (3, 557), (3, 715),
    (4, 384), (4, 542), (4, 731),
]
for i, (ridx, slot_px) in enumerate(INROW_CRAH_SLOTS, 1):
    cx = SLOT_X_MM[SLOT_INDEX[slot_px]] + CAB_W / 2.0
    ys, yn, _f = ROWS[ridx - 1]
    cy = (ys + yn) / 2.0
    crah_centres.append((cx, cy))
    u = box_element("IfcAirTerminal", "InRow CRAH %02d" % i, "NOTDEFINED", "CRAH",
                    cx, cy, 0.0, INROW_W, INROW_D, INROW_H)
    pset(u, "Pset_DCM_CRAH", [
        ("Type", "LABEL", "InRow"), ("WidthMm", "REAL", INROW_W),
        ("DepthMm", "REAL", INROW_D), ("HeightMm", "REAL", INROW_H),
    ])
for i, (px, py) in enumerate(SOUTH_CRAH_PX, 1):
    cx, cy = px_to_mm_x(px), SOUTH_D / 2.0
    crah_centres.append((cx, cy))
    u = box_element("IfcAirTerminal", "Perimeter CRAH S%d" % i, "NOTDEFINED", "CRAH",
                    cx, cy, 0.0, SOUTH_W, SOUTH_D, SOUTH_H)
    pset(u, "Pset_DCM_CRAH", [
        ("Type", "LABEL", "Perimeter"), ("WidthMm", "REAL", SOUTH_W),
        ("DepthMm", "REAL", SOUTH_D), ("HeightMm", "REAL", SOUTH_H),
    ])

# ----------------------------------------------------------------------- PDUs
pdu_clearance = None
for i, (cx, cy) in enumerate(PDUS, 1):
    pdu = box_element("IfcElectricDistributionBoard", "PDU %d" % i, "NOTDEFINED",
                      "PDU", cx, cy, 0.0, PDU_W, PDU_D, PDU_H)
    # vertical clearance PDU top -> nearest CHW pipe (bottom of insulation)
    best = None
    for s in CHW_SEGS:
        d = point_seg_dist(cx, cy, s)
        if best is None or d < best:
            best = d
    pdu_clearance = (PIPE_ZC - PIPE_R) - PDU_H
    pset(pdu, "Pset_DCM_PDU", [
        ("WidthMm", "REAL", PDU_W), ("DepthMm", "REAL", PDU_D),
        ("HeightMm", "REAL", PDU_H),
        ("DedicatedSpaceAboveMm", "INTEGER", 1800),
        ("ChilledWaterFreeAbove", "BOOLEAN", True),
    ])
    pset(pdu, "Pset_DCM_Clearance", [
        ("VerticalClearancePduTopToChilledWaterMm", "REAL", pdu_clearance),
        ("NearestChilledWaterPlanDistanceMm", "REAL", best),
    ])

# ------------------------------------------------------ containment roofs
for i, (x1, y1, x2, y2) in enumerate(ROOFS, 1):
    roof = f.createIfcSlab(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner,
                           Name="Containment Roof %d" % i,
                           Description="Cold aisle containment roof",
                           ObjectType="ContainmentRoof", ObjectPlacement=None,
                           Representation=None, PredefinedType="ROOF")
    add_product(roof, [extrude(rect_profile(0.0, 0.0, x2 - x1, y2 - y1), ROOF_Z1 - ROOF_Z0)],
                placement((x1 + x2) / 2.0, (y1 + y2) / 2.0, ROOF_Z0,
                          axis=(0.0, 0.0, 1.0), ref=(1.0, 0.0, 0.0)))
    pset(roof, "Pset_DCM_Containment", [
        ("RoofBottomMm", "REAL", ROOF_Z0), ("RoofTopMm", "REAL", ROOF_Z1),
    ])

# ------------------------------------------------------------------ sprinklers
# Pre-compute per-head clearances to each overhead service (vertical, mm).
services_z = [
    ("CableTray", TRAY_SEGS, TRAY_W, TRAY_Z0 + TRAY_H),
    ("Busway", BUS_SEGS, BUS_W, BUS_Z0 + BUS_H),
    ("ChilledWater", CHW_SEGS, 2 * PIPE_R, PIPE_ZC + PIPE_R),
]
for i, (px, py) in enumerate(SPRINKLER_PX, 1):
    hx, hy = px_to_mm_x(px), px_to_mm_y(py)
    drop = extrude(rect_profile(0.0, 0.0, 50.0, 50.0), CEILING_Z - DEFLECTOR_TOP_Z)
    disc_pts = []
    for k in range(12):
        a = 2 * math.pi * k / 12.0
        disc_pts.append((60.0 * math.cos(a), 60.0 * math.sin(a)))
    disc = extrude(poly_profile(disc_pts), DEFLECTOR_TOP_Z - DEFLECTOR_Z)
    spr = f.createIfcFireSuppressionTerminal(
        GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name="Sprinkler Head %03d" % i,
        Description="Sprinkler head", ObjectType="SprinklerHead",
        ObjectPlacement=None, Representation=None, PredefinedType="NOTDEFINED")
    add_product(spr, [drop, disc],
                placement(hx, hy, DEFLECTOR_Z, axis=(0.0, 0.0, 1.0), ref=(1.0, 0.0, 0.0)))
    props = [("DeflectorHeightMm", "REAL", DEFLECTOR_Z),
             ("CeilingHeightMm", "REAL", CEILING_Z)]
    for sname, segs, halfw, topz in services_z:
        best = None
        for s in segs:
            if point_seg_dist(hx, hy, s) <= halfw / 2.0 + 60.0:
                clr = DEFLECTOR_Z - topz
                if best is None or clr < best:
                    best = clr
        props.append(("ClearanceBelowDeflectorTo%sMm" % sname, "REAL",
                      best if best is not None else -1.0))
    pset(spr, "Pset_DCM_Sprinkler", props)


# ------------------------------------------------------------------- routing
def dir_axes(seg):
    x1, y1, x2, y2 = seg
    dx, dy = x2 - x1, y2 - y1
    if dx > 0:
        return (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)
    if dx < 0:
        return (-1.0, 0.0, 0.0), (0.0, -1.0, 0.0)
    if dy > 0:
        return (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0)
    return (0.0, -1.0, 0.0), (1.0, 0.0, 0.0)


def route_segments(cls_name, predefined, objtype, display, segs, width, height,
                   z_bottom, total_overhead, pset_name, extra_props, sep_value=None):
    created = []
    for i, seg in enumerate(segs, 1):
        x1, y1, x2, y2 = seg
        length = seg_len(seg)
        axis, ref = dir_axes(seg)
        prof = rect_profile(0.0, height / 2.0, width, height)
        solid = extrude(prof, length)
        kw = dict(GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner,
                  Name="%s Segment %d" % (display, i), Description=display,
                  ObjectType=objtype, ObjectPlacement=None, Representation=None)
        if predefined is not None:
            kw["PredefinedType"] = predefined
        ent = getattr(f, "create" + cls_name)(**kw)
        add_product(ent, [solid], placement(x1, y1, z_bottom, axis=axis, ref=ref))
        props = list(extra_props) + [
            ("SegmentLengthMm", "REAL", length),
            ("OverheadLengthMm", "REAL", length),
            ("UnderFloorLengthMm", "REAL", 0.0),
            ("NetworkOverheadLengthMm", "REAL", total_overhead),
            ("NetworkUnderFloorLengthMm", "REAL", 0.0),
            ("InsulationThicknessMm", "REAL", INSULATION_MM if objtype == "ChilledWaterPipe" else 0.0),
        ]
        if sep_value is not None:
            props.append(("MinSeparationToBuswayMm", "REAL", sep_value))
            props.append(("MinSeparationToCableTrayMm", "REAL", sep_value))
        pset(ent, pset_name, props)
        created.append(ent)
    return created


tray_total = sum(seg_len(s) for s in TRAY_SEGS)
bus_total = sum(seg_len(s) for s in BUS_SEGS)
chw_total = sum(seg_len(s) for s in CHW_SEGS)
tray_bus_sep = BUS_Z0 - (TRAY_Z0 + TRAY_H)   # 320 mm vertical edge gap

route_segments("IfcCableCarrierSegment", "NOTDEFINED", "CableTray", "Cable Tray",
               TRAY_SEGS, TRAY_W, TRAY_H, TRAY_Z0, tray_total, "Pset_DCM_CableTray",
               [("TierBottomMm", "REAL", TRAY_Z0),
                ("TierTopMm", "REAL", TRAY_Z0 + TRAY_H),
                ("WidthMm", "REAL", TRAY_W), ("DepthMm", "REAL", TRAY_H)],
               sep_value=tray_bus_sep)

route_segments("IfcFlowSegment", None, "Busway", "Busway",
               BUS_SEGS, BUS_W, BUS_H, BUS_Z0, bus_total, "Pset_DCM_Busway",
               [("TierBottomMm", "REAL", BUS_Z0),
                ("TierTopMm", "REAL", BUS_Z0 + BUS_H),
                ("WidthMm", "REAL", BUS_W), ("DepthMm", "REAL", BUS_H)],
               sep_value=tray_bus_sep)

# Chilled water: circular insulated profile, placement at pipe centre height.
pipe_pts = []
for k in range(16):
    a = 2 * math.pi * k / 16.0
    pipe_pts.append((PIPE_R * math.cos(a), PIPE_R * math.sin(a)))
for i, seg in enumerate(CHW_SEGS, 1):
    x1, y1, x2, y2 = seg
    length = seg_len(seg)
    axis, ref = dir_axes(seg)
    prof = poly_profile(pipe_pts)
    solid = extrude(prof, length)
    ent = f.createIfcPipeSegment(
        GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name="Chilled Water Pipe Segment %d" % i,
        Description="Chilled water pipe (insulated)", ObjectType="ChilledWaterPipe",
        ObjectPlacement=None, Representation=None, PredefinedType="NOTDEFINED")
    add_product(ent, [solid], placement(x1, y1, PIPE_ZC, axis=axis, ref=ref))
    pset(ent, "Pset_DCM_ChilledWater", [
        ("TierBottomMm", "REAL", PIPE_ZC - PIPE_R),
        ("TierTopMm", "REAL", PIPE_ZC + PIPE_R),
        ("OutsideDiameterMm", "REAL", 2 * PIPE_R),
        ("InsulationThicknessMm", "REAL", INSULATION_MM),
        ("SegmentLengthMm", "REAL", length),
        ("OverheadLengthMm", "REAL", length),
        ("UnderFloorLengthMm", "REAL", 0.0),
        ("NetworkOverheadLengthMm", "REAL", chw_total),
        ("NetworkUnderFloorLengthMm", "REAL", 0.0),
    ])

# Contain everything in the storey.
f.createIfcRelContainedInSpatialStructure(
    GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner, Name=None, Description=None,
    RelatedElements=all_products, RelatingStructure=storey)

import os
os.makedirs(os.path.dirname(os.path.abspath(OUT_PATH)), exist_ok=True)
f.write(OUT_PATH)
print("Wrote %s (%d products)" % (OUT_PATH, len(all_products)))
