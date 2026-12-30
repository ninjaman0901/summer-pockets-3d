"""B02｜Marin walk-in diner. Local +Z faces the street, +X is the working counter.
EP04 06:22–06:52 anchors dining and EP01 07:51–08:05 / EP26 17:05–17:25
anchor the bar front, reverse and kitchen. Distances, the hidden side of the
pass and exact seat clearances are gameplay design; no frame textures.
Run python3 tools/build_marin_canteen.py, then import in Godot 4.4.1.
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anime_mesh_lib import MeshBuilder, shade

M = MeshBuilder(seed=202612, col_name="CanteenSolids-colonly")

W = "TimberWood"
R = "KawaraRoof"
S = "Stonework"
MT = "MetalTrim"
GL = "WindowGlass"
LG = "LampGlow"
PL = "PlasterWall"
CL = "PaintedCloth"

PLASTER = "ddd6c6"
PLASTER_IN = "d2cfc4"
TIMBER = "422e23"
TIMBER_DARK = "322119"
WOOD_SIDING = "61402c"
WOOD_DARK = "482e20"
TABLE_HONEY = "be864c"
CUSHION_PURPLE = "5a3b7a"
FLOOR_CONC = "7c7c78"
TILE_BLUEGREY = "546272"
TILE_RIDGE = "8794a2"
NOREN_PLUM = "6d4266"
NOREN_TEXT = "f2ebde"
MAILBOX_RED = "be3a34"
CURB_GREY = "a6a194"
METAL_GREY = "5d646b"
IRON_DARK = "32363a"
GLASS_WARM = "d8d2bf"
SCOOTER_WHITE = "e8e4da"
SCOOTER_DARK = "3d2b23"
RED_CRT = "8a2e28"


def noren_calligraphy():
    nz = 2.18
    rod_y = 2.40
    M.tube(W, WOOD_DARK, (-2.42, rod_y, nz), (0.42, rod_y, nz), 0.022, sides=9)
    for sx in (-2.28, 0.28):
        M.box(MT, IRON_DARK, (sx, rod_y, nz - 0.14), (0.036, 0.036, 0.30))
        M.tube(MT, IRON_DARK, (sx, rod_y, nz), (sx, rod_y, nz + 0.03), 0.032, sides=8)
    panel_w = 0.57
    xs = [-1.92, -1.305, -0.69, -0.075]
    for idx, px in enumerate(xs):
        ys = [2.38, 2.24, 2.09, 1.94, 1.80]  # bottom at 1.80m -> clear headroom walking underneath!
        dzs = [0.00, 0.014, 0.028, 0.022, 0.008]
        for s in range(4):
            y0, y1 = ys[s], ys[s + 1]
            d0, d1 = dzs[s] + 0.005 * (idx % 2), dzs[s + 1] + 0.005 * ((idx + 1) % 2)
            c0 = shade(NOREN_PLUM, 0.90 + 0.05 * (s % 2))
            c1 = shade(NOREN_PLUM, 0.96 - 0.03 * s)
            M.face(CL, NOREN_PLUM, [(px - panel_w * 0.5, y1, nz + d1), (px + panel_w * 0.5, y1, nz + d1), (px + panel_w * 0.5, y0, nz + d0), (px - panel_w * 0.5, y0, nz + d0)], vcols=[c1, c1, c0, c0])
            M.face(CL, shade(NOREN_PLUM, 0.78), [(px + panel_w * 0.5, y1, nz + d1 - 0.008), (px - panel_w * 0.5, y1, nz + d1 - 0.008), (px - panel_w * 0.5, y0, nz + d0 - 0.008), (px + panel_w * 0.5, y0, nz + d0 - 0.008)])
        for tx in (-0.20, 0.0, 0.20):
            M.box(CL, shade(NOREN_PLUM, 0.84), (px + tx, rod_y + 0.01, nz), (0.045, 0.072, 0.052))
        tz = nz + 0.035
        cy = 2.08
        if idx == 0:  # ま
            M.beam(CL, NOREN_TEXT, (px - 0.13, cy + 0.10, tz), (px + 0.13, cy + 0.11, tz), 0.028, 0.012)
            M.beam(CL, NOREN_TEXT, (px - 0.11, cy + 0.01, tz), (px + 0.11, cy + 0.02, tz), 0.028, 0.012)
            M.beam(CL, NOREN_TEXT, (px + 0.01, cy + 0.16, tz), (px + 0.01, cy - 0.11, tz), 0.030, 0.012)
            M.beam(CL, NOREN_TEXT, (px + 0.01, cy - 0.11, tz), (px - 0.08, cy - 0.13, tz), 0.026, 0.012)
            M.beam(CL, NOREN_TEXT, (px - 0.08, cy - 0.13, tz), (px + 0.10, cy - 0.12, tz), 0.026, 0.012)
        elif idx == 1:  # り
            M.beam(CL, NOREN_TEXT, (px - 0.08, cy + 0.12, tz), (px - 0.09, cy - 0.06, tz), 0.030, 0.012)
            M.beam(CL, NOREN_TEXT, (px + 0.07, cy + 0.14, tz), (px + 0.08, cy - 0.08, tz), 0.032, 0.012)
            M.beam(CL, NOREN_TEXT, (px + 0.08, cy - 0.08, tz), (px - 0.03, cy - 0.18, tz), 0.028, 0.012)
        elif idx == 2:  # ん
            M.beam(CL, NOREN_TEXT, (px + 0.04, cy + 0.15, tz), (px - 0.10, cy - 0.14, tz), 0.032, 0.012)
            M.beam(CL, NOREN_TEXT, (px - 0.04, cy - 0.01, tz), (px + 0.04, cy + 0.01, tz), 0.026, 0.012)
            M.beam(CL, NOREN_TEXT, (px + 0.04, cy + 0.01, tz), (px + 0.03, cy - 0.11, tz), 0.026, 0.012)
            M.beam(CL, NOREN_TEXT, (px + 0.03, cy - 0.11, tz), (px + 0.12, cy - 0.09, tz), 0.026, 0.012)
        else:  # 食堂
            M.box(CL, NOREN_TEXT, (px, cy + 0.08, tz), (0.14, 0.09, 0.01))
            M.box(CL, NOREN_PLUM, (px, cy + 0.08, tz + 0.004), (0.08, 0.045, 0.006))
            M.box(CL, NOREN_TEXT, (px, cy - 0.08, tz), (0.15, 0.09, 0.01))
            M.box(CL, NOREN_PLUM, (px, cy - 0.08, tz + 0.004), (0.08, 0.045, 0.006))


def build_super_cub_scooter(x, z, yaw=-0.18):
    co, si = cos(yaw), sin(yaw)

    def p(lx, ly, lz):
        return (x + lx * co - lz * si, ly, z + lx * si + lz * co)

    for wz in (-0.56, 0.56):
        M.tube(MT, "242629", p(-0.048, 0.28, wz), p(0.048, 0.28, wz), 0.275, sides=16)
        M.tube(MT, "aeb4ba", p(-0.052, 0.28, wz), p(0.052, 0.28, wz), 0.195, sides=14)
        M.tube(MT, "bfc5cb", p(-0.060, 0.28, wz), p(0.060, 0.28, wz), 0.055, sides=10)
    M.beam(MT, SCOOTER_DARK, p(0, 0.34, -0.56), p(0, 0.54, 0.16), 0.16, 0.20)
    M.beam(MT, SCOOTER_DARK, p(0, 0.52, -0.66), p(0, 0.64, -0.14), 0.22, 0.24)
    M.beam(MT, SCOOTER_DARK, p(0, 0.30, 0.56), p(0, 0.94, 0.38), 0.11, 0.12)
    M.beam(CL, SCOOTER_WHITE, p(-0.15, 0.25, 0.33), p(-0.19, 0.80, 0.42), 0.045, 0.23)
    M.beam(CL, SCOOTER_WHITE, p(0.15, 0.25, 0.33), p(0.19, 0.80, 0.42), 0.045, 0.23)
    M.beam(CL, SCOOTER_WHITE, p(0, 0.52, 0.41), p(0, 0.80, 0.45), 0.15, 0.06)
    M.beam(CL, SCOOTER_WHITE, p(0, 0.46, 0.50), p(0, 0.58, 0.72), 0.09, 0.17)
    M.beam(MT, SCOOTER_DARK, p(-0.32, 0.95, 0.36), p(0.32, 0.95, 0.36), 0.042, 0.042)
    M.sphere(LG, "fff5d6", p(0, 0.94, 0.46), 0.076, 0.076, 0.045, seg=10, rings=6)
    M.box(CL, "3a2d27", p(0, 0.74, -0.16), (0.28, 0.10, 0.44), yaw=yaw)
    M.box(MT, "b4bac0", p(0, 0.69, -0.56), (0.28, 0.045, 0.30), yaw=yaw)
    M.tube(MT, "adb3ba", p(0.14, 0.24, -0.02), p(0.15, 0.33, -0.70), 0.038, sides=9, r2=0.044)
    M.colbox((x, 0.55, z), (0.68, 1.12, 1.50), yaw=yaw)


# Palette is painted in local linear colours. The frosted baffles and polished
# floor have a shared time-of-day response in lighting/marin_room.gdshader.
PANE = "MarinSash"
B = M.box
T = M.tube
E = M.sphere
FRAME = "48342f"
BEVEL = "83604a"
MILK = "e7e4d5"
IRON = "434549"
INOX = "a4a7a8"
ACCENT = "d6ac67"
LACQUER = "422722"


def trim_face(g, c, x, y, z, w, h, t, along_x=True, hit=False):
    size = (w, h, t) if along_x else (t, h, w)
    B(g, c, (x, y, z), size, hit=hit, bot_ao=.83)


def sash(cx, y0, y1, cz, span, cols, rows, along_x=True, thick=.06,
         frame=W, glass=PANE, color=FRAME, lock=False):
    """Two-sided wood glazing bars, inside an actual opening."""
    h = y1 - y0
    cy = (y0 + y1) / 2
    def strip(g, c, u, v, w, height, depth, offset=0.):
        x, z = (cx+u, cz+offset) if along_x else (cx+offset, cz+u)
        trim_face(g, c, x, v, z, w, height, depth, along_x)
    strip(glass, "f7eff6" if glass != GL else "474e57", 0, cy,
          span-.022, h-.022, .017)
    for c in range(cols+1):
        outer = c in (0, cols)
        w = thick if outer else thick*.50
        strip(frame, color, -span/2+c*span/cols, cy, w, h, thick*1.17)
    for r in range(rows+1):
        outer = r in (0, rows)
        w = thick if outer else thick*.405
        strip(frame, color, 0, y0+h*r/rows, span+thick, w, thick*1.25)
    if lock:
        strip(frame, BEVEL, -span/2+.014, cy, .014, h, thick*.32, thick*.67)
        strip(MT, "818284", .0, cy-.228, .035, .1, .023, .058)
        strip(MT, "aeb4ad", .022, cy-.212, .072, .016, .02, .074)


def street_door(x, stem, catch):
    # Rails, boards, glass and catches all move together with one body per leaf.
    glass = stem+"Pane"
    B(stem, TIMBER_DARK, (x,.519,1.61), (1.242,.91,.048))
    for i in range(9):
        B(stem, M.tint("795141", .10), (x-.528+.132*i,.505,1.61),
          (.127,.786,.061), bot_ao=.66)
    for s in (-1,1):
        B(stem, FRAME, (x+s*.585,.513,1.61), (.073,.919,.077))
    for y in (.095,.925):
        B(stem, FRAME, (x,y,1.61), (1.245,.082,.076))
    sash(x, .956, 2.358, 1.61, 1.172, 5, 5, thick=.068, frame=stem, glass=glass)
    for s in (-1,1):
        B(stem,"30231e",(x+catch*.589,1.035,1.61+s*.041),(.039,.17,.01))
        B(stem,"ad8b61",(x+catch*.589,1.035,1.61+s*.049),(.012,.119,.009))


def shell():
    # x = ±4.44, z = -4.44..+1.68 clear. Wall solids are deliberately split
    # around windows, including their OUTSIDE cedar skin, not occluded by liners.
    B(PL, PLASTER_IN, (0,1.86,-4.52), (8.88,3.64,.16), hit=True, bot_ao=.77)
    for s in (-1,1):
        panels = [(-4.6,1.84,.04,.96), (-4.6,1.84,2.66,3.68),
                  (-4.6,-3.66,.96,2.66), (.98,1.84,.96,2.66)]
        if s>0:
            panels = [(-4.6,1.84,.04,2.52),(-4.6,1.84,3.075,3.68),
                      (-4.6,-2.75,2.52,3.075),(.65,1.84,2.52,3.075)]
        for z0,z1,y0,y1 in panels:
            B(PL, "bbb7b5" if s<0 and y1<1 else PLASTER_IN,
              (s*4.52,(y0+y1)*.5,(z0+z1)*.5), (.16,y1-y0,z1-z0), hit=True,
              bot_ao=.72 if y0 < .1 else .94)
            if y0 < 2.6:
                M.wood_planks(W,4.613*s,z0,4.613*s,z1,max(y0,.06),min(y1,2.6),
                              base_col=WOOD_SIDING,step=.145)
        # Glazing has a physical barrier independent of the cosmetic grid.
        if s<0:
            M.colbox((-4.52,1.81,-1.34),(.16,1.70,4.64))
            for wz,w in ((-2.41,2.5),(-.09,2.14)):
                sash(-4.508,.985,2.64,wz,w,2,3,False,.074,lock=True)
            # Lower horizontal rail sits above the tabletop; deep sill, side jambs.
            for y in (.955,2.66):
                B(W,FRAME,(-4.508,y,-1.34),(.293,.092,4.84))
                B(W,BEVEL,(-4.356,y+.032,-1.34),(.018,.018,4.84))
            posts=(-3.67,-1.16,.99)
        else:
            M.colbox((4.52,2.8,-1.05),(.16,.56,3.40))
            sash(4.5,2.53,3.06,-1.05,3.4,6,1,False,.055,glass="MarinVent")
            for y in (2.515,3.087):
                B(W,FRAME,(4.5,y,-1.05),(.266,.08,3.57))
            posts=(-2.77,.66)
        for z in posts:
            B(W,FRAME,(s*4.5,1.748,z),(.275,3.416,.093),bot_ao=.68)
        B(W,FRAME,(s*4.421,.108,-1.36),(.048,.134,6.12))
        B(W,"533e30",(s*4.414,3.365,-1.36),(.07,.097,6.076))
    for x in (-4.38,-1.48,1.28,3.28,4.38):
        B(W,FRAME,(x,1.75,-4.392),(.101,3.42,.099),bot_ao=.74)
    B(W,FRAME,(0,.106,-4.412),(8.84,.13,.056))
    B(W,FRAME,(0,3.325,-4.405),(8.84,.124,.07))

    # Street wall: separate panel bays around door, kitchen sash and upper lights.
    for x0,x1,y0,y1 in ((-4.44,-2.25,.04,2.38),(.25,1.54,.04,2.38),
                         (1.54,4.44,.04,1.318),(1.54,4.44,2.205,2.38),
                         (4.13,4.44,1.318,2.205),(-4.44,4.44,2.38,2.94),
                         (-4.44,4.44,3.414,3.68),(-4.44,-2.325,2.94,3.414),
                         (2.945,4.44,2.94,3.414)):
        B(PL,PLASTER_IN,((x0+x1)*.5,(y0+y1)*.5,1.76),(x1-x0,y1-y0,.16),
          hit=True,bot_ao=.78)
        if y0<2.38:
            M.wood_planks(W,x0,1.852,x1,1.852,y0,y1,base_col=WOOD_SIDING,step=.137)
    for x in (-4.5,-2.311,.311,1.513,4.17,4.49):
        B(W,FRAME,(x,1.21,1.78),(.117,2.34,.242),bot_ao=.64)
    B(W,FRAME,(0,2.66,1.634),(8.994,.55,.117),bot_ao=.74)
    B(W,BEVEL,(0,2.39,1.616),(8.95,.025,.119))
    B(W,FRAME,(0,2.66,1.869),(9.18,.55,.111))
    for y in (2.426,2.911,3.446):
        B(W,WOOD_DARK,(0,y,1.759),(9.181,.089,.333))
    for x in (-2.328,.31,2.943):
        B(W,FRAME,(x,3.178,1.76),(.103,.53,.272))
    for x in (-1.01,1.63):
        sash(x,2.95,3.4,1.76,2.625,4,1,thick=.054)
    sash(2.835,1.321,2.194,1.765,2.588,10,3,thick=.062)
    M.colbox((2.835,1.76,1.76),(2.595,.887,.16))
    M.colbox((.31,3.174,1.76),(5.27,.49,.16))
    for y in (1.317,2.204):
        B(W,FRAME,(2.835,y,1.76),(2.677,.077,.309))
    B(MT,"85807c",(-1,.045,1.685),(2.507,.013,.256))
    B(MT,"c0bdb8",(-1,.052,1.61),(2.514,.007,.027))
    B(W,FRAME,(-1,2.414,1.596),(4.49,.071,.119))
    street_door(-1.625, "MarinDoorL", +1)
    street_door(-.375, "MarinDoorR", -1)
    # Quiet high ceiling, thin recessed joints rather than a heavy chestnut grid.
    B(PL,"d6d1c6",(0,3.5,-1.38),(8.961,.08,6.26))
    for x in (-2.9,-1.2,.5,2.2,3.9):
        B(PL,"aba392",(x,3.455,-1.38),(.014,.014,6.10))
    for z in (-3.86,-2.18,-.5,1.18):
        B(PL,"aaa492",(0,3.454,z),(8.84,.014,.012))


def ring_xy(color, ctr, r, wire=.005, n=20):
    x,y,z=ctr
    pts=[(x+r*cos(tau*i/n), y+r*sin(tau*i/n),z) for i in range(n)]
    for i in range(n):
        T(MT,color,pts[i-1],pts[i],wire,sides=5,caps=False)


def propeller(center, radius, count, wall_x=False):
    # EP26 17:25: separate square exhaust behind the counter and a round
    # wire-guarded fan on the street wall. Three broad blades on the exhaust.
    x,y,z=center
    def pt(u,v,d):
        return (x+d,y+v,z+u) if wall_x else (x+u,y+v,z+d)
    for i in range(count):
        a=tau*i/count+.36
        p=[pt(radius*(u*cos(a)-v*sin(a)),radius*(v*cos(a)+u*sin(a)),d)
           for u,v,d in ((.08,-.06,0),(.77,-.36,-.025),(.96,-.21,-.014),
                         (.91,.029,.008),(.64,.24,.011),(.14,.23,.008))]
        M.face(MT,"b4afa3",p)
        M.face(MT,"aaa79e",p[::-1])
    T(MT,"d2cbb9",pt(0,0,.02),pt(0,0,-.044),radius*.219,sides=14)


def lights_and_fans():
    for x,z in ((-3.27,-1.4),(.1,-1.81),(.10,.36),(2.76,-2.93),(2.76,-.19)):
        B(MT,"655a4d",(x,3.436,z),(.089,.046,.089))
        T(MT,"332e29",(x,3.416,z),(x,2.822,z),.009,sides=6)
        T(MT,"837467",(x,2.804,z),(x,2.878,z),.039,sides=9,r2=.022)
        T(CL,"ece4ce",(x,2.724,z),(x,2.81,z),.204,sides=18,r2=.046,caps=False)
        T(CL,"d3c8b2",(x,2.72,z),(x,2.73,z),.203,sides=18,r2=.204)
        E(LG,"ffefcd",(x,2.676,z),.054,.07,.054,seg=10,rings=6)

    # Fan bracket and the two unequal pull cords.
    x,y=2.74,2.823
    B(MT,"8b8880",(x,2.7,1.536),(.122,.465,.094))
    B(MT,"423d3b",(x,2.584,1.482),(.078,.155,.023))
    T(MT,"b3afa5",(x,2.74,1.5),(x,y,1.259),.045,sides=8)
    T(MT,"8c8982",(x,y,1.412),(x,y,1.203),.098,sides=12)
    propeller((x,y,1.173),.252,4)
    for z,r in ((1.205,.261),(1.161,.273),(1.106,.224),(1.087,.119)):
        ring_xy("c2bcb0",(x,y,z),r,.005)
    for i in range(22):
        a=tau*i/22
        pts=[(x+r*cos(a), y+r*sin(a), z)
             for r,z in ((.047,1.075),(.213,1.103),(.274,1.161),(.254,1.211))]
        for j in range(3):
            M.beam(MT,"b7b2a9",pts[j],pts[j+1],.005)
    E(MT,"dad4c9",(x,y,1.076),.067,.067,.026,seg=12,rings=5)
    for k in (0,1):
        sx=x-.037+k*.058
        T(CL,"e5dfd1",(sx,2.486,1.484),(sx-.01,2.177-k*.067,1.484),.005,5)
        E(MT,"cabfa8",(sx-.01,2.174-k*.067,1.484),.012,.019,.012,seg=7,rings=4)
    # Square high extractor sits in a separate dark ventilator strip.
    B(MT,"ddd4bf",(4.386,2.8,-1.047),(.2,.533,.56))
    T(MT,"77776f",(4.281,2.8,-1.047),(4.268,2.8,-1.047),.229,20)
    T(MT,"32373b",(4.262,2.8,-1.047),(4.254,2.8,-1.047),.206,20)
    propeller((4.224,2.8,-1.047),.196,3,True)
    B(MT,"d0c49e",(1.925,2.473,1.502),(.51,.254,.11))
    for row in range(2):
        for i in range(6):
            B(MT,"544d40",(1.80+.048*i,2.42+.105*row,1.429),(.022,.055,.047))
    B(MT,"dadbd1",(2.88,2.291,1.513),(2.52,.078,.152))
    T(CL,"f2efdb",(1.66,2.251,1.452),(4.052,2.251,1.452),.025,sides=8)

    # Red CRT is on a bracket shelf between door and kitchen. Horizontal
    # ribs, inset curved glass, twin rotary channel dials, feet and cable.
    x=.899
    B(W,"745643",(x,2.414,1.299),(1.249,.052,.664))
    for s in (-1,1):
        u=x+s*.528
        B(MT,"565955",(u,2.212,1.559),(.049,.396,.046))
        M.beam(MT,"656963",(u,2.061,1.553),(u,2.397,1.032),.032)
    for s in (-1,1):
        B(CL,"292527",(x+s*.232,2.459,1.316),(.061,.038,.301))
    B(CL,"6e2c26",(x,2.682,1.324),(.602,.417,.411))
    B(CL,"963d32",(x,2.682,1.099),(.614,.422,.082))
    B(CL,"302d2e",(x+.053,2.682,1.055),(.467,.384,.032))
    B("MarinTV","191f21",(x+.053,2.682,1.032),(.422,.334,.027))
    E("MarinTV","425258",(x+.053,2.682,1.017),.209,.166,.029,seg=16,rings=8)
    B(MT,"483333",(x-.237,2.68,1.052),(.108,.385,.018))
    for yy in (2.804,2.707):
        T(MT,"9d8a71",(x-.235,yy,1.051),(x-.235,yy,1.025),.033,sides=12)
        B(MT,"dfceb3",(x-.234,yy,1.021),(.033,.006,.012))
    for i in range(5):
        B(MT,"282124",(x-.238,2.53+.018*i,1.038),(.077,.009,.014))
    T(CL,"2d2c2b",(1.15,2.47,1.409),(1.318,2.474,1.58),.008,sides=6)

    # Full-width cool-air unit in the opposite corner; vents face the hall.
    x=-3.922
    B(MT,"c6c3ae",(x,1.213,1.422),(.79,2.344,.462),hit=True,bot_ao=.81)
    B(CL,"e1dccb",(x,1.227,1.18),(.775,2.288,.041))
    B(MT,"302d2c",(x,2.145,1.153),(.696,.337,.028))
    for i in range(9):
        B(MT,"68615b",(x,1.992+i*.038,1.123),(.692,.012,.053))
    B(MT,"a8a494",(x,1.761,1.136),(.153,.16,.029))
    B(MT,"4b4641",(x,1.778,1.116),(.127,.084,.016))
    for i in range(4):
        B(MT,"cac6ba",(x-.049+.032*i,1.708,1.109),(.019,.016,.017))
    B(MT,"807d72",(x,.682,1.139),(.697,.706,.036))
    for i in range(31):
        B(MT,"cfccba",(x,.348+.0221*i,1.115),(.69,.013,.017))
    B(MT,"d0ccba",(x,.984,1.132),(.014,1.258,.063))
    B(MT,"918a7e",(x,.142,1.14),(.729,.096,.054))


def cyl(g,c,x,y,z,r,h,rt=None,n=10):
    T(g,c,(x,y,z),(x,y+h,z),r,sides=n,r2=rt)


def condiment(x,y,z,sign=1):
    # A lacquered reddish square pot with real split sticks, and a separate
    # round seasoning tray. Keep this to the wall end, clear of both meals.
    u=z+sign*.077
    B(W,"452429",(x,y+.064,u),(.099,.128,.099))
    B(CL,"853335",(x,y+.126,u),(.106,.017,.105))
    B(W,"302126",(x,y+.006,u),(.104,.012,.102))
    for c in range(3):
        for r in range(4):
            sx,sz=x+(c-1)*.021,u+(r-1.5)*.0195
            h=.252+M.rng.uniform(-.008,.009)
            M.beam(CL,M.tint("f3d8b1",.08),(sx,y+.13,sz),
                   (sx+(c-1)*.007,y+h,sz+(r-1.5)*.006),.012)
    tz=z-sign*.076
    cyl(CL,"442b29",x,y,tz,.092,.014,.093,14)
    cyl(CL,"792326",x,y+.014,tz-.032*sign,.032,.089,.027)
    cyl(CL,"b8a294",x,y+.101,tz-.032*sign,.029,.031)
    cyl(CL,"252226",x+.027,y+.014,tz+.022*sign,.036,.073,.026)
    cyl(CL,"ba2a27",x+.027,y+.087,tz+.022*sign,.03,.023)
    B(CL,"b5332c",(x+.052,y+.106,tz+.022*sign),(.047,.012,.021))
    cyl(CL,"d7cbbb",x-.041,y+.014,tz+.022*sign,.023,.076,.028)
    E(MT,"dfd1c3",(x-.041,y+.093,tz+.022*sign),.028,.015,.028,seg=8,rings=4)


def set_meal(x,y,z,s):
    # Facing pairs, lacquered trays, rice bowls and red-lined soup cups.
    B(CL,"30232a",(x,y+.015,z),(.344,.030,.302))
    B(CL,"372933",(x,y+.029,z),(.327,.009,.286))
    tx,tz=x-.049,z-s*.022
    cyl(PL,"d9ded7",tx,y+.034,tz,.035,.012)
    cyl(PL,"e7e7d9",tx,y+.045,tz,.041,.09,.089,16)
    cyl(CL,"c79d65",tx,y+.135,tz,.08,.005,n=16)
    for i in range(5):
        E(CL,M.tint("d79347",.23),(tx+(i-2)*.025,y+.144,tz),.014,.013,
          .066-abs(i-2)*.009,seg=8,rings=4)
    sx,sz=x+.077,z+s*.033
    cyl(CL,"211d23",sx,y+.034,sz,.03,.01)
    cyl(CL,"211d23",sx,y+.044,sz,.032,.053,.057,14)
    cyl(CL,"8c2631",sx,y+.097,sz,.055,.004,n=14)
    cyl(CL,"715128",sx,y+.101,sz,.048,.002,n=12)
    for i in (-1,1):
        E(CL,"e5daae",(sx+i*.019,y+.105,sz-i*.011),.013,.006,.012,seg=6,rings=3)
        B(CL,"dbc198",(x-.012,y+.038,z+s*(.125+i*.005)),(.216,.006,.006),yaw=-.06*s)
    gx,gz=x-.226,z+s*.105
    cyl(CL,"85adc0",gx,y,gz,.034,.083,.04,12)
    cyl(CL,"b5d3de",gx,y+.083,gz,.04,.029,.041,12)
    cyl(CL,"d0e4eb",gx,y+.112,gz,.041,.005,.041,12)
    cyl(CL,"92b9c9",gx,y+.117,gz,.037,.001,n=12)
    B(CL,"d9f0f1",(gx+.036,y+.063,gz+.014),(.006,.084,.009))


def dining_chair(x,z,s):
    # Quiet inset panel across the back, not a repeated ladder of railings.
    timber = M.tint("c49758",.08)
    B(W,"ab7644",(x,.452,z),(.384,.051,.36),bot_ao=.70)
    B(CL,"633c68",(x,.488,z),(.37,.057,.342),bot_ao=.74)
    for k in (-1,1):
        u=x+k*.169
        B(W,timber,(u,.244,z-s*.152),(.039,.404,.041),bot_ao=.56)
        M.beam(W,timber,(u,.04,z+s*.143),(u,.861,z+s*.189),.044,.043)
        B(W,"d7b27b",(u,.857,z+s*.189),(.046,.01,.047))
        B(W,shade(timber,.84),(u,.263,z),(.023,.032,.305))
    for k in (-1,1):
        B(W,shade(timber,.89),(x+k*.074,.668,z+s*.17),(.141,.278,.026))
    for h in (.546,.795):
        B(W,timber,(x,h,z+s*.174),(.318,.066,.045),bot_ao=.91)
    M.colbox((x,.445,z),(.388,.807,.426))


def dining():
    for i,tz in enumerate((-2.92,-1.25,.37)):
        for window in (False,True):
            tx,tw = (-3.4,.886) if window else (.10,1.24)
            ty = .782
            B(W,"a16c42",(tx,.749,tz),(tw,.058,.796),bot_ao=.72)
            B(W,M.tint("ce9254" if i<2 else "d6a063",.06),
              (tx,ty-.008,tz),(tw-.014,.016,.788))
            # A single chrome pedestal as seen under the small table; twin
            # supports on the wide tabletops, not four identical wood legs.
            for ox in ((0,) if window else (-.357,.357)):
                cyl(MT,"87898a",tx+ox,.041,tz,.194,.026,.174,14)
                cyl(MT,"b4b2aa",tx+ox,.066,tz,.164,.042,.053,12)
                cyl(MT,"a1a4a6",tx+ox,.108,tz,.047,.578,n=10)
                cyl(MT,"777678",tx+ox,.686,tz,.053,.037,.115,10)
            M.colbox((tx,.408,tz),(tw,.746,.796))
            condiment(tx-tw*.5+.111,ty,tz)
            if window and i==1:
                for s in (-1,1):
                    set_meal(tx+.048,ty,tz+s*.186,s)
            for s in (-1,1):
                for dx in ((0,) if window else (-.312,.312)):
                    dining_chair(tx+dx,tz+s*.493,s)


def wall_prints():
    # Above and below are separate pieces; the relative heights and colours
    # belong to the reverse shot. Landscape/date motifs are original linework.
    def art(x,y,z,w,h,ink):
        B(CL,ink,(x,y,z),(w,h,.004))
    def landscape(x,y,z,w,h,sky,green):
        art(x,y,z,w,h,sky)
        art(x,y-.313*h,z+.003,w,.374*h,"548db4")
        for i in range(2):
            poly=[(-.5,-.21),(-.5,.16),(-.29,.317),(-.12,.197),(.13,.27),(.5,-.08),(.5,-.21)]
            # Short strips along the ridge keep the silhouette concave.
            for j in range(1,len(poly)-2):
                (u,v),(b,q)=poly[j],poly[j+1]
                dz=z+.006+i*.003
                M.face(CL,"6592ad" if i==0 else green,
                       [(x+u*w,y-h*.217,dz),(x+b*w,y-h*.217,dz),
                        (x+b*w,y+h*(q-i*.174),dz),(x+u*w,y+h*(v-i*.174),dz)])
        art(x-.124*w,y-.321*h,z+.012,.388*w,.026*h,"d3e1d9")
        art(x+.27*w,y-.25*h,z+.013,.124*w,.023*h,"cde2e6")
        for u,v,r in ((.29,.34,.05),(.18,.32,.083),(.145,.363,.058)):
            E(CL,"eae7d8",(x+u*w,y+h*v,z+.01),w*r,h*.052,.002,seg=8,rings=4)
    x=-2.85
    B(W,FRAME,(x,2.487,-4.401),(1.958,.832,.084))
    B(CL,"d8d5c1",(x,2.487,-4.354),(1.906,.779,.019))
    landscape(x,2.487,-4.34,1.843,.724,"5a9cce","366483")
    for x,y,w,h,ink,green in ((-3.373,1.488,.653,.863,"92bace","79955f"),
                               (-2.521,1.545,.558,.722,"dcb273","926763")):
        B(CL,"f2e8d5",(x,y,-4.429),(w,h,.017))
        B(MT,"635348",(x,y+.499*h,-4.41),(w+.012,.024,.025))
        landscape(x,y+.304*h,-4.416,w*.925,.324*h,ink,green)
        for c in range(7):
            for r in range(5):
                ink="ad4841" if c==0 else ("576994" if c==6 else "554f52")
                if (r==0 and c<2) or (r==4 and c>3):
                    continue
                u=x+(c-3)*w*.128
                v=y+(.058-r*.113)*h
                art(u,v,-4.412,.045*w,.023*h,ink)
                art(u-.017*w,v+.012*h,-4.408,.011*w,.041*h,ink)
    # Narrow vertical print on the plaster pier at the end of the side windows.
    B(W,"67432b",(-4.397,1.84,-4.017),(.034,1.17,.457))
    B(CL,"c6884f",(-4.372,1.84,-4.017),(.019,1.116,.415))
    E(CL,"f8d793",(-4.358,2.063,-4.046),.009,.158,.139,seg=14,rings=8)
    for i in range(4):
        M.beam(CL,"793d26",(-4.351,1.38+i*.117,-4.17),
               (-4.351,1.44+i*.116,-3.88),.024)
    # Runtime labels are anchored a few millimetres in front of these slips.
    B(W,"715748",(0,2.544,-4.407),(2.026,.105,.066))
    for i in range(6):
        B(W,"e4d4b0",(-.85+i*.34,2.24,-4.38),(.226,.692,.028))


def newspaper():
    # Recessed shelf; two actual tiers of stacks with cloth bands.
    B(W,"33201d",(2.485,.494,-3.025),(.044,.722,.78))
    for z in (-3.433,-2.613):
        B(W,"694037",(2.28,.473,z),(.518,.868,.058),bot_ao=.66)
    for y in (.144,.475):
        B(W,"81503c",(2.275,y,-3.024),(.494,.046,.777))
        for col in range(2):
            z=-3.216+.386*col
            for k in range(6+col):
                B(CL,M.tint("c0b9a8",.18),(2.249+M.rng.uniform(-.017,.017),
                  y+.044+k*.041,z),(.383,.039,.341),yaw=.008*(-1)**k,
                  bot_ao=.81)
                B(CL,"837e76",(2.053,y+.049+k*.041,z+.011),(.009,.011,.213))
            B(CL,"357472" if (col==1)!=(y>.4) else "665c52",
              (2.037,y+.162,z-.055),(.014,.268,.026))


def register():
    # Keyboard inclined towards the back end. The sloping side is deliberately
    # visible from the dining area (EP26). Key clusters are not a printed texture.
    x,z=2.223,-3.074
    B(MT,"d2d0be",(x,.994,z),(.419,.142,.523),bot_ao=.81)
    B(MT,"8e8d83",(x,.981,z-.264),(.36,.075,.014))
    B(CL,"514941",(x,.984,z-.273),(.18,.013,.009))
    def p(a,b,c):
        return (x+a,1.069+b+.4*c+.062,z+c)
    vs=[(x+u,1.061 if side==0 else 1.145+.40*v,z+v)
        for u,side,v in ((-.195,0,-.193),(.195,0,-.193),(.195,1,-.193),(-.195,1,-.193),
                         (-.195,0,.196),(.195,0,.196),(.195,1,.196),(-.195,1,.196))]
    M.solid(MT,"dfddcd",vs,bot_ao=.74)
    for i in range(6):
        for j in range(4):
            u=-.044+.035*i
            col="b39473" if i==0 or j==0 else "b8b6ae"
            B(MT,col,p(u,.022,-.141+j*.043),(.029,.015,.037))
    B(MT,"454648",p(.043,.028,.103),(.196,.047,.093))
    B(GL,"537676",p(.043,.054,.1),(.164,.016,.062))
    B(MT,"f3f1e8",p(-.129,.021,.052),(.077,.061,.146))
    B(MT,"55585b",p(-.129,.058,.019),(.063,.017,.017))
    B(CL,"f0eee3",p(-.129,.088,.019),(.057,.053,.009))
    # Upright cordless phone on a charger, facing the aisle.
    x,z=2.232,-3.44
    B(CL,"302d2d",(x,.951,z),(.169,.049,.115))
    M.beam(MT,"4d5152",(x,.969,z),(x+.045,1.204,z),.073,.067)
    M.beam(MT,"d9d6cc",(x-.029,.977,z),(x+.017,1.196,z),.078,.023)
    B(CL,"3e494e",(x-.001,1.135,z),(.014,.056,.061))
    for r in range(4):
        for c in range(3):
            B(CL,"323331",(x-.038+r*.005,1.002+r*.023,z-.023+.023*c),(.011,.015,.014))


def lucky_cat(x,y,z):
    # Hand-formed little lucky cat: calico markings, raised paw, whiskers and coin.
    fur="f4edda"
    def piece(c,u,v,w,rx,ry,rz):
        E(CL,c,(x+u,y+v,z+w),rx,ry,rz,seg=10,rings=6)
    piece(fur,0,.127,0,.101,.127,.119)
    piece(fur,-.005,.254,0,.094,.091,.107)
    for s in (-1,1):
        T(CL,fur,(x,y+.299,z+s*.064),(x-.017,y+.374,z+s*.079),.043,7,.006)
        T(CL,"b74338",(x-.032,y+.318,z+s*.066),(x-.031,y+.355,z+s*.075),.019,6,.004)
        piece(fur,-.046,.021,s*.073,.065,.024,.033)
        piece("172122",-.092,.266,s*.036,.013,.014,.011)
        piece("dba05b",-.018,.301,s*.067,.044,.017,.026)
        piece("d48758",-.095,.238,s*.068,.006,.004,.02)
    piece("3c3834",-.088,.139,-.058,.015,.043,.036)
    piece("bd693b",-.096,.138,-.044,.009,.046,.016)
    piece("9e3f35",-.104,.242,0,.007,.006,.011)
    cyl(CL,"ad2821",x,y+.184,z,.093,.025,n=15)
    piece("edbe5e",-.095,.191,0,.021,.02,.03)
    piece(fur,-.04,.211,-.105,.036,.12,.039)
    piece(fur,-.055,.316,-.106,.042,.039,.044)
    piece(fur,-.044,.119,.096,.044,.048,.039)
    piece("d9ab48",-.1,.109,.046,.018,.087,.046)
    for j in range(4):
        B(CL,"674625",(x-.119,y+.067+j*.027,z+.046),(.005,.007,.044-j*.004))


def diner_water():
    # Ivory / sky-blue machine for diners, separate from the metal appliance.
    x,z=2.276,.279
    B(CL,"e0d8ba",(x,1.209,z),(.404,.565,.355),bot_ao=.81)
    B(CL,"75998e",(x-.212,1.205,z),(.029,.536,.313))
    B(MT,"86afc0",(x-.224,1.207,z),(.032,.514,.298))
    B(MT,"586565",(x-.247,1.158,z),(.026,.302,.228))
    B(MT,"cdd0ca",(x-.289,.99,z),(.133,.044,.241))
    cyl(CL,"e4ce7a",x-.265,1.248,z,.041,.11,.028)
    B(MT,"7b786e",(x+.069,1.064,z-.186),(.123,.18,.017))
    for i in range(6):
        B(MT,"514f49",(x+.069,1.004+i*.024,z-.196),(.106,.009,.011))
    B(MT,"aeae9f",(x,1.506,z),(.388,.033,.35))
    for dx in (-.105,0,.105):
        for dz in (-.08,.08):
            cyl(CL,"b9d0d4",x+dx,1.524,z+dz,.042,.091,.034)
            cyl(CL,"e0e2df",x+dx,1.612,z+dz,.034,.011,n=10)


def counter():
    # Two work surfaces y=.925 / 1.253. Boards, narrow shadow gaps and
    # end grain make both faces distinct, including the staff side.
    M.colbox((2.372,.649,-1.505),(.89,1.213,4.113))
    B(W,"4b312b",(2.559,.609,-1.49),(.141,1.137,4.101),bot_ao=.61)
    B(W,"58372b",(2.306,.45,-1.011),(.468,.82,3.129),bot_ao=.59)
    B(W,"9c623f",(2.268,.891,-1.5),(.694,.068,4.122),bot_ao=.71)
    B(W,"a66d49",(2.608,1.219,-1.5),(.416,.068,4.127),bot_ao=.73)
    B(W,"693f32",(1.954,.84,-1.501),(.05,.049,4.091))
    B(W,"a8704c",(1.916,.904,-1.499),(.012,.014,4.125))
    B(W,"b78056",(2.393,1.249,-1.5),(.018,.019,4.124))
    B(W,"754536",(2.541,1.051,-1.49),(.158,.284,4.077))
    for i in range(30):
        z=-3.531+(i+.5)*.136
        B(W,M.tint("77513a",.13),(2.454,1.056,z),(.041,.255,.132),bot_ao=.72)
        B(W,M.tint("674435",.11),(2.635,.633,z),(.032,1.114,.131),bot_ao=.57)
        if i>=7:
            B(W,M.tint("76452f",.12),(2.065,.449,z),(.042,.813,.131),bot_ao=.58)
    for z in (-3.508,.526):
        B(W,"694735",(2.302,.446,z),(.618,.811,.06),bot_ao=.71)
    for x in (2.037,2.655):
        B(W,"362722",(x,.098,-1.478),(.043,.112,4.071))
    newspaper()
    register()
    lucky_cat(2.598,1.256,-2.766)
    diner_water()
    condiment(2.269,.925,-2.324)
    condiment(2.269,.925,-.20)
    cyl(CL,"783729",2.612,1.256,-3.191,.07,.028,.127,12)
    for z in (-2.079,-1.239,-.478):
        x=1.686
        cyl(MT,"777573",x,.041,z,.167,.028,.156,16)
        cyl(MT,"bab7af",x,.069,z,.101,.035,.031,12)
        cyl(MT,"bbc1c3",x,.102,z,.032,.506,n=10)
        cyl(MT,"969a9e",x,.562,z,.046,.044,.114,12)
        cyl(CL,"232127",x,.604,z,.164,.079,.177,18)
        cyl(CL,"434045",x,.679,z,.168,.013,.153,18)
        M.colbox((x,.367,z),(.347,.654,.347))


def cooking_hood():
    # Vertical riser backs onto the plaster, with a tapered skirt and filter.
    z=-3.16
    B(MT,"66605e",(4.068,3.106,z),(.715,.731,.606),bot_ao=.78)
    vs=[(x,y,z+u) for x,y,u in (
        (3.463,2.491,-.824),(4.431,2.491,-.824),(4.431,2.791,-.301),(3.711,2.791,-.301),
        (3.463,2.491,.824),(4.431,2.491,.824),(4.431,2.791,.301),(3.711,2.791,.301))]
    M.solid(MT,"a39189",vs,bot_ao=.84)
    B(MT,"817572",(3.949,2.344,z),(.976,.296,1.648),bot_ao=.68)
    B(MT,"a79c93",(3.947,2.194,z),(.995,.037,1.664))
    B(MT,"373538",(3.937,2.163,z),(.873,.034,1.558))
    for i in range(17):
        B(MT,"575251",(3.935,2.136,z-.704+i*.088),(.769,.023,.013))
    # Utensil rail, two dissimilar hanging iron pans, metal cup and cream bag.
    T(MT,"a49678",(4.261,1.951,-4.02),(4.261,1.951,-2.474),.014,sides=8)
    for z in (-3.966,-2.575):
        B(MT,"8d8062",(4.352,1.95,z),(.175,.038,.041))
    for z,rad in ((-3.047,.168),(-2.707,.122)):
        T(MT,"a27944",(4.264,1.951,z),(4.253,1.882,z),.017,sides=7)
        T(MT,"2e2a2c",(4.253,1.888,z),(4.192,1.575,z),.024,sides=8)
        T(MT,"363235",(4.126,1.534,z),(4.205,1.534,z),rad,16,rad*.86)
        T(MT,"201f24",(4.119,1.534,z),(4.125,1.534,z),rad*.9,16)
    for z in (-3.852,-3.423):
        T(MT,"bfb9ab",(4.261,1.944,z),(4.178,1.764,z),.009,sides=6)
    cyl(MT,"999b96",4.18,1.642,-3.852,.059,.124,.074)
    E(CL,"c1bcab",(4.14,1.559,-3.426),.084,.189,.143,seg=8,rings=6,fuzz=.13)
    for i in (-1,1):
        M.beam(CL,"dedacb",(4.17,1.65,-3.426+i*.089),(4.248,1.917,-3.426),.024)
    for i in range(3):
        M.beam(CL,"aea795",(4.057,1.664,-3.489+.06*i),
               (4.062,1.438,-3.505+.068*i),.011)


def bowl_stack(z,n,r,palette,porcelain=False):
    x,y=4.065,1.513
    for j in range(n):
        h=.076 if j==0 else .043
        c=palette[j%len(palette)]
        cyl(CL,c,x,y,z,r*(.67 if j==0 else .858),h,r,14)
        cyl(CL,shade(c,1.15),x,y+h-.01,z,r*1.017,.012,r*1.015,14)
        if porcelain: # irregular blue flower strokes form a band around the lip
            for k in range(6):
                a=pi+(k-2.5)*.41+.06*(-1)**j
                u=x+(r-.004)*cos(a)
                v=z+(r-.004)*sin(a)
                for w in (-1,1):
                    M.beam(CL,"4b6e8e",(u,y+h-.033,v),
                           (u+w*.009*sin(a)+.004*cos(a),y+h-.012,
                            v-w*.009*cos(a)+.004*sin(a)),.009)
        y+=h+.002
    cyl(CL,shade(palette[(n-1)%len(palette)],.71),x,y,z,r*.917,.001,n=14)


def tea_basket():
    # Two separate wire racks. Upper: tumblers laid on their sides.
    # Lower: smaller packets and bottles with individual caps.
    z=-.897
    for end in (-1,1):
        u=z+.214*end
        for i in range(6):
            x=3.894+.043*i
            T(MT,"dedbd0",(x,1.313,u),(x,1.456,u),.005,5)
        for y in (1.163,1.208,1.251,1.312,1.452):
            T(MT,"ddd7cb",(3.892,y,u),(4.134,y,u),.005,6)
        T(MT,"e2dfd1",(3.892,1.156,u),(3.892,1.509,u),.006,6)
        T(MT,"e2dfd1",(4.133,1.157,u),(4.133,1.464,u),.006,6)
    for y in (1.159,1.196,1.244,1.29,1.308):
        T(MT,"d1cfc1",(3.89,y,z-.224),(3.89,y,z+.224),.006,6)
        T(MT,"d1cfc1",(4.138,y,z-.224),(4.138,y,z+.224),.006,6)
    for i in range(8):
        u=z-.203+i*.058
        for y in (1.153,1.309):
            T(MT,"c8c7be",(3.89,y,u),(4.138,y,u),.006,5)
    for i in range(3):
        u=z-.134+i*.134
        T(CL,"d4d2cb",(3.919,1.366,u),(4.092,1.363,u+.019),.047,10,.053)
        T(CL,"e9e5df",(3.915,1.366,u),(3.921,1.366,u),.038,10)
    for i,c in enumerate(("e5e0b3","cdb782","f1e2c0","d19747","b3322a")):
        u=z-.156+i*.078
        cyl(CL,"705536" if i%2==0 else "4f694f",3.967,1.165,u,.032,.082)
        cyl(CL,c,3.967,1.247,u,.033,.037)


def kettle(x,y,z,rad,c):
    cyl(MT,c,x,y,z,rad*.947,.136,rad,14)
    cyl(MT,shade(c,.68),x,y+.134,z,rad*1.02,.012,n=14)
    cyl(MT,c,x,y+.146,z,rad,.02,rad*.6,14)
    for s in (-1,1):
        B(MT,"22232c",(x,y+.181,z+s*.031),(.018,.035,.013))
        B(MT,"343137",(x,y+.11,z+s*rad),(.048,.031,.065))
    B(MT,"292834",(x,y+.196,z),(.021,.017,.079))


def pantry():
    # EP01/04/26 give different occlusions of the same horizontal dark splashback.
    B(MT,"604942",(4.393,1.429,-1.28),(.068,1.048,2.473),bot_ao=.78)
    for z in (-2.51,-.068):
        B(W,FRAME,(4.338,1.722,z),(.098,1.715,.085))
    B(W,"85553b",(4.134,1.973,-1.544),(.545,.055,5.171),bot_ao=.66)
    B(W,"814e36",(4.124,1.482,-1.028),(.504,.058,3.061),bot_ao=.69)
    for z in (-3.96,-2.376,-.185,.758):
        M.beam(MT,"534643",(4.381,1.775,z),(3.99,1.947,z),.031)
    # High shelf: stacked dishes, lidded pots, jars, storage, small dial scale.
    for i in range(4):
        B(CL,"38343a",(4.137,2.015+i*.019,-3.868),(.299,.016,.333))
    for i in range(4):
        z=-3.577+i*.079
        cyl(CL,"b09f80",4.101,2.002,z,.029,.112,n=8)
        E(CL,"292529" if i<3 else "a7392e",(4.101,2.12,z),.03,.023,.03,seg=8,rings=4)
    kettle(4.114,2.002,-3.094,.154,"b7ae94")
    kettle(4.132,2.002,-2.701,.142,"a4a395")
    for i,c in enumerate(("b6aea0","bcb5a5","8d6b50","9a8162","c5b4a4")):
        u=-2.398+.128*i
        h=.126+i%3*.041
        cyl(CL,c,4.069,2.002,u,.056,h,n=10)
        cyl(CL,"664c38",4.069,2.002+h,u,.054,.022)
    B(CL,"8b8171",(4.109,2.116,-1.712),(.281,.227,.219))
    B(CL,"656363",(3.957,2.175,-1.712),(.027,.022,.132))
    for i,c in enumerate(("dab857","89aa6a","d97e59","ddd4ba")):
        cyl(CL,c,4.013,2.002,-1.495+i*.08,.034,.076+i*.02,n=8)
    B(CL,"973e45",(4.132,2.093,-1.013),(.232,.181,.259))
    cyl(CL,"ab3e44",4.121,2.18,-1.013,.136,.036,.167,12)
    T(MT,"80735b",(4.011,2.092,-1.013),(3.987,2.092,-1.013),.089,16)
    T(CL,"e8dac3",(3.985,2.092,-1.013),(3.972,2.092,-1.013),.077,16)
    M.beam(MT,"672420",(3.971,2.092,-1.013),(3.97,2.135,-.983),.007)
    cyl(MT,"393d44",4.084,2.0,-.716,.084,.228,.057)
    cyl(MT,"5f6260",4.084,2.228,-.716,.061,.032)
    kettle(4.099,2.002,-.39,.113,"8c8575")
    for u in (-.128,.026,.185):
        cyl(PL,"e5decf",4.114,2.0,u,.067,.172,n=10)
    for i in range(4):
        B(W,"6c4935",(4.18,2.019+i*.021,.603),(.288,.019,.441))
    # Lower shelf, cooking end to street end. Front faces point toward -X.
    B(MT,"e1d8c7",(4.117,1.666,-2.244),(.408,.304,.519),bot_ao=.83)
    B(CL,"383334",(3.906,1.666,-2.282),(.028,.277,.416))
    B(CL,"52525b",(3.887,1.664,-2.287),(.017,.197,.339))
    for h in (1.721,1.610):
        T(MT,"686564",(3.912,h,-2.022),(3.878,h,-2.022),.034,10)
    for j in range(2):
        u=-1.848+j*.191
        B(MT,"8d887d",(4.098,1.598,u),(.263,.168,.165),bot_ao=.74)
        B(MT,"605c54",(3.961,1.64,u),(.025,.027,.106))
    for i,h in enumerate((.106,.163,.123)):
        u=-1.441+i*.121
        cyl(CL,"302e35",4.056,1.512,u,.057,h,.046)
        cyl(MT,"888987",4.056,1.51+h,u,.046,.01)
    for i in range(8):
        B(CL,"302a31",(4.088,1.529+i*.028,-.89),(.282,.023,.302),bot_ao=.57)
    bowl_stack(-.577,4,.118,("ded9c9","e3dccf"))
    bowl_stack(-.333,5,.113,("cbcaba","ddd8cd"))
    bowl_stack(-.08,5,.114,("8da9b4","c0cbd1"),True)
    bowl_stack(.157,4,.107,("8fa3af","b1bdc4"),True)
    bowl_stack(.373,3,.083,("dad9c6",))
    tea_basket()


def prep_bench():
    B(MT,"6f7275",(4.054,.474,-1.884),(.758,.858,4.612),hit=True,bot_ao=.61)
    B(MT,"c1bfb8",(4.047,.89,-1.884),(.781,.062,4.637))
    for i in range(6):
        z=-3.811+i*.767
        B(MT,"909395",(3.665,.489,z),(.034,.682,.746),bot_ao=.76)
        B(MT,"babbb5",(3.626,.749,z),(.055,.023,.294))
    for z in (-3.723,-3.201,-2.689):
        cyl(MT,"363739",4.026,.922,z,.18,.021,n=12)
        cyl(MT,"67686b",4.026,.944,z,.125,.012,n=10)
        for i in range(4):
            B(MT,"272527",(4.027,.951,z),(.34,.018,.019),yaw=pi*.25*i)
    # Small grid trivet hanging over the metal splash patch.
    B(MT,"766457",(4.342,1.171,-2.177),(.041,.46,.537))
    for i in range(7):
        B(MT,"a7a193",(4.313,1.171,-2.387+i*.068),(.016,.391,.009))
        B(MT,"979186",(4.309,.995+i*.058,-2.168),(.013,.009,.443))
    B(MT,"737677",(3.998,.934,-1.423),(.522,.018,.694))
    B(MT,"474e4e",(3.999,.945,-1.421),(.446,.009,.619))
    T(MT,"b4b1a6",(4.245,.947,-1.449),(4.245,1.153,-1.449),.017,sides=8)
    T(MT,"b4b1a6",(4.245,1.153,-1.449),(4.064,1.153,-1.449),.017,sides=8)
    T(MT,"b4b1a6",(4.064,1.153,-1.449),(4.064,1.102,-1.449),.02,sides=8)
    # Tall bottles form an irregular cluster on either side of the basin.
    for i,c in enumerate(("c8b659","c17439","837b45","4c3c30","b9a552","88938a")):
        u=-.996+.115*i
        x=4.173+.055*(i%2)
        y=.924+.123+.011*(i%3)
        cyl(CL,c,x,.921,u,.039,y-.921,.036)
        cyl(CL,"e0dacc",x,.955,u,.04,.047,n=9)
        cyl(CL,c,x,y,u,.035,.037,.019)
        cyl(CL,"b5342d" if i%2 else "dacdb5",x,y+.037,u,.019,.032)
    cyl(CL,"569c95",3.868,.921,.075,.146,.124,.204,16)
    cyl(CL,"a9ded7",3.868,1.043,.075,.209,.019,.21,16)
    cyl(CL,"5d8f89",3.868,1.062,.075,.191,.004,n=16)
    for i in range(4):
        E(CL,"e9e4d7",(3.803+.041*i,1.062,.077),.026,.079,.126,seg=10,rings=5)
    cyl(CL,"d4bb50",4.203,.921,.261,.049,.189,n=10)
    cyl(CL,"f6f2da",4.203,1.11,.261,.049,.066,.021)
    B(CL,"decdb2",(4.173,1.184,.261),(.093,.028,.029))


def silver_dispenser():
    x,z=4.009,1.093
    B(MT,"a1a4a6",(x,.749,z),(.668,1.418,.639),hit=True,bot_ao=.74)
    B(MT,"c2c1bc",(x,1.464,z),(.68,.038,.645))
    B(MT,"787b7b",(3.663,.731,z),(.034,.912,.578))
    # Small dark ventilation perforations, not the blue trim of the dining machine.
    for i in range(7):
        for j in range(9):
            B(MT,"515356",(x-.208+i*.048,1.231+.02*j,z-.324),(.032,.011,.012))
    B(MT,"d2cfbe",(3.66,1.042,z),(.038,.106,.074))
    T(MT,"767a7e",(3.688,1.224,z-.142),(3.599,1.224,z-.142),.031,sides=8)
    T(MT,"929897",(3.599,1.224,z-.142),(3.599,1.148,z-.142),.022,sides=8)
    T(MT,"514d49",(3.605,1.238,z-.142),(3.631,1.312,z-.142),.017,sides=7)
    B(MT,"9f9b92",(3.618,.854,z-.111),(.125,.031,.282))
    # Slotted towel basket with rolled cloths, and two light green pitchers.
    B(CL,"bebfb3",(x-.109,1.529,z-.171),(.291,.096,.257))
    for i in range(7):
        B(MT,"959488",(x-.225+i*.038,1.53,z-.302),(.018,.054,.009))
    for i in range(3):
        E(CL,"e0ddd1",(x-.191+i*.088,1.589,z-.17),.042,.037,.113,seg=8,rings=5)
    for dx in (-.118,.126):
        xx=x+dx
        cyl(CL,"9daf60",xx,1.489,z+.108,.094,.227,.088,12)
        cyl(CL,"ebe3c8",xx,1.715,z+.108,.092,.029,n=12)
        B(CL,"a1ab62",(xx,1.599,z-.021),(.031,.179,.029))
        for sy in (1.529,1.673):
            B(CL,"acb570",(xx,sy,z+.008),(.032,.03,.072))
    T(MT,"b6b1a6",(4.351,1.825,.708),(4.022,1.825,.708),.009,sides=6)
    for i in range(8):
        B(CL,M.tint("e7ded6",.09),(4.061+i*.033,1.736,.708+.013*(-1)**i),
          (.036,.185,.03),bot_ao=.86)


def kitchen():
    cooking_hood()
    pantry()
    prep_bench()
    silver_dispenser()


def build_canteen():
    """HOLLOW Walk-In Marin Canteen (X = -4.60..+4.60, Z = -4.60..+1.84, floor y = 0.04, ceiling y = 3.50)."""
    z_back = -4.60
    z_front = 1.84
    z_mid = (z_back + z_front) * 0.5  # -1.38
    depth = z_front - z_back          # 6.44m

    # 1. Exterior Concrete Apron, Drainage Gutter & Interior Matte-Grey Concrete Floor (walkable y=0.04!)
    M.box(S, "aba598", (0.2, 0.008, 3.65), (12.8, 0.020, 4.0))
    M.box(S, "999488", (6.62, 0.045, 1.85), (0.16, 0.09, 7.65))
    M.box(S, "999488", (-6.22, 0.045, 1.85), (0.16, 0.09, 7.65))
    M.box(S, "8d887d", (0.2, 0.010, 5.48), (12.8, 0.024, 0.36))
    for gx in (-3.6, -0.4, 3.2):
        M.box(MT, "464c52", (gx, 0.016, 5.48), (0.95, 0.014, 0.30))
        for k in range(7):
            M.box(MT, "2b2f33", (gx - 0.38 + k * 0.126, 0.024, 5.48), (0.022, 0.006, 0.26))
    # Interior concrete floor slab extending flush to door threshold (ZERO trip lip!)
    M.box("MarinFloor", FLOOR_CONC, (0.0, 0.02, z_mid), (9.24, 0.042, depth + 0.08), hit=True)

    shell()

    # Front lean-to hisashi awning + Main Kawara Gable Roof spanning full 6.44m depth!
    M.fluted_sloped_sheet(MT, (-4.82, 2.86, 1.83), (4.82, 2.86, 1.83), (-4.82, 2.48, 2.98), (4.82, 2.48, 2.98), col="596674", pitch=0.10, amp=0.012)
    M.face(W, shade(WOOD_DARK, 0.80), [(-4.80, 2.44, 2.96), (4.80, 2.44, 2.96), (4.80, 2.81, 1.84), (-4.80, 2.81, 1.84)])
    for i in range(25):
        xx = -4.72 + i * (9.44 / 24.0)
        M.beam(W, M.tint(TIMBER, 0.08), (xx, 2.79, 1.84), (xx, 2.42, 2.94), 0.044, 0.056)
    M.box(W, TIMBER, (0.0, 2.45, 2.97), (9.68, 0.095, 0.085))
    M.tube(MT, METAL_GREY, (-4.84, 2.41, 3.03), (4.84, 2.41, 3.03), 0.036, sides=8)
    for sx in (-4.68, 4.68):
        M.beam(MT, METAL_GREY, (sx, 2.41, 3.00), (sx, 2.18, 1.94), 0.036)
        M.tube(MT, METAL_GREY, (sx, 2.18, 1.94), (sx, 0.05, 1.94), 0.028, sides=7)
    for end_x, sgn in ((-4.6, -1), (4.6, 1)):
        pts = [(end_x, 3.65, z_back), (end_x, 3.65, z_front), (end_x, 3.65 + 2.05, z_mid)]
        M.face(PL, PLASTER, pts if sgn > 0 else pts[::-1])
    M.kawara_roof_stier(
        R, W, 0.0, 3.65, z_mid,
        span_along_ridge=9.36, span_across=depth + 0.10, rise=2.08, ridge_axis="x",
        tile_color=TILE_BLUEGREY, ridge_color=TILE_RIDGE, eave_wood=TIMBER,
        pitch_overhang=0.54, gable_overhang=0.42, tile_pitch=0.22, rafter_pitch=0.44,
    )


    lights_and_fans()
    dining()
    wall_prints()
    counter()
    kitchen()

    # 4. EXTERIOR PROPS (Noren, Mailbox, A-Frame Chalkboard, Potted Plants, Super Cub!)
    # =========================================================================
    noren_calligraphy()
    M.box(CL, MAILBOX_RED, (-2.68, 1.48, 1.97), (0.36, 0.26, 0.14))
    M.box(CL, shade(MAILBOX_RED, 0.80), (-2.68, 1.59, 2.02), (0.39, 0.045, 0.11))
    M.box(MT, IRON_DARK, (-2.68, 1.54, 2.042), (0.24, 0.025, 0.01))
    M.tube(S, "c4c0b4", (-2.92, 0.02, 2.22), (-2.92, 0.42, 2.22), 0.14, sides=10, r2=0.19, hit=True)
    M.tube(S, "b06642", (-2.48, 0.02, 2.24), (-2.48, 0.25, 2.24), 0.10, sides=10, r2=0.13)
    ax, az, ayaw = -3.65, 2.48, 0.28
    M.box(W, WOOD_DARK, (ax, 0.48, az), (0.58, 0.92, 0.06), yaw=ayaw, hit=True)
    M.box(CL, "282c2f", (ax, 0.52, az), (0.48, 0.64, 0.074), yaw=ayaw)
    M.box(W, WOOD_DARK, (ax - 0.10, 0.46, az - 0.34), (0.54, 0.88, 0.05), yaw=ayaw)
    M.box(W, "8a6242", (-4.38, 0.46, 2.48), (0.70, 0.72, 0.70), hit=True)
    M.tube(W, "593f2e", (-4.38, 0.78, 2.48), (-4.38, 1.25, 2.48), 0.055, sides=7, r2=0.035)
    build_super_cub_scooter(3.25, 2.80, yaw=-0.16)


def main():
    build_canteen()
    out = Path(__file__).resolve().parents[1] / "assets/village/MarinCanteen.glb"
    M.export(out)


if __name__ == "__main__":
    main()
