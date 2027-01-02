# Builds every tribe, its cities, and the terrain. Run one target at a time:
#   blender -b --factory-startup -P build_assets.py -- <output dir> <kacha|hemman|saharin|hedprai|takhon|phidip|rachan|jamlaeng|yantra|phran|env> [units|city|houses]
# Without the last word it exports GLB files; with it, it only renders a review sheet.
# Units face -Y in Blender, which is +Z in the exported GLB.
import bpy, bmesh, math, os, sys
from mathutils import Matrix, Vector

OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(os.path.join(OUT, "models"), exist_ok=True)
os.makedirs(os.path.join(OUT, "renders"), exist_ok=True)


def hexc(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


TEAM, TEAM_D = hexc("C81E3A"), hexc("8E1230")
GOLD, GOLD_D = hexc("FFC22E"), hexc("D98A12")
SKIN, HAIR = hexc("C9813F"), hexc("231A1E")
WHITE, BLACK, CREAM = hexc("FFFFFF"), hexc("111114"), hexc("F6E7C6")
WOOD, WOOD_D = hexc("8A5128"), hexc("5C3218")
STEEL, STEEL_D = hexc("A9B6C4"), hexc("5F6C7A")
ELE, ELE_D, ELE_P = hexc("8C93A3"), hexc("6A7080"), hexc("E3A0A0")
STRAW, STRAW_D = hexc("E8C878"), hexc("C49A4A")
JADE, JADE_D = hexc("2FA56B"), hexc("1C7450")

MAT = bpy.data.materials.new("TribeVertexColor")
MAT.use_nodes = True
_nt = MAT.node_tree
_b = next(n for n in _nt.nodes if n.type == "BSDF_PRINCIPLED")
_b.inputs["Roughness"].default_value = .9
_b.inputs["Specular IOR Level"].default_value = .1
_a = _nt.nodes.new("ShaderNodeVertexColor")
_a.layer_name = "Color"
_nt.links.new(_a.outputs["Color"], _b.inputs["Base Color"])


STYLE = {}   # per-tribe overrides, see TRIBES


class Part:
    """One rigid, separately animatable piece. Pivot is in unit space."""

    def __init__(self, name, pivot=(0, 0, 0)):
        self.name, self.pivot = name, Vector(pivot)
        self.v, self.f, self.c = [], [], []

    def add(self, verts, faces, cols, M=None):
        o = len(self.v)
        self.v += [(M @ Vector(p)) if M else Vector(p) for p in verts]
        self.f += [[i + o for i in f] for f in faces]
        self.c += cols


def loft(P, rings, col, n=4, M=None, caps=(None, None)):
    """rings: (z, width, depth, x, y). col: one colour or one per segment."""
    cols = col if isinstance(col, list) else [col] * (len(rings) - 1)
    vs, fs, cs = [], [], []
    for z, w, d, x, y in rings:
        for i in range(n):
            if n == 4:
                sx, sy = [(-1, -1), (1, -1), (1, 1), (-1, 1)][i]
                vs.append((x + sx * w / 2, y + sy * d / 2, z))
            else:
                a = 2 * math.pi * (i + .5) / n
                k = 1 / math.cos(math.pi / n)
                vs.append((x + math.cos(a) * w / 2 * k, y + math.sin(a) * d / 2 * k, z))
    for r in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            fs.append([r * n + i, r * n + j, r * n + n + j, r * n + n + i])
            cs.append(cols[r])
    fs.append(list(range(n))[::-1]); cs.append(caps[0] or cols[0])
    fs.append([(len(rings) - 1) * n + i for i in range(n)]); cs.append(caps[1] or cols[-1])
    P.add(vs, fs, cs, M)


def box(P, c, s, col, M=None):
    x, y, z = c
    loft(P, [(z - s[2] / 2, s[0], s[1], x, y), (z + s[2] / 2, s[0], s[1], x, y)], col, M=M)


def seg(P, a, b, w0, w1, col, n=6, M=None):
    a, b = Vector(a), Vector(b)
    R = Matrix.Translation(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
    loft(P, [(0, w0, w0, 0, 0), ((b - a).length, w1, w1, 0, 0)], col, n, (M @ R) if M else R)


def chain(P, pts, ws, col, n=6, M=None):
    for i in range(len(pts) - 1):
        seg(P, pts[i], pts[i + 1], ws[i], ws[i + 1], col, n, M)


def plate(P, pts, y0, y1, col, M=None, edge=None):
    """Polygon in XZ, extruded along Y."""
    n = len(pts)
    vs = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    fs = [list(range(n)), list(range(n, 2 * n))[::-1]]
    fs += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    P.add(vs, fs, [col, col] + [edge or col] * n, M)


def T(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    r = math.radians
    return (Matrix.Translation((x, y, z)) @ Matrix.Rotation(r(rz), 4, "Z") @
            Matrix.Rotation(r(ry), 4, "Y") @ Matrix.Rotation(r(rx), 4, "X") @ Matrix.Scale(s, 4))


def mirror_pts(pts, s):
    return [(x * s, z) for x, z in pts]


# ---------------------------------------------------------------- humanoid
HZ = .84   # underside of the head


def eyes(P, y, z, skin_brow=None, dx=.125, iris=None):
    skin_brow, iris = skin_brow or HAIR, iris or BLACK
    for s in (-1, 1):
        box(P, (s * dx, y, z), (.125, .03, .165), WHITE)
        box(P, (s * (dx - .025), y - .014, z - .012), (.07, .03, .12), iris)
        plate(P, mirror_pts([(.045, z + .095), (.2, z + .125), (.2, z + .16), (.045, z + .125)], s),
              y - .02, y + .01, skin_brow)


def body(P, armour=False):
    if "body" in STYLE:
        return STYLE["body"](P, armour)
    # flared tunic, gold hem and a sash crossing the chest
    loft(P, [(.17, .6, .48, 0, 0), (.24, .585, .468, 0, 0)], GOLD)
    loft(P, [(.24, .57, .455, 0, 0), (.5, .47, .385, 0, 0), (.86, .36, .3, 0, 0)], [TEAM, TEAM])
    loft(P, [(.45, .505, .42, 0, 0), (.53, .475, .395, 0, 0)], GOLD)
    plate(P, [(-.075, .25), (.075, .25), (.055, .47), (-.055, .47)], -.245, -.19, CREAM)
    if armour:
        loft(P, [(.68, .56, .4, 0, 0), (.8, .5, .37, 0, 0), (.86, .34, .3, 0, 0)], [GOLD, GOLD_D], 8)
    else:
        plate(P, [(-.2, .78), (-.12, .85), (.2, .6), (.2, .53)], -.215, -.15, GOLD)


def head(P):
    if "face" in STYLE:
        return STYLE["face"](P)
    loft(P, [(HZ, .44, .42, 0, 0), (HZ + .1, .5, .47, 0, 0), (HZ + .44, .52, .49, 0, 0)], SKIN)
    for s in (-1, 1):
        box(P, (s * .27, .02, HZ + .2), (.05, .11, .14), SKIN)
        box(P, (s * .275, .0, HZ + .1), (.05, .06, .06), GOLD)
    eyes(P, -.247, HZ + .175)


def flares(P, z=HZ + .3):
    col = GOLD
    for s in (-1, 1):
        plate(P, mirror_pts([(.27, z - .1), (.36, z), (.41, z + .22), (.31, z + .13), (.26, z + .1)], s),
              -.07, -.01, col, edge=GOLD_D)


def headwear(P, kind):
    if "head" in STYLE:
        return STYLE["head"](P, kind)
    t = HZ + .44
    if kind == "topknot":
        loft(P, [(t - .06, .545, .515, 0, 0), (t + .05, .47, .44, 0, .01), (t + .1, .26, .26, 0, .03)], HAIR)
        loft(P, [(t - .09, .565, .535, 0, 0), (t - .0, .565, .535, 0, 0)], TEAM)
        plate(P, [(-.07, t - .1), (0, t - .13), (.07, t - .1), (0, t + .1)], -.3, -.25, GOLD)
        loft(P, [(t + .08, .13, .13, 0, .04), (t + .12, .13, .13, 0, .04)], GOLD, 6)
        loft(P, [(t + .12, .15, .15, 0, .04), (t + .21, .24, .24, 0, .04), (t + .32, .1, .1, 0, .04)], HAIR, 6)
        for a in (-35, -5):   # headband tails
            box(P, (0, 0, -.12), (.07, .025, .24), TEAM_D, T(.1, .29, t - .06, rx=24, ry=a))
    elif kind == "ngob":      # farmer's palm-leaf hat
        loft(P, [(t - .08, .54, .51, 0, 0), (t + .02, .5, .47, 0, 0)], HAIR)
        loft(P, [(t - .02, 1.0, 1.0, 0, 0), (t + .02, .98, .98, 0, 0), (t + .2, .5, .5, 0, 0),
                 (t + .3, .22, .22, 0, 0)], [STRAW_D, STRAW, STRAW], 8, caps=(STRAW_D, STRAW))
        loft(P, [(t + .11, .765, .765, 0, 0), (t + .16, .635, .635, 0, 0)], TEAM, 8)
        loft(P, [(t + .29, .16, .16, 0, 0), (t + .4, .03, .03, 0, 0)], GOLD, 6)
    elif kind == "helm":      # low rounded guard helmet
        loft(P, [(t - .1, .58, .55, 0, 0), (t - .01, .58, .55, 0, 0)], GOLD)
        loft(P, [(t - .01, .54, .51, 0, 0), (t + .13, .48, .45, 0, 0), (t + .22, .24, .22, 0, 0)], [TEAM, TEAM])
        loft(P, [(t + .2, .16, .16, 0, 0), (t + .26, .19, .19, 0, 0), (t + .36, .02, .02, 0, 0)], GOLD, 6)
        loft(P, [(HZ + .04, .54, .1, 0, .23), (t - .1, .57, .12, 0, .225)], TEAM_D)
        plate(P, [(-.09, t - .1), (0, t - .14), (.09, t - .1), (0, t + .13)], -.32, -.26, GOLD)
    elif kind == "spire":     # tiered crown helmet
        loft(P, [(t - .1, .59, .56, 0, 0), (t - .0, .6, .57, 0, 0)], GOLD)
        loft(P, [(t, .52, .5, 0, 0), (t + .1, .46, .44, 0, 0)], TEAM)
        loft(P, [(t + .1, .5, .48, 0, 0), (t + .15, .42, .4, 0, 0)], GOLD)
        loft(P, [(t + .15, .34, .33, 0, 0), (t + .24, .29, .28, 0, 0)], TEAM)
        loft(P, [(t + .24, .33, .32, 0, 0), (t + .29, .24, .23, 0, 0)], GOLD)
        loft(P, [(t + .29, .17, .17, 0, 0), (t + .4, .11, .11, 0, 0), (t + .66, .012, .012, 0, 0)], [GOLD_D, GOLD], 6)
        plate(P, [(-.1, t - .1), (0, t - .15), (.1, t - .1), (0, t + .15)], -.335, -.27, GOLD_D)
        flares(P)


def hand(name, x, y, z):
    P = Part(name, (x, y, z))
    box(P, (x, y, z), (.15, .15, .15), SKIN)
    loft(P, [(z + .07, .175, .175, x, y), (z + .115, .175, .175, x, y)], GOLD)
    return P


def foot(name, x, y=-.03):
    if "foot" in STYLE:
        return STYLE["foot"](name, x, y)
    P = Part(name, (x, 0, .1))
    loft(P, [(0, .21, .3, x, y), (.07, .21, .3, x, y), (.15, .17, .2, x, y + .04)], [SKIN, SKIN])
    loft(P, [(.13, .19, .22, x, y + .04), (.17, .19, .22, x, y + .04)], GOLD)
    return P


def sword(P, M, s=1.0):
    loft(P, [(-.2 * s, .05, .05, 0, 0), (.08 * s, .055, .055, 0, 0)], TEAM_D, 6, M)
    loft(P, [(-.25 * s, .09, .09, 0, 0), (-.19 * s, .07, .07, 0, 0)], GOLD, 6, M)
    loft(P, [(.08 * s, .17, .12, 0, 0), (.12 * s, .17, .12, 0, 0)], GOLD, 6, M)
    pts = [(-.055, .12), (.06, .12), (.1, .45), (.16, .72), (.2, .95), (.03, .8), (-.03, .5)]
    plate(P, [(x * s, z * s) for x, z in pts], -.032, .032, STEEL, M, STEEL_D)


def spear(P, M, l0=-.55, l1=.75, blade="leaf"):
    loft(P, [(l0, .05, .05, 0, 0), (l1, .05, .05, 0, 0)], WOOD, 6, M)
    loft(P, [(l1 - .06, .1, .1, 0, 0), (l1 + .02, .08, .08, 0, 0)], GOLD, 6, M)
    loft(P, [(l1 - .15, .15, .15, 0, 0), (l1 - .06, .05, .05, 0, 0)], TEAM, 6, M)
    if blade == "leaf":
        loft(P, [(l1 + .02, .05, .03, 0, 0), (l1 + .12, .16, .05, 0, 0), (l1 + .38, .008, .008, 0, 0)], STEEL, 4, M)
    else:   # curved glaive
        plate(P, [(-.04, l1), (.05, l1), (.09, l1 + .2), (.2, l1 + .46), (.02, l1 + .36), (-.09, l1 + .14)],
              -.032, .032, STEEL, M, STEEL_D)


def base_parts(headkind, armour=False, feet=True):
    B, H = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ))
    body(B, armour); head(H); headwear(H, headkind)
    return [B, H] + ([foot("FootL", .16), foot("FootR", -.16)] if feet else [])


# ---------------------------------------------------------------- units
def warrior():
    ps = base_parts("topknot")
    R, L = hand("HandR", -.4, -.16, .5), hand("HandL", .39, -.1, .46)
    STYLE.get("warrior", spear)(R, T(-.4, -.16, .5, rx=8, ry=-6))
    return ps + [R, L]


def archer():
    ps = base_parts("ngob")
    L, R = hand("HandL", .37, -.36, .56), hand("HandR", -.3, -.26, .56)
    M = T(.37, -.36, .56, rz=-78)
    bow = [(-.13, 0, .52), (.0, 0, .46), (.075, 0, .22), (.04, 0, 0), (.075, 0, -.22), (0, 0, -.46), (-.13, 0, -.52)]
    chain(L, bow, [.03, .05, .065, .07, .065, .05, .03], WOOD, 6, M)
    for z in (-.09, .09):
        loft(L, [(z - .03, .09, .09, .045, 0), (z + .03, .09, .09, .045, 0)], GOLD, 6, M)
    seg(L, (-.13, 0, .52), (-.13, 0, -.52), .012, .012, CREAM, 4, M)
    B = ps[0]
    Q = T(-.1, .25, .62, ry=-22)
    loft(B, [(-.25, .15, .13, 0, 0), (.16, .19, .16, 0, 0)], WOOD, 6, Q)
    loft(B, [(.12, .21, .18, 0, 0), (.18, .21, .18, 0, 0)], GOLD, 6, Q)
    for x, h in ((-.05, .3), (.01, .36), (.06, .29)):
        loft(B, [(.1, .02, .02, x, 0), (h, .02, .02, x, 0)], WOOD_D, 4, Q)
        plate(B, [(x - .035, h - .06), (x + .035, h - .06), (x + .035, h + .06), (x, h + .1), (x - .035, h + .06)],
              -.01, .01, CREAM, Q)
    seg(R, (-.3, -.26, .56), (-.3, -.62, .56), .02, .02, WOOD_D, 4)
    seg(R, (-.3, -.6, .56), (-.3, -.71, .56), .06, .005, STEEL, 4)
    return ps + [L, R]


def defender():
    ps = base_parts("helm", True)
    L, R = hand("HandL", .2, -.36, .5), hand("HandR", -.43, -.1, .5)
    M = T(.17, -.47, .5, rz=10)
    out = [(-.25, -.44), (.25, -.44), (.3, .0), (.27, .4), (0, .56), (-.27, .4), (-.3, .0)]
    plate(L, out, -.03, .035, GOLD, M, GOLD_D)
    plate(L, [(x * .84, z * .87) for x, z in out], -.055, -.02, TEAM, M, TEAM_D)
    plate(L, [(0, -.3), (.13, .02), (0, .36), (-.13, .02)], -.085, -.05, GOLD, M, GOLD_D)
    plate(L, [(0, -.12), (.06, .02), (0, .17), (-.06, .02)], -.11, -.08, CREAM, M)
    spear(R, T(-.43, -.1, .5, rx=4), -.48, .8)
    return ps + [L, R]


def swordsman():
    ps = base_parts("spire", True)
    R, L = hand("HandR", -.43, -.2, .5), hand("HandL", .43, -.2, .5)
    sw = STYLE.get("sword", sword)
    sw(R, T(-.43, -.2, .5, rx=22, ry=-24, rz=0) @ Matrix.Scale(-1, 4, (1, 0, 0)))
    sw(L, T(.43, -.2, .5, rx=22, ry=24))
    return ps + [R, L]


ALONG = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # local z -> -Y, local y -> +Z


def elephant(war=False):
    B, H = Part("MountBody", (0, 0, .5)), Part("MountHead", (0, -.42, 1.0))
    TR = Part("Trunk", (0, -.92, .92))
    loft(B, [(-.62, .34, .34, 0, .8), (-.46, .64, .62, 0, .8), (-.05, .76, .7, 0, .77), (.3, .7, .7, 0, .83),
             (.5, .44, .5, 0, .94)], ELE, 8, ALONG)
    chain(B, [(0, .58, .92), (0, .7, .7), (0, .68, .5)], [.09, .05, .035], ELE_D, 5)
    box(B, (0, .68, .46), (.05, .05, .09), HAIR)
    legs = []
    for nm, x, y in (("LegFL", .22, -.28), ("LegFR", -.22, -.28), ("LegBL", .22, .38), ("LegBR", -.22, .38)):
        P = Part(nm, (x, y, .6))
        loft(P, [(0, .27, .29, x, y), (.1, .26, .28, x, y), (.32, .22, .24, x, y), (.68, .3, .34, x, y)], ELE, 6)
        for dx in (-.075, 0, .075):
            box(P, (x + dx, y - .145 + abs(dx) * .25, .045), (.055, .04, .075), CREAM)
        if war:
            loft(P, [(.17, .3, .32, x, y), (.25, .29, .31, x, y)], GOLD, 6)
        legs.append(P)
    # skull with the twin forehead domes, cheeks, jaw
    loft(H, [(.38, .4, .44, 0, .98), (.56, .56, .6, 0, 1.05), (.78, .52, .56, 0, 1.03), (.96, .3, .36, 0, .95)],
         ELE, 8, ALONG)
    for s in (-1, 1):
        loft(H, [(1.22, .28, .3, s * .12, -.63), (1.33, .24, .26, s * .115, -.63), (1.4, .1, .12, s * .1, -.62)], ELE, 6)
    loft(H, [(.66, .16, .2, 0, -.74), (.82, .28, .3, 0, -.7)], ELE_D)
    for s in (-1, 1):
        # ear: big fan with a pink inner face
        ear = [(0, .22), (.17, .3), (.38, .21), (.45, -.02), (.36, -.28), (.2, -.43), (.1, -.24), (0, -.14)]
        M = T(s * .25, -.5, 1.05, rz=s * 24)
        plate(H, mirror_pts(ear, s), -.02, .03, ELE, M, ELE_D)
        plate(H, mirror_pts([(x * .74 + .05, z * .74) for x, z in ear], s), -.035, -.01, ELE_P, M)
        # eyes sit on the cheek planes and are visible from the front
        E = T(s * .268, -.74, 1.07, rz=s * 8)
        box(H, (0, 0, 0), (.03, .13, .13), WHITE, E)
        box(H, (s * .012, -.025, -.008), (.03, .075, .095), BLACK, E)
        box(H, (s * .012, 0, .085), (.05, .16, .035), ELE_D, E)
        tw = GOLD if war else CREAM
        chain(H, [(s * .17, -.86, .84), (s * .215, -1.06, .7), (s * .22, -1.26, .69), (s * .19, -1.42, .8)],
              [.11, .1, .07, .012], CREAM, 6)
        seg(H, (s * .165, -.84, .855), (s * .195, -.97, .765), .14, .13, tw if war else ELE_D, 6)
    chain(TR, [(0, -.86, .98), (0, -1.03, .76), (0, -1.09, .5), (0, -1.06, .27), (0, -1.16, .13), (0, -1.28, .15)],
          [.3, .23, .185, .15, .12, .1], ELE, 6)
    for y, z in ((-1.105, .7), (-1.16, .58), (-1.165, .46)):
        box(TR, (0, y + .015, z), (.13, .03, .025), ELE_D)

    # caparison
    def drape(y0, y1, off, low, col, edge=None):
        o = [(-.38 - off, low), (-.38 - off, .925 + off * .4), (-.157 - off * .4, 1.12 + off), (.157 + off * .4, 1.12 + off),
             (.38 + off, .925 + off * .4), (.38 + off, low)]
        i = [(.34, low), (.34, .9), (.14, 1.05), (-.14, 1.05), (-.34, .9), (-.34, low)]
        plate(B, o + i, y0, y1, col, edge=edge)
    drape(-.3, .34, .02, .46, GOLD)
    drape(-.26, .3, .04, .52, TEAM)
    for s in (-1, 1):
        D = T(s * .425, .02, .73, rz=90)
        plate(B, [(0, -.13), (.13, 0), (0, .13), (-.13, 0)], -.012, .012, GOLD, D)
        for y in (-.22, -.06, .1, .26):
            loft(B, [(.39, .02, .02, s * .4, y), (.47, .07, .07, s * .4, y)], TEAM_D, 5)
    # forehead ornament
    F = T(0, -.975, 1.175, rx=-32)
    big = 1.25 if war else 1
    plate(H, [(0, -.24 * big), (.12 * big, .02), (.07 * big, .13), (-.07 * big, .13), (-.12 * big, .02)], .0, .13, GOLD, F, GOLD_D)
    plate(H, [(0, -.12), (.055, .02), (0, .1), (-.055, .02)], -.025, .03, TEAM, F)
    if war:
        loft(H, [(1.36, .34, .22, 0, -.63), (1.44, .3, .2, 0, -.63), (1.46, .16, .14, 0, -.63), (1.66, .01, .01, 0, -.63)],
             [GOLD, GOLD, GOLD], 6)
        loft(B, [(.3, .725, .725, 0, .83), (.36, .68, .7, 0, .85)], GOLD, 8, ALONG)   # chest strap
        loft(B, [(1.12, .46, .5, 0, .02), (1.24, .56, .6, 0, .02)], [TEAM_D])       # howdah
        loft(B, [(1.24, .6, .64, 0, .02), (1.29, .6, .64, 0, .02)], GOLD)
        for s in (-1, 1):
            Y = T(s * .24, .34, 1.27)
            loft(B, [(0, .04, .04, 0, 0), (.95, .035, .035, 0, 0)], WOOD, 5, Y)
            plate(B, mirror_pts([(0, .55), (.3, .66), (.16, .74), (.3, .86), (0, .93)], s), -.012, .012, TEAM, Y)
            loft(B, [(.95, .07, .07, 0, 0), (1.07, .01, .01, 0, 0)], GOLD, 5, Y)
    return [B, H, TR] + legs


def lift(parts, dz, dy=0):
    M = Matrix.Translation((0, dy, dz))
    for p in parts:
        p.v = [M @ v for v in p.v]
        p.pivot = M @ p.pivot
    return parts


def rider():
    ps = base_parts("topknot", feet=False)
    R, L = hand("HandR", -.4, -.16, .52), hand("HandL", .34, -.27, .42)
    spear(R, T(-.4, -.16, .52, rx=16, ry=-8), -.4, .62)
    ps = lift(ps + [R, L], STYLE.get("seat", .96), .02)
    for s, n in ((1, "FootL"), (-1, "FootR")):
        f = foot(n, 0); ps += [f]
        M = T(s * STYLE.get("footx", .5), -.06, STYLE.get("footz", .72))
        f.v = [M @ v for v in f.v]; f.pivot = M @ f.pivot
    return STYLE.get("mount", elephant)() + ps


def knight():
    ps = base_parts("spire", True, feet=False)
    R, L = hand("HandR", -.44, -.2, .55), hand("HandL", .34, -.27, .42)
    spear(R, T(-.44, -.2, .55, rx=24, ry=-14), -.55, .72, "glaive")
    return STYLE.get("mount", elephant)(True) + lift(ps + [R, L], STYLE.get("seat", .96) + (0 if STYLE else .12), .02)


def naga_prow(F):
    for s in (-1, 1):
        chain(F, [(s * .3, -.55, .32), (s * .3, -.76, .46), (s * .3, -.74, .68), (s * .3, -.84, .82)], [.15, .15, .12, .12], GOLD, 6)
        seg(F, (s * .3, -.8, .8), (s * .3, -1.0, .78), .15, .06, GOLD, 6)
        plate(F, [(-.0, .84), (.09, .9), (.06, 1.12), (-.03, .95)], -.02, .02, TEAM, T(s * .3, -.8, 0, rz=90))
        for e in (-1, 1):
            box(F, (s * .3 + e * .062, -.85, .835), (.02, .05, .05), BLACK)


def catapult():
    F, A = Part("Frame", (0, 0, .3)), Part("Arm", (0, .12, .62))
    for s in (-1, 1):
        loft(F, [(.26, .12, 1.15, s * .3, 0), (.38, .12, 1.15, s * .3, 0)], WOOD)
        for y in (-.36, .36):
            W = T(s * .43, y, .23, ry=90)
            loft(F, [(-.05, .46, .46, 0, 0), (.05, .46, .46, 0, 0)], WOOD_D, 10, W, (WOOD, WOOD))
            loft(F, [(-.075, .16, .16, 0, 0), (.075, .16, .16, 0, 0)], GOLD, 8, W)
        seg(F, (s * .3, -.2, .36), (s * .3, .1, .98), .1, .09, WOOD, 4)
        seg(F, (s * .3, .42, .36), (s * .3, .1, .98), .1, .09, WOOD, 4)
        box(F, (s * .3, .1, .98), (.14, .14, .1), GOLD)
    STYLE.get("prow", naga_prow)(F)
    box(F, (0, -.45, .32), (.6, .1, .1), WOOD); box(F, (0, .45, .32), (.6, .1, .1), WOOD)
    box(F, (0, .1, .98), (.6, .09, .09), WOOD_D)
    seg(F, (-.36, .12, .62), (.36, .12, .62), .13, .13, TEAM, 8)
    seg(A, (0, .02, .56), (0, .66, 1.28), .1, .085, WOOD, 4)
    M = T(0, .7, 1.33, rx=-42)
    loft(A, [(-.05, .2, .2, 0, 0), (.06, .36, .36, 0, 0)], GOLD_D, 8, M)
    loft(A, [(.02, .2, .2, 0, 0), (.12, .32, .32, 0, 0), (.24, .3, .3, 0, 0), (.32, .14, .14, 0, 0)], STEEL_D, 7, M)
    return [F, A]


def giant():
    """Temple-guardian ogre: jade face, tusks, tiered crown, club."""
    B, H = Part("Body", (0, 0, .3)), Part("Head", (0, -.03, 1.36))
    loft(B, [(.26, 1.0, .74, 0, 0), (.36, .98, .72, 0, 0)], GOLD)
    loft(B, [(.36, .95, .7, 0, 0), (.72, .8, .6, 0, 0)], TEAM)
    loft(B, [(.7, .86, .66, 0, 0), (.83, .84, .64, 0, 0)], GOLD)
    loft(B, [(.83, .8, .6, 0, 0), (1.2, 1.08, .7, 0, 0), (1.42, .62, .5, 0, 0)], [TEAM, TEAM_D])
    plate(B, [(-.15, .28), (.15, .28), (.11, .74), (-.11, .74)], -.4, -.3, CREAM)
    plate(B, [(0, .22), (.09, .36), (0, .5), (-.09, .36)], -.42, -.38, GOLD)
    plate(B, [(-.3, 1.3), (.3, 1.3), (.2, 1.08), (0, .92), (-.2, 1.08)], -.385, -.27, GOLD, None, GOLD_D)
    plate(B, [(-.08, 1.15), (0, 1.25), (.08, 1.15), (0, 1.03)], -.41, -.37, TEAM)
    for s in (-1, 1):
        loft(B, [(1.12, .42, .56, s * .55, 0), (1.26, .4, .54, s * .57, 0), (1.36, .22, .34, s * .5, 0)], GOLD)
        plate(B, mirror_pts([(.52, 1.3), (.78, 1.24), (.92, 1.5), (.7, 1.42)], s), -.05, .05, GOLD_D)
    loft(H, [(1.36, .62, .56, 0, -.03), (1.5, .72, .64, 0, -.03), (1.98, .74, .66, 0, -.03)], JADE)
    for s in (-1, 1):
        plate(H, mirror_pts([(.36, 1.62), (.5, 1.72), (.52, 1.9), (.36, 1.84)], s), -.06, .02, JADE_D)
        box(H, (s * .17, -.365, 1.76), (.19, .04, .17), WHITE)
        box(H, (s * .14, -.385, 1.75), (.095, .04, .12), BLACK)
        plate(H, mirror_pts([(.03, 1.81), (.31, 1.9), (.33, 1.98), (.03, 1.88)], s), -.42, -.33, GOLD)
        loft(H, [(1.5, .1, .1, s * .19, -.37), (1.58, .085, .085, s * .2, -.39), (1.72, .01, .01, s * .235, -.4)], CREAM, 5)
    plate(H, [(-.09, 1.6), (.09, 1.6), (.045, 1.76), (-.045, 1.76)], -.42, -.33, JADE_D)
    box(H, (0, -.345, 1.5), (.46, .05, .075), TEAM_D)
    for x in (-.09, -.03, .03, .09):
        box(H, (x, -.365, 1.515), (.045, .03, .045), WHITE)
    z = 1.96
    loft(H, [(z, .84, .76, 0, -.03), (z + .11, .86, .78, 0, -.03)], GOLD)
    for i, (w, h) in enumerate(((.72, .13), (.54, .12), (.38, .11))):
        zz = z + .11 + i * .18
        loft(H, [(zz, w, w * .92, 0, -.03), (zz + h, w * .9, w * .83, 0, -.03)], TEAM)
        loft(H, [(zz + h, w * .97, w * .9, 0, -.03), (zz + .18, w * .8, w * .74, 0, -.03)], GOLD)
    loft(H, [(z + .65, .2, .2, 0, -.03), (z + .78, .14, .14, 0, -.03), (z + 1.08, .012, .012, 0, -.03)], [GOLD_D, GOLD], 6)
    plate(H, [(-.15, z), (0, z - .06), (.15, z), (0, z + .28)], -.49, -.4, GOLD_D)
    for s in (-1, 1):
        plate(H, mirror_pts([(.41, z - .1), (.54, z + .05), (.62, z + .38), (.46, z + .24), (.4, z + .1)], s),
              -.1, -.02, GOLD, edge=GOLD_D)
    parts = [B, H]
    for n, s in (("HandL", 1), ("HandR", -1)):
        P = Part(n, (s * .74, -.28, .8))
        box(P, (s * .74, -.28, .8), (.29, .29, .29), JADE)
        loft(P, [(.94, .34, .34, s * .74, -.28), (1.04, .34, .34, s * .74, -.28)], GOLD)
        parts.append(P)
    C = T(-.74, -.28, .8, rx=14, ry=-10)
    loft(parts[-1], [(-.42, .1, .1, 0, 0), (.3, .11, .11, 0, 0)], WOOD_D, 6, C)
    loft(parts[-1], [(-.5, .05, .05, 0, 0), (-.42, .17, .17, 0, 0), (-.36, .12, .12, 0, 0)], GOLD, 6, C)
    loft(parts[-1], [(.3, .2, .2, 0, 0), (.38, .24, .24, 0, 0), (.42, .24, .24, 0, 0), (.95, .36, .36, 0, 0), (1.02, .38, .38, 0, 0),
                     (1.08, .3, .3, 0, 0), (1.25, .03, .03, 0, 0)],
         [GOLD, GOLD, TEAM, GOLD, GOLD, GOLD_D], 8, C)
    loft(parts[-1], [(.62, .305, .305, 0, 0), (.7, .32, .32, 0, 0)], GOLD, 8, C)
    for n, s in (("FootL", 1), ("FootR", -1)):
        P = Part(n, (s * .28, 0, .2)); x = s * .28
        loft(P, [(0, .38, .52, x, -.06), (.13, .38, .52, x, -.06), (.24, .3, .36, x, .0)], [JADE, JADE])
        loft(P, [(.2, .34, .4, x, 0), (.28, .34, .4, x, 0)], GOLD)
        plate(P, [(-.07, .1), (.07, .1), (0, .26)], -.36, -.28, GOLD, T(x, 0, 0))
        parts.append(P)
    return parts


def build(name, fn):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    tris = 0
    for p in fn():
        me = bpy.data.meshes.new(name + "_" + p.name)
        me.from_pydata([v - p.pivot for v in p.v], [], p.f)
        at = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        for poly, c in zip(me.polygons, p.c):
            for li in poly.loop_indices:
                at.data[li].color = c
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        me.materials.append(MAT)
        me.calc_loop_triangles(); tris += len(me.loop_triangles)
        ob = bpy.data.objects.new(name + "_" + p.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent, ob.location = root, p.pivot
    print("UNIT", name, "tris", tris, "parts", len(root.children))
    return root


# ================================================================ shared bits
def setpal(**kw):
    globals().update(kw)


def drape(P, y0, y1, hw, top, low, col, edge=None):
    o = [(-hw, low), (-hw, top - .2), (-hw * .42, top), (hw * .42, top), (hw, top - .2), (hw, low)]
    i = [(hw - .05, low), (hw - .05, top - .22), (hw * .4, top - .05), (-hw * .4, top - .05), (-hw + .05, top - .22), (-hw + .05, low)]
    plate(P, o + i, y0, y1, col, edge=edge)


def legs4(x, yf, yb, top, w, col, toe=None, foot_w=None, band=None):
    out, fw = [], foot_w or w * 1.05
    for nm, sx, y in (("LegFL", 1, yf), ("LegFR", -1, yf), ("LegBL", 1, yb), ("LegBR", -1, yb)):
        P = Part(nm, (sx * x, y, top * .85))
        loft(P, [(0, fw, fw * 1.2, sx * x, y - .02), (.09, fw, fw * 1.15, sx * x, y - .02), (.2, w * .85, w * .9, sx * x, y),
                 (top, w * 1.15, w * 1.3, sx * x, y)], col, 6)
        if toe:
            for d in (-.3, 0, .3):
                box(P, (sx * x + d * fw, y - fw * .62, .035), (fw * .2, .05, .06), toe)
        if band:
            loft(P, [(.2, w * 1.12, w * 1.2, sx * x, y), (.28, w * 1.12, w * 1.2, sx * x, y)], band, 6)
        out.append(P)
    return out


def peye(P, x, y, z, s=.1, rz=0, iris=None, white=None):
    """Mount eye, looking forward."""
    M = T(x, y, z, rz=rz)
    box(P, (0, 0, 0), (s, .03, s * 1.15), white or WHITE, M)
    box(P, (-math.copysign(s * .16, x), -.013, -.008), (s * .58, .03, s * .8), iris or BLACK, M)


def crystal(P, x, y, z, w, h, col, rx=0, ry=0, n=5):
    loft(P, [(0, w * .7, w * .7, 0, 0), (h * .62, w, w, 0, 0), (h, .01, .01, 0, 0)], col, n, T(x, y, z, rx=rx, ry=ry))


def flame(P, x, y, z, w, h, col, col2=None, rx=0, ry=0):
    loft(P, [(0, w * .35, w * .35, 0, 0), (h * .3, w, w, 0, 0), (h, .01, .01, 0, 0)], [col, col2 or col], 5, T(x, y, z, rx=rx, ry=ry))


def fists(z, w, col, cuff, x=.76, y=-.26):
    out = []
    for n, s in (("HandL", 1), ("HandR", -1)):
        P = Part(n, (s * x, y, z))
        loft(P, [(z - w / 2, w * .85, w * .85, s * x, y), (z, w * 1.08, w * 1.08, s * x, y), (z + w / 2, w * .9, w * .9, s * x, y)], col)
        loft(P, [(z + w * .45, w * 1.15, w * 1.15, s * x, y), (z + w * .75, w * 1.15, w * 1.15, s * x, y)], cuff)
        out.append(P)
    return out


# ================================================================ snow tribe
FUR, FUR_D = hexc("EAF1F6"), hexc("B9CAD8")
ICE, ICE_D, ICE_L = hexc("7FD4F5"), hexc("3E9FD0"), hexc("D3F3FF")


def snow_body(P, armour):
    loft(P, [(.16, .63, .51, 0, 0), (.27, .61, .49, 0, 0)], FUR)
    loft(P, [(.27, .57, .455, 0, 0), (.5, .48, .395, 0, 0), (.86, .38, .32, 0, 0)], TEAM)
    loft(P, [(.46, .51, .43, 0, 0), (.53, .485, .405, 0, 0)], WOOD_D)
    box(P, (0, -.215, .495), (.1, .04, .1), GOLD)
    box(P, (0, -.21, .38), (.08, .06, .22), FUR)
    loft(P, [(.74, .58, .46, 0, 0), (.83, .6, .48, 0, 0), (.89, .4, .36, 0, 0)], [FUR, FUR_D], 8)
    if armour:
        for s in (-1, 1):
            crystal(P, s * .27, 0, .82, .13, .24, ICE, ry=s * 38)
        plate(P, [(-.13, .74), (.13, .74), (.09, .56), (-.09, .56)], -.25, -.17, STEEL)


def snow_head(P, kind):
    t = HZ + .44
    if kind == "topknot":        # fur hood, red beard
        loft(P, [(HZ + .02, .55, .3, 0, .13), (t - .02, .6, .33, 0, .12)], TEAM_D)
        loft(P, [(t - .06, .62, .58, 0, .01), (t + .06, .58, .54, 0, .02), (t + .2, .3, .28, 0, .06)], TEAM)
        loft(P, [(t - .1, .65, .14, 0, -.24), (t + .02, .65, .14, 0, -.24)], FUR)
        for s in (-1, 1):
            box(P, (s * .295, -.2, HZ + .2), (.09, .15, .32), FUR)
        loft(P, [(t + .17, .1, .1, 0, .06), (t + .25, .17, .17, 0, .07), (t + .33, .08, .08, 0, .07)], FUR, 6)
        plate(P, [(-.2, HZ + .07), (.2, HZ + .07), (.15, HZ - .07), (0, HZ - .16), (-.15, HZ - .07)], -.29, -.2, HAIR)
        box(P, (0, -.27, HZ + .075), (.26, .05, .05), HAIR)
    elif kind == "ngob":         # wolf pelt
        W, WD = hexc("8593A6"), hexc("5F6C80")
        loft(P, [(HZ - .02, .56, .26, 0, .16), (t - .04, .6, .3, 0, .13)], WD)
        loft(P, [(t - .06, .6, .62, 0, -.02), (t + .1, .52, .52, 0, .0), (t + .17, .36, .36, 0, .04)], W)
        loft(P, [(t - .05, .3, .2, 0, -.4), (t + .05, .24, .18, 0, -.38)], hexc("C9D3DE"))
        box(P, (0, -.5, t + .04), (.1, .04, .06), BLACK)
        for s in (-1, 1):
            plate(P, mirror_pts([(.1, t + .06), (.28, t + .06), (.24, t + .34)], s), -.04, .04, W, edge=WD)
            box(P, (s * .13, -.27, t + .06), (.08, .06, .03), hexc("FFD34E"))
            box(P, (s * .09, -.45, t - .07), (.03, .03, .06), WHITE)
        plate(P, [(-.17, HZ + .06), (.17, HZ + .06), (.1, HZ - .08), (-.1, HZ - .08)], -.28, -.2, HAIR)
    elif kind == "helm":         # steel cap with a fin
        loft(P, [(t - .12, .6, .57, 0, 0), (t - .0, .6, .57, 0, 0)], FUR)
        loft(P, [(t, .54, .51, 0, 0), (t + .16, .42, .4, 0, 0), (t + .22, .2, .2, 0, 0)], STEEL)
        plate(P, [(-.24, t + .02), (.3, t + .02), (.2, t + .24), (-.02, t + .34), (-.2, t + .2)], -.035, .035, TEAM, T(rz=90))
        box(P, (0, -.27, HZ + .24), (.07, .06, .22), STEEL_D)
        for s in (-1, 1):
            box(P, (s * .28, -.05, HZ + .2), (.06, .3, .26), STEEL_D)
        plate(P, [(-.2, HZ + .06), (.2, HZ + .06), (.1, HZ - .13), (-.1, HZ - .13)], -.29, -.2, HAIR)
    else:                        # ice crown
        loft(P, [(HZ + .04, .55, .2, 0, .2), (t - .06, .57, .22, 0, .18)], HAIR)
        loft(P, [(t - .1, .6, .57, 0, 0), (t + .0, .62, .59, 0, 0)], STEEL)
        loft(P, [(t - .02, .52, .5, 0, 0), (t + .06, .46, .44, 0, 0)], TEAM)
        for x, y, h in ((0, -.25, .42), (-.2, -.24, .26), (.2, -.24, .26), (-.27, .0, .32), (.27, 0, .32), (-.2, .24, .24), (.2, .24, .24), (0, .25, .34)):
            crystal(P, x, y, t - .02, .13, h, ICE if y > -.2 or x else ICE_L, rx=-y * 30, ry=x * 40)
        plate(P, [(-.21, HZ + .07), (.21, HZ + .07), (.13, HZ - .1), (0, HZ - .22), (-.13, HZ - .1)], -.29, -.2, HAIR)


def axe(P, M):
    loft(P, [(-.4, .055, .055, 0, 0), (.5, .055, .055, 0, 0)], WOOD, 6, M)
    loft(P, [(.27, .1, .1, 0, 0), (.47, .1, .1, 0, 0)], STEEL_D, 6, M)
    plate(P, [(-.03, .3), (-.2, .2), (-.32, .24), (-.35, .38), (-.31, .53), (-.2, .56), (-.03, .45)], -.035, .035, STEEL, M, STEEL_D)
    loft(P, [(.5, .08, .08, 0, 0), (.6, .01, .01, 0, 0)], STEEL, 5, M)


def ice_sword(P, M):
    loft(P, [(-.2, .055, .055, 0, 0), (.08, .055, .055, 0, 0)], WOOD_D, 6, M)
    loft(P, [(.07, .24, .1, 0, 0), (.13, .24, .1, 0, 0)], STEEL_D, 4, M)
    plate(P, [(-.07, .13), (.07, .13), (.085, .6), (0, .86), (-.085, .6)], -.035, .035, ICE, M, ICE_D)
    plate(P, [(-.02, .13), (.02, .13), (.02, .66), (-.02, .66)], -.05, .05, ICE_L, M)


def bear(war=False):
    W, WD = hexc("F2F5F7"), hexc("CBD7E0")
    B, H = Part("MountBody", (0, 0, .5)), Part("MountHead", (0, -.5, .82))
    loft(B, [(-.66, .36, .36, 0, .62), (-.45, .72, .66, 0, .67), (0, .76, .68, 0, .66), (.36, .74, .7, 0, .71), (.58, .48, .5, 0, .78)], W, 8, ALONG)
    box(B, (0, .68, .72), (.14, .1, .13), WD)
    loft(H, [(.48, .46, .46, 0, .84), (.66, .56, .54, 0, .9), (.86, .48, .46, 0, .89), (.92, .28, .27, 0, .82)], W, 8, ALONG)
    loft(H, [(.88, .29, .24, 0, .8), (1.13, .2, .17, 0, .78)], WD, 6, ALONG)
    box(H, (0, -1.13, .835), (.13, .06, .08), BLACK)
    box(H, (0, -1.09, .725), (.12, .06, .02), hexc("4B5563"))
    for s in (-1, 1):
        peye(H, s * .15, -.885, .97, .085, rz=s * 14)
        box(H, (s * .15, -.895, 1.035), (.12, .04, .025), WD, None)
        loft(H, [(1.06, .17, .1, s * .23, -.64), (1.2, .14, .08, s * .24, -.64), (1.24, .06, .05, s * .24, -.64)], W, 6)
        box(H, (s * .235, -.695, 1.14), (.075, .02, .08), hexc("E3A9B4"))
    drape(B, -.3, .32, .42, 1.05, .5, FUR)
    drape(B, -.25, .27, .44, 1.08, .56, TEAM)
    for s in (-1, 1):
        plate(B, [(0, -.11), (.11, 0), (0, .11), (-.11, 0)], -.012, .012, ICE, T(s * .45, .01, .72, rz=90))
    if war:
        loft(H, [(1.1, .4, .36, 0, -.7), (1.2, .34, .3, 0, -.7)], STEEL)
        for x, h in ((-.12, .22), (0, .34), (.12, .22)):
            crystal(H, x, -.7, 1.17, .1, h, ICE, ry=x * 90)
        loft(B, [(.34, .8, .76, 0, .72), (.44, .74, .72, 0, .74)], STEEL, 8, ALONG)
        for s in (-1, 1):
            for y in (-.34, .4):
                crystal(B, s * .36, y, .88, .16, .34, ICE, ry=s * 42)
    return [B, H] + legs4(.25, -.32, .4, .62, .24, W, hexc("5B6675"), .29, STEEL if war else None)


def ice_giant():
    R, RD, RL = hexc("6FA8CC"), hexc("4A7FA8"), hexc("BFE6F7")
    B, H = Part("Body", (0, 0, .4)), Part("Head", (0, -.1, 1.5))
    loft(B, [(.3, .66, .54, 0, 0), (.55, .82, .64, 0, 0), (.78, .7, .56, 0, 0)], RD, 7)
    loft(B, [(.7, .8, .62, 0, 0), (1.15, 1.3, .86, 0, .02), (1.5, .96, .7, 0, .04), (1.62, .5, .46, 0, .02)], [R, R, RL], 7)
    loft(B, [(.62, .86, .68, 0, 0), (.76, .84, .66, 0, 0)], FUR, 7)
    plate(B, [(-.2, .7), (.2, .7), (.14, .24), (0, .14), (-.14, .24)], -.42, -.32, TEAM)
    plate(B, [(0, 1.0), (.14, 1.2), (0, 1.42), (-.14, 1.2)], -.5, -.36, ICE_L, None, ICE)
    for s in (-1, 1):
        for x, y, z, w, h, a in ((.5, 0, 1.36, .26, .66, 34), (.66, .06, 1.22, .2, .46, 58), (.36, .16, 1.46, .2, .5, 14), (.52, -.22, 1.3, .16, .34, 44)):
            crystal(B, s * x, y, z, w, h, ICE, ry=s * a)
    loft(H, [(1.42, .5, .5, 0, -.14), (1.56, .66, .6, 0, -.14), (1.96, .62, .56, 0, -.12), (2.06, .4, .4, 0, -.1)], [R, R, RL])
    loft(H, [(1.8, .7, .2, 0, -.37), (1.9, .66, .18, 0, -.36)], RL)
    for s in (-1, 1):
        box(H, (s * .15, -.45, 1.74), (.15, .04, .09), hexc("FFF3A8"))
    plate(H, [(-.28, 1.62), (.28, 1.62), (.2, 1.4), (.07, 1.22), (0, 1.3), (-.08, 1.18), (-.2, 1.38)], -.52, -.4, ICE_L, None, ICE)
    for x, h in ((-.2, .32), (0, .5), (.2, .32)):
        crystal(H, x, -.12, 1.98, .18, h, ICE, ry=x * 90)
    hs = fists(.72, .4, R, FUR, .82, -.2)
    C = T(-.82, -.2, .72, rx=12, ry=-12)
    loft(hs[1], [(-.5, .1, .1, 0, 0), (.8, .11, .11, 0, 0)], WOOD_D, 6, C)
    loft(hs[1], [(.62, .3, .3, 0, 0), (.7, .52, .36, 0, 0), (1.04, .52, .36, 0, 0), (1.12, .3, .3, 0, 0)], ICE, 4, C)
    fs = []
    for n, s in (("FootL", 1), ("FootR", -1)):
        P = Part(n, (s * .27, 0, .25)); x = s * .27
        loft(P, [(0, .4, .52, x, -.05), (.16, .4, .5, x, -.05), (.4, .28, .3, x, .02)], [RD, R])
        fs.append(P)
    return [B, H] + hs + fs


def snow_prow(F):
    for s in (-1, 1):
        crystal(F, s * .3, -.6, .3, .2, .5, ICE, rx=50)


# ================================================================ desert tribe
TURQ, TURQ_D = hexc("19B5A5"), hexc("0E7F78")
SANDST, SANDST_D = hexc("E2BE7E"), hexc("B98E4E")


def desert_body(P, armour):
    loft(P, [(.17, .62, .5, 0, 0), (.24, .6, .485, 0, 0)], TURQ)
    loft(P, [(.24, .58, .465, 0, 0), (.5, .48, .395, 0, 0), (.86, .36, .31, 0, 0)], [CREAM, TEAM])
    plate(P, [(-.17, .26), (.17, .26), (.13, .5), (-.13, .5)], -.25, -.17, TEAM)
    loft(P, [(.45, .51, .425, 0, 0), (.53, .48, .4, 0, 0)], TURQ)
    box(P, (0, -.215, .49), (.12, .04, .1), GOLD)
    loft(P, [(.72, .53, .42, 0, 0), (.8, .5, .4, 0, 0), (.87, .34, .3, 0, 0)], [GOLD, TURQ] if armour else [CREAM, CREAM], 8)
    if armour:
        plate(P, [(-.15, .75), (.15, .75), (.0, .56)], -.24, -.17, GOLD)


def desert_head(P, kind):
    t = HZ + .44
    if kind == "topknot":        # wound turban and scarf
        loft(P, [(t - .1, .58, .55, 0, 0), (t - .01, .66, .62, 0, 0), (t + .08, .6, .57, 0, 0)], CREAM, 8)
        loft(P, [(t + .06, .58, .55, 0, .01), (t + .14, .54, .5, 0, .02), (t + .21, .36, .34, 0, .03)], TEAM, 8)
        loft(P, [(t + .19, .22, .22, 0, .03), (t + .27, .1, .1, 0, .03)], CREAM, 6)
        plate(P, [(-.06, t - .03), (0, t - .11), (.06, t - .03), (0, t + .1)], -.35, -.27, TURQ)
        crystal(P, 0, -.3, t + .06, .06, .24, WHITE, rx=8)
        plate(P, [(-.2, HZ - .1), (.2, HZ - .1), (.25, t - .06), (-.25, t - .06)], .2, .29, CREAM)
    elif kind == "ngob":         # hood and face veil
        loft(P, [(HZ - .06, .62, .34, 0, .13), (t - .02, .6, .36, 0, .1)], CREAM)
        loft(P, [(t - .06, .62, .6, 0, 0), (t + .06, .56, .54, 0, .01), (t + .14, .32, .32, 0, .04)], CREAM)
        loft(P, [(t - .05, .645, .625, 0, 0), (t + .02, .625, .605, 0, 0)], TEAM_D)
        plate(P, [(-.28, HZ + .1), (.28, HZ + .1), (.24, HZ - .06), (0, HZ - .17), (-.24, HZ - .06)], -.29, -.18, TEAM)
        for s in (-1, 1):
            box(P, (s * .29, -.14, HZ + .16), (.06, .24, .36), CREAM)
    elif kind == "helm":         # bronze cone with mail curtain
        loft(P, [(HZ - .04, .6, .32, 0, .14), (t - .08, .58, .34, 0, .12)], STEEL_D)
        loft(P, [(t - .12, .6, .57, 0, 0), (t - .02, .6, .57, 0, 0)], TURQ, 8)
        loft(P, [(t - .02, .56, .54, 0, 0), (t + .14, .44, .42, 0, 0), (t + .32, .12, .12, 0, 0), (t + .46, .015, .015, 0, 0)], GOLD, 8)
        for s in (-1, 1):
            box(P, (s * .285, -.1, HZ + .16), (.05, .2, .3), GOLD_D)
        plate(P, [(-.05, t - .1), (.05, t - .1), (.035, t + .08), (-.035, t + .08)], -.33, -.26, TEAM)
    else:                        # striped royal headcloth
        loft(P, [(t - .1, .6, .57, 0, 0), (t - .02, .6, .57, 0, 0)], GOLD)
        loft(P, [(t - .02, .62, .6, 0, .01), (t + .12, .5, .48, 0, .02), (t + .18, .3, .3, 0, .04)], [TEAM, TURQ])
        for i in range(6):
            z = t - .02 - i * .1
            w = .1 + i * .012
            for s in (-1, 1):
                loft(P, [(z - .1, w + .012, .28, s * (.31 + i * .012), .02), (z, w, .28, s * (.305 + i * .012), .02)], TEAM if i % 2 else TURQ)
        loft(P, [(HZ - .1, .5, .1, 0, .27), (t, .6, .12, 0, .24)], TEAM_D)
        chain(P, [(0, -.29, t - .04), (0, -.36, t + .08), (0, -.31, t + .2), (0, -.39, t + .27)], [.08, .1, .12, .05], GOLD, 6)
        box(P, (0, -.29, HZ - .07), (.07, .07, .2), GOLD_D)


def scimitar(P, M):
    loft(P, [(-.2, .05, .05, 0, 0), (.08, .055, .055, 0, 0)], WOOD_D, 6, M)
    loft(P, [(.07, .2, .12, 0, 0), (.12, .2, .12, 0, 0)], GOLD, 6, M)
    plate(P, [(-.05, .12), (.05, .12), (.12, .4), (.25, .62), (.36, .74), (.14, .78), (-.02, .56)], -.035, .035, STEEL, M, STEEL_D)


def camel(war=False):
    C, CD = hexc("D9A45B"), hexc("A97536")
    B, H = Part("MountBody", (0, 0, .7)), Part("MountHead", (0, -.5, 1.0))
    loft(B, [(-.6, .3, .32, 0, .92), (-.42, .56, .54, 0, .94), (0, .62, .56, 0, .9), (.36, .56, .56, 0, .94), (.54, .34, .38, 0, 1.0)], C, 8, ALONG)
    for y in (-.32, .42):
        loft(B, [(1.1, .42, .36, 0, y), (1.3, .3, .24, 0, y), (1.4, .12, .1, 0, y)], CD, 6)
    chain(B, [(0, .58, 1.0), (0, .66, .74), (0, .65, .6)], [.07, .05, .09], CD, 5)
    chain(H, [(0, -.44, .98), (0, -.74, .92), (0, -.9, 1.2), (0, -.9, 1.5)], [.34, .28, .22, .22], C, 6)
    loft(H, [(.74, .26, .26, 0, 1.6), (.86, .34, .34, 0, 1.62), (1.04, .28, .26, 0, 1.59), (1.12, .22, .2, 0, 1.54), (1.28, .2, .18, 0, 1.52)], C, 8, ALONG)
    box(H, (0, -1.28, 1.5), (.15, .03, .03), CD)
    for s in (-1, 1):
        box(H, (s * .05, -1.285, 1.565), (.035, .03, .025), BLACK)
        peye(H, s * .13, -1.045, 1.66, .085, rz=s * 22)
        box(H, (s * .135, -1.05, 1.72), (.12, .05, .03), CD)
        loft(H, [(1.74, .09, .06, s * .14, -.86), (1.9, .05, .04, s * .19, -.85)], C, 5)
    drape(B, -.16, .28, .37, 1.24, .68, TURQ)
    drape(B, -.11, .23, .39, 1.27, .74, TEAM)
    for s in (-1, 1):
        for y in (-.05, .07, .19):
            loft(B, [(.6, .02, .02, s * .38, y), (.7, .07, .07, s * .38, y)], CREAM, 5)
    loft(H, [(1.02, .305, .285, 0, 1.6), (1.07, .27, .25, 0, 1.58)], TEAM, 8, ALONG)
    if war:
        plate(H, [(-.13, .12), (.13, .12), (.1, -.08), (0, -.26), (-.1, -.08)], -.03, .03, GOLD, T(0, -1.06, 1.76, rx=-40), GOLD_D)
        loft(H, [(1.78, .06, .06, 0, -.9), (1.88, .16, .1, 0, -.9), (2.08, .02, .02, 0, -.86)], TEAM, 5)
        loft(B, [(.36, .64, .62, 0, .95), (.46, .54, .54, 0, .97)], GOLD, 8, ALONG)
    return [B, H] + legs4(.18, -.32, .4, .86, .17, C, None, .2, GOLD if war else None)


def desert_giant():
    """Jackal-headed stone colossus."""
    S, SD, BK = SANDST, SANDST_D, hexc("2A2B3A")
    B, H = Part("Body", (0, 0, .4)), Part("Head", (0, -.05, 1.5))
    loft(B, [(.34, .9, .66, 0, 0), (.76, .72, .54, 0, 0)], [CREAM])
    for x in (-.28, -.14, .14, .28):
        plate(B, [(x - .03, .34), (x + .03, .34), (x * .8 + .025, .74), (x * .8 - .025, .74)], -.36, -.24, SANDST_D)
    plate(B, [(-.1, .28), (.1, .28), (.09, .78), (-.09, .78)], -.4, -.26, TURQ)
    loft(B, [(.74, .76, .58, 0, 0), (.86, .74, .56, 0, 0)], GOLD)
    loft(B, [(.86, .7, .52, 0, 0), (1.25, 1.06, .66, 0, 0), (1.46, .8, .54, 0, 0)], [S, SD])
    loft(B, [(1.24, 1.12, .74, 0, 0), (1.33, 1.02, .72, 0, 0), (1.42, .88, .64, 0, 0), (1.52, .6, .5, 0, 0)], [TURQ, GOLD, TEAM], 8)
    for s in (-1, 1):
        loft(B, [(1.16, .34, .46, s * .58, 0), (1.34, .34, .46, s * .58, 0), (1.42, .2, .3, s * .56, 0)], GOLD)
    loft(H, [(1.46, .5, .46, 0, 0), (1.62, .6, .54, 0, -.02), (1.92, .58, .52, 0, -.02), (2.02, .4, .38, 0, 0)], BK)
    loft(H, [(.24, .36, .3, 0, 1.7), (.62, .19, .17, 0, 1.64)], BK, 6, ALONG)
    box(H, (0, -.625, 1.7), (.12, .05, .07), hexc("111118"))
    for s in (-1, 1):
        plate(H, mirror_pts([(.08, 1.96), (.3, 1.92), (.29, 2.3), (.22, 2.58), (.12, 2.3)], s), -.06, .04, BK, edge=GOLD_D)
        plate(H, mirror_pts([(.13, 1.98), (.25, 1.97), (.25, 2.26), (.21, 2.44), (.155, 2.26)], s), -.08, -.05, GOLD)
        box(H, (s * .19, -.295, 1.8), (.15, .04, .08), hexc("FFE36B"))
        box(H, (s * .17, -.31, 1.8), (.05, .04, .07), BLACK)
        for i in range(5):
            z = 1.9 - i * .1
            loft(H, [(z - .1, .15, .34, s * (.35 + i * .012), .06), (z, .14, .34, s * (.345 + i * .012), .06)], TEAM if i % 2 else TURQ)
    loft(H, [(1.88, .64, .58, 0, -.01), (1.97, .64, .58, 0, -.01)], GOLD)
    hs = fists(.8, .3, S, GOLD, .76, -.24)
    C = T(-.76, -.24, .8, rx=8, ry=-6)
    loft(hs[1], [(-.72, .09, .09, 0, 0), (1.1, .09, .09, 0, 0)], GOLD_D, 6, C)
    plate(hs[1], [(-.05, 1.05), (.05, 1.05), (.28, 1.24), (.3, 1.44), (.17, 1.3), (0, 1.24), (-.17, 1.3), (-.3, 1.44), (-.28, 1.24)], -.05, .05, GOLD, C, GOLD_D)
    loft(hs[1], [(1.3, .2, .2, 0, 0), (1.42, .28, .28, 0, 0), (1.54, .2, .2, 0, 0)], TURQ, 8, C)
    fs = []
    for n, s in (("FootL", 1), ("FootR", -1)):
        P = Part(n, (s * .24, 0, .25)); x = s * .24
        loft(P, [(0, .34, .54, x, -.08), (.14, .34, .5, x, -.08), (.4, .26, .28, x, .02)], [SD, S])
        loft(P, [(.22, .34, .38, x, 0), (.3, .32, .35, x, 0)], GOLD)
        fs.append(P)
    return [B, H] + hs + fs


def desert_prow(F):
    for s in (-1, 1):
        chain(F, [(s * .3, -.55, .32), (s * .3, -.74, .5), (s * .3, -.7, .74)], [.14, .16, .2], GOLD, 6)
        plate(F, [(-.13, .7), (.13, .7), (.0, .98)], -.03, .03, TURQ, T(s * .3, -.72, 0))


# ================================================================ mushroom tribe
CAP2, CAP2_D = hexc("CF9A5B"), hexc("9A6A38")          # tan bolete
CAPR, CAPR_D = hexc("D9472F"), hexc("A52C1E")          # fly agaric red
LEAF, LEAF_D = hexc("7FB23C"), hexc("55802A")
STEM_C = hexc("F6E8CB")


def shade(c, f):
    return tuple(min(1, x * f) for x in c[:3]) + (1,)



def mush(P, M, z, w, col, h, spots=None, n=10, under=None, seed=1, tip=0):
    """Parasol cap: rolled brim, shallow dome, flush polka dots lying on the facets."""
    prof = [(-.10, .78), (-.13, .93), (.02, 1.0), (.22, .955), (.5, .78), (.76, .5), (.93, .2)] if not tip else [(-.08, .8), (-.1, .95), (.03, 1.0), (.2, .84), (.45, .56), (.72, .3), (.92, .1)]
    ring = lambda u, r: [(math.cos(2 * math.pi * (i + .5) / n) * r * w / 2, math.sin(2 * math.pi * (i + .5) / n) * r * w / 2, z + u * h) for i in range(n)]
    vs = sum([ring(u, r) for u, r in prof], []) + [(0, 0, z + h * (1.12 if tip else 1))]
    fs, cs = [], []
    un = under or STEM_C
    tone = (1, .93, 1.05)
    for r in range(len(prof) - 1):
        for i in range(n):
            j = (i + 1) % n
            fs.append([r * n + i, r * n + j, r * n + n + j, r * n + n + i]); cs.append(shade(un, .84) if r == 0 else shade(col, .8) if r == 1 else shade(col, tone[(i + r) % 3]))
    L = len(prof) - 1
    for i in range(n):
        fs.append([L * n + i, L * n + (i + 1) % n, len(vs) - 1]); cs.append(shade(col, 1.08))
    fs.append(list(range(n))[::-1]); cs.append(shade(un, .92 if i % 2 else .84))
    P.add(vs, fs, cs, M)
    # gill ribs under the brim
    for i in range(n):
        a = 2 * math.pi * i / n
        box(P, (0, -w * .3, z - h * .115), (w * .02, w * .3, h * .03), un, M @ T(rz=math.degrees(a)))
    if not spots:
        return
    R = rnd(seed + int(w * 100))
    for r, every, size in ((3, 2, .19), (4, 2, .15), (5, 5, .13), (2, 3, .11)):
        for i in range(n):
            if (i + r * 1) % every:
                continue
            q = [Vector(vs[k]) for k in ((r) * n + i, (r) * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i)]
            c = sum(q, Vector()) / 4; nm = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
            if nm.z < 0: nm = -nm
            s = w * size * R.uniform(.8, 1.12)
            K = M @ Matrix.Translation(c) @ nm.to_track_quat("Z", "Y").to_matrix().to_4x4() @ T(rz=R.uniform(0, 60))
            loft(P, [(-.01, s, s * .86, 0, 0), (w * .014, s * .9, s * .78, 0, 0)], spots, 7, K)


def cap(P, x, y, z, w, col, under, spots=None, h=.36, M=None, n=8):
    mush(P, (M or Matrix()) @ T(x, y, z), 0, w, col, h, spots, n, under)


def shroom_body(P, armour):
    boot = hexc("6B4226")
    loft(P, [(.17, .56, .45, 0, 0), (.24, .56, .45, 0, 0)], CREAM)
    loft(P, [(.23, .56, .45, 0, 0), (.36, .53, .43, 0, 0), (.62, .43, .36, 0, 0), (.86, .36, .31, 0, 0)], [TEAM_D, TEAM, TEAM])
    loft(P, [(.4, .53, .435, 0, 0), (.47, .51, .42, 0, 0)], boot); box(P, (0, -.225, .435), (.09, .04, .09), hexc("E9B949"))
    for z in (.57, .68): box(P, (0, -.2 + (z - .57) * .2, z), (.045, .04, .045), CREAM)
    # the ring of a real toadstool, worn as a collar
    loft(P, [(.72, .66, .56, 0, 0), (.755, .68, .58, 0, 0), (.87, .34, .32, 0, 0)], [shade(CREAM, .86), CREAM], 10)
    if armour:
        bark = hexc("7F5230")
        for s in (-1, 1): loft(P, [(.7, .26, .34, s * .3, 0), (.79, .25, .33, s * .29, 0), (.86, .12, .2, s * .22, 0)], [bark, shade(bark, 1.2)], 6)
        plate(P, [(-.14, .72), (.14, .72), (.1, .5), (0, .44), (-.1, .5)], -.26, -.17, bark, None, shade(bark, .8)); plate(P, [(0, .5), (.05, .6), (0, .69), (-.05, .6)], -.28, -.24, LEAF)


def shroom_head(P, kind):
    t = HZ + .44
    for s in (-1, 1): box(P, (s * .19, -.247, HZ + .075), (.085, .02, .045), hexc("F0917C"))      # rosy cheeks
    box(P, (0, -.255, HZ + .1), (.055, .035, .045), hexc("DDB083"))
    if kind == "topknot":
        mush(P, Matrix(), t - .03, 1.06, CAPR, .4, CREAM, 10)
    elif kind == "ngob":         # pointed termite mushroom
        mush(P, Matrix(), t - .03, .94, CAP2, .52, None, 10, tip=1); loft(P, [(t + .07, .765, .765, 0, 0), (t + .11, .72, .72, 0, 0)], TEAM_D, 10)
        plate(P, [(0, 0), (.08, .1), (.06, .32), (-.04, .2)], -.012, .012, LEAF, T(.3, -.16, t + .08, ry=26, rz=-20))
    elif kind == "helm":         # acorn helmet
        loft(P, [(t - .16, .66, .64, 0, 0), (t - .05, .74, .72, 0, 0), (t + .08, .64, .62, 0, 0), (t + .2, .3, .3, 0, 0)], [WOOD_D, WOOD, shade(WOOD, .86)], 9)
        chain(P, [(0, 0, t + .18), (0, .02, t + .29), (.05, .05, t + .36)], [.1, .07, .06], WOOD_D, 5)
        for s in (-1, 1):
            plate(P, mirror_pts([(0, 0), (.13, .05), (.24, .17), (.07, .15)], s), -.015, .015, LEAF if s > 0 else LEAF_D, T(0, .02, t + .27)); box(P, (s * .28, -.06, HZ + .16), (.06, .24, .26), WOOD)
    else:                        # red cap, golden leaf circlet and a sprout on top
        mush(P, Matrix(), t - .01, 1.04, CAPR, .34, CREAM, 10)
        for i in range(-3, 4):
            plate(P, [(-.045, 0), (.045, 0), (.03, .1), (0, .17 + (.05 if i == 0 else 0)), (-.03, .1)], -.012, .012, hexc("F2C14A"), T(rz=i * 26) @ T(0, -.3, t - .1, rx=12), hexc("C58F26"))
        loft(P, [(t - .12, .57, .54, 0, 0), (t - .07, .57, .54, 0, 0)], hexc("F2C14A"))
        loft(P, [(t + .28, .13, .13, 0, 0), (t + .42, .09, .09, 0, 0)], STEM_C, 7); mush(P, Matrix(), t + .4, .34, CAP2, .15, None, 8)


def shroom_club(P, M):
    loft(P, [(-.42, .06, .06, 0, 0), (.34, .1, .1, 0, 0)], WOOD, 6, M)
    cap(P, 0, 0, .3, .4, CAP2, CREAM, CREAM, .22, M, 7)


def leaf_sword(P, M):
    loft(P, [(-.2, .055, .055, 0, 0), (.1, .055, .055, 0, 0)], WOOD_D, 6, M)
    loft(P, [(.08, .2, .1, 0, 0), (.14, .16, .1, 0, 0)], WOOD, 6, M)
    plate(P, [(-.04, .14), (.04, .14), (.14, .4), (.12, .66), (0, .92), (-.12, .66), (-.14, .4)], -.03, .03, LEAF, M, LEAF_D)
    plate(P, [(-.015, .14), (.015, .14), (.01, .8), (-.01, .8)], -.045, .045, CREAM, M)


def frog(war=False):
    G, GD, GL = hexc("6CBF4B"), hexc("468A34"), hexc("E3EBA0")
    B, H = Part("MountBody", (0, 0, .3)), Part("MountHead", (0, -.3, .5))
    loft(B, [(-.62, .42, .26, 0, .28), (-.3, .86, .5, 0, .36), (.12, .92, .6, 0, .43), (.36, .84, .56, 0, .46)], G, 8, ALONG)
    loft(H, [(.3, .86, .5, 0, .5), (.52, .86, .46, 0, .52), (.8, .66, .32, 0, .52), (.9, .4, .2, 0, .52)], G, 8, ALONG)
    loft(H, [(.3, .8, .26, 0, .33), (.56, .8, .24, 0, .35), (.8, .6, .16, 0, .39), (.88, .4, .1, 0, .41)], GL, 8, ALONG)
    for s in (-1, 1):
        loft(H, [(.68, .3, .3, s * .27, -.5), (.86, .32, .32, s * .28, -.5), (.98, .18, .18, s * .27, -.5)], G, 6)
        peye(H, s * .28, -.665, .84, .17, rz=s * 6)
        box(H, (s * .28, -.665, .95), (.21, .05, .035), GD)
        box(H, (s * .06, -.905, .57), (.03, .03, .025), GD)
        for y, w in ((.12, .15), (.36, .12)):
            loft(B, [(.0, w, w, 0, 0), (.04, w * .7, w * .7, 0, 0)], GD, 6, T(s * .33, y, .57, ry=s * 38))
    drape(B, -.2, .3, .38, .8, .5, CREAM)
    drape(B, -.16, .26, .4, .83, .55, TEAM)
    if war:
        for s in (-1, 1):
            cap(B, s * .46, .02, .42, .3, CAP2, CREAM, None, .16)
        plate(H, [(-.13, .1), (.13, .1), (.09, -.08), (0, -.2), (-.09, -.08)], -.03, .03, WOOD, T(0, -.78, .74, rx=-55), WOOD_D)
        loft(B, [(.24, .96, .64, 0, .44), (.34, .92, .6, 0, .45)], WOOD, 8, ALONG)
    out = []
    for nm, s, back in (("LegFL", 1, 0), ("LegFR", -1, 0), ("LegBL", 1, 1), ("LegBR", -1, 1)):
        y = .34 if back else -.42
        P = Part(nm, (s * .42, y, .3))
        if back:
            loft(P, [(.08, .22, .5, s * .52, y), (.34, .26, .56, s * .5, y), (.5, .14, .3, s * .46, y + .04)], G, 6)
            foot_c, L = (s * .56, y - .22), .46
        else:
            seg(P, (s * .36, y, .4), (s * .48, y - .06, .06), .2, .13, G, 6)
            foot_c, L = (s * .5, y - .14), .32
        plate(P, [(-.05, .14), (.05, .14), (.16, -L * .55), (.05, -L * .4), (0, -L * .62), (-.05, -L * .4), (-.16, -L * .55)], -.05, 0, GD,
              T(foot_c[0], foot_c[1], 0) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))))
        out.append(P)
    return [B, H] + out


