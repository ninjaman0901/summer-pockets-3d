"""Build the recessed port from the existing boat, a bow landing and new quay geometry.
Run Blender in the project root. Design coordinates are Godot world metres.
"""

import bpy, sys, math, random, json
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
import build_port2 as p
import build_landmarks as m
from build_landmarks import box as B, tube as T, beam as L, colbox as C, pts
from ground_sampler import GroundSampler

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
root = Path.cwd()
rng = random.Random(719)
m.PALETTE.update(
    Quay="c8c4b9",
    Salt="e2dcd0",
    Plinth="aba99f",
    Moss="85867c",
    Tar="44474c",
    SeaGrass="748f57",
    BoardShade="4d5a68", JettyBlue="587492", BlueFrame="316383",
    CanvasSea="395c77", CanvasPeach="ad6460", CanvasReed="999c70",
    IronOxide="855748", SeaCoal="3d4650", TintGlass="3f4b56",
    TenderIvory="acaa98", TenderMoss="576963", ApronShade="958777",
    ApronWarm="9d9186", ApronPale="a19789", DryJoint="746863",
    DockDark="766c69", DockWarm="988574", CapStone="aca196",
    SeaLight="b4ca76",
    SeaDark="85a760",
    Marine="27747c",
    Drift="aa8564",
    Gantry="f4edf0",
    GantryShadow="c9c4ce",
    Lacquer="ae3426",
    Fern="638449",
    SeaSlate="687889",
    Haze="95abba",
    Kiln="9d5942",
    Ochre="c29770",
    Dusk="626571",
    BlueHull="397991",
    BlueGlass="355970",
)


def slab(name, mat, x, y, z, w, h, d, solid=False):
    B(name, mat, (x, y, z), (w, h, d))
    if solid:
        C(name + "Body", (x, y, z), (w, h, d))


def post(name, mat, x, y, z, h, r):
    T(name, mat, (x, y, z), (x, y + h, z), r, seg=10)