def shroom_giant():
    """Walking tree stump under a huge cap."""
    BK, BKD, BL = hexc("8A5A34"), hexc("5F3B20"), hexc("C99B62")
    B, H = Part("Body", (0, 0, .4)), Part("Head", (0, -.05, 1.3))
    loft(B, [(.26, .78, .62, 0, 0), (.6, .7, .56, 0, 0), (1.0, .92, .66, 0, 0), (1.34, .8, .6, 0, 0), (1.42, .56, .46, 0, 0)], [BKD, BK, BK, BL], 7)
    for i in range(7):
        a = i / 7 * 2 * math.pi
        x, y = math.cos(a) * .42, math.sin(a) * .34
        plate(B, [(-.12, .2), (.12, .2), (.07, -.1), (0, -.22), (-.07, -.1)], -.03, .03, LEAF if i % 2 else LEAF_D, T(x, y, .62, rz=math.degrees(a) + 90))
    loft(B, [(.62, .8, .64, 0, 0), (.72, .8, .64, 0, 0)], TEAM, 7)
    plate(B, [(0, .88), (.13, 1.06), (0, 1.24), (-.13, 1.06)], -.42, -.3, CAP2, None, CAP2_D)
    for s in (-1, 1):
        cap(B, s * .5, .02, 1.16, .44, CAP2, CREAM, CREAM, .22)
        cap(B, s * .36, .3, .86, .24, CAPR, CREAM, None, .13)
    loft(H, [(1.36, .54, .5, 0, -.06), (1.5, .66, .58, 0, -.06), (1.88, .62, .56, 0, -.06)], BL)
    for s in (-1, 1):
        box(H, (s * .16, -.355, 1.72), (.18, .04, .15), hexc("FFF2A6"))
        box(H, (s * .13, -.375, 1.71), (.08, .04, .11), BLACK)
        plate(H, mirror_pts([(.03, 1.78), (.3, 1.84), (.32, 1.93), (.03, 1.85)], s), -.41, -.33, BKD)
        chain(H, [(s * .28, -.1, 1.6), (s * .46, -.1, 1.68), (s * .5, -.1, 1.82)], [.12, .08, .03], BKD, 5)
    plate(H, [(-.24, 1.58), (.24, 1.58), (.2, 1.4), (.1, 1.22), (0, 1.34), (-.1, 1.2), (-.2, 1.4)], -.42, -.32, LEAF_D, None, LEAF)
    loft(H, [(1.6, .14, .12, 0, -.38), (1.7, .1, .1, 0, -.36)], BK, 5)
    cap(H, 0, .02, 2.03, 1.24, CAPR, CREAM, CREAM, .6)
    hs = fists(.66, .36, BK, LEAF_D, .78, -.24)
    C = T(-.78, -.24, .66, rx=14, ry=-10)
    loft(hs[1], [(-.4, .12, .12, 0, 0), (.4, .2, .2, 0, 0), (.95, .36, .36, 0, 0), (1.1, .24, .24, 0, 0)], [BKD, BK, BL], 6, C)
    for a in range(0, 360, 90):
        loft(hs[1], [(0, .1, .1, 0, 0), (.16, .01, .01, 0, 0)], CREAM, 5, C @ T(0, 0, .8, rz=a) @ T(.15, 0, 0, ry=80))
    fs = []
    for n, s in (("FootL", 1), ("FootR", -1)):
        P = Part(n, (s * .25, 0, .25)); x = s * .25
        loft(P, [(0, .42, .5, x, -.05), (.14, .32, .38, x, -.03), (.4, .28, .3, x, 0)], [BKD, BK], 6)
        fs.append(P)
    return [B, H] + hs + fs


def shroom_prow(F):
    for s in (-1, 1):
        seg(F, (s * .3, -.55, .3), (s * .3, -.74, .56), .14, .11, CREAM, 6)
        cap(F, s * .3, -.76, .52, .34, CAPR, CREAM, CREAM, .2)


# ================================================================ special tribe: Phi Ta Khon spirits
CY, CY_D, CY_L = hexc("6FD8C4"), hexc("2F8C86"), hexc("D8F7EC")
VERM, VERM_D = hexc("D5322A"), hexc("9C1D20")
MUST, TEAL = hexc("E8B23C"), hexc("2F7F86")
MASK, INK = hexc("FBF3E2"), hexc("241A33")
SPIRIT, SPIRIT_D = hexc("6A55B8"), hexc("43347F")


def ghost_body(P, armour):
    # striped patchwork suit, fringed hem
    bands = [INK, VERM, CREAM, TEAM, MUST, TEAM_D, CREAM, VERM, TEAM]
    zs = [.17 + i * (.69 / len(bands)) for i in range(len(bands) + 1)]
    wd = lambda z: (.57 - (z - .17) * .3, .455 - (z - .17) * .215)
    for i, c in enumerate(bands):
        a, b = zs[i], zs[i + 1]; loft(P, [(a, *wd(a), 0, 0), (b, *wd(b), 0, 0)], c)
    loft(P, [(.44, .515, .42, 0, 0), (.51, .5, .405, 0, 0)], INK); plate(P, [(0, .4), (.075, .475), (0, .55), (-.075, .475)], -.245, -.18, GOLD, None, GOLD_D)
    cols = [VERM, MUST, TEAL, CREAM, TEAM, INK]
    for k, L in (("f", .56), ("b", .56), ("r", .45), ("l", .45)):
        F = side(Matrix(), k, .56, .45, .25)
        for i in range(6):
            x = -L / 2 + L * (i + .5) / 6
            plate(P, [(x - L * .075, .05), (x + L * .075, .05), (x + L * .06, -.09 - .03 * (i % 2)), (x, -.13 - .03 * (i % 2)), (x - L * .06, -.09 - .03 * (i % 2))], -.022, .012, cols[(i * 2 + len(k) + ord(k[0])) % 6], F)
    for i in range(8):                       # rag collar
        a = i * 45 + 22
        plate(P, [(-.1, .05), (.1, .05), (.07, -.1), (0, -.16), (-.07, -.1)], -.018, .018, cols[i % 6], T(rz=a) @ T(0, -.245, .8, rx=-24))
    if armour:
        for s in (-1, 1): loft(P, [(.72, .24, .34, s * .3, 0), (.8, .24, .34, s * .3, 0), (.9, .08, .14, s * .27, 0)], [GOLD, TEAM], 6)