def loop(g, x, y, z, r, t, mats, axis="z", n=20):
    def at(a):
        i, j = r * cos(a), r * sin(a)
        return (
            (x + i, y + j, z)
            if axis == "z"
            else (x, y + j, z + i)
            if axis == "x"
            else (x + i, y, z + j)
        )

    for i in range(n):
        T(g, mats[i * len(mats) // n], at(i * tau / n), at((i + 1) * tau / n), t, seg=6)


def sag(g, mat, a, b, drop, r):
    def at(t):
        x, y, z = [u + (v - u) * t for u, v in zip(a, b)]
        return (x, y - 4 * t * (1 - t) * drop, z)

    for j in range(9):
        T(g, mat, at(j / 9), at((j + 1) / 9), r, seg=6)


def sleeper(g, x1, x2, z1, z2, y=2):
    w, d = x2 - x1, z2 - z1
    slab(g, "Plinth", (x1 + x2) / 2, y - 1.77, (z1 + z2) / 2, w, 3.52, d)
    C(g + "Support", ((x1 + x2) / 2, y - 0.29, (z1 + z2) / 2), (w, 0.57, d))
    nx, nz = max(1, round(w / 3.3)), max(1, round(d / 3.4))
    for i in range(nx):
        for j in range(nz):
            slab(
                g,
                rng.choice(["ApronWarm", "ApronPale", "ApronWarm", "ApronShade"]),
                x1 + (i + 0.5) * w / nx,
                y - 0.028,
                z1 + (j + 0.5) * d / nz,
                w / nx - 0.014,
                0.064,
                d / nz - 0.014,
            )


def wall(name, x1, z1, x2, z2, h=0.75, y=2):
    n = math.ceil(math.hypot(x2 - x1, z2 - z1) / 2.82)
    for j in range(n):
        x = x1 + (j + 0.5) * (x2 - x1) / n
        z = z1 + (j + 0.5) * (z2 - z1) / n
        w = abs(x2 - x1) / n or 0.34
        d = abs(z2 - z1) / n or 0.34
        slab(
            name,
            rng.choice(["DockDark", "DockDark", "DockWarm"]),
            x,
            y + h * 0.5 - 0.05,
            z,
            w - 0.016,
            h + 0.1,
            d - 0.016,
        )
        slab(name, "CapStone", x, y + h, z, w + 0.005, 0.065, d + 0.005)
        if z1 == z2:
            T(
                name,
                "StoneShadow",
                (x, y + 0.054, z - 0.175),
                (x, y + 0.054, z + 0.175),
                0.045,
                seg=8,
            )
    C(
        name + "Stop",
        ((x1 + x2) / 2, y + h / 2, (z1 + z2) / 2),
        (abs(x2 - x1) or 0.34, h, abs(z2 - z1) or 0.34),
    )


def ferry():
    # The new entrance is at the flat end of the ship. Both sides are closed.
    p.STATIONS = p.STATIONS[:8] + [(25.65, 1.94, 0.35)]
    p.GATE = (90, 91)
    p.hull()
    for key in list(m.buckets):
        if key in [
            "CarDeckLane",
            "FerryMooringLines",
            "LowerFlaredBulwarks",
        ] or key.startswith("FerryTip25"):
            del m.buckets[key]
    # Remove only the two transverse deck rails (stern is restored separately).
    del m.buckets["FerryLowerWeatherGuard"]
    for s in [-1, 1]:
        for a, b in zip(p.STATIONS, p.STATIONS[1:]):
            p.railing(
                "FerryRails",
                (7.5 + s * a[1], a[0]),
                (7.5 + s * b[1], b[0]),
                p.DECK,
                p.WHITE,
                0.85,
                1.5,
            )
    p.railing("FerryRails", (6.71, 14.7), (8.29, 14.7), p.DECK, p.WHITE, 0.9, 1.3)
    # Shift the original aft seat to starboard, away from the centre aisle.
    for group in ["FerryInsetBench", "FerryInsetSeat-colonly"]:
        vv = m.buckets[group][0]
        vv[:] = [(x + 0.87, y, z) for x, y, z in vv]
    for key, (vertices, faces, materials) in m.buckets.items():
        for i, (u, v, y) in enumerate(vertices):
            vertices[i] = (
                46.0 + (25.65 + v) * 2.25,
                -(5 + (u - 7.5) * 1.87),
                1.995 + (y + 0.37) * 1.42,
            )
        if key == "PassengerFerryCrimsonHull":
            materials[:] = [
                "Lacquer" if k in [p.WHITE, p.RED] else k for k in materials
            ]
    for s in [-1, 1]:
        z = 5 + 3.46 * s
        outline = [
            (45.96, 1.86),
            (45.6, 3.45),
            (47.05, 3.45),
            (49.1, 2.59),
            (54, 2.56),
            (54, 1.86),
        ]
        pts(
            "BowCheeks",
            "Lacquer",
            [(x, y, z) for x, y in outline],
            [tuple(range(6)), tuple(reversed(range(6)))],
        )
        slab("BowCheeks", "Lacquer", 46.36, 2.72, z, 1.42, 1.47, 0.21)
        slab("BowCheeks", "Gantry", 46.32, 3.03, z + s * 0.12, 0.61, 0.13, 0.06)
        for i in range(8):
            slab(
                "FerryStair",
                "MaritimeCream",
                60 + i * 0.43,
                2.13 + i * 0.394,
                5 + s * 2.38,
                0.5,
                0.11,
                1.12,
            )
        for dz in [-0.53, 0.53]:
            L(
                "StairRail",
                "Gantry",
                (60, 3.1, 5 + s * 2.38 + dz),
                (63.25, 6, 5 + s * 2.38 + dz),
                0.055,
            )
        for x in [49, 62]:
            sag(
                "Mooring",
                "Straw",
                (x, 2.65, 5 + s * 4.05),
                (x - 2, 2.35, 5 + s * 5.95),
                0.29,
                0.049,
            )
    for s in [-1, 1]:
        # Closed bulwark behind the ramp cheek, continuous with the red hull.
        for a, b in zip(p.STATIONS, p.STATIONS[1:]):
            va, vb = 46 + (25.65 - a[0]) * 2.25, 46 + (25.65 - b[0]) * 2.25
            za, zb = 5 + s * (a[1] * 1.87 + 0.028), 5 + s * (b[1] * 1.87 + 0.028)
            L("Enamel", "Lacquer", (va, 2.17, za), (vb, 2.17, zb), 0.47, 0.11)
            L("RailCap", "Gantry", (va, 2.412, za), (vb, 2.412, zb), 0.043, 0.115)
    # Warm white bridge fascia with the island route.
    slab("BridgeName", "MaritimeCream", 46.53, 5.86, 5, 0.14, 1.01, 5.52)
    bpy.ops.object.text_add(location=(0, 29 - 46.44, 3.86), rotation=(pi / 2, 0, -pi))
    ob = bpy.context.object
    ob.name = "FerryName"
    ob.data.font = bpy.data.fonts.load(
        "/usr/share/fonts/adobe-source-han-sans/SourceHanSansCN-Bold.otf"
    )
    ob.data.body = "宇都　鳥白島"
    ob.data.align_x = "CENTER"
    ob.data.align_y = "CENTER"
    ob.data.size = 0.78
    ob.data.extrude = 0.008
    ob.data.materials.append(m.mat("Gunmetal"))
    bpy.ops.object.convert(target="MESH")


def gate():
    for z in [0.24, 9.76]:
        for x in [42.6, 44.14]:
            slab("GantryFoot", "Plinth", x, 2.29, z, 1.34, 0.59, 1.32, True)
            post("Capstan", "Gantry", x, 2.58, z, 6.8, 0.32)
            for y in [2.61, 3.2, 8.85]:
                post("Capstan", "GantryShadow", x, y, z, 0.16, 0.40)
        post("Lift", "Gunmetal", 43.34, 1.8, z, 3.55, 0.13)
        post("Lift", "GantryShadow", 43.34, 4.6, z, 4.1, 0.225)
        for i in range(16):
            post("Lift", "Rubber", 43.34, 2.55 + i * 0.12, z, 0.055, 0.159)
        for x in [42.92, 43.69]:
            L("Overhead", "Gantry", (x, 9.7, z - 0.25), (x, 9.7, z + 0.25), 0.092)
    slab("Portal", "Gantry", 43.32, 9.52, 5, 2.58, 1.12, 11.25)
    slab("Portal", "GantryShadow", 43.32, 8.97, 5, 2.66, 0.14, 11.29)
    for x in [42.09, 44.55]:
        for j in range(10):
            post("Safety", "Gantry", x, 10.08, -0.45 + 1.21 * j, 1.07, 0.033)
        for h in [10.36, 10.76, 11.15]:
            T("Safety", "Gantry", (x, h, -0.52), (x, h, 10.52), 0.04, seg=7)
        for z in [1.4, 3.65, 6.35, 8.6]:
            slab("Floodlight", "GantryShadow", x, 9.49, z, 0.43, 0.29, 0.36)
    post("Aerial", "Gantry", 43.3, 10.05, 0.15, 3.02, 0.041)
    slab("Bridge", "SeaGray", 45.14, 1.88, 5, 2.57, 0.236, 5.5, True)
    for i in range(15):
        slab(
            "BridgeTread", "Galvanized", 44.15 + i * 0.15, 2.006, 5, 0.037, 0.014, 5.31
        )
    for z in [2.23, 7.77]:
        for x in [43.9, 45.8]:
            post("RampRail", "SteelShade", x, 2, z, 0.99, 0.046)
        for h in [2.46, 2.98]:
            L("RampRail", "Galvanized", (43.88, h, z), (46, h, z), 0.055)
        C("RampLip", (44.95, 2.46, z), (2.2, 0.92, 0.1))


def lamp(x, z):
    # Dark collars below enamel posts; the horizontal luminaire faces the water.
    post("Lamp", "Gantry", x, 2, z, 4.48, 0.056)
    post("Lamp", "SeaGray", x, 2, z, 0.21, 0.095)
    slab("Lamp", "Gantry", x, 6.39, z + 0.245, 0.125, 0.14, 0.57)
    slab("Lamp", "OldWhite", x, 6.28, z + 0.39, 0.118, 0.116, 0.22)
    C("LampFoot", (x, 3.1, z), (.135, 2.2, .135))


def lookout():
    # The landing breaks diagonally towards the outer channel. This exposes
    # open sea at eye height without moving the ferry or hiding the south quay.
    plan = [(78,-14), (88,-14), (88,-10.27), (78,-.27)]
    m.poly_floor("LookoutNose", "Plinth", plan, 1.985, 3.48)
    m.poly_floor("LookoutNose", "ApronWarm", plan, 2.003, .035)
    m.poly_floor("LookoutNose-colonly", "CollisionProxy", plan, 1.995, .58)
    wall("CapeEnd",87.77,-13.8,87.77,-10.31,.79)
    # Parametric corner: metres along wall, then metres towards the water.
    def frame(u,v):
        return 82.86+(v-u)/math.sqrt(2), -5.405+(v+u)/math.sqrt(2)
    def part(tag,mat,u,v,y,w,t,h,solid=False):
        x,z=frame(u,v)
        B(tag,mat,(x,y,z),(w,h,t),-pi/4)
        if solid:
            C(tag,(x,y,z),(w,h,t),-pi/4)
    for a,b in [(-6.99,-.79),(.79,6.99)]:
        for j in range(3):
            u=a+(b-a)*(j+.5)/3
            part("Coping", "DockDark",u,0,2.325,(b-a)/3-.009,.375,.68)
            part("Coping", "CapStone",u,0,2.69,(b-a)/3-.009,.393,.06)
        part("CopingStop","StoneShadow",(a+b)/2,0,2.34,b-a,.365,.7,True)
    # Small secondary apron; the notch is accessible but the outer edge is kerbed.
    part("SignalStage","DockWarm",0,.72,.98,13.96,1.36,2.02,True)
    part("StageCurb","SeaGray",0,1.33,2.085,13.9,.14,.195,True)
    part("StageRail","PaintMarine",0,1.32,2.21,13.9,.15,.063)
    for u in [-6.88,6.88]:
        part("StageCap","SeaGray",u,.74,2.12,.16,1.31,.28,True)
    x,z=frame(-5.14,.72)
    slab("BeaconFoot","Quay",x,2.39,z,.87,.78,.87,True)
    post("HarborMark","FenderAmber",x,2.78,z,1.27,.092)
    for h,r in [(2.8,.19),(3.84,.145),(4.03,.21),(4.10,.115),(4.17,.06)]:
        post("HarborMark","Brass",x,h,z,.067,r)
    for s in [-1,1]:
        T("HarborMark","Brass",(x,3.86,z),(x+.2*s,3.93,z),.033,seg=8)
    for u in [-3.92,-3.29]:
        x,z=frame(u,1.06)
        post("WaterPipe","BlueHull",x,1.96,z,.49,.05)
    part("WaterPipe","BlueHull",-3.605,1.06,2.44,.68,.092,.095)
    # A second, smaller service mark is anchored on the inside return of the
    # low landing. Seen on the right along the lamp walk, not in the bay view.
    slab("InnerToe","DockWarm",77.79,.922,.39,2.21,2.126,1.39,True)
    slab("InnerPlinth","CapStone",77.93,2.39,.37,.92,.804,1.03,True)
    post("InnerSignal","FenderAmber",77.93,2.79,.37,1.103,.081)
    for y,r in [(2.795,.16),(3.68,.136),(3.845,.178),(3.91,.081)]:
        post("InnerSignal","Brass",77.93,y,.37,.058,r)
    T("SignalVane","FenderAmber",(77.93,3.77,.37),(77.93,3.83,.61),.047,seg=7)
    for x in [76.92,77.38]:
        post("InnerService","BlueHull",x,1.96,.79,.445,.047)
    L("InnerService","BlueHull",(76.92,2.39,.79),(77.38,2.39,.79),.084)
    slab("InnerEdge","PaintMarine",77.79,2.034,1.02,2.2,.099,.104,True)
    # A grated line runs inland from just to the left of the gap. Fine joints
    # are separate from the collision plane, never step barriers.
    part("Runoff","SeaCoal",-2,-5.12,2.013,.32,9.88,.022)
    for j in range(67):
        part("Grate","SteelShade",-2,-.24-j*.146,2.03,.283,.024,.014)
    for u in [-2.053,-1.948]:
        part("LongRail","SteelShade",u,-5.12,2.03,.014,9.88,.012)
    for j in range(5):
        # Restricted to the triangular extension, stop at the original apron.
        v=-.91-1.99*j
        a=max(-6.85, -11.78-v)
        b=min(6.85, 6.84+v)
        part("Joint","DryJoint",(a+b)/2,v,2.006,b-a,.024,.009)
    lamp(*frame(1.64,-1.24))
    # A wedge of grass wraps the tilted platform and connects the rear lawn.
    m.poly_floor("Lawn","SeaGrass",[(37.52,-13.225),(76.34,-13.225),
        frame(1.97,-2.83),frame(1.97,-1.51),(75.4,-3.775),(37.52,-3.775)],2.026,.031)


def quay():
    sleeper("Court", 31.2, 44, -14, 16)
    sleeper("Lookout", 44, 78, -14, -0.27)
    sleeper("Terminal", 44, 69, 10.27, 17)
    for s in [-1, 1]:
        z = 5 + s * 5.49
        if s<0:
            wall("Parapet",45.18,z,77.92,z,.79)
        else:
            wall("Parapet",45.18,z,68.72,z,.83)
        for x in [47, 53, 59, 65]:
            post("Tie", "Gunmetal", x, 2, 5 + s * 5.99, 0.33, 0.135)
            post("Tie", "Rubber", x, 2.315, 5 + s * 5.99, 0.07, 0.19)
            loop("DockRubber", x, 1.24, 5 + s * 5.2, 0.414, 0.115, ["Rubber"])
        wall("Lip", 44, 5 + s * 2.9, 44, 5 + s * 4.68, 0.62)
    lookout()
    # The right bank's long overhanging terminal roof sits behind the gantry.
    slab("Portico","BoardShade",34.1,6.15,-2.07,6.9,.16,23.35)
    slab("PorticoEdge","ConcreteEdge",34.1,6.29,-2.07,7.15,.14,23.52)
    slab("Gutter","SteelShade",37.67,6.195,-2.07,.085,.107,23.54)
    for z in [-13.41,-10.7,-6.83,-3.7,-.93,1.9,8.99]:
        for x in [31.55,37.15]:
            if x<32 and -10.7<=z<=-6.8: continue
            post("PorticoPosts","SeaGray",x,2,z,4.11,.069)
            post("PillarCap","Galvanized",x,5.86,z,.21,.097)
            slab("PillarBase","WalkStone",x,2.11,z,.23,.22,.23)
            C("PorchColumn",(x,4,z),(.166,4,.166))
    for i in range(56):
        slab("Soffit","SlatShade",34.13,6.041,-13.57+i*.42,6.74,.063,.043)
    for x in [31.55,37.15]:
        slab("Rafter","BoardShade",x,6.01,-2.07,.16,.16,23.35)
    for z in [-12.07,-5.18,.52,5.2]:
        slab("StripLight","OldWhite",35.32,5.984,z,.12,.08,1.26)
    slab("RearTicket","OldWhite",33.31,4,-8.1,4.25,4,5.12,True)
    slab("RearSkirt","SeaSlate",33.31,2.23,-8.1,4.38,.46,5.18)
    slab("TicketWindow","TintGlass",35.48,3.94,-8.1,.12,1.93,4.69)
    for j in range(5):
        slab("TicketSash","Galvanized",35.56,3.94,-10.43+1.165*j,.083,2,.07)
    for h in [2.98,4.66,4.92]:
        slab("TicketSash","SteelShade",35.56,h,-8.1,.071,.05,4.7)
    slab("Counter","SeaGray",35.61,2.96,-8.1,.49,.11,4.92)
    slab("RearReturn","ConcreteEdge",32.24,4,-.46,3.24,4,1.34,True)
    for z in [-12.04,-4.93,1.53]:
        slab("Timetable","Marine",35.43,5.27,z,.08,.37,1.27)
        for step in [-.55,.55]:
            post("Hangers","Gunmetal",35.43,5.42,z+step,.63,.019)
    # Windowed open passage behind the booth. No posts cross the boarding axis.
    slab("SidePane","TintGlass",33.18,3.93,-10.695,3.16,1.96,.06)
    for i in range(4):
        slab("SideMullion","Galvanized",31.63+1.04*i,3.93,-10.75,.07,2.04,.08)
    wall("ParkEdge",31.48,-13.8,59.91,-13.8,.68)
    wall("ParkEdge",62.09,-13.8,87.77,-13.8,.68)
    wall("ParkEdge", 31.48, -13.8, 31.48, -5.6, 0.68)
    wall("TerminalEnd", 68.78, 10.5, 68.78, 16.77)
    wall("TerminalEnd", 54, 16.77, 68.8, 16.77)
    for i in range(18):
        slab("Walk", "ApronPale", 36 + i * 2.3, 2.01, -2.12, 2.28, 0.024, 2.85)
    for x in [39, 53, 67]:
        lamp(x,-3.74)
    for x in [39, 66]:
        for j in range(4):
            slab("Bench", "FloorOak", x, 2.48, -10 + j * 0.13, 2.35, 0.095, 0.112)
        for u in [-0.86, 0.86]:
            slab("Bench", "SteelShade", x + u, 2.21, -9.8, 0.13, 0.44, 0.5)
        C("Bench", (x, 2.26, -9.82), (2.4, 0.52, 0.55))
    # Low seat wall beside the waiting court, with through passages on both sides.
    wall("WaitingKerb", 34.75, 11.64, 38.88, 11.64, 0.48)
    for j in range(3):
        slab("SeatBoard", "FloorOak", 36.82, 2.56, 11.5 + j * 0.14, 4.2, 0.079, 0.122)
    # Shore office across the basin.
    slab("WaitingRoom", "OldWhite", 51, 4.79, 13.9, 9.2, 5.58, 4.36, True)
    for y in [4.92, 7.73]:
        slab("OfficeRoof", "ConcreteEdge", 51, y, 13.9, 10.12, 0.23, 5.55)
        slab("OfficeRoof", "SeaSlate", 51, y + 0.127, 13.9, 10.22, 0.07, 5.63)
        for x in [47.55, 49.85, 52.15, 54.45]:
            slab("OfficeGlass", "BlueGlass", x, y - 1.37, 11.69, 1.71, 1.25, 0.09)
            for j in [-0.85, 0, 0.85]:
                slab("OfficeSash", "Gantry", x + j, y - 1.37, 11.63, 0.05, 1.27, 0.048)
        for z in [12.93, 14.9]:
            slab("OfficeGlass", "BlueGlass", 55.62, y - 1.37, z, 0.12, 1.26, 1.35)
    for z in [-13, -11, -9]:
        for i in range(5):
            u = 39 + i * 0.32
            # Timber-edged low garden strips face the open sea.
            slab("PlantBed", "SlatShade", u, 2.14, z, 0.325, 0.25, 0.45)
            for n in [-1, 0, 1]:
                T(
                    "Plant",
                    "LeafMint" if n else "LeafDark",
                    (u, 2.21, z + 0.1 * n),
                    (u + 0.1 * n, 2.56 + 0.13 * sin(i + n), z + 0.06 * n),
                    0.16,
                    0.055,
                    7,
                )


def float_dock(x, z, length, width):
    for s in [-1, 1]:
        for j in range(int(length / 2)):
            q = x + 1 + 2 * j
            T(
                "OrangeFloats",
                "LampCoral",
                (q - 0.95, 0.19, z + s * width * 0.32),
                (q + 0.95, 0.19, z + s * width * 0.32),
                0.34,
                seg=9,
            )
            loop("Tires", q, 0.52, z + s * width * 0.5, 0.247, 0.088, ["Tar"], n=12)
    slab("Pontoon", "Gunmetal", x + length * 0.5, 0.56, z, length, 0.26, width)
    for j in range(round(length * 3)):
        slab(
            "Boards",
            rng.choice(["Drift", "FloorOak", "CedarMellow"]),
            x + (j + 0.5) / 3,
            0.711,
            z,
            0.326,
            0.062,
            width,
        )
    for j in range(5):
        for s in [-1, 1]:
            u = x + 1 + j * (length - 2) / 4
            post(
                "Cleats",
                "Galvanized",
                u,
                0.73,
                z + s * (width * 0.5 - 0.17),
                0.21,
                0.066,
            )
            L(
                "Cleats",
                "Galvanized",
                (u - 0.15, 0.94, z + s * (width * 0.5 - 0.17)),
                (u + 0.15, 0.94, z + s * (width * 0.5 - 0.17)),
                0.065,
            )


def trawler(x, z, size, paint):
    def point(u, y, v):
        return (x + u * size, y * size, z + v * size)

    def hullbox(mat, u, y, v, w, h, d):
        B("Workboat", mat, point(u, y, v), (w * size, h * size, d * size))

    stations = [(0, 0.095), (1, 1.04), (2.9, 1.48), (7.4, 1.57), (10, 1.23)]
    for s in [-1, 1]:
        for (a, wa), (b, wb) in zip(stations, stations[1:]):
            for y0, y1, r0, r1, mat in [
                (-0.52, 0.16, 0.45, 0.81, "Lacquer"),
                (0.16, 1.13, 0.81, 1, paint),
                (1.13, 1.3, 1, 1, "Gantry"),
            ]:
                vs = [
                    point(u, y, s * r * w)
                    for u, y, r, w in [
                        (a, y0, r0, wa),
                        (b, y0, r0, wb),
                        (b, y1, r1, wb),
                        (a, y1, r1, wa),
                    ]
                ]
                pts("FishingHull", mat, vs, [(0, 1, 2, 3), (3, 2, 1, 0)])
            L(
                "Gunwale",
                "SeaGray",
                point(a, 1.32, s * wa),
                point(b, 1.32, s * wb),
                0.088 * size,
            )
        for j in range(5):
            post(
                "WorkRail",
                "Gantry",
                x + (2.9 + j * 1.2) * size,
                1.28 * size,
                z + s * 1.46 * size,
                0.36 * size,
                0.026,
            )
        L(
            "WorkRail",
            "Gantry",
            point(2.9, 1.62, s * 1.46),
            point(7.7, 1.62, s * 1.46),
            0.033,
        )
    m.poly_floor(
        "FishingHull",
        "Marine",
        [
            (x + size * a, z + size * w * s)
            for s in [-1, 1]
            for a, w in (stations if s < 0 else stations[::-1])
        ],
        1.14 * size,
        0.14,
    )
    hullbox(paint, 10, 0.6, 0, 0.07, 1.4, 2.46)
    hullbox("OldWhite", 6, 1.7, 0, 2.8, 1.21, 2.2)
    hullbox("BlueGlass", 6, 2.64, 0, 2.52, 0.87, 2.09)
    for u in [4.72, 6, 7.28]:
        for v in [-1.06, 0, 1.06]:
            hullbox("Marine", u, 2.61, v, 0.085, 1.1, 0.082)
    hullbox("OldWhite", 6, 3.15, 0, 3.16, 0.16, 2.58)
    hullbox("Marine", 6, 3.26, 0, 3.3, 0.07, 2.71)
    post("Mast", "Gantry", x + size * 6, 3.29 * size, z, 1.67 * size, 0.038)
    L("Mast", "Gantry", point(6, 4.48, -0.6), point(6, 4.48, 0.6), 0.048)
    hullbox("Gantry", 2, 1.42, 0, 1.4, 0.47, 0.88)
    # Vented forward hatch, wipers, navigation domes and coaming.
    for j in range(5):
        hullbox("Gunmetal", 1.285, 1.265 + 0.06 * j, 0, 0.023, 0.024, 0.61)
    for s in [-1, 1]:
        L(
            "Wiper",
            "Gunmetal",
            point(4.69, 2.27, 0.49 * s),
            point(4.69, 2.88, 0.85 * s),
            0.019,
        )
        L(
            "Seam",
            "SeaGray",
            point(1.2, 1.28, s * 1.05),
            point(4.51, 1.26, s * 1.4),
            0.043,
        )
        post(
            "Signal",
            "OldWhite",
            x + size * 5.21,
            3.27 * size,
            z + s * 0.89 * size,
            0.16 * size,
            0.08,
        )
        post(
            "Signal",
            "LampCoral" if s > 0 else "PaintMarine",
            x + size * 5.21,
            3.43 * size,
            z + s * 0.89 * size,
            0.084 * size,
            0.065,
        )
    for j in range(6):
        hullbox("Galvanized", 4.69, 1.88 - 0.086 * j, 0, 0.025, 0.053, 0.36)
    hullbox("Bootstripe", 4.64, 2.21, 0, 0.16, 0.08, 2.07)
    hullbox("Marine", 4.62, 3.09, 0, 0.12, 0.1, 2.23)
    hullbox("Gunmetal", 0.54, 1.38, 0, 0.44, 0.13, 0.24)
    for j in range(4):
        loop(
            "Winch",
            x + size * (3.33 + 0.08 * j),
            1.46 * size,
            z - 0.33 * size,
            0.25 * size,
            0.061,
            ["SteelShade"],
            "x",
            12,
        )

def fishing_port():
    # Slim, faded-blue floating dock in the northern inlet. The berth faces
    # land: from its tip, the blue frame stands against two stone terraces.
    start, end, z, width = 57.0, 105.0, -20.3, 3.02
    float_dock(start,z,end-start,width)
    slab("DeckPaint","JettyBlue",81,.754,z,48,.045,width)
    C("FloatDeck",(81,.614,z),(48,.326,width))
    for j in range(24):
        slab("FloatJoint","SteelShade",58+2*j,.779,z,.022,.01,width-.012)
    for side in [-1,1]:
        pos=z+side*1.19
        slab("MooringGate","BlueFrame",58.07,1.84,pos,.36,2.99,.394,True)
        slab("PostCover","IronOxide",58.07,.92,pos,.367,.28,.407)
        slab("GateKnee","JettyBlue",58.07,2.98,pos,.41,.27,.52)
    slab("GateHeader","BlueFrame",58.07,3.15,z,.255,.24,3.13)
    for x in [57.07,104.92]:
        C("FloatEnd",(x,1.18,z),(.14,.83,width))
        for side in [-1,1]:
            post("DockPin","SeaCoal",x,.745,z+side*1.32,.69,.091)
        sag("EndRope","Straw",(x,1.39,z-1.32),(x,1.39,z+1.32),.17,.026)
    # Flat hinge plates cover both landings. Starting the slope on top of
    # the apron would leave the uphill player caught against its vertical face.
    slab("UpperHinge","SteelShade",61,1.928,-14.045,1.97,.134,.59,True)
    slab("LowerHinge","SteelShade",61,.717,-18.88,1.97,.12,.6,True)
    L("LandingRamp","SteelShade",(61,1.918,-14.34),(61,.70,-18.58),1.97,.145)
    pts("LandingRamp-colonly","CollisionProxy",[
        (60.015,.777,-18.58),(60.015,1.995,-14.34),
        (61.985,1.995,-14.34),(61.985,.777,-18.58)],[(0,1,2),(0,2,3)])
    for side in [-1,1]:
        x=61+side*.946
        for j in range(5):
            post("JettyRail","Gantry",x,1.995-.3045*j,-14.34-1.06*j,.93,.034)
        for y in [.46,.91]:
            L("JettyRail","Gantry",(x,1.995+y,-14.34),(x,.777+y,-18.58),.054)
            for a,b,h in [(-13.76,-14.34,1.995),(-18.58,-19.07,.777)]:
                L("JettyRail","Gantry",(x,h+y,a),(x,h+y,b),.054)
        for a,b,h in [(-13.76,-14.34,1.995),(-19.07,-18.58,.777)]:
            post("JettyRail","Gantry",x,h,a,.93,.034)
            C("JettyHingeRail",(x,h+.45,(a+b)/2),(.074,.94,abs(b-a)))
        L("JettyRails-colonly","CollisionProxy",(x,2.445,-14.34),(x,1.227,-18.58),.074,.94)
    for j in range(19):
        L("RampStrip","Galvanized",(60.10,2.002-.0641*j,-14.34-.223*j),
          (61.90,2.002-.0641*j,-14.34-.223*j),.033)
    C("DockSide",(81,1.12,z-1.49),(48,.71,.15))
    for x,w in [(58.5,3),(84,42)]:
        C("DockSide",(x,1.12,z+1.49),(w,.71,.15))
    # Close the upstream end with a low poured embankment behind the blue frame.
    slab("LandwardBank","GraniteWarm",53.71,1.19,-21.6,1.84,2.72,5.29,True)
    slab("BankCrown","GraniteCool",53.71,2.59,-21.6,1.94,.174,5.46)
    for j in range(6):
        slab("CrownBlock","WalkStone",54.66,1.1,-23.81+.881*j,.066,2.68,.86)
    # Retaining walls follow the shoreline rather than enclosing the open basin.
    for j in range(17):
        x=55.0+2.52*j
        toe=-24.2-min(j,7)*.706
        slab("InletSill","GraniteJoint",x,.23,toe,2.54,2.17,1.37,True)
        slab("InletLip","Plinth",x,1.35,toe,2.535,.16,1.445)
        for k in range(3):
            slab("FacingStone",["GraniteCool","StoneShadow","Moss"][(j+k)%3],x,.3+k*.33,toe+.69,2.51,.313,.14)
        bank=toe-1.3
        slab("InletShoulder","WalkStone",x,1.91,bank,2.512,1.87,1.66,True)
        slab("InletShoulderCap","GranitePale",x,2.819,bank,2.56,.126,1.74)
        if j%3==0:
            post("InletPole","SeaSlate",x,2.82,bank,3.61,.048)
            slab("InletLamp","ConcreteEdge",x,6.46,bank+.22,.10,.09,.51)
        if j<7:
            slab("RockGrade","GraniteCool",x,3.18,bank-1.43,2.53,2.25,1.96)
            slab("RockGradeLip","Plinth",x,4.33,bank-1.43,2.53,.11,2.02)
    # Narrow skiffs alongside the landings; a pair of tarp-covered ones.
    for j,(x,length,paint) in enumerate([
        (64.51,3.68,"PaintAqua"),(68.11,3.74,"CanvasPeach"),(72.36,4.14,"TenderIvory"),
        (78.12,4.5,"CanvasReed"),(81.39,3.6,"Bootstripe"),(86.91,4.12,"CanvasPeach"),
        (92.21,4.11,"PaintAqua"),(97.46,4.64,"TenderMoss")]):
        dz=z+1.86
        rim=[(x+u,dz+length*v) for u,v in [(-.57,0),(.57,0),(.79,.54),(.54,.84),(0,1),(-.54,.84),(-.79,.54)]]
        m.poly_floor("Skiff",paint,rim,.54,.79)
        for a,b in zip(rim,rim[1:]+rim[:1]):
            L("SkiffRail","TenderIvory", (a[0],.61,a[1]),(b[0],.61,b[1]),.085,.144)
        for v in [.21,.52]:
            slab("Seat","Drift",x,.68,dz+length*v,1.36,.068,.23)
        if j%3:
            for u in [-.68,.68]:
                for v in [.15,.65]:
                    post("LeanTo","SteelShade",x+u,.55,dz+v*length,.9,.022)
            slab("SkiffCanvas",paint,x,1.46,dz+.4*length,1.44,.052,.55*length)
            L("Crown","Galvanized",(x,1.51,dz+.13*length),(x,1.51,dz+.68*length),.045)
        else:
            for n in range(3):
                loop("SkiffCoil",x-.1,.65+n*.047,dz+.39*length,.28,.026,["Straw"],"y",10)
        sag("Painter","Straw",(x-.44,.64,dz),(x-.9,.88,z+1.38),.21,.021)
    # The cabin boats are built locally along +X, then turned north. Their
    # lengths follow charted clearance to the other bank, not a uniform row.
    boats=[
        (64.37,.453,"TenderIvory","CanvasReed"),(68.24,.517,"BlueHull",None),
        (72.74,.566,"TenderMoss","CanvasSea"),(77.33,.548,"TenderIvory",None),
        (83.81,.562,"BoardShade","CanvasPeach"),(88.30,.605,"TenderIvory","CanvasReed"),
        (94.28,.678,"BlueFrame",None),(98.58,.791,"TenderIvory","CanvasSea"),
        (102.92,.87,"TenderIvory",None)]
    for i,(x,size,paint,canvas) in enumerate(boats):
        dz=z-1.97
        offsets={k:len(v[0]) for k,v in m.buckets.items()}
        trawler(0,0,size,paint)
        # Window seals, metal uprights and a working stern, not a row of copies.
        def fit(color, cx, h, cz, sx, sy, sz):
            B("FishingTrim",color,(cx*size,h*size,cz*size),(sx*size,sy*size,sz*size))
        for v in [-1.069,1.069]:
            fit("TintGlass",6,2.64,v,2.51,.84,.052)
            fit("IronOxide",5.11,2.127,v*1.04,.137,.155,.035)
            fit("BoardShade",6.31,2.148,v*1.04,.42,.082,.039)
            for u in [5.38,6.48]:
                fit("BoardShade",u,2.67,v*1.035,.053,.91,.046)
        for v in [-.49,.49]:
            fit("TintGlass",4.705,2.66,v,.036,.79,.89)
        for v in [-.91,.91]:
            fit("BoardShade",5.16,3.193,v,.052,.11,.086)
        def local(u,y,v):
            return (u*size,y*size,v*size)
        def rod(a,b,r=.026,mat="Galvanized"):
            T("Bimini",mat,local(*a),local(*b),r*size,seg=7)
        for v in [-1.13,1.13]:
            for u in [1.74,4.14,9.46]:
                rod((u,1.23,v),(u,3.44,v))
            rod((1.74,3.44,v),(9.46,3.44,v))
            for u in [4.82,5.97,7.19]:
                rod((u,2.18,v),(u,3.09,v),.041,"SeaCoal")
            rod((4.66,2.25,v),(7.33,2.25,v),.042,"SeaCoal")
            rod((4.66,3.08,v),(7.33,3.08,v),.042,"SeaCoal")
        for u in [1.74,4.14,9.46]:
            rod((u,3.44,-1.13),(u,3.44,1.13))
        if canvas:
            B("Canvas",canvas,local(3,3.43,0),(2.84*size,.066*size,2.32*size))
        else:
            for j in range(4):
                rod((1.74,3.44,-1.05+j*.7),(4.14,3.44,-1.05+j*.7),.015)
        h=[6.1,8.2,9.36,6.26,5.21,9.81,7.8,6.94,8.45][i]
        rod((7.7,1.32,0),(7.7,h,0),.042,"SeaCoal")
        for v in [-1.12,1.12]:
            sag("Rig","BoardShade",local(7.7,h,0),local(2,1.33,v),.075,.012)
            sag("Rig","BoardShade",local(7.7,h-.31,0),local(9.75,1.34,v),.059,.011)
        if i%2:
            B("Hold","TenderIvory",local(8.7,1.68,0),(1.6*size,.91*size,1.86*size))
            B("HoldCover","CanvasSea",local(8.7,2.14,0),(1.67*size,.12*size,1.97*size))
        else:
            for v in [-.67,.51]:
                post("FishTub","CanvasPeach" if v<0 else "SeaSlate",8.66*size,1.13*size,v*size,.64*size,.395*size)
        for k,(vv,_,_) in m.buckets.items():
            for j in range(offsets.get(k,0),len(vv)):
                u,by,h=vv[j]
                vv[j]=(x-by,-dz+u,h)
        for off in [-.64,.64]:
            sag("DockLines","Straw",(x+off,1.26*size,dz-.7),(x+off*1.73,.83,z-1.31),.21,.019)
    for i in range(7):
        for side in [-1,1]:
            mark=z+1.4*side
            for u in [-.09,.09]:
                post("Ubolt","Galvanized",60+6*i+u,.76,mark,.13,.021)
            L("Ubolt","Galvanized",(59.91+6*i,.89,mark),(60.09+6*i,.89,mark),.045)


def south_boatyard():
    # Small salt sheds at the inland end of the beach. They sit clear of
    # the headland footpath, tree and rocks; doors face the village path.
    for n,(x,z,floor,wide,deep,high,tile) in enumerate([
        (109.55,39.25,2.84,4.32,3.58,2.63,"KawaraMid"),
        (115.06,39.22,3.40,4.96,3.91,2.87,"NorenIndigo")]):
        base=wide/2
        back=deep/2
        top=floor+high
        slab("SaltBase","StoneShadow",x,(floor-.12)/2,z,wide+.28,floor+.12,deep+.22,True)
        slab("SaltShed","OldWhite" if not n else "WarmPlaster",x,floor+high*.5,z,wide,high,deep,True)
        for side in [-1,1]:
            xx=x+base*side
            for zz in [z-back,z+back]:
                slab("SaltPost","InkTimber",xx,floor+high/2,zz,.12,high,.12)
            slab("SaltWindow","DeepGlass",x+side*base*.44,floor+1.58,z-back-.038,wide*.32,1.06,.07)
            for sign in [-1,0,1]:
                slab("SaltMullion","OldWhite",x+side*base*.44+sign*wide*.16,floor+1.58,z-back-.081,.046,1.12,.046)
            slab("Shutter","SeaSlate",x+side*.55,floor+1.08,z+back+.035,1.06,2.16,.082)
            L("EaveTile",tile,(x,top-.09,z+side*(back+.29)),(x,top+.83,z),wide+.56,.14)
            slab("BoardRail","CedarEnd",x,top-.18,z+side*back,wide+.15,.18,.14)
            pts("SaltGable","GranitePale",[(xx,top,z-back),(xx,top,z+back),(xx,top+.79,z)],[(0,1,2)] if side<0 else [(0,2,1)])
        L("ShedRidge","KawaraDark",(x-base-.34,top+.866,z),(x+base+.34,top+.866,z),.165)
    for x,z in [(106.87,38.09),(112.14,38.64),(118.18,39.62)]:
        post("LocalGrid","SteelShade",x,2.3,z,5.45,.072)
        slab("Porcelain","GranitePale",x,7.42,z,.09,.087,.81)
    for v in [-.27,.27]:
        sag("GridSpan","SeaCoal",(106.87,7.49,38.09+v),(112.14,7.49,38.64+v),.39,.018)
        sag("GridSpan","SeaCoal",(112.14,7.49,38.64+v),(118.18,7.49,39.62+v),.28,.018)


def shore():
    # A stepped tidal inlet on the east bank, linked to the existing HarborRoad.
    for i in range(15):
        x = 77 + i * 2
        slab("Promenade", "Quay", x, 1.02, 36.9, 2.0, 3.16, 4.2)
        slab(
            "CastPanels",
            rng.choice(["Salt", "Quay", "ConcreteEdge"]),
            x,
            2.58,
            36.9,
            1.992,
            0.065,
            4.16,
        )
    C("Promenade", (91, 2.33, 36.9), (30, 0.54, 4.2))
    for a, b in [(76, 84), (87, 106)]:
        for j in range(a, b + 1, 2):
            post("TimberPins", "InkTimber", j, 2.6, 35.09, 0.9, 0.085)
            if j > a:
                for y in [2.92, 3.31]:
                    sag("Hemp", "Straw", (j - 2, y, 35.09), (j, y, 35.09), 0.066, 0.032)
        C("PinStop", ((a + b) * 0.5, 3.0, 35.09), (b - a, 0.82, 0.12))
    for i in range(7):
        slab(
            "WaterSteps",
            "GranitePale",
            85.5,
            2.44 - 0.192 * i,
            34.6 - i * 0.43,
            3,
            0.32,
            0.434,
        )
    # Match both landings with a continuous, upward-facing inclined plane.
    pts("Slipway-colonly","CollisionProxy",[(83.99,1.23,31.72),(83.99,2.61,34.65),(87.01,2.61,34.65),(87.01,1.23,31.72)],[(0,1,2),(0,2,3)])
    C("SlipLanding",(85.5,2.5,34.77),(3.02,.2,.29))
    sleeper("SandShelf",76,106,25,34.8,1.23)
    # Light sloping intertidal apron, including collision down to the wet toe.
    for j in range(30):
        x = 76 + j

        def toe(x):
            return 18.6 + 1.62 * sin(x * 0.28) + 0.013 * (x - 90) ** 2

        quad = [
            (x, 1.24, 25.13),
            (x + 1, 1.24, 25.13),
            (x + 1, -0.38, toe(x + 1)),
            (x, -0.38, toe(x)),
        ]
        for tag in ["BeachSlope", "BeachSlope-colonly"]:
            pts(tag, "WalkSand", quad, [(0, 1, 2), (0, 2, 3)])
    for j in range(20):
        a = 76 + j * 0.53
        z = 27 + 2.3 * sin(j * 1.29)
        T("Pebbles", "GraniteWarm", (a, 1.18, z), (a, 1.33, z), 0.22, 0.125, 7)
    for i in range(30):
        slab("SandFlat", "WalkSand", 76.5 + i, 1.145, 29.92, 0.999, 0.21, 9.8)
    # The low pedestrian sea wall returns to the stair opening.
    for x1,x2 in [(76,84),(87,106)]:
        for x in range(x1,x2):
            L("SeaWall",rng.choice(["GraniteWarm","Plinth","GraniteCool"]),(x+.5,1.22,34.11),(x+.5,2.54,34.68),.987,.3)
    # Low natural-stone mole with individual bonded facing blocks.
    for i in range(3):
        for j in range(10):
            x = 75.85 + 0.1 * sin(i + j)
            z = 25.4 + j * 1.05
            T(
                "StoneToe",
                rng.choice(["GraniteWarm", "GraniteCool", "GranitePale"]),
                (x, 0.47 * i, z),
                (x, 0.47 * i + 0.78, z),
                0.92,
                0.63,
                7,
            )
    for j in range(9):
        z = 34.5 - j * 1.95
        slab("Mole", "GraniteJoint", 104.5, 0.27, z, 3.2, 3.55, 1.96)
        slab("Crown", "GranitePale", 104.5, 2.078, z, 3.35, 0.085, 1.944)
        for side in [-1, 1]:
            for i in range(5):
                B(
                    "Masonry",
                    rng.choice(
                        ["GraniteWarm", "GranitePale", "GraniteCool", "StoneShadow"]
                    ),
                    (
                        104.5 + 1.57 * side,
                        0.19 + i * 0.415,
                        z + (0.2 if i % 2 else -0.13),
                    ),
                    (0.33, 0.425, 1.9),
                    rng.uniform(-0.06, 0.06),
                )
    C("SeaMole", (104.5, 1.75, 26.7), (3.2, 0.69, 17.55))
    for j in range(5):
        # Dark wet toe stones tumble into the channel at the wavebreak.
        for k in range(3):
            h=1.38-j*.25+.23*sin(j*1.5+k)
            T("BeachRiprap",["GraniteJoint","StoneShadow","GraniteCool"][(j+k)%3],
              (103.04+k*1.42,-.57,17.81-j*.96),(103.32+k*1.28,h,17.78-j*.96),1.18,.74,7)
    slab("MoleEnd","GraniteWarm",104.5,2.20,18.14,3.20,.27,.26,True)


# All geometry below is in east/up/south coordinates, then converted once to
# the existing A01 anchor. The canopy is already in the original local frame.
ferry()
vessel = set(m.buckets) | {
    "FerryName",
    "Bridge",
    "BridgeTread",
    "BridgeBody-colonly",
    "RampRail",
    "RampLip-colonly",
}
gate()
quay()
fishing_port()
shore()
import port_terraces

port_terraces.design(root)
south_boatyard()
# Read the freshly rebuilt planting list, keeping regeneration deterministic.
trees_path = root / "assets/village/dock_trees.json"
garden = json.loads(trees_path.read_text())
land = GroundSampler(root)
for x,z,h in [(107,42.2,4.68),(111,43.5,6.4),(114,43.64,5.1),
    (118.15,42.3,5.4),(120.74,41.5,4.1),(122.96,41.45,3.15),
    (125.4,40.1,2.82),(127.91,39.75,2.25),(129.6,38.6,1.7),
    (53.44,-28.5,2.03),(51.12,-25.3,1.82),(50.54,-23.72,2.21),
    (47.33,-22.84,2.23),(56.12,-27.67,1.73),(59.31,-29,2.45)]:
    garden.append([x,round(land.new(x,z),2),z,h])
trees_path.write_text(json.dumps(garden))
# Separate front and rear face vertices where the original kit used two
# windings of the same polygon. This preserves glass on both sides.
for tag in [
    "WheelhouseForwardTrapezoids",
    "WheelhouseSideTrapezoids",
    "BowCheeks",
    "FishingHull",
]:
    vv, ff, mm = m.buckets[tag]
    seen = set()
    for i, face in enumerate(ff):
        key = frozenset(face)
        if key in seen:
            ff[i] = tuple(range(len(vv), len(vv) + len(face)))
            vv.extend([vv[k] for k in face])
        seen.add(key)
# Match the sunlit scene exposure without changing P1 lighting elsewhere.
for mat in [
    "Quay",
    "Salt",
    "MaritimeCream",
    "Gantry",
    "GantryShadow",
    "ConcreteEdge",
    "CementSalt0",
    "CementSalt1",
    "SeaGrass",
    "OldWhite",
    "PaperIvory",
    "WalkSand",
    "WarmPlaster",
    "GranitePale",
]:
    rgb = bytes.fromhex(m.PALETTE[mat])
    m.PALETTE[mat] = "".join(f"{int(c * 0.846):02x}" for c in rgb)
for key, (vs, fs, ms) in m.buckets.items():
    for i, (x, by, y) in enumerate(vs):
        vs[i] = (5 + by, 29 - x, y - 2)
p.shelter()
vessel_root = bpy.data.objects.new("BerthedFerry", None)
bpy.context.collection.objects.link(vessel_root)
bpy.data.objects["FerryName"].parent = vessel_root
for group in list(m.buckets):
    if group in ["HarborApronDirectionalStriping", "WaitingTrafficCones"]:
        continue
    obj = m.build_mesh(group)
    if group in vessel:
        obj.parent = vessel_root
    if group in p.WAITING_SHELTER_GROUPS or group.startswith("WaitingCanopyPost_"):
        obj.location = p.WAITING_SHELTER_LAND_SHIFT
bpy.context.scene.unit_settings.system = "METRIC"
bpy.ops.wm.save_as_mainfile(filepath=str(root / "source_blender/harbor/berth.blend"))
bpy.ops.export_scene.gltf(
    filepath=str(root / "assets/landmarks/berth.glb"),
    export_format="GLB",
    export_animations=False,
)