def mask_face(P, w=.5, z0=HZ - .12, h=.62, y=-.26, k=1.0):
    """Dan Sai festival mask: long and pointed, flame brows, ear-to-ear fanged grin, blade nose."""
    yf = lambda x: y - .07 * k + .15 * k * abs(x) / (.54 * w)

    def paint(pts, col, lift=.012, both=True):
        for s in ((-1, 1) if both else (1,)):
            q = [(s * u * w, z0 + v * h) for u, v in pts]
            n = len(q)
            vs = [(x, yf(x) - lift * k, z) for x, z in q] + [(x, yf(x) + .02, z) for x, z in q]
            P.add(vs, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], [col] * (n + 2))
    side = [(0, 0), (.17, .07), (.37, .24), (.5, .46), (.53, .78), (.47, 1.0), (0, 1.0)]
    n = len(side)
    for s in (-1, 1):                       # shell, then a gold rim
        q = [(s * u * w, z0 + v * h) for u, v in side]
        vs = [(x, yf(x), z) for x, z in q] + [(x * .96, y + .12 * k, z) for x, z in q]
        P.add(vs, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], [MASK, INK] + [VERM_D] * n)
    paint([(0, .0), (.17, .07), (.37, .24), (.5, .46), (.475, .47), (.35, .28), (.16, .115), (0, .05)], GOLD, .014)
    # grin
    paint([(0, .09), (.17, .15), (.33, .31), (.49, .57), (.4, .47), (.27, .4), (.12, .35), (0, .335)], INK, .012)
    paint([(0, .13), (.16, .19), (.29, .32), (.4, .455), (.26, .37), (.11, .315), (0, .3)], VERM, .018)
    for u, v, L, s in ((.05, .315, -.075, .042), (.135, .335, -.09, .045), (.225, .375, -.095, .042), (.31, .425, -.07, .034)):
        paint([(u - s, v), (u + s, v + .02), (u + .012, v + L)], WHITE, .026)
    for u, v, L, s in ((.075, .145, .07, .04), (.175, .195, .09, .042), (.265, .29, .08, .034)):
        paint([(u - s, v - .01), (u + s, v + .025), (u + .004, v + L)], WHITE, .026)
    # eyes
    paint([(.07, .565), (.2, .535), (.36, .6), (.44, .69), (.3, .69), (.14, .645)], INK, .014)
    paint([(.13, .588), (.22, .572), (.335, .635), (.25, .655), (.15, .632)], MUST, .022); paint([(.19, .585), (.245, .583), (.255, .645), (.2, .642)], INK, .028)
    # flame brows and cheek flames
    paint([(.05, .665), (.14, .69), (.3, .73), (.45, .72), (.525, .9), (.43, .825), (.4, .985), (.31, .84), (.23, .96), (.18, .81), (.09, .86)], VERM, .014)
    paint([(.1, .7), (.2, .725), (.31, .76), (.42, .755), (.36, .8), (.33, .88), (.27, .79), (.215, .87), (.17, .765)], MUST, .022)
    paint([(.45, .5), (.515, .56), (.52, .7), (.485, .63)], VERM, .014)
    paint([(0, .74), (.045, .82), (0, .93)], GOLD, .02); paint([(0, .79), (.02, .825), (0, .875)], VERM, .026)
    # blade nose
    pts = [(0, yf(0) - .01, z0 + h * .7), (0, yf(0) - .1 * k, z0 + h * .46), (0, yf(0) - .15 * k, z0 + h * .2), (0, yf(0) - .16 * k, z0 - h * .04), (0, yf(0) - .24 * k, z0 - h * .13)]
    chain(P, pts, [.05 * k, .075 * k, .06 * k, .042 * k, .012 * k], VERM, 5)
    seg(P, pts[0], pts[1], .056 * k, .082 * k, GOLD, 5)


def ghost_face(P):
    loft(P, [(HZ - .02, .4, .36, 0, .05), (HZ + .1, .47, .42, 0, .05), (HZ + .46, .48, .43, 0, .05)], INK)
    for i in range(5): plate(P, [(-.05, 0), (.05, 0), (.04, -.3), (0, -.36), (-.04, -.3)], -.015, .015, (VERM, CREAM, TEAM, MUST, TEAL)[i], T(-.19 + i * .095, .275, HZ + .42))
    mask_face(P, .52, HZ - .2, .68, -.24, .9)


def basket(P, z, w0, w1, h, y=0, col=None):
    """Huat: the rice steamer, pinched so that it flares into two wings; painted red with gold."""
    n = 12
    def ring(w, d, zz, wing):
        o = []
        for i in range(n):
            a = 2 * math.pi * (i + .5) / n
            o.append((math.cos(a) * w / 2, y + math.sin(a) * d / 2, zz + wing * abs(math.cos(a)) ** 2.2))
        return o
    c = col or VERM
    rs = [ring(w0, w0 * .92, z, 0), ring(w0 * 1.02, w0 * .94, z + h * .16, 0), ring(w0 + (w1 - w0) * .5, w0 * .98, z + h * .58, h * .12), ring(w1 * .97, w0 * 1.0, z + h * .9, h * .4), ring(w1, w0 * 1.03, z + h, h * .46), ring(w1 * .8, w0 * .74, z + h * .8, h * .34)]
    cs = [GOLD, c, shade(c, .94), GOLD, INK]
    vs, fs, co = sum(rs, []), [], []
    for r in range(len(rs) - 1):
        for i in range(n):
            j = (i + 1) % n; fs.append([r * n + i, r * n + j, r * n + n + j, r * n + n + i]); co.append(cs[r])
    fs.append(list(range(n))[::-1]); co.append(INK); fs.append([5 * n + i for i in range(n)]); co.append(STRAW_D)
    P.add(vs, fs, co)
    # painted crest
    F = T(0, y - w0 * .485, z + h * .5, rx=-4)
    s = w0
    plate(P, [(0, -.3 * h), (.16 * s, .02 * h), (0, .34 * h), (-.16 * s, .02 * h)], -.022, .02, GOLD, F, GOLD_D); plate(P, [(0, -.16 * h), (.08 * s, .02 * h), (0, .2 * h), (-.08 * s, .02 * h)], -.034, .0, TEAM, F)
    for q in (-1, 1): plate(P, mirror_pts([(.17 * s, -.14 * h), (.34 * s, .04 * h), (.4 * s, .3 * h), (.24 * s, .12 * h)], q), -.0, .06, GOLD, F)


def ghost_head(P, kind):
    t = HZ + .46
    if kind == "topknot":
        basket(P, t - .03, .5, .92, .34, .03)
    elif kind == "ngob":         # tall narrow steamer with tassels
        basket(P, t - .03, .47, .78, .46, .03, TEAM)
        for s in (-1, 1):
            box(P, (s * .37, .03, t + .42), (.02, .02, .2), GOLD); loft(P, [(t + .2, .07, .07, s * .37, .03), (t + .32, .03, .03, s * .37, .03)], VERM, 5)
    elif kind == "helm":         # carved wooden helmet with buffalo horns
        loft(P, [(t - .05, .54, .5, 0, .03), (t + .03, .54, .5, 0, .03)], GOLD, 8); loft(P, [(t + .03, .5, .46, 0, .03), (t + .14, .4, .37, 0, .03), (t + .2, .18, .17, 0, .03)], [VERM, VERM_D], 8)
        for s in (-1, 1):
            chain(P, [(s * .2, .03, t + .05), (s * .4, .03, t + .12), (s * .48, .0, t + .3), (s * .4, -.05, t + .46)], [.15, .13, .09, .015], INK, 6); seg(P, (s * .24, .03, t + .065), (s * .3, .03, t + .085), .155, .15, GOLD, 6)
        loft(P, [(t + .18, .1, .1, 0, .03), (t + .25, .13, .13, 0, .03), (t + .38, .01, .01, 0, .03)], GOLD, 6)
    else:                        # great festival crown
        basket(P, t - .03, .52, .98, .36, .03)
        loft(P, [(t + .24, .3, .28, 0, .03), (t + .36, .22, .2, 0, .03), (t + .4, .27, .25, 0, .03), (t + .5, .15, .14, 0, .03), (t + .54, .18, .17, 0, .03), (t + .86, .01, .01, 0, .03)], [TEAM, GOLD, TEAM, GOLD, GOLD], 8)
        for s in (-1, 1): flame(P, s * .24, .03, t + .3, .12, .28, VERM, MUST, ry=s * 14)


def ghost_foot(name, x, y=-.03):
    P = Part(name, (x, 0, .1))
    loft(P, [(0, .21, .3, x, y), (.07, .21, .3, x, y), (.15, .17, .2, x, y + .04)], [INK, VERM]); loft(P, [(.13, .19, .22, x, y + .04), (.17, .19, .22, x, y + .04)], GOLD)
    return P


def sickle(P, M):
    """the festival's oversized wooden sabre"""
    loft(P, [(-.26, .06, .06, 0, 0), (.08, .06, .06, 0, 0)], VERM, 6, M); loft(P, [(-.31, .1, .1, 0, 0), (-.25, .07, .07, 0, 0)], GOLD, 6, M); loft(P, [(.07, .2, .12, 0, 0), (.12, .2, .12, 0, 0)], GOLD, 6, M)
    w = hexc("6B4630")
    plate(P, [(-.06, .12), (.06, .12), (.09, .4), (.17, .66), (.3, .86), (.1, .9), (-.05, .74), (-.09, .45)], -.04, .04, w, M, shade(w, .75)); plate(P, [(.17, .66), (.3, .86), (.1, .9), (.02, .82)], -.048, .048, VERM, M)
    plate(P, [(-.03, .2), (.02, .2), (.05, .45), (.1, .66), (.05, .68), (-.01, .46)], -.05, .05, MUST, M)


def ghost_sword(P, M):
    loft(P, [(-.2, .055, .055, 0, 0), (.08, .055, .055, 0, 0)], VERM, 6, M); loft(P, [(.07, .22, .12, 0, 0), (.13, .16, .12, 0, 0)], GOLD, 6, M)
    plate(P, [(-.06, .13), (.06, .13), (.1, .32), (.05, .46), (.12, .62), (.06, .74), (.08, .96), (-.04, .78), (-.0, .62), (-.08, .46), (-.02, .3)], -.03, .03, STEEL, M, STEEL_D)


def tiger(war=False):
    """white spirit tiger"""
    V, K, G = hexc("F1EADD"), INK, hexc("E9A03B")
    B, H = Part("MountBody", (0, 0, .5)), Part("MountHead", (0, -.45, .85))
    loft(B, [(-.64, .3, .34, 0, .68), (-.44, .54, .54, 0, .69), (-.1, .5, .46, 0, .7), (.3, .6, .58, 0, .74), (.54, .4, .42, 0, .82)], V, 8, ALONG)
    def stripe(y, hw, top, low, L=.045): drape(B, y - L / 2, y + L / 2, hw + .012, top + .012, low, K)
    for y, hw, top, low in ((.57, .19, .9, .72), (.49, .255, .955, .66), (.39, .275, .965, .72), (-.33, .305, 1.035, .66), (-.42, .27, 1.03, .74)): stripe(y, hw, top, low)
    chain(B, [(0, .58, .76), (0, .8, .78), (0, .93, .96), (0, .87, 1.16), (0, .93, 1.26)], [.12, .1, .09, .085, .05], V, 6)
    for a, b in (((0, .74, .772), (0, .8, .785)), ((0, .9, .92), (0, .925, .965)), ((0, .885, 1.1), (0, .87, 1.16))): seg(B, a, b, .108, .108, K, 6)
    loft(H, [(.5, .4, .4, 0, .9), (.62, .56, .52, 0, .95), (.82, .54, .48, 0, .94), (.9, .4, .36, 0, .91)], V, 8, ALONG)
    for s in (-1, 1): loft(H, [(.8, .2, .2, s * .26, .84), (.86, .02, .02, s * .3, .8)], V, 5, ALONG)
    loft(H, [(.86, .32, .2, 0, .83), (1.02, .25, .15, 0, .82)], WHITE, 6, ALONG); box(H, (0, -1.03, .885), (.11, .05, .055), VERM); box(H, (0, -1.025, .79), (.15, .03, .02), K)
    for s in (-1, 1):
        plate(H, mirror_pts([(.05, .955), (.13, .935), (.23, 1.0), (.2, 1.035), (.1, 1.02)], s), -.93, -.87, K); box(H, (s * .135, -.935, .988), (.075, .02, .045), G); box(H, (s * .125, -.948, .988), (.025, .015, .045), K)
        for q in ([(.03, 1.07), (.12, 1.1), (.03, 1.1)], [(.03, 1.12), (.09, 1.15), (.03, 1.15)], [(.17, 1.07), (.25, 1.04), (.21, 1.1)]): plate(H, mirror_pts(q, s), -.92, -.84, K)
        plate(H, mirror_pts([(.1, 1.13), (.28, 1.08), (.27, 1.24), (.21, 1.31)], s), -.7, -.62, V, edge=K); plate(H, mirror_pts([(.15, 1.13), (.25, 1.1), (.23, 1.23)], s), -.72, -.69, hexc("E3A0A0"))
        plate(H, mirror_pts([(.07, .775), (.11, .775), (.09, .68)], s), -1.02, -.98, WHITE)
        for z in (.98, .9, .82): plate(H, [(-.09, z), (.09, z + .02), (.09, z - .02)], -.012, .012, K, T(s * .275, -.7, 0, rz=s * 90))
    drape(B, -.27, .25, .33, 1.0, .52, GOLD); drape(B, -.23, .21, .35, 1.03, .57, TEAM)
    for s in (-1, 1): plate(B, [(0, -.12), (.12, 0), (0, .12), (-.12, 0)], -.012, .012, GOLD, T(s * .36, -.01, .74, rz=90)); plate(B, [(0, -.06), (.06, 0), (0, .06), (-.06, 0)], -.02, .02, VERM, T(s * .36, -.01, .74, rz=90))
    if war:
        plate(H, [(-.14, .12), (0, .2), (.14, .12), (.09, -.06), (0, -.18), (-.09, -.06)], -.03, .03, GOLD, T(0, -.86, 1.17, rx=-50), GOLD_D); plate(H, [(0, -.1), (.05, .02), (0, .12), (-.05, .02)], -.045, .0, VERM, T(0, -.86, 1.17, rx=-50))
        loft(B, [(.32, .67, .65, 0, .76), (.4, .62, .6, 0, .78)], GOLD, 8, ALONG)
        for s in (-1, 1): flame(H, s * .2, -.62, 1.2, .1, .3, VERM, MUST, ry=s * 22)
    legs = legs4(.19, -.32, .4, .66, .19, V, K, .23, GOLD if war else None)
    for P in legs[:]:
        x, y = P.pivot.x, P.pivot.y
        for z in (.36, .46): loft(P, [(z, .215, .24, x, y), (z + .035, .22, .245, x, y)], K, 6)
    return [B, H] + legs


def ghost_giant():
    """The great mask walks: a head as big as its body, rag cloak, festival crown."""
    B, H = Part("Body", (0, 0, .4)), Part("Head", (0, -.1, 1.2))
    bands = [INK, VERM, CREAM, TEAM, MUST, TEAM_D, VERM, CREAM, TEAM]
    for i, c in enumerate(bands):
        a, b = .3 + i * .125, .3 + (i + 1) * .125; w = lambda z: (.86 + .22 * math.sin((z - .3) * 2.4), .64 + .1 * math.sin((z - .3) * 2.4)); loft(B, [(a, *w(a), 0, .02), (b, *w(b), 0, .02)], c)
    cols = [VERM, MUST, TEAL, CREAM, TEAM, INK]
    for r, (z, rad) in enumerate(((.42, .47), (1.3, .5))):
        for i in range(14):
            a = 360 / 14 * i + r * 12; q = math.radians(a - 90)
            plate(B, [(-.13, .1), (.13, .1), (.1, -.14), (0, -.24 - .05 * (i % 2)), (-.1, -.14)], -.022, .022, cols[(i + r * 2) % 6], T(math.cos(q) * rad * 1.02, .02 + math.sin(q) * rad * .76, z, rz=a) @ T(rx=-14))
    for s in (-1, 1): loft(B, [(1.12, .42, .5, s * .56, .02), (1.26, .42, .5, s * .56, .02), (1.42, .14, .2, s * .5, .02)], [GOLD, TEAM], 6)
    loft(H, [(1.2, .62, .5, 0, .06), (2.08, .8, .6, 0, .06)], INK)
    mask_face(H, .92, .98, 1.16, -.32, 1.6)
    basket(H, 2.08, .84, 1.6, .5, .03)
    loft(H, [(2.44, .5, .44, 0, .03), (2.6, .38, .34, 0, .03), (2.66, .46, .4, 0, .03), (2.8, .26, .24, 0, .03), (2.86, .32, .3, 0, .03), (3.3, .012, .012, 0, .03)], [TEAM, GOLD, TEAM, GOLD, GOLD], 8)
    for s in (-1, 1): flame(H, s * .42, .03, 2.5, .2, .46, VERM, MUST, ry=s * 14)
    hs = fists(.82, .32, INK, GOLD, .82, -.26)
    C = T(-.82, -.26, .82, rx=10, ry=-14) @ Matrix.Scale(-1.5, 4, (1, 0, 0)) @ Matrix.Diagonal((1, 1.5, 1.5, 1)); sickle(hs[1], C)
    fs = []
    for n, s in (("FootL", 1), ("FootR", -1)):
        P = Part(n, (s * .25, 0, .2)); x = s * .25
        loft(P, [(0, .36, .5, x, -.05), (.13, .36, .5, x, -.05), (.32, .28, .32, x, .02)], [INK, VERM]); loft(P, [(.22, .33, .4, x, .0), (.29, .33, .38, x, .0)], GOLD); fs.append(P)
    return [B, H] + hs + fs


def medium():
    """Spirit medium: replaces the catapult. Lantern staff and three orbiting wisps."""
    ps = base_parts("helm", True)
    R, L = hand("HandR", -.42, -.18, .52), hand("HandL", .42, -.3, .66)
    M = T(-.42, -.18, .52, rx=6, ry=-5)
    loft(R, [(-.5, .05, .05, 0, 0), (.82, .05, .05, 0, 0)], INK, 6, M)
    chain(R, [(0, 0, .8), (-.04, -.12, .96), (0, -.27, .94)], [.06, .05, .04], INK, 5, M)
    loft(R, [(.6, .1, .1, 0, -.27), (.65, .22, .22, 0, -.27), (.82, .22, .22, 0, -.27), (.9, .06, .06, 0, -.27)], [GOLD, CY_L, GOLD], 6, M)
    flame(L, .42, -.3, .76, .2, .4, CY, CY_L)
    O = Part("Orbit", (0, 0, .8))
    for a in (20, 140, 260):
        q = math.radians(a)
        flame(O, math.cos(q) * .62, math.sin(q) * .62, .74, .13, .28, CY, CY_L)
    return ps + [R, L, O]


def spirit():
    B, H = Part("Body", (0, 0, .4)), Part("Head", (0, 0, .7))
    loft(B, [(.1, .06, .06, .1, .26), (.24, .22, .22, .03, .14), (.45, .42, .38, 0, .03), (.7, .3, .28, 0, 0)], [CY_D, CY, CY], 7)
    loft(H, [(.66, .4, .38, 0, 0), (.8, .52, .48, 0, 0), (1.06, .46, .44, 0, 0), (1.18, .2, .2, 0, .02)], CY_L, 7)
    for s in (-1, 1):
        box(H, (s * .12, -.235, .93), (.11, .05, .16), INK)
        box(H, (s * .12, -.255, .96), (.04, .04, .05), WHITE)
    box(H, (0, -.235, .77), (.12, .05, .07), INK)
    flame(H, 0, .02, 1.12, .2, .34, CY, CY_L)
    ps = [B, H]
    for n, s in (("HandL", 1), ("HandR", -1)):
        P = Part(n, (s * .34, -.16, .6)); box(P, (s * .34, -.16, .6), (.13, .13, .13), CY_L); ps.append(P)
    return ps


# ================================================================ cities
# Every tribe has its own set of distinct buildings; LAYOUT composes them into five city levels.
LIT = hexc("FFD978")
SNOWC, SNOWD = hexc("F7FBFF"), hexc("D3E2EE")
STONE, STONE_D = hexc("A9A7A0"), hexc("7F7D7A")
PLASTER = hexc("F7EFDD")


def shade(c, f):
    return tuple(min(1, x * f) for x in c[:3]) + (1,)


def hexa(P, a, b, col, M):
    """closed box from two quads (4 pts each)"""
    P.add(a + b, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], [col] * 6, M)


def roofprof(u, W, H, c):
    return W / 2 * (1 - u), H * u ** c


def tileroof(P, M, L, W, H, col, trim, c=1.0, rows=4, cols=4, th=.04, gable=None, inset=.07, finial=None, ridge=None, rowcols=None, tb=.05):
    """Overlapping tile courses, closed gables, barge boards and finials. Ridge runs along local Y, eaves at z=0."""
    tone = (1.0, .88, 1.1, .94, 1.04)
    for s in (-1, 1):
        for r in range(rows):
            x0, z0 = roofprof(r / rows, W, H, c); x1, z1 = roofprof((r + 1) / rows, W, H, c)
            for k in range(cols):
                y0, y1 = -L / 2 + L * k / cols, -L / 2 + L * (k + 1) / cols
                base = rowcols[r] if rowcols else col
                hexa(P, [(s * (x0 + .02), y0, z0 - .012), (s * (x0 + .02), y1, z0 - .012), (s * x1, y1, z1 - th * .5), (s * x1, y0, z1 - th * .5)],
                     [(s * (x0 + .02), y0, z0 + th), (s * (x0 + .02), y1, z0 + th), (s * x1, y1, z1 + th * .3), (s * x1, y0, z1 + th * .3)], shade(base, tone[(r * 3 + k * 2 + (s > 0)) % 5]), M)
    pr = [roofprof(i / rows, W, H, c) for i in range(rows + 1)]
    if gable:
        k = .9
        pts = [(-x * k, z * k) for x, z in pr] + [(x * k, z * k) for x, z in reversed(pr[:-1])]
        plate(P, pts, -L / 2 + inset, L / 2 - inset, gable, M)
    for e in (-1, 1):
        y = e * (L / 2 + .005)
        for s in (-1, 1):
            for i in range(rows):
                (xa, za), (xb, zb) = pr[i], pr[i + 1]
                hexa(P, [(s * (xa + .02), y - .02, za - .02), (s * xb, y - .02, zb - .02), (s * xb, y - .02, zb + tb), (s * (xa + .02), y - .02, za + tb)],
                     [(s * (xa + .02), y + .02, za - .02), (s * xb, y + .02, zb - .02), (s * xb, y + .02, zb + tb), (s * (xa + .02), y + .02, za + tb)], trim, M)
            if finial == "thai":
                plate(P, [(s * W / 2 - s * .02, -.01), (s * (W / 2 + .05), 0), (s * (W / 2 + .1), .1), (s * (W / 2 + .03), .06)], y - .018, y + .018, trim, M)
        if finial == "thai":
            loft(P, [(H, .055, .055, 0, y), (H + .1, .04, .04, 0, y + e * .02), (H + .24, .008, .008, 0, y + e * .07)], trim, 4, M)
        elif finial == "dragon":
            chain(P, [(0, y - e * .02, H), (0, y + e * .07, H + .1), (0, y + e * .1, H + .2), (0, y + e * .19, H + .22)], [.06, .055, .05, .02], trim, 5, M)
        elif finial == "ghost":
            chain(P, [(0, y, H), (0, y + e * .02, H + .13), (0, y + e * .1, H + .22), (0, y + e * .08, H + .3)], [.06, .045, .03, .006], trim, 5, M)
    box(P, (0, 0, H + .015), (.05, L + .02, .05), ridge or trim, M)


def side(M, k, w, d, z=0, o=0):
    """matrix of a wall face: f front, b back, r right, l left; local -Y points outwards"""
    return M @ {"f": T(o, -d / 2, z), "b": T(o, d / 2, z, rz=180), "r": T(w / 2, o, z, rz=90), "l": T(-w / 2, o, z, rz=-90)}[k]


def door(P, F, w=.13, h=.2, col=None, frame=None, step=None):
    box(P, (0, -.012, h / 2), (w + .045, .035, h + .03), frame or WOOD_D, F)
    box(P, (0, -.026, h / 2 - .005), (w, .03, h - .01), col or WOOD, F)
    box(P, (w * .28, -.045, h * .46), (.018, .012, .018), GOLD, F)
    if step:
        box(P, (0, -.07, .015), (w + .08, .1, .03), step, F)


def window(P, F, w=.09, h=.1, frame=None, glow=None, shut=None):
    """F origin is the centre of the window"""
    box(P, (0, -.01, 0), (w + .035, .03, h + .035), frame or WOOD_D, F)
    box(P, (0, -.022, 0), (w, .02, h), glow or LIT, F)
    box(P, (0, -.032, 0), (.012, .012, h), frame or WOOD_D, F)
    box(P, (0, -.032, 0), (w, .012, .012), frame or WOOD_D, F)
    box(P, (0, -.03, -h / 2 - .02), (w + .06, .05, .018), frame or WOOD_D, F)
    if shut:
        for s in (-1, 1):
            box(P, (s * (w / 2 + .045), -.018, 0), (.05, .02, h + .02), shut, F)


def frame_walls(P, M, w, d, h, wall, post, z=0, n=3, beams=True):
    box(P, (0, 0, z + h / 2), (w, d, h), wall, M)
    for a in (-1, 1):
        for b in (-1, 1):
            box(P, (a * w / 2, b * d / 2, z + h / 2), (.045, .045, h), post, M)
    for k, L in (("f", w), ("b", w), ("r", d), ("l", d)):
        F = side(M, k, w, d, z)
        if beams:
            for q in (.02, h - .02):
                box(P, (0, -.008, q), (L, .022, .032), post, F)
        for i in range(1, n):
            box(P, (-L / 2 + L * i / n, -.005, h / 2), (.02, .018, h), post, F)


def bush(P, x, y, r, col, M=None, dot=None):
    M = M or Matrix()
    loft(P, [(0, r * 1.5, r * 1.5, x, y), (r * .7, r * 2, r * 2, x, y), (r * 1.4, r * 1.1, r * 1.1, x, y), (r * 1.6, r * .3, r * .3, x, y)], col, 6, M)
    if dot:
        for a in (20, 140, 260):
            q = math.radians(a)
            box(P, (x + math.cos(q) * r * .85, y + math.sin(q) * r * .85, r), (.035, .035, .035), dot, M)


def paving(P, pts, col, seed=1, s=.13):
    """irregular flagstones along a polyline"""
    R = rnd(seed)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / (s * .95)))
        nx, ny = -(y1 - y0), (x1 - x0); q = math.hypot(nx, ny); nx, ny = nx / q, ny / q
        for i in range(n):
            for o in (-.5, .5):
                t = (i + .5) / n
                x, y = x0 + (x1 - x0) * t + nx * o * s, y0 + (y1 - y0) * t + ny * o * s
                w = s * R.uniform(.72, .9)
                loft(P, [(0, w, w, 0, 0), (.022, w * .92, w * .92, 0, 0)], shade(col, R.uniform(.88, 1.08)), 6 if R.random() < .5 else 5, T(x, y, 0, rz=R.uniform(0, 70)))


# ---------------------------------------------------------------- kacha: Thai timber houses, viharn, prasat
def k_house(P, M, w=.5, d=.66, st=.17, wall=None, porch=True):
    wall = wall or hexc("A8683A"); post = hexc("5C3218")
    for a in (-1, 0, 1):
        for b in (-1, 1):
            box(P, (b * w * .46, a * d * .44, st / 2), (.05, .05, st), post, M)
    box(P, (0, 0, st), (w + .1, d + .1, .035), hexc("7A4A26"), M)
    frame_walls(P, M, w, d, .22, wall, post, st + .015, 4)
    window(P, side(M, "r", w, d, st + .13, -.12)); window(P, side(M, "r", w, d, st + .13, .16)); window(P, side(M, "l", w, d, st + .13, -.12)); window(P, side(M, "l", w, d, st + .13, .16))
    tileroof(P, M @ T(0, 0, st + .22), d + .24, w + .3, .46, TEAM, GOLD_D, 1.55, 5, 4, gable=hexc("7A3F22"), finial="thai", tb=.055)
    if porch:
        box(P, (0, -d / 2 - .17, st), (w * .9, .3, .03), hexc("8A5A30"), M)
        for s in (-1, 1):
            box(P, (s * w * .42, -d / 2 - .3, st / 2 + .06), (.035, .035, st + .16), post, M)
            box(P, (s * w * .42, -d / 2 - .17, st + .11), (.02, .27, .02), post, M)
            box(P, (s * w * .3, -d / 2 - .31, st + .11), (w * .25, .02, .02), post, M)
        door(P, side(M, "f", w, d, st + .015), .12, .19, hexc("C4803F"), GOLD_D)
        for i in range(3):
            box(P, (0, -d / 2 - .36 - i * .055, st * (.78 - i * .3)), (.15, .06, .025), hexc("8A5A30"), M)


def k1(P):
    k_house(P, Matrix())


def k2(P):       # twin gables joined by a terrace, like the big riverside houses
    k_house(P, T(-.2, .1, 0, s=.8), porch=False)
    k_house(P, T(.27, .0, 0, s=.8))
    box(P, (.03, -.1, .14), (.2, .5, .03), hexc("8A5A30"))


def k3(P):       # open sala pavilion on white pillars
    for i, (w, h) in enumerate(((.72, .05), (.62, .05))):
        box(P, (0, 0, .025 + i * .05), (w, w, h), PLASTER if i else STONE)
    for a in (-1, 1):
        for b in (-1, 1):
            loft(P, [(.1, .06, .06, a * .23, b * .23), (.4, .05, .05, a * .23, b * .23)], TEAM_D)
            box(P, (a * .23, b * .23, .38), (.09, .09, .03), GOLD)
    box(P, (0, 0, .2), (.18, .18, .2), GOLD_D); loft(P, [(.3, .16, .16, 0, 0), (.36, .1, .1, 0, 0)], GOLD, 6)
    tileroof(P, T(0, 0, .4), .78, .78, .22, TEAM, GOLD, 1.3, 3, 4, finial="thai", gable=TEAM_D)
    tileroof(P, T(0, 0, .52), .54, .5, .34, hexc("2E8B57"), GOLD, 1.5, 4, 3, finial="thai", gable=GOLD_D)


def k4(P):       # two-storey library
    M = Matrix()
    box(P, (0, 0, .05), (.72, .72, .1), STONE); box(P, (0, 0, .11), (.64, .64, .03), PLASTER)
    frame_walls(P, M, .52, .52, .28, PLASTER, GOLD_D, .12, 3)
    door(P, side(M, "f", .52, .52, .12), .13, .21, TEAM_D, GOLD, STONE); window(P, side(M, "r", .52, .52, .28)); window(P, side(M, "l", .52, .52, .28))
    for rz in (0, 90):
        tileroof(P, T(0, 0, .4, rz=rz), .84, .8, .12, TEAM, GOLD, 1.0, 2, 4)
    frame_walls(P, M, .38, .38, .2, hexc("A8683A"), hexc("5C3218"), .5, 3)
    window(P, side(M, "f", .38, .38, .61)); window(P, side(M, "r", .38, .38, .61))
    tileroof(P, T(0, 0, .7), .62, .62, .46, TEAM, GOLD, 1.55, 5, 4, finial="thai", gable=GOLD_D)


def viharn(P, M, k=1.0):
    """white hall with telescoping roofs"""
    box(P, (0, 0, .04), (.76, .96, .08), STONE, M); box(P, (0, 0, .1), (.68, .88, .05), PLASTER, M)
    box(P, (0, .02, .29), (.5, .7, .34), PLASTER, M)
    for s in (-1, 1):
        for y in (-.36, -.14, .08, .3):
            box(P, (s * .27, y, .29), (.04, .05, .34), GOLD, M)
        for y in (-.25, -.03, .19):
            window(P, side(M, "r" if s > 0 else "l", .5, .7, .29, y + .02), .07, .15, GOLD, TEAM_D)
    for x in (-.2, -.07, .07, .2):
        loft(P, [(.12, .055, .055, x, -.41), (.46, .045, .045, x, -.41)], GOLD if abs(x) < .1 else PLASTER, 6, M)
    door(P, side(M, "f", .5, .66, .12), .12, .24, TEAM_D, GOLD)
    for i in range(3):
        box(P, (0, -.5 - i * .05, .09 - i * .03), (.3, .06, .03), PLASTER, M)
    for s in (-1, 1):
        chain(P, [(s * .19, -.46, .13), (s * .19, -.6, .05), (s * .19, -.68, .1), (s * .19, -.7, .2)], [.05, .05, .05, .015], GOLD, 5, M)
    tileroof(P, M @ T(0, .0, .44), .98, .84, .26, TEAM, GOLD, 1.25, 3, 5, gable=GOLD_D, finial="thai")
    tileroof(P, M @ T(0, .02, .56), .78, .56, .4, hexc("2E8B57"), GOLD, 1.5, 4, 4, gable=GOLD, finial="thai", rowcols=[hexc("2E8B57"), TEAM, TEAM, TEAM])
    tileroof(P, M @ T(0, .04, .69), .56, .42, .42, TEAM, GOLD, 1.5, 4, 3, gable=GOLD, finial="thai")


def k_hall(P):
    viharn(P, Matrix())


def k_castle(P):  # cruciform throne hall with a mondop spire
    for i, w in enumerate((1.12, 1.0, .88)):
        box(P, (0, 0, .04 + i * .07), (w, w, .08), (STONE, PLASTER, PLASTER)[i])
        box(P, (0, 0, .075 + i * .07), (w + .02, w + .02, .018), GOLD)
    for rz in (0, 90):
        M = T(0, 0, .22, rz=rz)
        box(P, (0, 0, .17), (.36, .84, .34), PLASTER, M)
        for e in (-1, 1):
            E = M @ T(rz=0 if e < 0 else 180)
            for x in (-.15, .15):
                loft(P, [(0, .06, .06, x, -.43), (.34, .05, .05, x, -.43)], GOLD, 6, E)
            door(P, side(E, "f", .36, .84), .12, .24, TEAM_D, GOLD)
            for y in (-.28,):
                window(P, side(E, "r", .36, .84, .18, y), .06, .14, GOLD, TEAM_D)
        tileroof(P, M @ T(0, 0, .33), 1.0, .54, .26, hexc("2E8B57"), GOLD, 1.35, 3, 5, gable=GOLD_D, finial="thai", rowcols=[hexc("2E8B57"), TEAM, TEAM])
        tileroof(P, M @ T(0, 0, .45), .74, .4, .34, TEAM, GOLD, 1.5, 4, 4, gable=GOLD, finial="thai")
    for i in range(3):
        box(P, (0, -.6 - i * .05, .17 - i * .06), (.26, .06, .05), PLASTER)
        box(P, (.6 + i * .05, 0, .17 - i * .06), (.06, .26, .05), PLASTER)
    z = .92
    for i, w in enumerate((.4, .34, .28, .22, .17)):
        loft(P, [(z, w, w, 0, 0), (z + .05, w * .98, w * .98, 0, 0), (z + .085, w * .7, w * .7, 0, 0)], [TEAM if i % 2 == 0 else hexc("2E8B57"), GOLD], 4)
        for a in range(4):
            plate(P, [(-.035, 0), (.035, 0), (0, .09)], -.01, .01, GOLD, T(0, 0, z + .03, rz=a * 90) @ T(0, -w / 2, 0))
        z += .085
    loft(P, [(z, .11, .11, 0, 0), (z + .1, .13, .13, 0, 0), (z + .16, .07, .07, 0, 0), (z + .5, .008, .008, 0, 0)], GOLD, 8)


def chedi(P, M=None):
    M = M or Matrix()
    for i, w in enumerate((.44, .38, .32)):
        loft(P, [(i * .05, w, w, 0, 0), (i * .05 + .05, w * .95, w * .95, 0, 0)], PLASTER if i == 0 else GOLD, 8, M)
    loft(P, [(.15, .3, .3, 0, 0), (.24, .3, .3, 0, 0), (.36, .2, .2, 0, 0), (.42, .1, .1, 0, 0)], GOLD, 8, M)
    box(P, (0, 0, .45), (.12, .12, .06), GOLD_D, M)
    for i in range(5):
        w = .1 - i * .015
        loft(P, [(.48 + i * .04, w, w, 0, 0), (.515 + i * .04, w * .8, w * .8, 0, 0)], GOLD, 8, M)
    loft(P, [(.68, .035, .035, 0, 0), (.95, .004, .004, 0, 0)], GOLD, 6, M)


def k_garden(P):
    paving(P, [(.95, -.95), (.35, -.35), (-.1, .1)], hexc("E3D3A8"), 3)
    paving(P, [(.35, -.35), (.55, .3)], hexc("E3D3A8"), 4); paving(P, [(.35, -.35), (-.4, -.45)], hexc("E3D3A8"), 5)
    loft(P, [(0, .42, .34, .02, -.86), (.05, .4, .32, .02, -.86)], STONE, 8, caps=(None, hexc("3FA9D6")))
    for x, y in ((-.05, -.84), (.1, -.92)):
        for a in range(0, 360, 90):
            plate(P, [(-.02, 0), (.02, 0), (0, .07)], -.006, .006, hexc("FF8CC8"), T(x, y, .05, rz=a) @ T(rx=28))
    for x, y, s in ((-1.0, -.98, .9), (1.0, .98, 1.0), (.98, .28, .7)):
        chain(P, [(x, y, 0), (x + .02, y, .24 * s), (x + .05, y, .46 * s)], [.07, .05, .045], WOOD, 5)
        for a in range(0, 360, 60):
            plate(P, [(0, 0), (.1, .05), (.25, -.05), (.12, 0)], -.035, .035, hexc("3FA34A") if a % 120 else hexc("2C7F3D"), T(x + .05, y, .46 * s, rz=a))
    bush(P, -.98, .98, .08, hexc("4CAF50"), None, hexc("FF6FA5")); bush(P, .62, -.02, .06, hexc("4CAF50"), None, hexc("FFD34E"))


# ---------------------------------------------------------------- hemman: stabbur, log longhouse, stave church
LOG, LOG_D = hexc("7A4B2A"), hexc("54321C")


def logs(P, M, w, d, h, z=0, n=5, col=None):
    t = h / n
    box(P, (0, 0, z + h / 2), (w - .05, d - .05, h), LOG_D, M)
    for i in range(n):
        c = shade(col or LOG, 1.08 if i % 2 else .92); q = z + t * (i + .5)
        for s in (-1, 1):
            seg(P, (-w / 2 - .05, s * (d / 2 - .02), q), (w / 2 + .05, s * (d / 2 - .02), q), t * .98, t * .98, c, 6, M)
            seg(P, (s * (w / 2 - .02), -d / 2 - .05, q), (s * (w / 2 - .02), d / 2 + .05, q), t * .98, t * .98, c, 6, M)


def snowroof(P, M, L, W, H, rows=4, cols=4, finial="dragon", gable=None, c=1.0):
    tileroof(P, M, L, W, H, TEAM, hexc("E3C28A"), c, rows, cols, .035, gable=gable or LOG, finial=finial, rowcols=[TEAM] + [TEAM_D] * (rows - 1), tb=.05)
    # thick snow blanket with a ragged lower edge, on top of the courses
    R = rnd(int(L * 100 + W * 10))
    ln = math.hypot(W / 2, H); ox, oz, top = .085 * H / ln, .085 * W / 2 / ln, .085 * ln / (W / 2)   # constant thickness on any pitch
    for s in (-1, 1):
        n = 5
        for k in range(n):
            u = R.uniform(.2, .42); y0, y1 = -L / 2 * .94 + L * .94 * k / n, -L / 2 * .94 + L * .94 * (k + 1) / n
            (xa, za), (xb, zb) = roofprof(u, W, H, c), roofprof(1, W, H, c)
            hexa(P, [(s * xa, y0, za), (s * xa, y1, za), (0, y1, zb), (0, y0, zb)],
                 [(s * (xa + ox), y0, za + oz), (s * (xa + ox), y1, za + oz), (0, y1, zb + top), (0, y0, zb + top)], SNOWC if (k + (s > 0)) % 2 else shade(SNOWC, .93), M)


def chimney(P, M, x, y, z0, z1):
    box(P, (x, y, (z0 + z1) / 2), (.1, .1, z1 - z0), STONE_D, M); box(P, (x, y, z1), (.13, .13, .035), STONE, M); box(P, (x, y, z1 + .03), (.11, .11, .03), SNOWC, M)


def h1(P):       # stabbur: storehouse on stone feet, upper floor wider than the lower
    M = Matrix()
    for a in (-1, 1):
        for b in (-1, 1):
            loft(P, [(0, .11, .11, a * .19, b * .2), (.09, .07, .07, a * .19, b * .2), (.11, .14, .14, a * .19, b * .2), (.14, .14, .14, a * .19, b * .2)], [STONE, STONE_D, STONE])
    logs(P, M, .46, .48, .2, .14, 4)
    door(P, side(M, "f", .46, .48, .15), .12, .17, TEAM, hexc("E3C28A"))
    box(P, (0, 0, .36), (.64, .66, .045), hexc("9A6236"), M)
    frame_walls(P, M, .58, .6, .2, hexc("8A5530"), hexc("C99560"), .38, 5)
    window(P, side(M, "f", .58, .6, .49), .1, .09, hexc("E3C28A")); window(P, side(M, "r", .58, .6, .49), .1, .09, hexc("E3C28A"))
    snowroof(P, T(0, 0, .58), .84, .84, .42)
    for i in range(2):
        box(P, (0, -.34 - i * .07, .1 - i * .05), (.18, .07, .03), hexc("9A6236"), M)


def h2(P):       # log longhouse with chimney
    M = T(rz=90)
    box(P, (0, 0, .03), (.56, .86, .06), STONE_D, M)
    logs(P, M, .48, .78, .26, .05, 5)
    door(P, side(M, "l", .48, .78, .06, .12), .13, .2, TEAM, hexc("E3C28A"), STONE)
    window(P, side(M, "l", .48, .78, .19, -.18), .1, .09, hexc("E3C28A"), None, TEAM); window(P, side(M, "f", .48, .78, .19), .11, .1, hexc("E3C28A"), None, TEAM)
    snowroof(P, M @ T(0, 0, .3), 1.0, .74, .4, 4, 5)
    chimney(P, M, .14, .18, .42, .84)


def h3(P):       # steep A-frame
    M = Matrix()
    box(P, (0, 0, .03), (.66, .66, .06), STONE_D, M)
    snowroof(P, T(0, 0, .05), .7, .78, .84, 5, 4, "dragon", hexc("9A6236"))
    F = T(0, -.29, .06)
    door(P, F, .14, .22, TEAM, hexc("E3C28A"), STONE); window(P, F @ T(0, 0, .4), .13, .12, hexc("E3C28A"))
    box(P, (0, -.32, .29), (.34, .08, .03), hexc("E3C28A"))
    for s in (-1, 1):
        seg(P, (s * .24, -.5, 0), (s * .24, -.5, .06), .13, .13, LOG, 6)


def h4(P):       # three-storey guild house
    M = Matrix()
    box(P, (0, 0, .09), (.58, .58, .18), STONE, M)
    for x, z, w in ((-.18, .05, .14), (.02, .12, .16), (.2, .05, .12), (-.12, .14, .1)):
        box(P, (x, -.292, z), (w, .02, .06), shade(STONE_D, 1.1)); box(P, (.292, x, z), (.02, w, .06), shade(STONE_D, 1.1))
    door(P, side(M, "f", .58, .58), .14, .2, TEAM, hexc("E3C28A"), STONE_D)
    logs(P, M, .54, .54, .22, .18, 4)
    window(P, side(M, "f", .56, .56, .3)); window(P, side(M, "r", .56, .56, .3))
    box(P, (0, 0, .42), (.68, .68, .04), hexc("E3C28A"), M)
    frame_walls(P, M, .6, .6, .22, PLASTER, LOG_D, .44, 4)
    for k in "frl":
        for o in (-.15, .15):
            window(P, side(M, k, .6, .6, .56, o), .08, .1, LOG_D, None, TEAM)
    snowroof(P, T(0, 0, .66), .86, .86, .5)
    chimney(P, M, .2, .16, .8, 1.24)


def h_hall(P):   # mead hall
    M = Matrix()
    box(P, (0, 0, .04), (.86, 1.06, .08), STONE, M)
    logs(P, M, .56, .86, .26, .08, 5)
    for s in (-1, 1):
        for y in (-.4, -.13, .14, .41):
            seg(P, (s * .42, y, .08), (s * .3, y, .4), .05, .05, hexc("C99560"), 5, M)
            if y < .4:
                window(P, side(M, "r" if s > 0 else "l", .58, .86, .22, (y + .13) * 1), .07, .09, hexc("E3C28A"))
    door(P, side(M, "f", .56, .9, .08), .2, .26, TEAM, hexc("E3C28A"), STONE_D)
    for s in (-1, 1):
        loft(P, [(.08, .07, .07, s * .2, -.56), (.42, .055, .055, s * .2, -.56)], TEAM, 6, M)
    snowroof(P, T(0, .02, .34), 1.12, .98, .5, 5, 6)
    tileroof(P, T(0, -.52, .4), .22, .56, .3, TEAM, hexc("E3C28A"), 1, 3, 1, gable=LOG, finial="dragon")
    for s in (-1, 1):
        plate(P, [(s * .1 - .05, .0), (s * .1 + .05, 0), (s * .1, .12)], -.01, .01, ICE, T(0, -.475, .5))
    snowroof(P, T(0, .1, .76), .4, .34, .24, 3, 2)
    chimney(P, M, .24, .34, .5, 1.02)


def h_castle(P): # stave church in tiers, set in ice
    M = Matrix()
    box(P, (0, 0, .06), (1.14, 1.14, .12), STONE); box(P, (0, 0, .13), (1.04, 1.04, .03), SNOWC)
    frame_walls(P, M, .84, .84, .22, hexc("6B4226"), hexc("C99560"), .14, 6)
    door(P, side(M, "f", .84, .84, .14), .16, .2, TEAM, hexc("E3C28A")); door(P, side(M, "r", .84, .84, .14), .16, .2, TEAM, hexc("E3C28A"))
    def ring(z, w, h, c1, inner):     # hipped skirt roof
        for i in range(3):
            a, b = w + (inner - w) * i / 3, w + (inner - w) * (i + 1) / 3
            loft(P, [(z + h * i / 3, a + .03, a + .03, 0, 0), (z + h * i / 3 + .035, a + .03, a + .03, 0, 0), (z + h * (i + 1) / 3 + .01, b, b, 0, 0)], [shade(c1, .8), SNOWC if i == 2 else shade(c1, 1 - .1 * (i % 2))])
    ring(.36, 1.08, .2, TEAM, .66)
    for rz in (0, 90, -90, 180):
        tileroof(P, T(rz=rz) @ T(0, -.42, .38), .3, .38, .26, TEAM, hexc("E3C28A"), 1, 3, 1, gable=LOG, finial="dragon")
    frame_walls(P, M, .58, .58, .2, hexc("6B4226"), hexc("C99560"), .54, 4)
    for k in "fr":
        for o in (-.14, .14): window(P, side(M, k, .58, .58, .65, o), .08, .09, hexc("E3C28A"))
    ring(.74, .8, .22, TEAM, .4)
    frame_walls(P, M, .36, .36, .16, hexc("6B4226"), hexc("C99560"), .94, 3)
    snowroof(P, T(0, 0, 1.09), .54, .54, .3, 3, 3); tileroof(P, T(0, 0, 1.09, rz=90), .54, .54, .28, TEAM, hexc("E3C28A"), 1, 3, 3, finial="dragon")
    loft(P, [(1.32, .13, .13, 0, 0), (1.42, .13, .13, 0, 0), (1.44, .19, .19, 0, 0), (1.8, .01, .01, 0, 0)], [hexc("C99560"), TEAM, TEAM], 4)
    for x, y, w, h, a in ((-.56, .5, .2, .8, 12), (-.6, .2, .15, .5, 20), (.5, .56, .18, .62, -8), (-.56, -.52, .16, .5, 14), (.2, .6, .13, .4, 0)):
        crystal(P, x, y, 0, w, h, ICE if w < .19 else ICE_L, ry=-a, rx=a * .5)


def h_tower(P):  # watch tower with brazier
    for a in (-1, 1):
        for b in (-1, 1):
            seg(P, (a * .2, b * .2, 0), (a * .13, b * .13, .66), .055, .05, LOG, 5)
    for k in range(4):
        F = T(rz=k * 90)
        seg(P, (-.18, -.18, .12), (.14, -.15, .5), .035, .035, LOG_D, 4, F)
    box(P, (0, 0, .66), (.44, .44, .04), hexc("9A6236"))
    for k in range(4):
        box(P, (0, -.2, .75), (.42, .03, .12), LOG, T(rz=k * 90))
    for a in (-1, 1):
        for b in (-1, 1):
            box(P, (a * .19, b * .19, .82), (.035, .035, .3), LOG_D)
    loft(P, [(.96, .54, .54, 0, 0), (.99, .54, .54, 0, 0), (1.3, .02, .02, 0, 0)], [TEAM_D, TEAM]); loft(P, [(1.1, .37, .37, 0, 0), (1.34, .02, .02, 0, 0)], SNOWC)
    flame(P, 0, 0, .7, .13, .2, hexc("FF8A2A"), LIT)


def h_garden(P):
    paving(P, [(.95, -.95), (.35, -.35), (-.1, .1)], hexc("B7C2CC"), 3); paving(P, [(.35, -.35), (.5, .3)], hexc("B7C2CC"), 4); paving(P, [(.35, -.35), (-.4, -.45)], hexc("B7C2CC"), 5)
    for x, y, s in ((-1.0, -.98, .9), (1.0, 1.0, 1.0), (1.0, .28, .7), (-.98, 1.0, .8)):
        loft(P, [(0, .06, .06, x, y), (.12, .06, .06, x, y)], LOG_D, 5)
        for z, w in ((.08, .3), (.22, .24), (.35, .16)):
            loft(P, [(z * s, w * s, w * s, x, y), ((z + .12) * s, w * .5 * s, w * .5 * s, x, y), ((z + .24) * s, .01, .01, x, y)], [hexc("2C6E63"), SNOWC], 6)
    for i, (y, z) in enumerate(((-.1, .05), (0, .05), (.1, .05), (-.05, .13), (.05, .13))):     # firewood
        seg(P, (.0, -.86 + y, z), (.24, -.86 + y, z), .09, .09, LOG if i % 2 else hexc("9A6236"), 6)
    for z, w in ((0, .17), (.12, .13), (.22, .1)):                                             # snowman
        loft(P, [(z, w * .7, w * .7, .64, -.03), (z + w * .5, w, w, .64, -.03), (z + w * .95, w * .6, w * .6, .64, -.03)], SNOWC, 7)
    box(P, (.655, -.1, .275), (.02, .07, .02), hexc("FF8A2A"))


# ---------------------------------------------------------------- saharin: kasbah houses, domes, pyramid temple
MUD, MUD_D, MUD_L = hexc("D9A25F"), hexc("B47C40"), hexc("EFC98C")


def mud(P, M, w, d, h, z=0, col=None, parapet=True, taper=.95, beams=True):
    c = col or MUD
    loft(P, [(z, w, d, 0, 0), (z + h, w * taper, d * taper, 0, 0)], c, 4, M)
    W, D = w * taper, d * taper
    if parapet:
        for s in (-1, 1):
            box(P, (0, s * (D / 2 - .02), z + h + .03), (W, .04, .06), c, M); box(P, (s * (W / 2 - .02), 0, z + h + .03), (.04, D, .06), c, M)
        for a in (-1, 1):
            for b in (-1, 1):
                loft(P, [(z + h, .1, .1, a * (W / 2 - .03), b * (D / 2 - .03)), (z + h + .12, .06, .06, a * (W / 2 - .03), b * (D / 2 - .03))], shade(c, 1.08), 4, M)
    if beams:
        for k, L in (("f", W), ("r", D), ("l", D)):
            n = max(2, int(L / .13))
            for i in range(n):
                seg(P, (-L / 2 + L * (i + .5) / n, .02, h - .04), (-L / 2 + L * (i + .5) / n, -.05, h - .04), .03, .03, hexc("6B4226"), 5, side(M, k, w * (taper + .02), d * (taper + .02), z))


def arch(P, F, w=.12, h=.2, frame=None, col=None):
    q = [(-w / 2, 0), (w / 2, 0), (w / 2, h * .66), (w * .3, h * .88), (0, h), (-w * .3, h * .88), (-w / 2, h * .66)]
    plate(P, [(x * 1.36, z * 1.12) for x, z in q], -.02, .02, frame or CREAM, F); plate(P, q, -.034, .0, col or TURQ_D, F)


def slot(P, F, w=.05, h=.1, col=None):
    plate(P, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h * .3), (0, h * .55), (-w / 2, h * .3)], -.02, .01, col or hexc("5A3A1E"), F)


def dome(P, M, w, z, col, h=1.0):
    loft(P, [(z, w, w, 0, 0), (z + w * .2 * h, w * 1.06, w * 1.06, 0, 0), (z + w * .46 * h, w * .84, w * .84, 0, 0), (z + w * .66 * h, w * .42, w * .42, 0, 0), (z + w * .8 * h, .03, .03, 0, 0)],
         [col, shade(col, 1.1), col, shade(col, 1.1)], 8, M)
    loft(P, [(z + w * .76 * h, .035, .035, 0, 0), (z + w * .82 * h, .05, .05, 0, 0), (z + w * .82 * h + .12, .005, .005, 0, 0)], GOLD, 6, M)


def awning(P, F, w, dp, c1, c2):
    for i in range(5):
        x0, x1 = -w / 2 + w * i / 5, -w / 2 + w * (i + 1) / 5
        hexa(P, [(x0, 0, 0), (x1, 0, 0), (x1, -dp, -.09), (x0, -dp, -.09)], [(x0, 0, .02), (x1, 0, .02), (x1, -dp, -.07), (x0, -dp, -.07)], c1 if i % 2 == 0 else c2, F)
    for s in (-1, 1):
        box(P, (s * (w / 2 - .02), -dp + .01, -.09 - .1), (.02, .02, .22), hexc("6B4226"), F)


def s1(P):       # courtyard house: two volumes, outside stair, awning
    mud(P, T(-.08, .08, 0), .56, .56, .32)
    mud(P, T(-.16, .16, 0), .32, .34, .22, .32, MUD_L)
    door(P, T(-.12, -.2, 0), .13, .2, TURQ, CREAM)
    awning(P, T(-.12, -.2, .28), .3, .17, TEAM, CREAM)
    for i in range(6):
        box(P, (.255, -.18 + i * .075, .025 + i * .026), (.12, .08, .05 + i * .052), MUD_D)
    slot(P, T(-.16, -.015, .45)); slot(P, T(.0, .16, .45, rz=90)); slot(P, T(.19, .22, .24, rz=90)); slot(P, T(.09, -.2, .2))


def s2(P):       # white dome house
    M = Matrix()
    mud(P, M, .64, .64, .3, 0, PLASTER, True, .96, False)
    loft(P, [(.3, .46, .46, 0, 0), (.4, .44, .44, 0, 0)], PLASTER, 8); dome(P, M, .46, .4, TURQ)
    arch(P, side(M, "f", .63, .63), .15, .23, TEAM, hexc("6B4226"))
    for k, o in (("f", -.2), ("f", .2), ("r", -.16), ("r", .16), ("l", 0)):
        arch(P, side(M, k, .625, .625, .1, o), .07, .13, TURQ, hexc("2B5F7A"))
    box(P, (0, 0, .275), (.655, .655, .03), TEAM)


def s3(P):       # beehive cluster
    for x, y, w, h in ((-.14, .14, .5, .66), (.22, -.02, .36, .44), (-.18, -.26, .3, .36)):
        M = T(x, y, 0)
        loft(P, [(0, w, w, 0, 0), (h * .34, w * .96, w * .96, 0, 0), (h * .66, w * .68, w * .68, 0, 0), (h * .9, w * .3, w * .3, 0, 0), (h, w * .12, w * .12, 0, 0)], [MUD, MUD_L, MUD, MUD_D], 9, M)
        for a in range(0, 360, 60):
            seg(P, (math.cos(math.radians(a)) * w * .4, math.sin(math.radians(a)) * w * .4, h * .5), (math.cos(math.radians(a)) * w * .52, math.sin(math.radians(a)) * w * .52, h * .52), .025, .025, hexc("6B4226"), 4, M)
        arch(P, T(x, y - w * .49, 0), .11, .17, CREAM, hexc("6B4226"))
        arch(P, T(x + w * .49, y, .03, rz=90), .07, .11, TEAM, hexc("6B4226"))


def s4(P):       # kasbah tower house
    M = Matrix()
    mud(P, M, .7, .6, .26)
    mud(P, T(-.1, .06, 0), .44, .44, .84, 0, MUD_L, True, .84)
    for z in (.36, .52, .68):
        for o in (-.08, .08):
            slot(P, T(-.1 + o, .06 - .215 + z * .036, z)); slot(P, T(-.1 + .215 - z * .036, .06 + o, z, rz=90))
    for i in range(4):                      # carved band
        plate(P, [(-.04, 0), (0, .05), (.04, 0), (0, -.05)], -.015, .01, TEAM, T(-.1 - .13 + i * .087, .06 - .186, .765))
        plate(P, [(-.04, 0), (0, .05), (.04, 0), (0, -.05)], -.015, .01, TEAM, T(.09, .06 - .13 + i * .087, .765, rz=90))
    door(P, side(M, "f", .7, .6, 0, .12), .14, .2, TURQ, CREAM); awning(P, T(.12, -.3, .27), .28, .16, TURQ, CREAM); slot(P, side(M, "r", .7, .6, .15, 0))


def pylon(P, M, w=.26, h=.5):
    loft(P, [(0, w, .2, 0, 0), (h, w * .8, .14, 0, 0)], MUD_L, 4, M)
    loft(P, [(h, w * .92, .2, 0, 0), (h + .05, w * .98, .23, 0, 0)], TURQ, 4, M); box(P, (0, 0, h + .06), (w, .24, .025), GOLD, M)
    plate(P, [(-w * .2, h * .3), (w * .2, h * .3), (w * .16, h * .8), (-w * .16, h * .8)], -.105, -.07, TEAM, M @ T(rx=-3))


def s_hall(P):   # small temple: pylons, columns, roof slab
    box(P, (0, 0, .03), (.9, 1.02, .06), MUD_D)
    box(P, (0, .14, .25), (.66, .62, .38), MUD_L); box(P, (0, .14, .45), (.74, .7, .04), TURQ); box(P, (0, .14, .48), (.76, .72, .025), GOLD)
    mud(P, T(0, .2, 0), .38, .38, .18, .49, MUD, False, .95, False); dome(P, T(0, .2, 0), .32, .67, TEAM, .9)
    for s in (-1, 1):
        for y in (-.02, .16, .34):
            loft(P, [(.06, .07, .07, s * .37, y), (.36, .055, .055, s * .37, y), (.4, .1, .1, s * .37, y), (.43, .1, .1, s * .37, y)], [CREAM, TEAM, TURQ], 7)
        pylon(P, T(s * .25, -.32, .06), .32, .5)
        loft(P, [(.06, .08, .08, s * .4, -.47), (.5, .05, .05, s * .4, -.47), (.58, .004, .004, s * .4, -.47)], [MUD_L, GOLD])
    box(P, (0, -.3, .42), (.24, .14, .08), MUD_L); box(P, (0, -.3, .47), (.26, .18, .025), GOLD)
    plate(P, [(-.1, 0), (0, .05), (.1, 0), (0, -.05)], -.02, .01, GOLD, T(0, -.375, .42))
    arch(P, T(0, -.24, .06), .15, .3, GOLD, hexc("5A3A1E"))


def s_castle(P): # stepped pyramid with golden cap and gate temple
    n = 9
    for i in range(n):
        w = 1.16 - i * .115; z = i * .105
        loft(P, [(z, w, w, -.02, .02), (z + .105, w - .035, w - .035, -.02, .02)], shade(MUD_L if i % 2 else MUD, 1))
        if i % 3 == 2: box(P, (-.02, .02, z + .1), (w - .015, w - .015, .018), TURQ)
    loft(P, [(n * .105, .2, .2, -.02, .02), (n * .105 + .26, .004, .004, -.02, .02)], GOLD)
    for i in range(12):
        box(P, (-.02, -.6 + i * .04, .03 + i * .062), (.2, .06, .07), CREAM);
    for s in (-1, 1):
        plate(P, [(-.62, 0), (-.5, .0), (-.06, .74), (-.1, .8)], -.02, .02, MUD_D, T(-.02 + s * .125, 0, 0, rz=90))
        pylon(P, T(-.02 + s * .23, -.64, 0), .24, .36)
        loft(P, [(0, .11, .11, s * .52, -.6), (.05, .11, .11, s * .52, -.6), (.06, .075, .075, s * .52, -.6), (.62, .05, .05, s * .52, -.6), (.72, .004, .004, s * .52, -.6)], [MUD_D, MUD_D, CREAM, GOLD])
    box(P, (-.02, -.64, .3), (.24, .12, .06), TURQ); box(P, (-.02, -.64, .34), (.26, .16, .025), GOLD)
    arch(P, T(.565, .02, 0, rz=90), .16, .24, GOLD, hexc("5A3A1E"))
    loft(P, [(.95, .001, .001, -.02, .02), (.96, .32, .32, -.02, .02), (.985, .3, .3, -.02, .02)], TEAM)


def s_tower(P):  # slim prayer tower
    loft(P, [(0, .36, .36, 0, 0), (.1, .32, .32, 0, 0)], MUD_D); loft(P, [(.1, .28, .28, 0, 0), (.72, .22, .22, 0, 0)], PLASTER)
    for z in (.26, .46): slot(P, T(0, -.13 + z * .03, z), .06, .12, TURQ_D); slot(P, T(.13 - z * .03, 0, z, rz=90), .06, .12, TURQ_D)
    box(P, (0, 0, .62), (.245, .245, .03), TEAM); box(P, (0, 0, .74), (.34, .34, .04), GOLD)
    for a in (-1, 1):
        for b in (-1, 1): box(P, (a * .1, b * .1, .84), (.03, .03, .18), CREAM)
    box(P, (0, 0, .94), (.28, .28, .03), CREAM); dome(P, Matrix(), .23, .95, TURQ, 1.15)


def s_garden(P):
    paving(P, [(.95, -.95), (.35, -.35), (-.1, .1)], hexc("C99A5C"), 3); paving(P, [(.35, -.35), (.5, .3)], hexc("C99A5C"), 4); paving(P, [(.35, -.35), (-.4, -.45)], hexc("C99A5C"), 5)
    loft(P, [(0, .46, .36, .0, -.86), (.045, .42, .32, .0, -.86)], MUD_D, 7, caps=(None, hexc("2FB7D6")))
    for x, y, s in ((-.24, -1.0, .9), (.2, -1.0, .7), (1.0, 1.0, 1.0), (-1.0, .98, .8)):
        chain(P, [(x, y, 0), (x - .03, y, .24 * s), (x, y, .5 * s)], [.07, .05, .045], hexc("9A6B3A"), 5)
        for a in range(0, 360, 60):
            plate(P, [(0, 0), (.1, .05), (.25, -.07), (.12, 0)], -.035, .035, hexc("6FA53A") if a % 120 else hexc("55852E"), T(x, y, .5 * s, rz=a))
    for x, y, s in ((.62, .02, 1), (.73, .06, .8), (.67, -.09, .7)):
        loft(P, [(0, .06 * s, .06 * s, x, y), (.06 * s, .12 * s, .12 * s, x, y), (.12 * s, .06 * s, .06 * s, x, y), (.15 * s, .08 * s, .08 * s, x, y)], hexc("B5562E"), 7)


# ---------------------------------------------------------------- hedprai: mushroom cottages
STEM, STEM_D = hexc("F6E8CB"), hexc("DDC79C")


def mcap(P, M, z, w, col, h=None, spots=CREAM, n=11):
    mush(P, M, z, w, col, h or w * .44, spots, n, STEM_D)


def stem(P, M, w, h, n=9, bulge=1.0):
    """plump foot, timber beams set into the plaster, frill under the cap"""
    loft(P, [(0, w * 1.12, w * 1.12, 0, 0), (h * .1, w * 1.2, w * 1.2, 0, 0), (h * .4, w * 1.06, w * 1.06, 0, 0), (h, w * .8, w * .8, 0, 0)], [STONE, STEM, shade(STEM, .97)], n, M)
    loft(P, [(h * .72, w * 1.12, w * 1.12, 0, 0), (h * .76, w * 1.16, w * 1.16, 0, 0), (h * .96, w * .84, w * .84, 0, 0)], [STEM_D, CREAM], n, M)
    for a in (-128, -52, 38, 142): seg(P, (math.cos(math.radians(a)) * w * .59, math.sin(math.radians(a)) * w * .59, h * .08), (math.cos(math.radians(a)) * w * .48, math.sin(math.radians(a)) * w * .48, h * .72), .045, .04, WOOD, 4, M)


def pennant(P, x, y, h):
    box(P, (x, y, h / 2), (.025, .025, h), WOOD_D); loft(P, [(h, .05, .05, x, y), (h + .06, .01, .01, x, y)], hexc("F2C14A"), 5)
    plate(P, [(0, 0), (.2, -.03), (.15, -.08), (.2, -.14), (0, -.16)], -.012, .012, TEAM, T(x, y, h - .02, rz=-45))


def rdoor(P, F, w=.15, h=.22):
    q = [(-w / 2, 0), (w / 2, 0), (w / 2, h * .55), (w * .36, h * .84), (0, h), (-w * .36, h * .84), (-w / 2, h * .55)]
    plate(P, [(x * 1.34, z * 1.13) for x, z in q], -.03, .05, WOOD_D, F); plate(P, q, -.045, .0, hexc("B8743A"), F)
    for x in (-w * .17, w * .17): box(P, (x, -.047, h * .42), (.008, .008, h * .7), WOOD_D, F)
    box(P, (w * .3, -.055, h * .42), (.022, .02, .022), GOLD, F); loft(P, [(0, .28, .16, 0, -.08), (.025, .24, .14, 0, -.08)], STONE, 7, F)


def rwin(P, F, r=.06):
    loft(P, [(-.05, r * 2.6, r * 2.6, 0, 0), (.025, r * 2.5, r * 2.5, 0, 0)], WOOD_D, 8, F @ T(rx=90)); loft(P, [(0, r * 1.9, r * 1.9, 0, 0), (.036, r * 1.8, r * 1.8, 0, 0)], LIT, 8, F @ T(rx=90))
    box(P, (0, -.04, 0), (.014, .014, r * 1.8), WOOD_D, F); box(P, (0, -.04, 0), (r * 1.8, .014, .014), WOOD_D, F)


def pipe(P, M, x, y, z):
    chain(P, [(x, y, z), (x + .04, y, z + .13), (x + .02, y, z + .22)], [.075, .07, .065], hexc("9A5A3A"), 6, M); loft(P, [(z + .21, .1, .1, x + .02, y), (z + .25, .1, .1, x + .02, y)], hexc("6B3A26"), 6, M)


def dormer(P, M, z, r):
    F = M @ T(0, -r, z)
    box(P, (0, .08, .05), (.16, .2, .14), STEM, F); rwin(P, F @ T(0, -.02, .055), .045); tileroof(P, F @ T(0, .06, .11), .26, .25, .12, CAP2, WOOD_D, 1, 2, 2, gable=STEM_D)


def m1(P):
    M = Matrix()
    stem(P, M, .5, .36); mcap(P, M, .34, .86, CAPR)
    rdoor(P, T(0, -.27, 0)); rwin(P, T(.25, -.02, .2, rz=90)); rwin(P, T(-.25, 0, .2, rz=-90))
    pipe(P, M, .16, .14, .62); dormer(P, T(rz=52), .46, .36)


def m2(P):       # two caps joined by a little bridge
    A, B = T(-.2, .16, 0), T(.27, -.12, 0)
    stem(P, A, .4, .5); mcap(P, A, .48, .7, CAP2); stem(P, B, .34, .3); mcap(P, B, .28, .56, CAPR)
    rdoor(P, A @ T(0, -.21, 0), .13, .2); rwin(P, A @ T(.2, 0, .32, rz=90), .05); rwin(P, A @ T(0, -.19, .34), .05); rdoor(P, B @ T(.0, -.18, 0), .11, .17); rwin(P, B @ T(.175, 0, .16, rz=90), .045)
    pipe(P, A, -.1, .12, .74)


def m3(P):       # hollow stump with a leaf-shingle roof
    bark = hexc("7F5230")
    loft(P, [(0, .72, .72, 0, 0), (.08, .58, .58, 0, 0), (.34, .5, .5, 0, 0)], [shade(bark, .8), bark], 9)
    for a in range(0, 360, 60):
        q = math.radians(a + 25); seg(P, (math.cos(q) * .2, math.sin(q) * .2, .16), (math.cos(q) * .44, math.sin(q) * .44, 0), .14, .05, shade(bark, .85), 5)
    for i in range(4):
        w0, z = .78 - i * .19, .32 + i * .13
        for a in range(0, 360, 36):
            plate(P, [(-.09 + i * .015, 0), (0, -.07), (.09 - i * .015, 0), (.05 - i * .01, .15), (-.05 + i * .01, .15)], -.015, .015, shade(LEAF if i % 2 else LEAF_D, .9 + (a // 36 % 3) * .1), T(rz=a + i * 18) @ T(0, -w0 / 2, z, rx=-38))
        loft(P, [(z, w0 * .9, w0 * .9, 0, 0), (z + .13, max(.04, w0 * .9 - .2), max(.04, w0 * .9 - .2), 0, 0)], LEAF_D, 10)
    chain(P, [(0, 0, .8), (.03, 0, .94), (.1, 0, 1.0)], [.05, .035, .02], bark, 5)
    rdoor(P, T(0, -.27, 0)); rwin(P, T(.26, 0, .2, rz=90), .05)
    cap(P, .32, -.3, .1, .16, CAP2, CREAM, None, .09); loft(P, [(0, .05, .05, .32, -.3), (.12, .04, .04, .32, -.3)], STEM, 6)


def m4(P):       # tall twisted tower mushroom
    M = Matrix()
    chain(P, [(0, 0, 0), (-.03, .02, .3), (.03, 0, .62), (0, .02, .86)], [.52, .4, .34, .3], STEM, 9)
    loft(P, [(0, .62, .62, 0, 0), (.06, .52, .52, 0, 0)], STEM_D, 9)
    mcap(P, T(.0, .02, 0), .84, .76, CAPR, .46); mcap(P, T(.24, -.1, 0), .42, .34, CAP2, .17, CREAM, 8); mcap(P, T(-.22, -.08, 0), .6, .3, CAP2, .15, CREAM, 8)
    rdoor(P, T(0, -.25, 0)); rwin(P, T(-.02, -.19, .38), .05); rwin(P, T(.19, .02, .62, rz=90), .05); rwin(P, T(.03, -.175, .68), .045)
    for i in range(5): box(P, (math.cos(-1.2 + i * .42) * .27, math.sin(-1.2 + i * .42) * .27, .06 + i * .06), (.12, .1, .025), WOOD)


def m_hall(P):
    M = Matrix(); pennant(P, .44, -.3, .9); pennant(P, -.44, -.3, .9)
    stem(P, M, .7, .46, 11); mcap(P, M, .44, 1.12, CAPR, .5, CREAM, 12)
    rdoor(P, T(0, -.38, 0), .2, .28)
    for a in (-55, 55): rwin(P, T(rz=a) @ T(0, -.35, .24), .06)
    rwin(P, T(.35, 0, .24, rz=90), .06)
    stem(P, T(0, 0, .84), .3, .24); mcap(P, T(0, 0, .84), .22, .56, CAP2, .32); rwin(P, T(0, -.14, .96), .045); rwin(P, T(.14, 0, .96, rz=90), .045)
    dormer(P, T(rz=30), .56, .46); dormer(P, T(rz=75), .56, .46); pipe(P, M, -.3, .2, .72)


def m_castle(P): # the elder mushroom
    M = Matrix()
    loft(P, [(0, 1.0, 1.0, 0, 0), (.06, .86, .86, 0, 0), (.3, .58, .58, 0, 0), (.8, .46, .46, 0, 0), (1.1, .44, .44, 0, 0)], [hexc("6FA53A"), STEM_D, STEM, STEM], 11)
    for a in range(0, 360, 60):
        q = math.radians(a); chain(P, [(math.cos(q) * .24, math.sin(q) * .24, .26), (math.cos(q) * .44, math.sin(q) * .44, .08), (math.cos(q) * .58, math.sin(q) * .58, 0)], [.16, .12, .04], STEM_D, 5)
    mcap(P, M, 1.02, 1.16, CAPR, .56, CREAM, 12)
    stem(P, T(0, 0, 1.5), .26, .2); mcap(P, T(0, 0, 1.5), .18, .5, CAP2, .34); loft(P, [(2.0, .03, .03, 0, 0), (2.04, .08, .08, 0, 0), (2.1, .01, .01, 0, 0)], GOLD, 6)
    rdoor(P, T(0, -.36, .05), .2, .28)
    for a, z in ((10, .52), (62, .66), (100, .46), (-40, .7), (24, .84)): rwin(P, T(rz=a) @ T(0, -.265 + (z - .4) * .05, z), .05)
    for i in range(13):                 # spiral stair with balcony
        a = math.radians(-60 + i * 17); r = .37 - i * .004
        box(P, (0, 0, 0), (.2, .1, .03), WOOD, T(math.cos(a) * r, math.sin(a) * r, .12 + i * .052, rz=math.degrees(a)))
    for a, z, w, c in ((-100, .56, .42, CAP2), (35, .4, .36, CAP2), (150, .6, .44, CAP2)):
        q = math.radians(a); mcap(P, T(math.cos(q) * .32, math.sin(q) * .32, 0), z, w, c, w * .42, CREAM, 8)
    for a in (-75, -15, 45):            # lanterns
        q = math.radians(a); x, y = math.cos(q) * .5, math.sin(q) * .5
        box(P, (x, y, .87), (.01, .01, .14), WOOD_D); loft(P, [(.72, .04, .04, x, y), (.76, .08, .08, x, y), (.81, .04, .04, x, y)], LIT, 6)


def m_tower(P):
    pennant(P, .2, -.16, .62)
    loft(P, [(0, .3, .3, 0, 0), (.1, .22, .22, 0, 0), (.6, .16, .16, 0, 0)], STEM, 8); mcap(P, Matrix(), .58, .46, CAP2, .28, CREAM, 9)
    loft(P, [(.34, .3, .3, 0, 0), (.37, .3, .3, 0, 0)], WOOD, 8)
    for a in range(0, 360, 45): box(P, (0, -.14, .42), (.02, .02, .1), WOOD_D, T(rz=a))
    rwin(P, T(0, -.085, .48), .035); rdoor(P, T(0, -.14, 0), .1, .16)
    loft(P, [(.86, .05, .05, 0, 0), (.9, .11, .11, 0, 0), (.98, .01, .01, 0, 0)], LIT, 6)


def m_garden(P):
    paving(P, [(.95, -.95), (.35, -.35), (-.1, .1)], hexc("C9B27C"), 3); paving(P, [(.35, -.35), (.5, .3)], hexc("C9B27C"), 4); paving(P, [(.35, -.35), (-.4, -.45)], hexc("C9B27C"), 5)
    for x, y, s, c in ((-1.0, -.98, 1.0, CAP2), (-.86, -1.02, .6, CAPR), (1.0, 1.0, 1.1, CAPR), (.98, .3, .7, CAP2), (.86, .24, .45, CAPR), (-1.0, 1.0, .8, CAPR)):
        loft(P, [(0, .1 * s, .1 * s, x, y), (.22 * s, .06 * s, .06 * s, x, y)], STEM, 6); cap(P, x, y, .18 * s, .28 * s, c, CREAM, CREAM, .15 * s, None, 7)
    for i in range(5):
        box(P, (-.14 + i * .1, -.8, .07), (.03, .02, .14), WOOD)
    for z in (.05, .1): box(P, (.06, -.8, z), (.46, .015, .02), WOOD_D)
    for i, c in enumerate((hexc("FF8CC8"), LIT, hexc("FF8CC8"), WHITE)): bush(P, -.1 + i * .11, -.93, .04, LEAF_D, None, c)


# ---------------------------------------------------------------- takhon: haunted timber houses, spirit shrines, mask temple
GW, GW_D, GLOW = hexc("5E3D33"), hexc("3D2724"), hexc("FFDf8A".upper())


def groof(P, M, L, W, H, rows=4, cols=4, c=1.6):
    tileroof(P, M, L, W, H, TEAM, GOLD, c, rows, cols, .04, gable=GW_D, finial="ghost", tb=.05)


def lantern(P, x, y, z, M=None, c=None):
    M = M or Matrix()
    box(P, (x, y, z + .07), (.01, .01, .08), INK, M); loft(P, [(z - .05, .035, .035, x, y), (z, .075, .075, x, y), (z + .045, .035, .035, x, y)], c or CAP2, 6, M)


def t1(P):       # crooked cottage, leaning upper floor
    M = Matrix()
    box(P, (0, 0, .03), (.6, .62, .06), STONE_D)
    frame_walls(P, M, .5, .52, .24, GW, INK, .05, 4)
    door(P, side(M, "f", .5, .52, .05), .13, .19, TEAM_D, GOLD, STONE_D); window(P, side(M, "r", .5, .52, .18, .1), .09, .1, INK, GLOW)
    K = T(.02, 0, .29, ry=5)
    box(P, (0, 0, 0), (.62, .64, .04), INK, K); frame_walls(P, K, .54, .56, .2, hexc("7A5140"), INK, .02, 4)
    window(P, side(K, "f", .54, .56, .12), .12, .1, INK, GLOW); window(P, side(K, "r", .54, .56, .12), .1, .1, INK, GLOW)
    groof(P, K @ T(0, 0, .21), .84, .84, .56, 5)
    for s in (-1, 1): lantern(P, s * .2, -.4, .24)


def t2(P):       # row of spirit houses on pillars, as in roadside shrines
    box(P, (0, 0, .03), (.86, .66, .06), STONE);
    for x, y, s, h in ((-.22, .1, 1.0, .42), (.24, .04, .8, .32), (.0, -.2, .62, .22)):
        M = T(x, y, .05)
        loft(P, [(0, .16 * s, .16 * s, 0, 0), (.05, .09 * s, .09 * s, 0, 0), (h, .08 * s, .08 * s, 0, 0), (h + .03, .16 * s, .16 * s, 0, 0)], PLASTER, 4, M)
        K = M @ T(0, 0, h + .03, s=s)
        box(P, (0, 0, .015), (.4, .4, .03), GOLD_D, K); box(P, (0, 0, .11), (.24, .24, .16), PLASTER, K)
        for k in "fr": plate(P, [(-.06, 0), (.06, 0), (.06, .08), (0, .13), (-.06, .08)], -.015, .01, GLOW, side(K, k, .24, .24, .04))
        for a in (-1, 1):
            for b in (-1, 1): box(P, (a * .16, b * .16, .11), (.025, .025, .17), GOLD, K)
        tileroof(P, K @ T(0, 0, .19), .5, .46, .16, TEAM, GOLD, 1.2, 2, 3, finial="ghost"); tileroof(P, K @ T(0, 0, .28), .34, .32, .26, TEAM, GOLD, 1.5, 3, 2, gable=GOLD, finial="ghost")
        loft(P, [(.52, .05, .05, 0, 0), (.74, .005, .005, 0, 0)], GOLD, 5, K)
    for i in range(5):
        loft(P, [(.06, .05, .05, -.3 + i * .15, -.29), (.12, .07, .07, -.3 + i * .15, -.29)], CAP2 if i % 2 else LIT, 6)


def t3(P):       # mask gate house
    M = Matrix()
    box(P, (0, .06, .03), (.68, .6, .06), STONE_D); frame_walls(P, T(0, .08, 0), .5, .44, .42, GW, INK, .05, 4)
    F = Part("m"); mask_face(F, .46, .07, .5, 0, .8); P.add(F.v, F.f, F.c, T(0, -.2, .0))
    window(P, side(T(0, .08, 0), "r", .5, .44, .28), .1, .12, INK, GLOW); window(P, side(T(0, .08, 0), "l", .5, .44, .28), .1, .12, INK, GLOW)
    groof(P, T(0, .04, .5), .74, .82, .5, 4)
    for s in (-1, 1): lantern(P, s * .33, -.24, .36)


def t4(P):       # leaning three-storey pagoda of ill repute
    box(P, (0, 0, .03), (.62, .62, .06), STONE_D); K = T(0, 0, .05)
    for i, (w, h, lean) in enumerate(((.5, .26, 0), (.42, .22, -4), (.34, .2, 7))):
        K = K @ T(ry=lean)
        frame_walls(P, K, w, w, h, GW if i % 2 == 0 else hexc("7A5140"), INK, 0, 3)
        if i == 0: door(P, side(K, "f", w, w), .13, .19, TEAM_D, GOLD, STONE_D)
        else: window(P, side(K, "f", w, w, h * .55), .1, .1, INK, GLOW)
        window(P, side(K, "r", w, w, h * .55), .1, .1, INK, GLOW)
        if i < 2:
            for q in range(3):
                a = w + .34 - q * .11; b = a - .11
                loft(P, [(h - .03 + q * .045, a, a, 0, 0), (h + .0 + q * .045, a, a, 0, 0), (h + .03 + q * .045, b, b, 0, 0)], [GOLD_D if q == 0 else TEAM_D, shade(TEAM, 1 - q * .08)], 4, K)
            for a in range(4): chain(P, [(w * .5 + .14, w * .5 + .14, h), (w * .5 + .2, w * .5 + .2, h + .08), (w * .5 + .18, w * .5 + .18, h + .15)], [.05, .03, .005], GOLD, 4, K @ T(rz=a * 90))
            K = K @ T(0, 0, h + .06)
        else: groof(P, K @ T(0, 0, h), .56, .58, .5, 5, 3)


def t_hall(P):   # haunted viharn
    M = Matrix()
    box(P, (0, 0, .04), (.82, 1.0, .08), STONE_D); box(P, (0, 0, .1), (.74, .92, .05), INK)
    frame_walls(P, M, .54, .72, .34, hexc("7A5140"), INK, .12, 5)
    for k in "rl":
        for o in (-.22, 0, .22): plate(P, [(-.045, 0), (.045, 0), (.045, .12), (0, .19), (-.045, .12)], -.025, .01, GLOW, side(M, k, .54, .72, .19, o))
    F = Part("m"); mask_face(F, .4, .13, .44, 0, .66); P.add(F.v, F.f, F.c, T(0, -.42, 0))
    for x in (-.3, .3): loft(P, [(.12, .07, .07, x, -.46), (.46, .055, .055, x, -.46)], GOLD, 6)
    groof(P, T(0, 0, .46), 1.04, .92, .3, 3, 5, 1.3); groof(P, T(0, .02, .6), .8, .6, .46, 4, 4); groof(P, T(0, .04, .76), .54, .42, .48, 4, 3)
    for s in (-1, 1): lantern(P, s * .38, -.5, .36, None, LIT)


def t_castle(P): # temple of the great mask
    for i, w in enumerate((1.16, 1.04)): loft(P, [(i * .07, w, w, 0, 0), (i * .07 + .07, w - .04, w - .04, 0, 0)], (STONE_D, INK)[i])
    M = T(0, 0, .14); frame_walls(P, M, .74, .74, .72, GW, INK, 0, 5)
    for rz in (0, 90):
        F = Part("m"); mask_face(F, .62, .02, .72, 0, 1.1); P.add(F.v, F.f, F.c, T(rz=rz) @ T(0, -.45, .14))
    for q in range(3):
        a = 1.06 - q * .15; loft(P, [(.86 + q * .055, a, a, 0, 0), (.9 + q * .055, a, a, 0, 0), (.95 + q * .055, a - .15, a - .15, 0, 0)], [GOLD_D if q == 0 else TEAM_D, shade(TEAM, 1 - q * .07)])
    for a in range(4): chain(P, [(.5, .5, .9), (.62, .62, .98), (.6, .6, 1.14)], [.09, .06, .008], GOLD, 5, T(rz=a * 90))
    frame_walls(P, T(0, 0, 1.02), .46, .46, .2, hexc("7A5140"), INK, 0, 3)
    for k in "fr": window(P, side(T(0, 0, 1.02), k, .46, .46, .11), .12, .12, INK, GLOW)
    for rz in (0, 90): groof(P, T(0, 0, 1.2, rz=rz), .74, .54, .42, 4, 4)
    loft(P, [(1.56, .16, .16, 0, 0), (1.62, .2, .2, 0, 0), (1.66, .1, .1, 0, 0), (2.05, .008, .008, 0, 0)], GOLD, 6)
    for x, y in ((-.53, -.53), (.53, .53), (.53, -.53)):
        loft(P, [(.07, .13, .13, x, y), (.24, .09, .09, x, y), (.26, .16, .16, x, y), (.3, .16, .16, x, y)], INK, 6); flame(P, x, y, .3, .15, .32, CY, CY_L)


def t_tower(P):  # bone-white pole with banners and spirit fire
    loft(P, [(0, .32, .32, 0, 0), (.07, .28, .28, 0, 0)], STONE_D, 6); chain(P, [(0, 0, .05), (.02, 0, .4), (-.02, 0, .8)], [.1, .08, .06], INK, 6)
    for z, c, s in ((.72, TEAM, 1), (.52, GOLD, -1), (.34, CAP2, 1)):
        plate(P, mirror_pts([(.02, 0), (.3, -.02), (.24, -.07), (.3, -.13), (.02, -.14)], s), -.01, .01, c, T(0, 0, z, rz=-40))
    F = Part("m"); mask_face(F, .34, 0, .44, 0, .6); P.add(F.v, F.f, F.c, T(-.02, -.07, .72)); basket(P, 1.14, .3, .58, .2)


def t_garden(P):
    paving(P, [(.95, -.95), (.35, -.35), (-.1, .1)], hexc("9C93C9"), 3); paving(P, [(.35, -.35), (.5, .3)], hexc("9C93C9"), 4); paving(P, [(.35, -.35), (-.4, -.45)], hexc("9C93C9"), 5)
    for x, y, s in ((-1.0, -.98, .9), (1.0, 1.0, 1.0), (-1.0, 1.0, .8)):
        chain(P, [(x, y, 0), (x + .03, y, .2 * s), (x - .03, y, .4 * s)], [.09, .07, .045], INK, 5)
        for a, h in ((20, .18), (150, .24), (270, .14)):
            q = math.radians(a); ex, ey, ez = x + math.cos(q) * .14, y + math.sin(q) * .14, (.36 + h) * s
            seg(P, (x - .02, y, .34 * s), (ex, ey, ez), .04, .015, INK, 4); loft(P, [(ez - .05, .02, .02, ex, ey), (ez + .02, .2, .2, ex, ey), (ez + .1, .02, .02, ex, ey)], hexc("A98BE0") if a != 150 else hexc("CDB6F2"), 5)
    for x, y, h, r in ((-.12, -.86, .2, 6), (.08, -.92, .15, -8), (.02, -.72, .12, 4)):
        plate(P, [(-.06, 0), (.06, 0), (.06, h * .7), (0, h), (-.06, h * .7)], -.02, .02, STONE, T(x, y, 0, ry=r), STONE_D)
    flame(P, .64, .0, .0, .1, .2, CY, CY_L); flame(P, .97, .28, 0, .13, .26, CY, CY_L)


# the undead tribe has its own file; it runs in this namespace so setpal() reaches it too
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "undead.py"), encoding="utf8").read(), "undead.py", "exec"), globals())

exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rachan.py"), encoding="utf8").read(), "rachan.py", "exec"), globals())
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jamlaeng.py"), encoding="utf8").read(), "jamlaeng.py", "exec"), globals())
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yantra.py"), encoding="utf8").read(), "yantra.py", "exec"), globals())
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "beasts.py"), encoding="utf8").read(), "beasts.py", "exec"), globals())
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "beasts2.py"), encoding="utf8").read(), "beasts2.py", "exec"), globals())
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "phran.py"), encoding="utf8").read(), "phran.py", "exec"), globals())
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ships.py"), encoding="utf8").read(), "ships.py", "exec"), globals())

BUILDINGS = {
    "phran": dict(a=q1, b=q2, c=q3, d=q4, hall=q_hall, castle=q_castle, tower=q_tower, garden=q_garden),
    "yantra": dict(a=y1, b=y2, c=y3, d=y4, hall=y_hall, castle=y_castle, tower=y_tower, garden=y_garden),
    "rachan": dict(a=b1, b=b2, c=b3, d=b4, hall=b_hall, castle=b_castle, tower=b_tower, garden=b_garden),
    "jamlaeng": dict(a=j1, b=j2, c=j3, d=j4, hall=j_hall, castle=j_castle, tower=j_tower, garden=j_garden),
    "phidip": dict(a=n1, b=n2, c=n3, d=n4, hall=n_hall, castle=n_castle, tower=n_tower, garden=n_garden),
    "kacha": dict(a=k1, b=k2, c=k3, d=k4, hall=k_hall, castle=k_castle, tower=chedi, garden=k_garden),
    "hemman": dict(a=h1, b=h2, c=h3, d=h4, hall=h_hall, castle=h_castle, tower=h_tower, garden=h_garden),
    "saharin": dict(a=s1, b=s2, c=s3, d=s4, hall=s_hall, castle=s_castle, tower=s_tower, garden=s_garden),
    "hedprai": dict(a=m1, b=m2, c=m3, d=m4, hall=m_hall, castle=m_castle, tower=m_tower, garden=m_garden),
    "takhon": dict(a=t1, b=t2, c=t3, d=t4, hall=t_hall, castle=t_castle, tower=t_tower, garden=t_garden),
}
# (building, x, y, scale). "main" is the hall, or the castle in a capital. The front corner stays free for the unit.
LAYOUT = {
    1: [("a", -.42, .42, 1.0)],
    2: [("a", -.46, .44, 1.0), ("c", .52, .66, .86)],
    3: [("main", -.4, .4, .92), ("c", .56, .68, .8), ("b", -.62, -.62, .78)],
    4: [("main", -.38, .38, 1.0), ("d", .6, .66, .84), ("b", -.62, -.64, .82), ("tower", .1, .94, .7)],
    5: [("main", -.36, .36, 1.12), ("d", .62, .64, .92), ("d", -.64, -.62, .92), ("tower", .12, .95, .85), ("tower", -.96, -.08, .85)],
}


def ring_wall(P, tr):
    q = .97
    st, sd = {"kacha": (PLASTER, GOLD_D), "hemman": (LOG, LOG_D), "saharin": (MUD, MUD_D), "hedprai": (WOOD, WOOD_D), "takhon": (hexc("EADFCB"), GW_D), "phidip": (ASH, ASH_D), "rachan": (PLANK, PLANK_D), "jamlaeng": (JW, JW_D), "yantra": (YW, YW_D), "phran": (TIM, TIM_D)}[tr]
    for (cx, cy), L, rz in (((-q, 0), 2.06, 90), ((0, q), 2.06, 0), ((-.42, -q), 1.2, 0), ((q, .42), 1.2, 90)):
        M = T(cx, cy, 0, rz=rz)
        if tr in ("hemman", "hedprai", "rachan", "phran"):          # palisade
            n = int(L / .1)
            for i in range(n):
                x = -L / 2 + L * (i + .5) / n; h = (.4 if tr == "rachan" else .3) + (i % 3) * .025
                loft(P, [(0, .095, .095, x, 0), (h, .09, .09, x, 0), (h + .08, .01, .01, x, 0)], shade(st, .9 + (i % 3) * .1), 5, M)
            for z in (.1, .24): box(P, (0, -.045, z), (L, .025, .035), sd, M); box(P, (0, .045, z), (L, .025, .035), sd, M)
        else:
            box(P, (0, 0, .03), (L, .15, .06), shade(sd, .8), M); box(P, (0, 0, .17), (L, .1, .26), st, M)
            n = int(L / .17)
            for i in range(n):
                x = -L / 2 + L * (i + .5) / n
                if tr == "saharin": loft(P, [(.3, .11, .1, x, 0), (.36, .08, .1, x, 0), (.4, .04, .1, x, 0)], shade(st, 1.1), 4, M)
                elif tr == "phidip": box(P, (x, 0, .36), (.022, .022, .14), IRON_D, M); plate(P, [(-.03, 0), (.03, 0), (0, .08)], -.01, .01, GOLD_D, M @ T(x, 0, .42))
                elif tr == "jamlaeng": loft(P, [(.3, .13, .1, x, 0), (.37, .06, .06, x, 0), (.44, .01, .01, x, 0)], shade(LOTUS, .94 + (i % 2) * .1), 5, M)
                elif i % 2 == 0: box(P, (x, 0, .32), (.12, .12, .07), sd, M)
                box(P, (x, -.055, .17), (.02, .02, .2), shade(st, .86), M)
            if tr == "kacha": tileroof(P, M @ T(0, 0, .33, rz=90), L, .22, .07, TEAM, GOLD, 1, 1, max(4, n // 2), .03)
    for i, (x, y) in enumerate(((-q, q), (-q, -q), (q, q), (.2, -q), (q, -.2))):
        M = T(x, y, 0)
        gate = i > 2; h = .46 if gate else .54
        if tr in ("hemman", "hedprai", "rachan", "phran"):
            for a in range(0, 360, 60): loft(P, [(0, .09, .09, .09, 0), (h, .085, .085, .09, 0)], shade(st, .9 + (a // 60 % 3) * .08), 5, M @ T(rz=a))
        else: loft(P, [(0, .28, .28, 0, 0), (.08, .24, .24, 0, 0), (h, .2, .2, 0, 0)], [shade(sd, .8), st], 4, M)
        box(P, (0, 0, h), (.3, .3, .04), sd, M)
        if tr == "phidip":
            for a in range(4): pin(P, .12, .12, h, .05, .2, None, M @ T(rz=a * 90))
            loft(P, [(h + .02, .24, .24, 0, 0), (h + .42, .01, .01, 0, 0)], TEAM, 4, M)
        elif tr == "rachan": [bamboo(P, (.13, .13, h), (.13, .13, h + .2), .03, M @ T(rz=a * 90), 3) for a in range(4)]; thatch(P, M @ T(0, 0, h + .19), .42, .42, .24, 3); flagpole(P, x, y, h + .62, RED if gate else YANT)
        elif tr == "jamlaeng": jcap(P, M, h + .02, gate)
        elif tr == "phran": hide_roof(P, M @ T(0, 0, h + .05), .42, .3, 6, True); trophy(P, M @ T(0, -.12, h - .08), .2) if gate else None
        elif tr == "yantra": y_roof(P, M @ T(0, 0, h + .04), .4, .26, 1, 6); box(P, (0, -.11, h - .16), (.07, .02, .12), GLOW, M)
        elif tr == "saharin": dome(P, M, .22, h + .02, TURQ if gate else TEAM)
        elif tr == "hedprai": mcap(P, M, h + .03, .4, CAPR if not gate else CAP2, .22, CREAM, 8)
        elif tr == "hemman": loft(P, [(h + .02, .36, .36, 0, 0), (h + .05, .36, .36, 0, 0), (h + .34, .01, .01, 0, 0)], [TEAM_D, TEAM], 4, M); loft(P, [(h + .16, .23, .23, 0, 0), (h + .37, .01, .01, 0, 0)], SNOWC, 4, M)
        else:
            r, t2_ = (TEAM, GOLD) if tr == "kacha" else (TEAM, GOLD_D)
            tileroof(P, M @ T(0, 0, h + .02), .38, .38, .3, r, t2_, 1.5, 3, 2, gable=t2_ if tr == "kacha" else INK, finial="thai" if tr == "kacha" else "ghost")


def city_parts(tr):
    out = {}
    for k, fn in BUILDINGS[tr].items():
        P = Part("m"); fn(P); out[k] = P
    P = Part("m"); ring_wall(P, tr); out["wall"] = P
    return out


def compose(parts, level, capital, wall):
    P = Part("m")
    P.add(parts["garden"].v, parts["garden"].f, parts["garden"].c)
    for k, x, y, s in LAYOUT[level]:
        if k == "a" and capital: k = "castle"
        if k == "main": k = "castle" if capital else "hall"
        q = parts[k]
        P.add(q.v, q.f, q.c, T(x, y, 0, s=s * (.86 if k == "castle" else 1)))
    if wall:
        P.add(parts["wall"].v, parts["wall"].f, parts["wall"].c)
    return P


# ================================================================ terrain and buildings
def rnd(seed):
    import random
    return random.Random(seed)


def gable(P, x, y, z, w, d, h, col, edge=None):
    plate(P, [(-w / 2, 0), (w / 2, 0), (0, h)], -d / 2, d / 2, col, T(x, y, z), edge)


def scatter(n, seed, r=.85, gap=.36):
    R, pts = rnd(seed), []
    for _ in range(4000):
        p = (R.uniform(-r, r), R.uniform(-r, r))
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > gap for q in pts):
            pts.append(p)
            if len(pts) == n:
                break
    return [(x, y, R.uniform(.82, 1.18)) for x, y in pts]


def env_parts():
    E = {}

    def new(n):
        E[n] = Part("m"); return E[n]
    # --- forests
    P = new("forest_kacha")
    for i, (x, y, s) in enumerate(scatter(9, 3, .82, .42)):
        if i % 3 == 0:                          # palm
            chain(P, [(x, y, 0), (x + .03, y, .3 * s), (x + .09, y, .58 * s)], [.09, .07, .06], WOOD, 5)
            for a in range(0, 360, 60):
                plate(P, [(0, 0), (.14, .07), (.32, -.06), (.15, -.0)], -.05, .05, hexc("3FA34A") if a % 120 else hexc("2C7F3D"), T(x + .09, y, .58 * s, rz=a))
        else:
            loft(P, [(0, .08, .08, x, y), (.24 * s, .06, .06, x, y)], WOOD, 5)
            loft(P, [(.18 * s, .26 * s, .26 * s, x, y), (.34 * s, .42 * s, .42 * s, x, y), (.58 * s, .26 * s, .26 * s, x, y), (.7 * s, .05, .05, x, y)], hexc("37A34B") if i % 2 else hexc("52B848"), 6)
    P = new("forest_hemman")
    for x, y, s in scatter(11, 5, .84, .36):
        loft(P, [(0, .07, .07, x, y), (.14, .07, .07, x, y)], WOOD_D, 5)
        for z, w in ((.1, .36), (.28, .28), (.44, .19)):
            loft(P, [(z * s, w * s, w * s, x, y), ((z + .16) * s, w * .5 * s, w * .5 * s, x, y), ((z + .3) * s, .01, .01, x, y)], [hexc("2C6E63"), FUR], 6)
    P = new("forest_saharin")
    for i, (x, y, s) in enumerate(scatter(7, 8, .8, .46)):
        g, gd = hexc("5FA052"), hexc("3F7A3E")
        if i % 2 == 0:                          # cactus
            loft(P, [(0, .13, .13, x, y), (.48 * s, .14, .14, x, y), (.56 * s, .05, .05, x, y)], g, 6)
            chain(P, [(x, y, .2 * s), (x + .17, y, .22 * s), (x + .17, y, .4 * s)], [.08, .09, .07], gd, 5)
            chain(P, [(x, y, .28 * s), (x - .15, y, .3 * s), (x - .15, y, .44 * s)], [.07, .08, .06], g, 5)
            loft(P, [(.54 * s, .03, .03, x, y), (.6 * s, .1, .1, x, y), (.64 * s, .03, .03, x, y)], hexc("F25C8A"), 5)
        else:
            chain(P, [(x, y, 0), (x - .04, y, .34 * s), (x - .02, y, .66 * s)], [.1, .07, .06], hexc("B07B45"), 5)
            for a in range(0, 360, 60):
                plate(P, [(0, 0), (.14, .07), (.34, -.09), (.15, 0)], -.05, .05, hexc("7FAE3F") if a % 120 else hexc("5E8A32"), T(x - .02, y, .66 * s, rz=a))
    P = new("forest_hedprai")
    for i, (x, y, s) in enumerate(scatter(9, 13, .82, .42)):
        if i % 2 == 0:
            loft(P, [(0, .12, .12, x, y), (.34 * s, .08, .08, x, y)], CREAM, 6)
            cap(P, x, y, .3 * s, .42 * s, (CAPR, CAP2, CAPR)[i // 2 % 3], CREAM, CREAM, .2 * s, None, 7)
        else:
            loft(P, [(0, .09, .09, x, y), (.26 * s, .07, .07, x, y)], WOOD_D, 5)
            loft(P, [(.2 * s, .3 * s, .3 * s, x, y), (.4 * s, .4 * s, .4 * s, x, y), (.74 * s, .02, .02, x, y)], hexc("4F8F4A") if i % 4 == 1 else hexc("6FA544"), 6)
    P = new("forest_takhon")
    vi = [hexc("9A78DC"), hexc("B79AEB"), hexc("7F5CC4")]
    for i, (x, y, s) in enumerate(scatter(8, 21, .8, .46)):
        chain(P, [(x, y, 0), (x + .05, y, .2 * s), (x, y, .42 * s)], [.12, .09, .07], hexc("4A3038"), 5)
        for dx, dy, z, w in ((0, 0, .36, .44), (.12, -.06, .3, .26), (-.12, .05, .32, .26)):
            loft(P, [(z * s, w * .7 * s, w * .7 * s, x + dx, y + dy), ((z + .1) * s, w * s, w * s, x + dx, y + dy), ((z + .26) * s, w * .62 * s, w * .62 * s, x + dx, y + dy), ((z + .34) * s, .04, .04, x + dx, y + dy)], vi[(i + int(dx * 10)) % 3], 7)
        if i % 3 == 0:
            loft(P, [(.2 * s, .03, .03, x + .16, y - .14), (.25 * s, .08, .08, x + .16, y - .14), (.31 * s, .03, .03, x + .16, y - .14)], hexc("FFD978"), 6)
    # --- mountains
    def mountain(n, c, cd, top, seed, sharp=1.0, flat=False):
        P = new(n); R = rnd(seed)
        def peak(x, y, w, h, k):
            N = 7
            def ring(z, r):
                return [(x + math.cos(2 * math.pi * i / N + k) * r * R.uniform(.86, 1.1), y + math.sin(2 * math.pi * i / N + k) * r * R.uniform(.86, 1.1), z * R.uniform(.96, 1.04)) for i in range(N)]
            rs = [ring(0, w), ring(h * .5, w * .56), ring(h * .72, w * (.5 if flat else .32))]
            tip = [(x + R.uniform(-.03, .03), y, h)] if not flat else ring(h * .8, w * .44)
            vs = sum(rs, []) + tip
            fs, cs = [], []
            for r in range(2):
                for i in range(N):
                    j = (i + 1) % N
                    fs.append([r * N + i, r * N + j, r * N + N + j, r * N + N + i]); cs.append(c if (i + r) % 2 else cd)
            if flat:
                for i in range(N):
                    j = (i + 1) % N
                    fs.append([2 * N + i, 2 * N + j, 3 * N + j, 3 * N + i]); cs.append(top)
                fs.append([3 * N + i for i in range(N)]); cs.append(top)
            else:
                for i in range(N):
                    fs.append([2 * N + i, 2 * N + (i + 1) % N, 3 * N]); cs.append(top)
            fs.append(list(range(N))[::-1]); cs.append(cd)
            P.add(vs, fs, cs)
        peak(-.12, .14, .86, 1.2 * sharp, .2); peak(.5, -.36, .5, .66 * sharp, .7); peak(-.62, -.5, .4, .42 * sharp, .1)
    mountain("mountain_kacha", hexc("8A8F98"), hexc("6E737E"), hexc("7FBF5A"), 1)
    mountain("mountain_hemman", hexc("8FA6BC"), hexc("6F88A2"), WHITE, 2, 1.15)
    mountain("mountain_saharin", hexc("D98E4F"), hexc("B86D36"), hexc("EDB070"), 3, .9, True)
    mountain("mountain_hedprai", hexc("7C6A5C"), hexc("5F5047"), hexc("9ABF4A"), 4, .95)
    mountain("mountain_takhon", hexc("7D7299"), hexc("625880"), hexc("D9CDF3"), 5, 1.12)
    # --- fruit
    def fruits(n, fn, seed):
        P = new(n)
        for x, y, s in scatter(3, seed, .5, .55):
            fn(P, x, y, s)
    def mango(P, x, y, s):
        loft(P, [(0, .16, .16, x, y), (.14, .3, .26, x, y), (.28, .2, .18, x, y), (.32, .06, .06, x, y)], hexc("FFB52B"), 7)
        plate(P, [(0, 0), (.12, .06), (.2, .02), (.1, -.02)], -.03, .03, hexc("3FA34A"), T(x, y, .31, rz=30))
    def berry(P, x, y, s):
        for dx, dy, z in ((0, 0, .1), (.13, .06, .08), (.04, -.13, .08), (.06, 0, .22)):
            loft(P, [(z - .08, .08, .08, x + dx, y + dy), (z, .17, .17, x + dx, y + dy), (z + .08, .08, .08, x + dx, y + dy)], hexc("3D6BE0") if dx < .1 else hexc("D8365A"), 6)
        plate(P, [(0, 0), (.12, .08), (.2, .02)], -.03, .03, hexc("3E8F6A"), T(x + .05, y, .28))
    def dates(P, x, y, s):
        loft(P, [(0, .2, .2, x, y), (.1, .32, .32, x, y), (.2, .26, .26, x, y), (.26, .06, .06, x, y)], hexc("E9662C"), 5)
        for a in (0, 120, 240):
            plate(P, [(0, 0), (.1, .1), (.04, .2)], -.02, .02, hexc("6B9B3A"), T(x, y, .24, rz=a))
    def shroomf(P, x, y, s):
        loft(P, [(0, .14, .14, x, y), (.2, .1, .1, x, y)], CREAM, 6)
        cap(P, x, y, .15, .36, hexc("E0533F"), CREAM, CREAM, .2, None, 7)
    def lotus(P, x, y, s):
        for a in range(0, 360, 60):
            plate(P, [(-.05, 0), (.05, 0), (.08, .16), (0, .3), (-.08, .16)], -.015, .015, TEAM_T if a % 120 else hexc("FF8CC8"), T(x, y, .02, rz=a) @ T(0, -.08, 0, rx=30))
        loft(P, [(.02, .1, .1, x, y), (.18, .12, .12, x, y)], hexc("FFD34E"), 6)
    fruits("fruit_kacha", mango, 2); fruits("fruit_hemman", berry, 4); fruits("fruit_saharin", dates, 6)
    fruits("fruit_hedprai", shroomf, 9); fruits("fruit_takhon", lotus, 11)
    # --- wild animals (small, single mesh)
    def beast(n, c, cd, z, w, L, hd, ears, legh, extra=None):
        P = new(n)
        M = T(0, .05, 0, rz=28)
        loft(P, [(-L / 2, w * .7, w * .7, 0, z), (0, w, w, 0, z), (L / 2, w * .75, w * .8, 0, z + .04)], c, 6, M @ ALONG)
        hy, hz = -L / 2 - hd * .3, z + w * .42
        loft(P, [(-hy - hd * .5, hd, hd, 0, hz), (-hy + hd * .2, hd * .95, hd * .9, 0, hz), (-hy + hd * .75, hd * .45, hd * .4, 0, hz - hd * .16)], c, 6, M @ ALONG)
        box(P, (0, hy - hd * .76, hz - hd * .1), (hd * .22, .04, hd * .16), BLACK, M)
        for s in (-1, 1):
            box(P, (s * hd * .33, hy - hd * .24, hz + hd * .16), (.06, .05, .07), WHITE, M)
            box(P, (s * hd * .31, hy - hd * .3, hz + hd * .16), (.035, .05, .05), BLACK, M)
            ears(P, s, hy, hz, hd, M)
            for y in (-L * .32, L * .34):
                loft(P, [(0, .09, .1, s * w * .3, y), (legh, .12, .13, s * w * .3, y)], cd, 5, M)
        if extra:
            extra(P, M, L, z, w, hy, hz)
    def e_round(P, s, y, z, h, M): box(P, (s * h * .36, y + h * .1, z + h * .5), (.09, .05, .1), hexc("5B4032"), M)
    def e_long(P, s, y, z, h, M): plate(P, mirror_pts([(.03, 0), (.12, 0), (.13, .3), (.06, .34)], s), -.02, .03, WHITE, M @ T(0, y + h * .1, z + h * .4))
    def e_point(P, s, y, z, h, M): plate(P, mirror_pts([(.04, 0), (.17, 0), (.18, .24)], s), -.02, .03, hexc("E0803A"), M @ T(0, y + h * .1, z + h * .36))
    def e_leaf(P, s, y, z, h, M): plate(P, mirror_pts([(.1, 0), (.26, .02), (.2, -.08)], s), -.02, .03, hexc("8E5A3A"), M @ T(0, y + h * .1, z + h * .2))
    def e_horn(P, s, y, z, h, M): chain(P, [(s * .1, y, z + h * .4), (s * .2, y, z + h * .9), (s * .12, y, z + h * 1.3)], [.07, .05, .01], hexc("D9A93B"), 5, M)
    def tail_fox(P, M, L, z, w, hy, hz):
        chain(P, [(0, L / 2, z), (0, L / 2 + .2, z + .1), (0, L / 2 + .3, z + .28)], [.1, .17, .03], hexc("F6E7C6"), 6, M)
    def tusk(P, M, L, z, w, hy, hz):
        for s in (-1, 1):
            loft(P, [(0, .05, .05, 0, 0), (.13, .01, .01, 0, 0)], WHITE, 5, M @ T(s * .09, hy - .2, hz - .1))
        plate(P, [(-L * .4, z + w * .4), (L * .4, z + w * .4), (L * .1, z + w * .72), (-L * .3, z + w * .6)], -.03, .03, hexc("3F2A1E"), M @ T(rz=90))
    beast("animal_kacha", hexc("7A5238"), hexc("5B3B28"), .34, .42, .66, .32, e_round, .22, tusk)          # boar
    beast("animal_hemman", WHITE, hexc("D5DEE6"), .24, .34, .42, .28, e_long, .12)                           # snow hare
    beast("animal_saharin", hexc("E8924A"), hexc("B8662A"), .32, .28, .54, .28, e_point, .24, tail_fox)     # fennec
    beast("animal_hedprai", hexc("B9783F"), hexc("8A5529"), .44, .3, .56, .24, e_leaf, .36)                  # deer
    beast("animal_takhon", hexc("EFE6F7"), hexc("BFAFD8"), .4, .32, .56, .26, e_horn, .3)                    # spirit deer
    undead_env(new, beast, mountain); rachan_env(new, beast, mountain); jamlaeng_env(new, beast, mountain); yantra_env(new, beast, mountain); phran_env(new, beast, mountain)
    ships_env(new)
    # --- shared props
    G, GD = hexc("8FD14A"), hexc("E6C24A")
    P = new("crop")
    for x, y, s in scatter(16, 31, .86, .32):
        loft(P, [(0, .05, .05, x, y), (.24 * s, .01, .01, x, y)], G, 4)
        loft(P, [(0, .04, .04, x + .06, y), (.17 * s, .01, .01, x + .07, y)], hexc("6DB13A"), 4)
    P = new("farm")
    for i in range(5):
        y = -.8 + i * .4
        box(P, (0, y, .035), (1.9, .27, .07), hexc("8A5A34"))
        for k in range(8):
            x = -.84 + k * .24
            loft(P, [(.06, .06, .06, x, y), (.24, .1, .1, x, y), (.36, .02, .02, x, y)], [G, GD], 5)
    P = new("metal")
    for x, y, z, s in ((.3, -.62, .22, 1), (.05, -.72, .1, .8), (.62, -.5, .16, .85), (-.4, -.42, .3, .9)):
        loft(P, [(-.1, .12 * s, .12 * s, 0, 0), (0, .24 * s, .24 * s, 0, 0), (.12 * s, .1 * s, .1 * s, 0, 0)], hexc("FFC93A"), 6, T(x, y, z, rx=20, ry=15))
    P = new("mine")
    box(P, (.36, -.72, .2), (.4, .2, .4), BLACK)
    for x in (.14, .58):
        box(P, (x, -.84, .22), (.09, .1, .46), WOOD)
    box(P, (.36, -.84, .46), (.6, .12, .1), WOOD_D)
    for s in (-.09, .09):
        box(P, (.36 + s, -.95, .02), (.03, .3, .03), STEEL_D)
    box(P, (.36, -1.0, .13), (.24, .22, .14), STEEL_D)
    loft(P, [(.19, .22, .2, .36, -1.0), (.29, .06, .06, .36, -1.0)], hexc("FFC93A"), 5)
    P = new("fish")
    for x, y, a in ((-.3, .25, 20), (.35, -.1, 60), (-.1, -.45, -20)):
        M = T(x, y, .05, rz=a)
        loft(P, [(-.2, .04, .05, 0, .02), (0, .15, .14, 0, .03), (.2, .02, .03, 0, .03)], hexc("FF9A4A"), 6, M @ ALONG)
        plate(P, [(0, 0), (.14, .1), (.14, -.05)], -.02, .02, hexc("E0682A"), M @ T(0, .15, .03, rz=90))
    P = new("lumber")
    for y, z in ((-.16, .08), (0, .08), (.16, .08), (-.08, .22), (.08, .22)):
        seg(P, (-.3, .45 + y, z), (.35, .45 + y, z), .15, .15, WOOD, 6)
    box(P, (.45, -.45, .17), (.52, .46, .34), WOOD); gable(P, .45, -.45, .34, .66, .56, .3, hexc("B5432E"), hexc("8A2F20"))
    box(P, (.45, -.69, .12), (.13, .02, .22), WOOD_D)
    loft(P, [(0, .24, .24, -.5, -.4), (.16, .2, .2, -.5, -.4)], WOOD, 7, caps=(None, hexc("DDB27A")))
    plate(P, [(-.02, 0), (.02, 0), (.02, .36), (-.02, .36)], -.015, .015, WOOD_D, T(-.48, -.4, .16, ry=30))
    plate(P, [(-.14, .28), (.02, .26), (.02, .37), (-.14, .4)], -.02, .02, STEEL, T(-.48, -.4, .16, ry=30))
    P = new("sawmill")
    box(P, (-.1, .1, .22), (1.0, .8, .44), WOOD); gable(P, -.1, .1, .44, 1.16, .92, .46, hexc("D9A046"), hexc("A87426"))
    loft(P, [(-.03, .62, .62, 0, 0), (.03, .62, .62, 0, 0)], STEEL, 12, T(.62, -.3, .28, ry=90))
    loft(P, [(-.06, .14, .14, 0, 0), (.06, .14, .14, 0, 0)], hexc("B5432E"), 6, T(.62, -.3, .28, ry=90))
    seg(P, (.5, -.75, .1), (.5, .2, .1), .15, .15, WOOD_D, 6)
    P = new("windmill")
    loft(P, [(0, .72, .72, 0, .1), (.9, .46, .46, 0, .1)], CREAM, 8)
    loft(P, [(.88, .6, .6, 0, .1), (1.24, .02, .02, 0, .1)], hexc("B5432E"), 8)
    box(P, (0, -.24, .16), (.18, .06, .3), WOOD_D)
    H = T(.2, -.16, .92, rz=40)
    for a in range(0, 360, 90):
        plate(P, [(-.02, 0), (.03, 0), (.03, .72), (-.02, .72)], -.02, .0, WOOD_D, H @ T(ry=a + 20))
        plate(P, [(.03, .16), (.2, .16), (.2, .7), (.03, .7)], -.03, -.01, WHITE, H @ T(ry=a + 20))
    P = new("forge")
    box(P, (-.15, .15, .24), (1.0, .8, .48), hexc("7C828E")); gable(P, -.15, .15, .48, 1.12, .92, .34, hexc("4C5160"), hexc("363A47"))
    loft(P, [(.4, .3, .3, -.4, .35), (1.15, .22, .22, -.4, .35)], hexc("9A4A3A")); loft(P, [(1.13, .28, .28, -.4, .35), (1.2, .28, .28, -.4, .35)], hexc("6B2F26"))
    box(P, (.36, .1, .18), (.03, .3, .26), hexc("FF7A1E")); box(P, (-.15, -.26, .18), (.34, .03, .28), hexc("FF9A2E"))
    loft(P, [(0, .2, .16, .6, -.55), (.12, .12, .1, .6, -.55), (.2, .14, .12, .6, -.55), (.3, .38, .18, .6, -.55)], STEEL_D)
    P = new("market")
    for x, y, c in ((-.45, .35, "D8365A"), (.4, .4, "2B9BD6"), (-.4, -.45, "F0A020")):
        box(P, (x, y, .13), (.56, .4, .26), WOOD)
        for a in (-1, 1):
            box(P, (x + a * .26, y - .18, .34), (.04, .04, .4), WOOD_D)
        for i in range(5):
            plate(P, [(-.06, 0), (.06, 0), (.06, .03), (-.06, .03)], -.3, .3, hexc(c) if i % 2 == 0 else WHITE, T(x - .24 + i * .12, y - .04, .54, rx=18))
        for i in range(3):
            loft(P, [(.26, .12, .12, x - .16 + i * .16, y - .08), (.36, .05, .05, x - .16 + i * .16, y - .08)], (hexc("FFB52B"), hexc("6DB13A"), hexc("E0533F"))[i], 6)
    P = new("temple")
    for i in range(3):
        box(P, (0, 0, .05 + i * .09), (1.3 - i * .18, 1.3 - i * .18, .1), CREAM if i % 2 == 0 else hexc("DCCBA2"))
    for a in range(0, 360, 60):
        q = math.radians(a + 30)
        loft(P, [(.26, .13, .13, math.cos(q) * .38, math.sin(q) * .38), (.72, .1, .1, math.cos(q) * .38, math.sin(q) * .38)], WHITE, 6)
    loft(P, [(.7, .98, .98, 0, 0), (.8, .98, .98, 0, 0), (1.0, .5, .5, 0, 0), (1.12, .3, .3, 0, 0), (1.45, .01, .01, 0, 0)], [hexc("F2C94C"), CREAM, hexc("F2C94C"), hexc("F2C94C")], 6)
    crystal(P, 0, 0, .28, .22, .42, CY)
    P = new("village")
    for x, y, s in ((-.4, .35, 1.1), (.42, .42, .95), (.02, -.35, 1.0)):
        loft(P, [(0, .46 * s, .46 * s, x, y), (.2 * s, .42 * s, .42 * s, x, y)], hexc("C99B62"), 8)
        loft(P, [(.18 * s, .64 * s, .64 * s, x, y), (.36 * s, .4 * s, .4 * s, x, y), (.56 * s, .03, .03, x, y)], [hexc("D9BC74"), hexc("C6A55A")], 8)
        box(P, (x, y - .23 * s, .09 * s), (.13, .03, .17 * s), WOOD_D)
    for a in (25, 150):
        seg(P, (.5 + math.cos(math.radians(a)) * .12, -.25 + math.sin(math.radians(a)) * .12, .04), (.5 - math.cos(math.radians(a)) * .12, -.25 - math.sin(math.radians(a)) * .12, .06), .06, .06, WOOD_D, 5)
    flame(P, .5, -.25, .05, .15, .26, hexc("FF8A2A"), hexc("FFD34E"))
    P = new("ruin")
    S, SD = hexc("A6A2B4"), hexc("7F7B90")
    for x, y, h in ((-.5, .45, .8), (.45, .5, .46), (-.52, -.4, .34), (.5, -.35, .62)):
        box(P, (x, y, .05), (.32, .32, .1), SD)
        loft(P, [(.1, .22, .22, x, y), (h, .2, .2, x, y), (h + .05, .1, .16, x + .03, y)], S, 6)
    box(P, (.0, .5, .12), (.5, .2, .2), SD, T(rz=8))
    loft(P, [(0, .5, .5, 0, 0), (.14, .4, .4, 0, 0)], SD, 6)
    crystal(P, 0, 0, .2, .3, .56, hexc("FFD34E"))
    P = new("raft")
    for i in range(5):
        seg(P, (-.4 + i * .2, .62, .0), (-.4 + i * .2, -.62, .0), .2, .2, WOOD if i % 2 else WOOD_D, 6)
    for y in (-.4, .4):
        box(P, (0, y, .11), (1.0, .09, .05), hexc("D9BC74"))
    P = new("cloud")
    R = rnd(5)
    for x, y, w, h in ((-.4, .4, .9, .44), (.42, .42, .84, .38), (-.42, -.42, .86, .4), (.4, -.4, .92, .46), (0, 0, 1.0, .58)):
        loft(P, [(0, w * .84, w * .84, x, y), (h * .45, w * 1.06, w * 1.06, x, y), (h * .8, w * .72, w * .72, x, y), (h, w * .34, w * .34, x, y)],
             [hexc("C9D3EE"), hexc("EAF0FF"), WHITE], 7, caps=(None, WHITE))
    return E


TEAM_T = hexc("A77BE8")

# ================================================================ tribe table
base = dict(TEAM=TEAM, TEAM_D=TEAM_D, GOLD=GOLD, GOLD_D=GOLD_D, SKIN=SKIN, HAIR=HAIR, STEEL=STEEL, STEEL_D=STEEL_D,
            WOOD=WOOD, WOOD_D=WOOD_D, CREAM=CREAM, STYLE={})
TRIBES = {
    "kacha": dict(base),
    "hemman": dict(base, TEAM=hexc("2F74E0"), TEAM_D=hexc("1D4CA3"), GOLD=hexc("EAF1F6"), GOLD_D=hexc("B9CAD8"), SKIN=hexc("EDBB92"), HAIR=hexc("B4512A"),
                   STYLE=dict(body=snow_body, head=snow_head, warrior=axe, sword=ice_sword, mount=bear, seat=.9, footx=.5, footz=.66,
                              giant=ice_giant, prow=snow_prow)),
    "saharin": dict(base, TEAM=hexc("F39A1D"), TEAM_D=hexc("BF6E10"), GOLD=hexc("FFD257"), GOLD_D=hexc("D39A26"), SKIN=hexc("A8693C"),
                    STYLE=dict(body=desert_body, head=desert_head, warrior=scimitar, sword=scimitar, mount=camel, seat=1.09, footx=.46, footz=.86,
                               giant=desert_giant, prow=desert_prow)),
    "hedprai": dict(base, TEAM=hexc("2A9D7C"), TEAM_D=hexc("1B6E58"), GOLD=hexc("E3BE84"), GOLD_D=hexc("A87B45"), SKIN=hexc("E9B888"), HAIR=hexc("6B3F22"),
                    STYLE=dict(body=shroom_body, head=shroom_head, warrior=shroom_club, sword=leaf_sword, mount=frog, seat=.63, footx=.46, footz=.42,
                               giant=shroom_giant, prow=shroom_prow)),
    "takhon": dict(base, TEAM=hexc("6D45B8"), TEAM_D=hexc("452A80"), GOLD=hexc("FFC22E"), GOLD_D=hexc("D98A12"), SKIN=hexc("E8D9C0"), STEEL=hexc("B7C0CE"), STEEL_D=hexc("5F6C7A"),
                   WOOD=hexc("6B4630"), WOOD_D=hexc("3E2820"),
                   STYLE=dict(body=ghost_body, face=ghost_face, head=ghost_head, foot=ghost_foot, warrior=sickle, sword=ghost_sword, mount=tiger, seat=.86,
                              footx=.36, footz=.5, giant=ghost_giant, catapult=medium)),
    "phidip": dict(base, TEAM=hexc("414F5C"), TEAM_D=hexc("2B353F"), GOLD=hexc("CFA445"), GOLD_D=hexc("94702A"), SKIN=hexc("93AE7C"), HAIR=hexc("231F2A"), STEEL=hexc("AEBBC4"), STEEL_D=hexc("5F6C7A"),
                   WOOD=hexc("6E5138"), WOOD_D=hexc("40301F"), STYLE=UNDEAD),
    "rachan": dict(base, TEAM=hexc("8A5A2B"), TEAM_D=hexc("5E3B1B"), GOLD=hexc("E0B04A"), GOLD_D=hexc("A87A2A"), SKIN=hexc("CE8E55"), HAIR=hexc("231C1E"), STEEL=hexc("B4BEC8"), STEEL_D=hexc("69747F"), STYLE=RACHAN),
    "jamlaeng": dict(base, TEAM=hexc("C8487E"), TEAM_D=hexc("8E2C58"), GOLD=hexc("FFC94A"), GOLD_D=hexc("C98A22"), SKIN=hexc("E8B184"), HAIR=hexc("2A1F2C"), STYLE=JAMLAENG),
    "yantra": dict(base, TEAM=hexc("16A7A6"), TEAM_D=hexc("0C6C72"), GOLD=hexc("D9A441"), GOLD_D=hexc("95682A"), SKIN=hexc("D89B6A"), HAIR=hexc("1E1A22"), STEEL=hexc("C3D0D6"), STEEL_D=hexc("6C7C86"), STYLE=YANTRA),
    "phran": dict(base, TEAM=MUS, TEAM_D=MUS_D, GOLD=hexc("E6B422"), GOLD_D=hexc("A87A12"), SKIN=HTAN, HAIR=hexc("2B2228"), STYLE=PHRAN),
}


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)


def flat(P, name):
    """single-mesh object under an empty called name"""
    P.name = "mesh"
    return build(name, lambda: [P])


def export(path, roots):
    bpy.ops.object.select_all(action="DESELECT")
    for r in roots:
        r.select_set(True)
        for o in r.children:
            o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_animations=False)


def studio():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    if os.environ.get("CPU"):                       # when the graphics driver hangs: $env:CPU = 1
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 2
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("W"); sc.world.use_nodes = True
    bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = hexc("BFE3F2"); bg.inputs[1].default_value = .95
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 2.6; sun.data.angle = .05
    sun.rotation_euler = Vector((.55, .8, -1.0)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"; sc.camera = cam
    return sc, cam


def sheet(path, roots, cols, dx, dy, scale, res, ground, z=.5, az=32, el=28):
    sc, cam = studio()
    a, e = math.radians(az), math.radians(el)
    right, back = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    rows = (len(roots) + cols - 1) // cols
    for i, r in enumerate(roots):
        p = right * ((i % cols - (cols - 1) / 2) * dx) + back * (((rows - 1) / 2 - i // cols) * dy)
        r.location = p
        P = Part("tile")
        loft(P, [(-.3, 2.2, 2.2, 0, 0), (-.12, 2.2, 2.2, 0, 0), (0, 2.2, 2.2, 0, 0)], [hexc("9A6236"), hexc("6FBF3F")], caps=(None, ground))
        build("tile", lambda: [P]).location = p
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = Vector((0, 0, z)) + d * 40
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = scale
    sc.render.resolution_x, sc.render.resolution_y = [int(r * float(os.environ.get("ZOOM", 1))) for r in res]
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def units_for(tr):
    st = TRIBES[tr]["STYLE"]
    if tr in ("phidip", "rachan", "jamlaeng", "yantra", "phran"): return list(st.items())
    us = [("warrior", warrior), ("archer", archer), ("rider", rider), ("defender", defender), ("swordsman", swordsman),
          ("catapult", st.get("catapult", catapult)), ("knight", knight), ("giant", st.get("giant", giant))]
    return us + ([("spirit", spirit)] if tr == "takhon" else [])


def main():
    args = sys.argv[sys.argv.index("--") + 2:]
    what = args[0]
    show = args[1] if len(args) > 1 else ""          # "", units, city, houses
    grd = {"hemman": "EEF4F8", "saharin": "F0D48C", "hedprai": "A9BF4A", "takhon": "A79BC9", "phidip": "98A082", "rachan": "C9B765", "jamlaeng": "8CC9A4", "yantra": "A9C4B4", "phran": "8FA866"}
    img = lambda n: os.path.join(OUT, "renders", n + "_" + what + ".png")
    clear()
    if what == "env":
        setpal(**TRIBES["kacha"])
        rs = [flat(P, n) for n, P in env_parts().items()]
        if show == "ships":
            rs = [r for r in rs if r.name.startswith(("ship_", "port", "raft"))]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if (o.parent or o) not in rs]
            return sheet(os.path.join(OUT, "renders", "ships.png"), rs, 3, 3.6, 5.4, 12.4, (1500, 1000), hexc("3FA6E6"), .5)
        if show:
            sheet(os.path.join(OUT, "renders", "env.png"), rs, 7, 3.3, 5.0, 23.5, (1400, 875), hexc("8BD450"))
        else:
            export(os.path.join(OUT, "models", "env.glb"), rs)
        return
    setpal(**TRIBES[what])
    g = hexc(grd.get(what, "8BD450"))
    if show in ("hero", "heroback"):                 # one unit up close: $env:HERO = "giant"
        r = [build("hero", dict(units_for(what))[os.environ.get("HERO", "giant")])]
        return sheet(img(show), r, 1, 3, 3, 4.6, (900, 900), g, 1.15, 32 if show == "hero" else 200, 24)
    if show == "units":
        us = [build(n, f) for n, f in units_for(what)]
        return sheet(img("units"), us, 8 if len(us) > 13 else 6 if len(us) > 10 else 5 if len(us) > 8 else 4, 2.75 if len(us) > 13 else 3.1 if len(us) > 10 else 3.7, 7.6, 22.4 if len(us) > 13 else 18.9 if len(us) > 8 else 15.2, (1500, 842), g, .75)
    parts = city_parts(what)
    if show == "city":
        cs = [flat(compose(parts, *a), "c%d" % i) for i, a in enumerate(((1, False, False), (3, False, False), (5, False, True), (2, True, False), (4, True, False), (5, True, True)))]
        return sheet(img("city"), cs, 3, 3.5, 6.4, 11.2, (1500, 1060), g, .45)
    if show == "houses":
        cs = [flat(P, n) for n, P in parts.items() if n not in ("garden", "wall")]
        for c in cs:
            c.scale = (1.7,) * 3
        return sheet(img("houses"), cs, 4, 3.3, 6.4, 13.6, (1500, 960), g, .8)
    us = [build(n, f) for n, f in units_for(what)]
    cs = [flat(P, "city_" + n) for n, P in parts.items()]
    export(os.path.join(OUT, "models", "tribe_%s.glb" % what), us + cs)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "blender", "tribe_%s.blend" % what))
    import json
    with open(os.path.join(OUT, "models", "city_layout.json"), "w") as f:
        json.dump(LAYOUT, f)


main()
print("DONE", sys.argv[sys.argv.index("--") + 2:])
