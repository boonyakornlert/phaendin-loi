# The beast hunters (phran), DRAFT for the owner, 2027-01-02. Original creatures, people and powers.
# Runs inside build_assets.py's namespace (see beast_draft.py). Parts whose name starts with "fx" glow.
ROCK, ROCK_L, ROCK_D = hexc("77727F"), hexc("A19BA6"), hexc("4B4755")
MOSS, MOSS_L = hexc("6E9440"), hexc("9DBB55")
ABR, ABR_L = hexc("FFA42E"), hexc("FFE29A")
SEA, SEA_L, SEA_D = hexc("24447E"), hexc("4677B8"), hexc("162B57")
BEL = hexc("F1E9DA")
SHD, SHD_L, SHD_D = hexc("2A2438"), hexc("4B4066"), hexc("171320")
VIO, VIO_L = hexc("9A6BE8"), hexc("DCC8FF")
BNE, BNE_D = hexc("EFE3C8"), hexc("BBA67F")
CRU, CRU_L, CRU_D = hexc("3D2F33"), hexc("5E474A"), hexc("241B20")
LAV, LAV_L = hexc("FF6A1F"), hexc("FFD25A")
BRK, BRK_D = hexc("EFE6D2"), hexc("B9A88A")
LEF, LEF_L, LEF_D = hexc("C23A2E"), hexc("F0703E"), hexc("8E2430")
OBS, OBS_L, OBS_D = hexc("1E1B2A"), hexc("3A344E"), hexc("100E18")
SUNG, SUNG_L = hexc("FFC23A"), hexc("FFF2B8")
LTH, LTH_D, LTH_L = hexc("3A2C2A"), hexc("231A1B"), hexc("5D4741")
MUS, MUS_D = hexc("E6B422"), hexc("A87A12")
HTAN = hexc("D69A6C")


def spine(P, pts, W, H, col, n=8, belly=None, back=None, M=None, jit=.06, seed=1):
    """one continuous body along a path; rings follow the bend, so animals look grown rather than stacked"""
    p = [Vector(q) for q in pts]; R = rnd(seed); vs, fs, cs = [], [], []; cl = col if isinstance(col, list) else [col] * (len(p) - 1)
    for i, c in enumerate(p):
        t = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized(); s = t.cross(Vector((0, 0, 1)))
        s = s.normalized() if s.length > .15 else Vector((1, 0, 0)); u = s.cross(t)
        for k in range(n): a = 2 * math.pi * (k + .5) / n; vs.append(c + s * (math.cos(a) * W[i] / 2) + u * (math.sin(a) * H[i] / 2))
    for i in range(len(p) - 1):
        for k in range(n):
            a = math.sin(2 * math.pi * (k + 1) / n); c = belly if belly and a < -.45 else back if back and a > .6 else cl[i]
            fs.append([i * n + k, i * n + (k + 1) % n, i * n + n + (k + 1) % n, i * n + n + k]); cs.append(shade(c, R.uniform(1 - jit, 1 + jit)))
    fs += [list(range(n))[::-1], [(len(p) - 1) * n + k for k in range(n)]]; cs += [cl[0], cl[-1]]; P.add(vs, fs, cs, M)


def spike(P, a, b, w, col, n=5, M=None): seg(P, a, b, w, .006, col, n, M)


def limb(name, hip, knee, ank, toe, w, col, dark, claw=None, n=7, paw=1.0):
    """a leg with a real knee, a paw and claws"""
    P = Part(name, hip); k = Vector(knee); spine(P, [hip, tuple((Vector(hip) + k) / 2), knee, ank, (toe[0], toe[1], .07)], [w * 1.5, w * 1.35, w * .9, w * .68, w * .8], [w * 1.7, w * 1.5, w * .95, w * .72, w * .8], [col, col, col, dark], n)
    loft(P, [(0, w * 1.25 * paw, w * 1.5 * paw, toe[0], toe[1] - .03), (.08 * paw, w * 1.2 * paw, w * 1.4 * paw, toe[0], toe[1] - .02), (.17 * paw, w * .7 * paw, w * .8 * paw, toe[0], toe[1] + .03)], dark, 7)
    if claw: [spike(P, (toe[0] + d * w * .42 * paw, toe[1] - w * .62 * paw, .06), (toe[0] + d * w * .5 * paw, toe[1] - w * 1.25 * paw, .01), w * .28, claw, 4) for d in (-1, 0, 1)]
    return P


def slit(P, x, y, z, w, h, col, rz=0, ry=0, lid=None):
    """narrow angry eye on the side of a snout"""
    s = 1 if x > 0 else -1; M = T(x, y, z, rz=rz * s, ry=ry * s); plate(P, mirror_pts([(-w, -h * .2), (0, -h * .6), (w, h * .5), (-w * .1, h * .5)], s), -.02, .02, col, M)
    if lid: plate(P, mirror_pts([(-w * 1.25, h * .1), (w * 1.2, h * .6), (w * 1.1, h * 1.3), (-w * 1.2, h * .8)], s), -.04, .02, lid, M)


def cute(P, x, y, z, r, iris, rz=0):
    """big round baby eye with a light in it"""
    for s in (-1, 1):
        M = T(s * x, y, z, rz=s * rz) @ T(rx=90); loft(P, [(-.02, r * 2, r * 2.2, 0, 0), (.015, r * 1.9, r * 2.1, 0, 0)], BLACK, 9, M); loft(P, [(.01, r * 1.5, r * 1.65, 0, -r * .1), (.022, r * 1.4, r * 1.5, 0, -r * .1)], iris, 9, M)
        loft(P, [(.02, r * .8, r * 1.0, 0, 0), (.03, r * .7, r * .9, 0, 0)], BLACK, 8, M); loft(P, [(.028, r * .5, r * .5, -r * .3, r * .5), (.038, r * .45, r * .45, -r * .3, r * .5)], WHITE, 6, M)


def pine(P, x, y, z, s, M=None):
    seg(P, (x, y, z), (x, y, z + .1 * s), .04 * s, .03 * s, WOOD_D, 5, M); [loft(P, [(z + (.07 + i * .1) * s, (.2 - i * .05) * s, (.2 - i * .05) * s, x, y), (z + (.22 + i * .1) * s, .01, .01, x, y)], (hexc("3F6B3A"), hexc("54823F"), hexc("6B984A"))[i], 6, M) for i in range(3)]


# ================================================================ five wild kinds: cub, then grown
def crag(k=1.0):
    """Phupha: a boar the size of a hill that carries its own mountain range"""
    B, H, G = Part("MountBody", (0, 0, .8)), Part("MountHead", (0, -.62, .95)), Part("fxCore")
    spine(B, [(0, .86, .84), (0, .66, .9), (0, .2, .96), (0, -.28, 1.0), (0, -.62, .98), (0, -.8, .94)], [.3, .84, 1.12, 1.2, .94, .6], [.3, .76, .96, 1.06, .9, .6], ROCK, 9, hexc("8D7F78"), ROCK_D, seed=3)
    R = rnd(5)
    for x, y, z, w, h, rx, ry in ((0, -.16, 1.34, .74, .98, 4, 0), (.34, .12, 1.26, .56, .66, -6, 20), (-.34, .08, 1.26, .58, .74, -4, -18), (.04, .44, 1.24, .58, .64, -14, 2), (-.22, -.5, 1.26, .42, .48, 16, -14), (.26, -.46, 1.26, .4, .44, 14, 16)):
        M = T(x, y, z, rx=rx, ry=ry); loft(B, [(-.14, w * 1.12, w, 0, 0), (h * .3, w * .78, w * .7, .02, 0), (h * .62, w * .46, w * .42, -.02, 0)], [ROCK_D, ROCK], 6, M)
        loft(B, [(h * .6, w * .5, w * .46, -.02, 0), (h * .8, w * .26, w * .24, .01, 0), (h, .02, .02, 0, 0)], [hexc("E9EEF2"), WHITE], 6, M)
        for i in range(2): a = R.uniform(0, 360); M2 = M @ T(rz=a); plate(B, [(-.1, -.1), (.12, -.1), (.02, h * .44)], -w * .42, -w * .28, ROCK_L, M2 @ T(rx=-14))
    for x, y, z, s in ((.46, -.2, 1.26, 1.1), (-.5, -.22, 1.24, 1.2), (.42, .46, 1.16, 1.0), (-.38, .5, 1.16, 1.1), (.0, -.66, 1.34, .9), (-.56, .18, 1.12, .9)): pine(B, x, y, z, s)
    for s in (-1, 1):
        for y, z, w in ((-.3, .9, .36), (.24, .88, .34)): plate(B, mirror_pts([(-.16, -.2), (.14, -.16), (.2, .1), (.02, .24), (-.18, .14)], s), -.05, .05, MOSS if y < 0 else MOSS_L, T(s * .56, y, z + .16, rz=s * 90, rx=-26 if s > 0 else -26))
        for y, z, h, a in ((-.04, 1.1, .3, 52), (.1, 1.06, .22, 66), (.52, 1.0, .26, 50)): crystal(G, s * .44, y, z, .13, h, ABR, 0, s * a); crystal(G, s * .46, y, z, .07, h * 1.2, ABR_L, 10, s * a)
    # head: wedge of stone, brow ridge, four tusks
    spine(H, [(0, -.6, 1.0), (0, -.86, .98), (0, -1.14, .82), (0, -1.36, .68), (0, -1.44, .66)], [.72, .74, .56, .38, .34], [.74, .72, .52, .36, .28], ROCK, 8, hexc("8D7F78"), ROCK_D, seed=8)
    loft(H, [(0, .36, .3, 0, 0), (.06, .3, .24, 0, 0)], hexc("B98A86"), 7, T(0, -1.44, .66, rx=82)); [box(H, (s * .07, -1.505, .67), (.05, .03, .09), CRU_D) for s in (-1, 1)]
    plate(H, [(-.36, 0), (-.14, .1), (.14, .1), (.36, 0), (.2, -.1), (-.2, -.1)], -.12, .1, ROCK_L, T(0, -1.02, 1.22, rx=-34))
    for s in (-1, 1):
        slit(G, s * .3, -1.06, 1.0, .08, .09, ABR_L, 52, -6); plate(H, mirror_pts([(-.12, .03), (.12, .09), (.1, .17), (-.12, .1)], s), -.05, .04, ROCK_D, T(s * .31, -1.06, 1.0, rz=s * 52))
        chain(H, [(s * .2, -1.18, .6), (s * .46, -1.44, .5), (s * .6, -1.72, .74), (s * .5, -1.84, 1.12), (s * .36, -1.8, 1.34)], [.2, .19, .15, .09, .01], BNE, 7); loft(H, [(-.05, .23, .23, 0, 0), (.05, .22, .22, 0, 0)], MUS, 7, T(s * .36, -1.34, .54, rx=64, rz=s * 44))
        chain(H, [(s * .22, -1.02, .6), (s * .42, -1.14, .48), (s * .52, -1.3, .6), (s * .5, -1.38, .78)], [.13, .12, .08, .01], BNE_D, 6)
        plate(H, mirror_pts([(0, 0), (.16, .04), (.34, .3), (.1, .22)], s), -.03, .03, ROCK, T(s * .3, -.74, 1.2, rz=s * -20), hexc("B98A86"))
    for i in range(5): crystal(H, 0, -.72 - i * .1, 1.34 - i * .035, .1, .22 - i * .025, MOSS if i % 2 else ROCK_L, 20, 0)
    L = [limb(n, (s * .42, y, .8), (s * .5, y + b, .44), (s * .48, y, .2), (s * .48, y - .04, 0), .28, ROCK, ROCK_D, ROCK_L, 7, 1.15) for n, s, y, b in (("LegFL", 1, -.46, -.06), ("LegFR", -1, -.46, -.06), ("LegBL", 1, .5, .08), ("LegBR", -1, .5, .08))]
    chain(B, [(0, .84, .96), (.04, 1.06, 1.02), (.0, 1.2, .86)], [.12, .08, .07], ROCK_D, 6); crystal(G, 0, 1.2, .84, .16, .24, ABR, 130)
    return [B, H, G] + L


def crag_cub():
    """a round pebble with trotters; one little peak, one sapling"""
    B, H, G = Part("MountBody", (0, 0, .4)), Part("MountHead", (0, -.3, .5)), Part("fxCore")
    spine(B, [(0, .48, .46), (0, .34, .48), (0, 0, .5), (0, -.28, .5), (0, -.44, .5)], [.24, .6, .78, .74, .5], [.24, .56, .7, .7, .5], ROCK, 9, hexc("A3948C"), ROCK_D, seed=2)
    M = T(0, .08, .78, rx=-8); loft(B, [(-.08, .46, .42, 0, 0), (.18, .28, .26, 0, 0)], ROCK_L, 6, M); loft(B, [(.17, .3, .28, 0, 0), (.36, .02, .02, 0, 0)], WHITE, 6, M); pine(B, .24, -.06, .76, .9); crystal(G, -.24, .1, .72, .11, .26, ABR, 0, -28)
    spine(H, [(0, -.28, .54), (0, -.5, .54), (0, -.68, .48), (0, -.78, .46)], [.56, .6, .38, .26], [.56, .58, .34, .22], ROCK, 8, hexc("A3948C"), ROCK_D); loft(H, [(0, .25, .2, 0, 0), (.05, .22, .17, 0, 0)], hexc("D79C96"), 7, T(0, -.78, .46, rx=86)); [box(H, (s * .05, -.835, .465), (.035, .02, .06), CRU_D) for s in (-1, 1)]
    cute(H, .18, -.685, .62, .075, ABR, 26); [spike(H, (s * .15, -.68, .38), (s * .26, -.8, .52), .07, BNE, 5) for s in (-1, 1)]; [plate(H, mirror_pts([(0, 0), (.1, .02), (.2, .2), (.04, .14)], s), -.02, .02, ROCK, T(s * .2, -.4, .76), hexc("D79C96")) for s in (-1, 1)]
    L = legs4(.22, -.24, .28, .42, .17, ROCK_D); return [B, H, G] + L


def whale():
    """Mekha: a whale that swims through cloud; temple lanterns hang from its fins and it rains where it sleeps"""
    B, H, G = Part("Body", (0, 0, 1.2)), Part("Head", (0, -.4, 1.3)), Part("fxCore")
    pts = [(0, -1.24, 1.26), (0, -1.14, 1.3), (0, -.78, 1.38), (0, -.3, 1.44), (0, .2, 1.42), (0, .66, 1.42), (0, 1.02, 1.54), (0, 1.26, 1.74)]
    spine(B, pts, [.5, .84, 1.16, 1.24, 1.0, .58, .3, .18], [.34, .62, .92, 1.0, .82, .5, .26, .14], [SEA, SEA, SEA, SEA_L, SEA, SEA, SEA_D], 11, BEL, SEA_D, seed=4)
    for i in range(5): chain(B, [(-.34 + i * .17, -1.16 + abs(i - 2) * .05, 1.06), (-.36 + i * .18, -.7, .955), (-.3 + i * .15, -.14, .945)], [.022, .03, .012], BNE_D, 4)      # throat grooves
    for s in (-1, 1):                                # great wing fins
        pf = [(s * .42, -.52, 1.3), (s * .98, -.44, 1.5), (s * 1.5, -.12, 1.62), (s * 1.82, .34, 1.44)]; pb = [(s * .44, .0, 1.3), (s * .94, .1, 1.46), (s * 1.36, .26, 1.55), (s * 1.8, .4, 1.43)]; v = [Vector(q) for q in pf + pb]
        for i in range(3): a, b, c, d = v[i], v[i + 1], v[i + 5], v[i + 4]; o = Vector((0, 0, .05)); P = B; P.add([a + o, b + o, c + o, d + o, a - o, b - o, c - o, d - o], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 1, 5, 4], [3, 2, 6, 7], [1, 2, 6, 5], [0, 3, 7, 4]], [(SEA_L, SEA, SEA_D)[i], BEL, SEA_L, SEA, SEA_D, SEA])
        for q, k in (((s * 1.0, -.2, 1.44), 1.0), ((s * 1.42, .04, 1.55), .82)):        # lanterns
            seg(B, q, (q[0], q[1], q[2] - .22), .014, .014, MUS_D, 4); z = q[2] - .22; loft(B, [(z - .02, .16 * k, .16 * k, q[0], q[1]), (z + .03, .05, .05, q[0], q[1])], MUS, 6); loft(G, [(z - .2 * k, .1 * k, .1 * k, q[0], q[1]), (z - .12 * k, .18 * k, .18 * k, q[0], q[1]), (z - .02, .12 * k, .12 * k, q[0], q[1])], ABR_L, 7); loft(B, [(z - .25 * k, .1 * k, .1 * k, q[0], q[1]), (z - .2 * k, .12 * k, .12 * k, q[0], q[1])], MUS_D, 6)
        plate(B, mirror_pts([(0, 0), (.24, .12), (.62, .44), (.66, .6), (.34, .42), (.04, .16)], s), -.03, .03, SEA, T(0, 1.24, 1.68, rx=-40), SEA_L)      # flukes
        M = T(s * .5, -.9, 1.34, rz=s * 62); loft(B, [(0, .15, .13, 0, 0), (.03, .13, .11, 0, 0)], BEL, 8, M @ T(rx=90)); loft(B, [(.03, .09, .1, 0, 0), (.045, .08, .09, 0, 0)], BLACK, 8, M @ T(rx=90)); box(B, (s * .018, -.05, .025), (.03, .015, .03), WHITE, M); plate(B, mirror_pts([(-.11, .06), (.11, .08), (.08, .13), (-.1, .11)], s), -.05, .0, SEA_D, M)
        chain(B, [(s * .36, -1.14, 1.16), (s * .62, -1.38, 1.04), (s * .74, -1.3, .8), (s * .96, -1.38, .62)], [.06, .045, .035, .006], MUS, 5)          # barbels
        R = rnd(9 + s)
        for i in range(9): y = -.8 + i * .17; x = .575 * math.sqrt(max(.05, 1 - ((y + .25) / 1.15) ** 2)); loft(G, [(0, .06, .06, 0, 0), (.02, .03, .03, 0, 0)], SUNG_L, 5, T(s * x * .98, y, 1.5 + R.uniform(-.1, .14), ry=s * 72))
    chain(B, [(-.5, -1.06, 1.2), (-.26, -1.2, 1.16), (0, -1.25, 1.15), (.26, -1.2, 1.16), (.5, -1.06, 1.2)], [.03] * 5, SEA_D, 4)
    for i, (y, h) in enumerate(((-.42, .3), (-.16, .4), (.1, .34), (.34, .26), (.56, .18))): plate(B, [(-.13, 0), (.13, -.02), (.3, h)], -.025, .025, MUS if i % 2 else SEA_L, T(0, y, 1.9 - max(0, i - 1) * .07, rz=90), MUS_D)
    R = rnd(3)                                        # the cloud it lies on
    for i in range(11): a = i * 33; r = R.uniform(.3, .85); w = R.uniform(.44, .72); x, y = math.cos(math.radians(a)) * r * .8, math.sin(math.radians(a)) * r * 1.1; loft(H, [(.42, w * .6, w * .6, x, y), (.54, w, w, x, y), (.68, w * .8, w * .8, x, y), (.78, w * .3, w * .3, x, y)], [hexc("BCC9E4"), hexc("E4ECFA"), WHITE], 7)
    for i in range(8): x, y = R.uniform(-.6, .6), R.uniform(-.8, .7); seg(H, (x, y, R.uniform(.12, .2)), (x + .02, y, R.uniform(.3, .42)), .012, .03, hexc("8EC4EE"), 4)
    return [B, H, G]


def whale_cub():
    B, H, G = Part("Body", (0, 0, .7)), Part("Head", (0, 0, .7)), Part("fxCore")
    spine(B, [(0, -.5, .72), (0, -.42, .74), (0, -.16, .78), (0, .14, .78), (0, .38, .78), (0, .56, .9)], [.36, .6, .8, .66, .3, .12], [.3, .54, .7, .58, .26, .1], SEA_L, 10, BEL, SEA)
    for s in (-1, 1): plate(B, mirror_pts([(0, 0), (.3, .06), (.44, .22), (.12, .2)], s), -.03, .03, SEA_L, T(s * .32, -.08, .66, rx=-62), BEL); plate(B, mirror_pts([(0, 0), (.16, .08), (.3, .28), (.08, .16)], s), -.02, .02, SEA_L, T(0, .54, .86, rx=-34), SEA)
    cute(B, .235, -.44, .78, .08, hexc("7FC3F0"), 38); chain(B, [(-.13, -.5, .64), (0, -.525, .6), (.13, -.5, .64)], [.022] * 3, SEA_D, 4)
    seg(B, (0, -.2, 1.1), (.0, -.3, 1.26), .02, .015, MUS_D, 4); loft(G, [(1.2, .08, .08, 0, -.32), (1.27, .13, .13, 0, -.32), (1.34, .07, .07, 0, -.32)], ABR_L, 7)
    for x, y, w in ((-.2, .05, .4), (.2, .08, .42), (0, -.14, .44), (0, .26, .36)): loft(H, [(.14, w * .6, w * .6, x, y), (.22, w, w, x, y), (.32, w * .5, w * .5, x, y)], [hexc("D3DEF2"), WHITE], 7)
    return [B, H, G]


def shade_cat():
    """Ngao: a hunting cat with a bone mask; its mane is torn night and each of its three tails ends in a blade"""
    B, H, G = Part("MountBody", (0, 0, .8)), Part("MountHead", (0, -.7, 1.0)), Part("fxCore")
    spine(B, [(0, .8, .92), (0, .58, 1.02), (0, .2, .92), (0, -.2, .9), (0, -.5, .9), (0, -.76, 1.0), (0, -.9, 1.1)], [.22, .5, .46, .54, .6, .46, .36], [.24, .54, .46, .58, .68, .56, .4], SHD, 8, SHD_L, SHD_D, seed=6)
    for s in (-1, 1):
        for y, z in ((-.34, .96), (-.1, .92), (.14, .92), (.44, 1.0)): plate(G, mirror_pts([(-.05, -.14), (.05, -.05), (.0, .2), (-.04, .04)], s), -.012, .012, VIO, T(s * .285, y, z, rz=s * 90, rx=-8))
    R = rnd(7)
    for i in range(17):                               # mane and smoke
        a = -110 + i * 13.5; M = T(0, -.72, 1.04, rx=-38) @ T(ry=a) @ T(0, 0, .2, rx=R.uniform(26, 44)); L = R.uniform(.4, .62); plate(B, [(-.11, 0), (.1, 0), (.09, L * .5), (.02, L), (-.05, L * .55)], -.025, .025, SHD_D if i % 2 else SHD_L, M, VIO if i % 3 == 0 else SHD)
    for s, x1, z1, x2, z2 in ((-1, -.4, 1.5, -.62, 2.1), (0, .0, 1.62, .06, 2.4), (1, .42, 1.46, .66, 2.0)):
        spine(B, [(0, .78, .98), (x1 * .4, 1.06, 1.14), (x1, 1.2, z1), (x2, 1.06, z2 - .12), (x2 * 1.02, .9, z2 + .04)], [.13, .12, .1, .08, .05], [.13, .12, .1, .08, .05], SHD, 6); plate(G, [(0, -.06), (.13, .1), (.1, .36), (-.12, .74), (-.02, .34), (-.08, .1)], -.018, .018, VIO_L, T(x2 * 1.02, .88, z2, rx=32, ry=s * 20), VIO)
    spine(H, [(0, -.8, 1.14), (0, -1.0, 1.16), (0, -1.2, 1.08), (0, -1.36, 1.02)], [.4, .48, .34, .2], [.42, .44, .3, .18], SHD, 8, SHD_L, SHD_D)
    plate(H, [(0, -.27), (.1, -.2), (.13, -.02), (.25, .1), (.2, .25), (.07, .19), (0, .3), (-.07, .19), (-.2, .25), (-.25, .1), (-.13, -.02), (-.1, -.2)], -.05, .05, BNE, T(0, -1.27, 1.17, rx=-36), BNE_D)          # bone mask
    plate(G, [(0, -.0), (.03, .08), (0, .2), (-.03, .08)], -.066, -.04, VIO, T(0, -1.27, 1.17, rx=-36))
    for s in (-1, 1):
        plate(H, mirror_pts([(.045, .0), (.18, .09), (.16, .14), (.05, .07)], s), -.062, -.04, BLACK, T(0, -1.27, 1.17, rx=-36)); plate(G, mirror_pts([(.07, .03), (.15, .085), (.13, .11), (.07, .065)], s), -.072, -.05, VIO_L, T(0, -1.27, 1.17, rx=-36))
        plate(H, mirror_pts([(-.1, 0), (.1, .02), (.13, .46), (.0, .24)], s), -.035, .035, SHD_D, T(s * .18, -.94, 1.32, rx=18, ry=s * 10), VIO); spike(H, (s * .07, -1.36, .98), (s * .08, -1.38, .82), .05, BNE, 4)
        chain(H, [(s * .2, -1.1, 1.3), (s * .34, -1.06, 1.5), (s * .3, -1.2, 1.72)], [.08, .06, .006], BNE, 5)
    L = [limb("LegFL", (.24, -.5, .84), (.3, -.6, .48), (.3, -.7, .2), (.3, -.84, 0), .17, SHD, SHD_D, BNE, 7, 1.25), limb("LegFR", (-.24, -.48, .84), (-.3, -.34, .5), (-.28, -.3, .22), (-.28, -.42, 0), .17, SHD, SHD_D, BNE, 7, 1.25),
         limb("LegBL", (.22, .56, .96), (.3, .36, .56), (.3, .7, .3), (.3, .6, 0), .19, SHD, SHD_D, BNE, 7, 1.15), limb("LegBR", (-.22, .58, .96), (-.3, .6, .54), (-.3, .94, .3), (-.3, .84, 0), .19, SHD, SHD_D, BNE, 7, 1.15)]
    return [B, H, G] + L


def shade_kit():
    B, H, G = Part("MountBody", (0, 0, .4)), Part("MountHead", (0, -.2, .6)), Part("fxCore")
    spine(B, [(0, .4, .3), (0, .26, .34), (0, .02, .42), (0, -.14, .54)], [.24, .44, .42, .3], [.24, .46, .46, .34], SHD, 8, SHD_L, SHD_D); spine(B, [(0, .38, .34), (.14, .62, .4), (.18, .7, .7), (.08, .6, .86)], [.1, .1, .08, .05], [.1, .1, .08, .05], SHD, 6); plate(G, [(0, -.03), (.08, .06), (-.03, .32), (-.06, .06)], -.015, .015, VIO_L, T(.08, .6, .84, rx=16), VIO)
    spine(H, [(0, -.02, .76), (0, -.2, .78), (0, -.4, .74), (0, -.48, .7)], [.44, .64, .5, .3], [.4, .56, .42, .22], SHD, 9, SHD_L, SHD_D); cute(H, .15, -.45, .78, .085, VIO, 18)
    plate(H, [(.0, .0), (.16, .02), (.22, .16), (.12, .22), (0, .12)], -.03, .03, BNE, T(.02, -.44, .9, rx=-34), BNE_D); box(H, (0, -.5, .69), (.05, .03, .035), hexc("D79CB0"))
    for s in (-1, 1): plate(H, mirror_pts([(-.13, 0), (.11, 0), (.1, .34)], s), -.03, .03, SHD_D, T(s * .2, -.16, .98, ry=s * 12), VIO); spike(H, (s * .05, -.48, .66), (s * .05, -.49, .59), .03, WHITE, 4)
    for i in range(7): plate(B, [(-.07, 0), (.07, 0), (0, .2)], -.02, .02, SHD_L if i % 2 else SHD_D, T(0, -.16, .6, rx=-50) @ T(ry=-96 + i * 32) @ T(0, 0, .18, rx=36), SHD)
    return [B, H, G] + legs4(.13, -.1, .24, .42, .12, SHD_D)


def forge():
    """Tao Fai: a salamander that swallowed a volcano; the vents on its back smoke before it breathes"""
    B, H, G = Part("MountBody", (0, 0, .5)), Part("MountHead", (0, -.7, .6)), Part("fxCore")
    path = [(.5, 1.5, .2), (.2, 1.34, .26), (-.06, 1.06, .36), (-.06, .66, .52), (0, .2, .62), (0, -.3, .64), (0, -.66, .66)]; W = [.04, .18, .32, .66, .98, .94, .7]; Hh = [.04, .18, .3, .54, .72, .7, .58]
    spine(B, path, W, Hh, CRU, 9, LAV, CRU_D, seed=5)
    spine(G, path[1:], [w * 1.015 for w in W[1:]], [h * .8 for h in Hh[1:]], LAV, 9, LAV_L)                                       # fire showing between the plates
    for y, w, z in ((-.62, .8, .8), (-.32, 1.02, .92), (-.02, 1.1, .94), (.28, 1.06, .9), (.56, .86, .78), (.82, .6, .64)):
        for s in (-1, 1): plate(B, mirror_pts([(.0, .05), (w * .3, .03), (w * .52, -.16), (w * .56, -.42), (w * .44, -.46), (w * .38, -.2), (0, -.06)], s), -.15, .11, CRU if int(y * 100) % 4 else CRU_L, T(-.02 if y > .5 else 0, y, z, rx=10), CRU_L)
    for x, y, h, w in ((0, -.34, .46, .4), (.26, .04, .36, .32), (-.26, .02, .4, .34), (0, .36, .36, .32)):                        # vents
        M = T(x, y, .9 - abs(x) * .2, rx=-12, ry=x * 60); loft(B, [(-.06, w * 1.2, w * 1.2, 0, 0), (h * .6, w * .76, w * .76, 0, 0), (h, w * .84, w * .84, 0, 0)], [CRU_L, CRU_D], 7, M); loft(G, [(h - .02, w * .6, w * .6, 0, 0), (h + .03, w * .5, w * .5, 0, 0)], LAV_L, 7, M); flame(G, *(M @ Vector((0, 0, h))), w * .52, h * 1.1, LAV, LAV_L, -10); flame(G, *(M @ Vector((.03, .03, h))), w * .3, h * .7, LAV_L, SUNG_L)
    for y, w, z in ((-.47, .94, .74), (-.17, 1.08, .78), (.13, 1.1, .78), (.42, .98, .7), (.7, .76, .58)):
        for s in (-1, 1): chain(G, [(s * w * .2, y, z + .2), (s * w * .4, y + .03, z + .12), (s * w * .52, y - .03, z - .06), (s * w * .535, y + .03, z - .22), (s * w * .47, y, z - .36)], [.05, .075, .09, .075, .03], LAV, 5); chain(G, [(s * w * .5, y + .0, z + .0), (s * w * .6, y - .03, z - .1), (s * w * .56, y + .02, z - .2)], [.02, .035, .015], LAV_L, 4)
    for s in (-1, 1): chain(G, [(s * .2, -1.5, .8), (s * .17, -1.28, .93), (s * .24, -1.05, 1.02), (s * .12, -.84, 1.07)], [.02, .045, .045, .015], LAV, 5)
    # wide flat head, jaws open on the furnace
    spine(H, [(0, -.6, .78), (0, -.86, .86), (0, -1.16, .84), (0, -1.44, .76), (0, -1.58, .72)], [.76, .98, .94, .68, .4], [.44, .42, .34, .24, .14], CRU, 9, LAV, CRU_D, seed=9)
    spine(H, [(0, -.62, .56), (0, -.86, .46), (0, -1.14, .36), (0, -1.38, .32), (0, -1.48, .32)], [.7, .9, .84, .6, .36], [.34, .26, .2, .14, .1], CRU_L, 9, hexc("B96A3C"), LAV); spine(G, [(0, -.66, .68), (0, -.94, .62), (0, -1.2, .54)], [.6, .7, .4], [.3, .26, .1], LAV_L, 8)
    for s in (-1, 1):
        for i in range(5): a = (.43 - i * .055, -1.02 - i * .11); spike(H, (s * a[0], a[1], .7 - i * .006), (s * a[0], a[1] - .02, .55), .075, BNE, 4); spike(H, (s * (a[0] - .03), a[1], .42 - i * .012), (s * (a[0] - .03), a[1] - .02, .54), .06, BNE, 4)
        M = T(s * .36, -1.06, 1.02, rz=s * 30); loft(H, [(-.12, .28, .28, 0, 0), (.04, .22, .22, 0, 0), (.1, .08, .08, 0, 0)], CRU_L, 7, M); loft(G, [(0, .15, .15, 0, 0), (.02, .1, .1, 0, 0)], LAV_L, 8, M @ T(0, -.115, .0, rx=74)); box(H, (0, -.15, .0), (.025, .03, .12), BLACK, M)
        for i, (y, z, L) in enumerate(((-.66, .9, .6), (-.58, .78, .56), (-.56, .64, .46))): spike(H, (s * .36, y, z), (s * (.44 + L), y + .24 + i * .05, z + .22 - i * .14), .17, CRU_D, 5); spike(G, (s * (.3 + L * .6), y + .13 + i * .03, z + .13 - i * .08), (s * (.5 + L), y + .27 + i * .05, z + .255 - i * .15), .1, LAV, 5)
        box(H, (s * .12, -1.53, .82), (.06, .05, .03), BLACK)
    L = [limb(n, (s * .4, y, .52), (s * .82, y + b, .6), (s * .86, y + b * .5 - .06, .26), (s * .9, y - .14, 0), .2, CRU, CRU_D, LAV_L, 7, 1.35) for n, s, y, b in (("LegFL", 1, -.42, .02), ("LegFR", -1, -.34, .06), ("LegBL", 1, .5, .14), ("LegBR", -1, .58, .1))]
    for P in L: k = P.pivot; q = 1 if k.x > 0 else -1; chain(G, [(k.x + q * .2, k.y - .02, .68), (q * .84, k.y - .02, .62), (q * .95, k.y - .02, .42), (q * .95, k.y - .08, .2)], [.02, .06, .06, .02], LAV, 5)
    for i in range(4): spike(B, (-.05 + i * .06, .9 + i * .13, .5 - i * .06), (-.03 + i * .07, 1.0 + i * .13, .72 - i * .08), .12, CRU_L, 5)
    return [B, H, G] + L


def forge_pup():
    B, H, G = Part("MountBody", (0, 0, .3)), Part("MountHead", (0, -.24, .4)), Part("fxCore")
    spine(B, [(.2, .78, .12), (.08, .6, .18), (0, .34, .28), (0, .04, .34), (0, -.22, .36)], [.05, .18, .4, .5, .42], [.05, .16, .34, .42, .36], CRU_L, 8, hexc("F0A268"), CRU)
    M = T(0, .1, .5, rx=-8); loft(B, [(-.06, .3, .3, 0, 0), (.14, .18, .18, 0, 0), (.2, .21, .21, 0, 0)], CRU_D, 7, M); flame(G, 0, .08, .68, .13, .28, LAV, LAV_L)
    spine(H, [(0, -.14, .46), (0, -.34, .48), (0, -.56, .44), (0, -.68, .4)], [.5, .66, .56, .32], [.4, .46, .36, .2], CRU_L, 9, hexc("F0A268"), CRU); cute(H, .22, -.57, .54, .085, LAV, 32); chain(H, [(-.14, -.66, .34), (0, -.7, .31), (.14, -.66, .34)], [.02] * 3, CRU_D, 4)
    for s in (-1, 1): [spike(G, (s * .24, -.22 + i * .05, .56 - i * .1), (s * (.5 - i * .04), -.1 + i * .05, .68 - i * .16), .09, LAV, 5) for i in range(3)]
    L = [limb(n, (s * .2, y, .28), (s * .36, y, .28), (s * .36, y, .12), (s * .38, y - .04, 0), .1, CRU_L, CRU, None, 6, 1.3) for n, s, y in (("LegFL", 1, -.16), ("LegFR", -1, -.16), ("LegBL", 1, .26), ("LegBR", -1, .26))]; return [B, H, G] + L


def leafball(P, x, y, z, r, c, seed, M=None):
    R = rnd(seed); loft(P, [(z - r * .5, r * 1.0, r * 1.0, x, y), (z - r * .05, r * 2.0, r * 1.9, x, y), (z + r * .5, r * 1.3, r * 1.3, x, y), (z + r * .8, r * .3, r * .3, x, y)], [shade(c, .78), c, shade(c, 1.2)], 7, M)
    for i in range(5): a = R.uniform(0, 6.28); plate(P, [(0, 0), (r * .3, r * .22), (r * .62, 0), (r * .3, -r * .14)], -.012, .012, shade(c, R.uniform(.9, 1.4)), (M or Matrix()) @ T(x + math.cos(a) * r * .7, y + math.sin(a) * r * .7, z + R.uniform(-.3, .3) * r, rz=math.degrees(a), ry=R.uniform(10, 50)))


def grove():
    """Phruek: a white stag whose antlers are an old maple in full red; grass grows where it steps"""
    B, H, G = Part("MountBody", (0, 0, 1.0)), Part("MountHead", (0, -.7, 1.6)), Part("fxCore")
    spine(B, [(0, .7, 1.1), (0, .54, 1.16), (0, .16, 1.1), (0, -.22, 1.1), (0, -.5, 1.2), (0, -.68, 1.48), (0, -.78, 1.76)], [.2, .5, .46, .54, .5, .32, .24], [.24, .52, .5, .6, .62, .4, .26], BRK, 8, WHITE, BRK_D, seed=7)
    for s in (-1, 1):
        for y, z, k in ((-.36, 1.16, 1), (-.06, 1.1, .8), (.24, 1.12, .9), (.5, 1.18, .8)): plate(B, mirror_pts([(-.03, -.12 * k), (.035, -.02), (.01, .16 * k), (-.03, .03)], s), -.012, .012, hexc("7B5F49"), T(s * .262, y, z, rz=s * 90, rx=-6))
        for i in range(5): y = -.56 + i * .22; plate(B, mirror_pts([(0, .1), (.14, .04), (.26, -.12), (.2, -.34), (.12, -.22), (.06, -.36), (.0, -.16)], s), -.12, .1, MOSS if i % 2 else MOSS_L, T(s * .04, y, 1.37 - (.05 if 0 < i < 4 else 0), rx=6), hexc("55752F"))
    R = rnd(2)
    for i in range(9): a = R.uniform(-150, -30); plate(B, [(-.06, 0), (.06, 0), (.02, -.34), (-.03, -.26)], -.02, .02, MOSS_L if i % 2 else MOSS, T(math.cos(math.radians(a)) * .22, -.62 + math.sin(math.radians(a)) * .18, 1.5 - i * .03, rz=a + 90, rx=-8))       # mossy ruff
    spine(H, [(0, -.72, 1.74), (0, -.88, 1.84), (0, -1.08, 1.76), (0, -1.28, 1.64), (0, -1.34, 1.62)], [.24, .3, .24, .16, .12], [.26, .3, .24, .16, .1], BRK, 8, WHITE, BRK_D); box(H, (0, -1.36, 1.645), (.1, .05, .06), CRU_D)
    plate(H, [(0, -.16), (.07, .02), (.05, .2), (0, .3), (-.05, .2), (-.07, .02)], -.02, .02, MUS, T(0, -1.02, 1.92, rx=-56), MUS_D); plate(G, [(0, -.06), (.03, .03), (0, .13), (-.03, .03)], -.035, -.01, hexc("FFD9A0"), T(0, -1.02, 1.92, rx=-56))
    LG = [limb(n, (s * .2, y, 1.02), (s * .2, y + b, .6), (s * .2, y + c, .28), (s * .2, y + c - .05, 0), .13, BRK, hexc("6C5140"), None, 7, .9) for n, s, y, b, c in (("LegFL", 1, -.44, -.14, -.02), ("LegFR", -1, -.4, .0, .02), ("LegBL", 1, .5, -.04, .2), ("LegBR", -1, .5, .06, .3))]
    for P in LG: x, y = P.pivot.x, P.pivot.y; [chain(P, [(x, y + (.14 if y > 0 else -.02), .2), (x + math.cos(a) * .17, y + (.14 if y > 0 else -.04) + math.sin(a) * .17, .05), (x + math.cos(a) * .3, y + (.14 if y > 0 else -.04) + math.sin(a) * .3, .015)], [.06, .05, .01], hexc("6C5140"), 4) for a in (.4, 2.1, 3.9, 5.4)]
    for s in (-1, 1):
        slit(G, s * .135, -1.04, 1.84, .05, .06, hexc("FFE9B0"), 62, 0); plate(H, mirror_pts([(0, 0), (.16, .03), (.3, .12), (.12, .13)], s), -.02, .02, BRK, T(s * .12, -.8, 1.9, rz=s * -14), hexc("D9A08A"))
        A = [(s * .08, -.84, 1.96), (s * .24, -.76, 2.2), (s * .5, -.66, 2.38), (s * .7, -.6, 2.66), (s * .68, -.66, 2.94)]; chain(H, A, [.1, .1, .085, .06, .02], hexc("7B5F49"), 6)
        for a, b, w in ((A[1], (s * .2, -1.0, 2.52), .07), (A[2], (s * .84, -.86, 2.44), .06), (A[2], (s * .36, -.5, 2.74), .065), (A[3], (s * .98, -.5, 2.8), .05)): seg(H, a, b, w, .025, hexc("7B5F49"), 5)
        for i, (x, y, z, r, c) in enumerate(((.2, -1.0, 2.6, .17, LEF_L), (.9, -.84, 2.5, .17, LEF), (.36, -.5, 2.86, .24, LEF), (.68, -.62, 2.98, .25, LEF_L), (1.02, -.5, 2.86, .19, LEF_D), (.56, -.82, 2.66, .17, LEF))): leafball(H, s * x, y, z, r, c, i * 3 + s)
        for x, y, z in ((.84, -.84, 2.3), (.46, -.9, 2.42), (1.0, -.5, 2.6)): seg(H, (s * x, y, z + .1), (s * x, y, z - .02), .01, .01, hexc("7B5F49"), 4); loft(G, [(z - .13, .03, .03, s * x, y), (z - .07, .1, .1, s * x, y), (z - .01, .03, .03, s * x, y)], SUNG_L, 6)
    leafball(H, 0, -.6, 2.72, .24, LEF_D, 21); chain(B, [(0, .7, 1.2), (0, .86, 1.24), (0, .94, 1.1)], [.08, .07, .05], BRK, 5); leafball(B, 0, .94, 1.08, .12, LEF_L, 5)
    return [B, H, G] + LG


def grove_fawn():
    B, H, G = Part("MountBody", (0, 0, .5)), Part("MountHead", (0, -.3, .8)), Part("fxCore")
    spine(B, [(0, .36, .5), (0, .24, .52), (0, -.02, .5), (0, -.22, .54), (0, -.3, .72)], [.14, .34, .32, .3, .18], [.14, .34, .32, .36, .2], BRK, 8, WHITE, BRK_D); R = rnd(4)
    for i in range(8): s = 1 if i % 2 else -1; loft(B, [(0, .05, .05, 0, 0), (.015, .03, .03, 0, 0)], LEF_L, 5, T(s * .15, -.14 + i * .05, .58 + R.uniform(-.05, .05), ry=s * 76))
    spine(H, [(0, -.22, .86), (0, -.36, .9), (0, -.54, .84), (0, -.66, .78)], [.32, .46, .36, .18], [.3, .42, .3, .15], BRK, 9, WHITE, BRK_D); cute(H, .155, -.535, .89, .075, LEF_L, 34); box(H, (0, -.68, .79), (.07, .04, .05), CRU_D)
    for s in (-1, 1): plate(H, mirror_pts([(0, 0), (.14, .03), (.28, .12), (.1, .12)], s), -.02, .02, BRK, T(s * .16, -.28, .98), hexc("D9A08A")); chain(H, [(s * .08, -.32, 1.08), (s * .13, -.32, 1.22), (s * .2, -.32, 1.32)], [.045, .035, .02], hexc("7B5F49"), 5); [plate(H, [(0, 0), (.07, .05), (.17, .02), (.08, -.04)], -.012, .012, LEF_L if a % 2 else LEF, T(s * .2, -.32, 1.32, ry=a * 50 - 70, rz=0 if s > 0 else 180)) for a in range(3)]
    plate(B, [(0, 0), (.1, .07), (.2, 0), (.1, -.05)], -.015, .015, LEF, T(0, .38, .54, rz=90, ry=-30)); return [B, H, G] + legs4(.12, -.2, .24, .46, .08, BRK, None, .1, MOSS)


# ================================================================ the one nobody tames twice
def eclipse():
    """Khlon Tawan: the sun eater. Black scales over molten gold; its horns close round a stolen, darkened sun"""
    B, H, G = Part("Body", (0, 0, 1.1)), Part("Head", (0, -.8, 2.2)), Part("fxCore")
    path = [(0, .72, .98), (0, .52, 1.12), (0, .1, 1.1), (0, -.34, 1.2), (0, -.62, 1.5), (0, -.66, 1.9), (0, -.74, 2.18)]
    spine(B, path, [.3, .66, .68, .84, .7, .46, .4], [.34, .7, .72, .9, .76, .54, .44], OBS, 9, OBS_L, OBS_D, seed=8)
    for i in range(5): z = 1.02 + i * .2; w = (.5, .56, .48, .4, .34)[i]; y = (-.74, -.9, -.985, -.95, -.97)[i]; plate(B, [(-w / 2, .1), (0, .14), (w / 2, .1), (w * .34, -.06), (0, -.13), (-w * .34, -.06)], -.05, .05, MUS if i % 2 else SUNG, T(0, y, z, rx=-(34, 18, 4, -4, 0)[i]), MUS_D)      # golden breast plates
    for s in (-1, 1):
        for y, z, k in ((-.3, 1.28, 1.2), (-.04, 1.16, 1), (.22, 1.14, 1), (.48, 1.14, .9)): plate(G, mirror_pts([(-.03, -.2 * k), (.07, -.06), (.01, .0), (.08, .1), (-.02, .24 * k), (-.0, .05), (-.07, .0)], s), -.012, .012, SUNG, T(s * (.43 if y < -.2 else .36), y, z, rz=s * 90, rx=-6))
        # ragged wings like torn banners, folded up
        rt = Vector((s * .3, -.2, 1.5)); el = Vector((s * 1.02, .22, 2.3)); tp = Vector((s * 1.5, .1, 3.02)); chain(B, [rt, el, tp], [.17, .11, .02], OBS_D, 6); spike(B, el, el + Vector((s * .1, -.26, .16)), .09, SUNG, 5)
        ends = [Vector((s * 1.72, .5, 2.2)), Vector((s * 1.52, .72, 1.6)), Vector((s * 1.12, .86, 1.16)), Vector((s * .46, .6, 1.12))]; prev = tp
        for i, e in enumerate(ends):
            chain(B, [el, (el + e) / 2 + Vector((0, 0, .06)), e], [.06, .045, .008], OBS_D, 5); mid = (prev + e) / 2 * .8 + el * .2; o = Vector((0, .012, 0)); B.add([el + o, prev + o, mid + o, e + o, el - o, prev - o, mid - o, e - o], [[0, 1, 2, 3], [7, 6, 5, 4]], [shade(TEAM, 1 - i * .07), shade(TEAM_D, 1 - i * .05)]); prev = e
            seg(G, mid, mid * .3 + prev * .7, .016, .01, SUNG, 4); seg(G, mid, mid * .4 + el * .6, .016, .002, SUNG, 4)
    R = rnd(6)
    for i in range(11): a = -100 + i * 20; L = R.uniform(.42, .66); plate(B, [(-.1, 0), (.1, 0), (.06, L * .5), (.02, L), (-.05, L * .5)], -.025, .025, OBS_L if i % 2 else OBS_D, T(0, -.58, 1.9, rx=-16) @ T(ry=a) @ T(0, 0, .2, rx=40), SUNG if i % 2 else OBS)
    for i in range(7): y = -.1 + i * .12; spike(B, (0, y, 1.46 - abs(i - 2) * .012), (0, y + .18, 1.74 - i * .025), .13, OBS_L if i % 2 else SUNG, 5)
    spine(H, [(0, -.72, 2.2), (0, -.9, 2.28), (0, -1.14, 2.18), (0, -1.4, 2.04), (0, -1.5, 2.0)], [.42, .54, .42, .26, .18], [.42, .46, .34, .2, .12], OBS, 8, OBS_L, OBS_D); spine(H, [(0, -.86, 2.06), (0, -1.1, 1.92), (0, -1.34, 1.82), (0, -1.4, 1.82)], [.36, .32, .2, .12], [.18, .13, .1, .07], OBS_L, 7); spine(G, [(0, -.84, 2.12), (0, -1.08, 2.04), (0, -1.26, 1.96)], [.28, .24, .08], [.14, .1, .04], SUNG, 6)
    plate(H, [(0, -.3), (.08, -.1), (.2, .06), (.1, .12), (0, .3), (-.1, .12), (-.2, .06), (-.08, -.1)], -.03, .03, SUNG, T(0, -1.16, 2.36, rx=-62), MUS_D)
    for s in (-1, 1):
        slit(G, s * .215, -1.08, 2.26, .075, .07, SUNG_L, 56, 0, None); plate(H, mirror_pts([(-.13, .03), (.13, .1), (.12, .17), (-.12, .09)], s), -.05, .03, OBS_D, T(s * .22, -1.08, 2.26, rz=s * 56))
        for i in range(4): spike(H, (s * (.16 - i * .025), -1.16 - i * .09, 2.05 - i * .035), (s * (.16 - i * .025), -1.18 - i * .09, 1.92 - i * .035), .05, BNE, 4)
        hp = [(s * .18, -.86, 2.44)] + [(s * math.sin(math.radians(a)) * .5, -.8, 3.06 - math.cos(math.radians(a)) * .5) for a in (30, 62, 95, 128, 158)]; chain(H, hp, [.17, .17, .15, .12, .085, .01], OBS_L, 7); [loft(H, [(-.025, .2 - i * .02, .2 - i * .02, 0, 0), (.025, .2 - i * .02, .2 - i * .02, 0, 0)], SUNG, 7, Matrix.Translation(Vector(hp[i])) @ (Vector(hp[i + 1]) - Vector(hp[i - 1])).to_track_quat("Z", "Y").to_matrix().to_4x4()) for i in (1, 2, 3)]
        chain(H, [(s * .2, -.8, 2.16), (s * .46, -.66, 2.2), (s * .66, -.74, 2.4)], [.12, .09, .006], OBS_L, 5); chain(H, [(s * .1, -1.42, 1.98), (s * .34, -1.56, 1.84), (s * .4, -1.5, 1.5), (s * .56, -1.58, 1.3)], [.04, .032, .024, .004], SUNG, 4)
    sun(G, H, (0, -.8, 3.08), .29)
    L = [limb("LegFL", (.34, -.36, 1.1), (.44, -.42, .62), (.42, -.5, .28), (.42, -.64, 0), .25, OBS, OBS_D, SUNG, 8, 1.2), limb("LegFR", (-.34, -.34, 1.1), (-.46, -.56, .76), (-.46, -.84, .5), (-.46, -.92, .0), .25, OBS, OBS_D, SUNG, 8, 1.2),
         limb("LegBL", (.3, .5, 1.08), (.44, .28, .64), (.42, .66, .34), (.42, .54, 0), .27, OBS, OBS_D, SUNG, 8, 1.1), limb("LegBR", (-.3, .52, 1.08), (-.44, .4, .62), (-.42, .78, .34), (-.42, .66, 0), .27, OBS, OBS_D, SUNG, 8, 1.1)]
    spine(B, [(0, .7, 1.0), (.1, 1.06, .84), (.36, 1.36, .5), (.8, 1.42, .3), (1.16, 1.16, .34), (1.2, .86, .5)], [.3, .26, .2, .15, .1, .03], [.32, .26, .2, .15, .1, .03], OBS, 7, OBS_L, OBS_D); [plate(G, [(0, -.05), (.1, .1), (0, .42), (-.1, .1)], -.02, .02, SUNG, T(1.2, .9, .46, rx=40 - i * 40, ry=10)) for i in range(3)]
    return [B, H, G] + L


def sun(G, D, c, r, flare=1.0):
    """a black disc in a burning ring"""
    M = T(*c); loft(D, [(-.05, r * 1.7, r * 1.7, 0, 0), (.05, r * 1.7, r * 1.7, 0, 0)], BLACK, 16, M @ T(rx=90)); loft(G, [(-.02, r * 2.05, r * 2.05, 0, 0), (.02, r * 2.05, r * 2.05, 0, 0)], SUNG_L, 20, M @ T(rx=90))
    for i in range(16): L = r * (1.5 if i % 2 else 1.26) * flare; plate(G, [(-.06 * r / .29, r * .96), (.06 * r / .29, r * .96), (0, L)], -.012, .012, SUNG, M @ T(ry=i * 22.5))


# ================================================================ the people: young, quick, dressed in leather and mustard silk
def p_body(P, mantle=True, skirt=True):
    for s in (-1, 1): loft(P, [(.12, .2, .24, s * .135, 0), (.3, .22, .27, s * .135, 0), (.46, .23, .3, s * .115, 0)], [LTH_D, LTH])
    loft(P, [(.42, .4, .31, 0, 0), (.6, .4, .31, 0, 0), (.78, .5, .35, 0, 0), (.87, .28, .24, 0, 0)], [LTH_D, LTH, LTH_L]); plate(P, [(-.06, .86), (.06, .86), (.0, .66)], -.186, -.14, HTAN)
    plate(P, [(-.22, .8), (-.12, .86), (.2, .54), (.12, .47)], -.205, -.15, MUS, None, MUS_D); loft(P, [(.44, .46, .365, 0, 0), (.5, .45, .36, 0, 0)], MUS_D); loft(P, [(-.02, .12, .12, 0, 0), (.025, .1, .1, 0, 0)], BNE, 6, T(0, -.19, .47, rx=90))
    if skirt:
        for s in (-1, 1): plate(P, mirror_pts([(.05, .46), (.24, .48), (.34, .16), (.24, .22), (.16, .1)], s), -.21, -.175, LTH, None, MUS); plate(P, [(-.16, .48), (.16, .48), (.24, .14), (.08, .2), (-.06, .08), (-.22, .16)], -.018, .018, LTH, T(s * .25, .01, 0, rz=90), MUS)
        plate(P, [(-.24, .5), (.24, .5), (.36, .06), (.16, .2), (.02, .04), (-.14, .2), (-.34, .08)], .17, .205, LTH, None, MUS)
    if mantle:                                       # fur over one shoulder
        R = rnd(5)
        for i in range(12): a = i * 30; plate(P, [(-.08, .03), (.08, .03), (.07, -.12), (.0, -.2 - R.uniform(0, .06)), (-.06, -.11)], -.025, .025, (CRU_L, hexc("7D675C"), LTH_L)[i % 3], T(.29, .02, .82) @ T(rz=a) @ T(0, -.1, 0, rx=-44))
        loft(P, [(.8, .24, .28, .28, .02), (.87, .1, .12, .26, .02)], hexc("7D675C"), 7)
        for i in range(3): spike(P, (.1 - i * .09, -.2, .8 - i * .06), (.1 - i * .1, -.24, .68 - i * .06), .045, BNE, 4)


def p_hand(n, s, e, w, sleeve=None, skin=None, cuff=True, k=1.0):
    P = Part(n, (s * .26, 0, .77)); sh = (s * .26, 0, .77); chain(P, [sh, e, w], [.16 * k, .14 * k, .11 * k], sleeve or LTH, 6); box(P, w, (.13 * k,) * 3, skin or HTAN)
    if cuff: a, b = Vector(e), Vector(w); M = Matrix.Translation(a.lerp(b, .45)) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4(); loft(P, [(0, .165 * k, .165 * k, 0, 0), ((b - a).length * .42, .15 * k, .15 * k, 0, 0)], MUS, 6, M)
    return P


def p_foot(n, x): P = y_foot(n, x); P.c = [LTH_D if c == INKC_L else MUS_D if c == BRS else LTH for c in P.c]; return P
def p_feet(): return [p_foot("FootL", .15), p_foot("FootR", -.15)]


def p_face(P, skin, iris, brow):
    """the leading man's face in other colours"""
    keep = {k: globals()[k] for k in ("FAIR", "FAIR_D", "AMB", "NIGHT_D")}; setpal(FAIR=skin, FAIR_D=shade(skin, .78), AMB=iris, NIGHT_D=brow); y_idol(P); setpal(**keep)


def horns_band(P, t, k=1.0, col=None):
    loft(P, [(t - .12, .575, .545, 0, .0), (t - .05, .575, .545, 0, .0)], MUS, 8)
    for s in (-1, 1): chain(P, [(s * .25, -.05, t - .08), (s * .4 * k, -.06, t + .06), (s * .45 * k, -.1, t + .26 * k), (s * .36 * k, -.16, t + .42 * k)], [.1, .09, .06, .006], col or BNE, 6)


def coil(G, c, r, turns=1, z=0, w=.03, M=None, wob=.0): chain(G, [(c[0] + math.cos(a) * r * (1 + wob * math.sin(a * 3)), c[1] + math.sin(a) * r * (1 + wob * math.sin(a * 3)), c[2] + z * i / (22 * turns)) for i, a in enumerate([2 * math.pi * j / 22 for j in range(22 * turns + 1)])], [w] * (22 * turns + 1), SUNG_L, 5, M)


def p_snare():
    """the snarer: short wolf-cut hair, half a beast mask, a noose of light overhead"""
    B, H, G = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ)), Part("fxLasso"); p_body(B); p_face(H, HTAN, hexc("E09A2A"), hexc("2B2228")); t = HZ + .42; spikes(H, t, hexc("2B2228"), 4, 10, .19); horns_band(H, t, .9)
    M = T(-.2, -.24, t + .02, rx=-24, rz=-30, ry=-14); plate(H, [(0, -.2), (.1, -.12), (.17, .04), (.1, .16), (0, .1), (-.1, .16), (-.17, .04), (-.1, -.12)], -.04, .03, BNE, M, BNE_D); [plate(H, mirror_pts([(.03, .0), (.11, .05), (.09, .09), (.03, .05)], q), -.052, -.03, LTH_D, M) for q in (-1, 1)]
    for a in (-24, 4): plate(H, [(-.05, 0), (.05, 0), (.08, -.5), (.0, -.42), (-.06, -.52)], -.012, .012, MUS, T(.05, .28, HZ + .02, rx=38, ry=a), MUS_D)
    R, L = p_hand("HandR", -1, (-.46, .04, .96), (-.44, -.06, 1.26)), p_hand("HandL", 1, (.42, -.08, .58), (.36, -.34, .6)); coil(G, (-.2, -.1, 1.86), .5, 1, 0, .034, None, .05); chain(G, [(-.44, -.06, 1.26), (-.52, -.1, 1.56), (-.66, -.14, 1.86)], [.03] * 3, SUNG_L, 5); chain(G, [(-.44, -.06, 1.26), (-.3, -.3, .9), (.1, -.42, .5), (.36, -.34, .6)], [.026] * 4, SUNG_L, 5)
    for i in range(3): coil(G, (.3, -.02, .4), .12 + i * .012, 1, .0, .028, T(.02, -.0, 0))
    return [B, H, G, R, L] + p_feet()


def p_piper():
    """the piper: braided girl with a fox-eared hood; her antler flute wakes any beast"""
    B, H, G = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ)), Part("fxNotes"); p_body(B, False); hc = hexc("C77B3A"); p_face(H, hexc("F0C29A"), hexc("3FA06A"), hexc("6B3A22")); t = HZ + .42
    loft(H, [(t - .12, .55, .5, 0, .02), (t + .03, .53, .49, 0, .01), (t + .11, .3, .3, 0, .03)], hc); [plate(H, [(x - .07, t + .03), (x + .07, t + .03), (x + .02, t - k)], -.288, -.238, shade(hc, 1.1)) for x, k in ((-.2, .24), (-.08, .13), (.06, .12), (.19, .26))]
    loft(H, [(HZ + .0, .5, .2, 0, .2), (t, .6, .3, 0, .15)], LTH); loft(H, [(t - .04, .6, .46, 0, .08), (t + .1, .52, .42, 0, .08), (t + .18, .2, .2, 0, .1)], LTH, 8)
    for s in (-1, 1): plate(H, mirror_pts([(-.13, 0), (.1, -.03), (.13, .38)], s), -.04, .04, LTH, T(s * .2, .02, t + .08, ry=s * 10), MUS); chain(H, [(s * .25, -.08, HZ + .2), (s * .29, -.14, HZ - .06), (s * .25, -.2, HZ - .34), (s * .26, -.2, HZ - .46)], [.12, .13, .1, .02], hc, 6); loft(H, [(-.03, .13, .13, 0, 0), (.03, .13, .13, 0, 0)], MUS, 6, T(s * .25, -.2, HZ - .36))
    R, L = p_hand("HandR", -1, (-.46, -.14, .74), (-.2, -.42, .88), None, hexc("E9B990")), p_hand("HandL", 1, (.46, -.16, .7), (.26, -.44, .78), None, hexc("E9B990")); chain(R, [(-.04, -.32, .93), (-.22, -.44, .9), (-.5, -.52, .82), (-.76, -.5, .88), (-.86, -.42, 1.04)], [.05, .06, .065, .08, .15], BNE, 7); [spike(R, (-.56, -.52, .84), (-.62, -.58, 1.06), .05, BNE_D, 5), loft(R, [(-.03, .1, .1, 0, 0), (.03, .1, .1, 0, 0)], MUS, 6, T(-.38, -.48, .86, ry=70))]
    for i in range(3): r = .22 + i * .2; chain(G, [(-.9 - i * .07 + math.sin(a) * .06, -.4, 1.1 + i * .12) if 0 else (-.92 - math.cos(a) * r * .55, -.36 + math.sin(a * 1.5) * .05, 1.14 + math.sin(a) * r) for a in [-.9 + j * .3 for j in range(7)]], [.008, .03, .04, .04, .04, .03, .008], MOSS_L if i % 2 else SUNG_L, 5)
    plate(B, [(-.22, .84), (.22, .84), (.34, .2), (.1, .32), (-.06, .16), (-.34, .26)], .2, .23, MUS, T(rx=6), MUS_D); return [B, H, G, R, L] + p_feet()


WIN, WIN_L, WIN_D = hexc("5A1830"), hexc("8C2B46"), hexc("35101F")


def p_lord():
    """Phraewa-bound: the young lord of beasts. Wine-dark wolf-cut hair, gold-green eyes, the sun eater's arm where his own should be"""
    B, H, G = Part("Body", (0, 0, 1.0)), Part("Head", (0, 0, 2.0)), Part("fxCore"); sk = hexc("E2AB80")
    for s in (-1, 1): loft(B, [(.16, .17, .2, s * .16, 0), (.55, .22, .25, s * .16, -.01), (1.04, .25, .3, s * .12, 0)], [LTH_D, LTH], 6); loft(B, [(.44, .25, .28, s * .16, -.01), (.52, .25, .28, s * .16, -.01)], MUS_D, 6)
    loft(B, [(1.0, .44, .32, 0, 0), (1.2, .36, .27, 0, 0), (1.5, .54, .35, 0, 0), (1.72, .6, .34, 0, 0), (1.84, .26, .23, 0, 0)], [LTH_D, sk, sk, sk], 6); loft(B, [(1.8, .17, .17, 0, 0), (1.98, .16, .17, 0, -.01)], sk, 6)
    for s in (-1, 1): plate(B, mirror_pts([(.015, 1.72), (.22, 1.7), (.22, 1.56), (.03, 1.53)], s), -.19, -.13, shade(sk, 1.07)); [box(B, (s * .06, -.155 - .0, z), (.085, .03, .055), shade(sk, 1.06)) for z in (1.42, 1.33, 1.24)]; plate(B, mirror_pts([(.17, 1.8), (.3, 1.74), (.33, 1.1), (.24, 1.02), (.19, 1.4)], s), -.21, -.16, LTH, None, MUS)
    plate(G, [(-.17, 1.76), (-.07, 1.66), (-.11, 1.6), (.0, 1.46), (-.04, 1.42), (-.13, 1.56), (-.1, 1.62), (-.2, 1.72)], -.212, -.19, SUNG)            # the mark spreading from the arm
    loft(B, [(1.0, .47, .35, 0, 0), (1.13, .43, .32, 0, 0)], MUS_D, 6); loft(B, [(-.02, .2, .2, 0, 0), (.04, .16, .16, 0, 0)], BNE, 7, T(0, -.2, 1.07, rx=90)); [chain(B, [(.14 + k * .05, -.18, 1.05), (.22 + k * .06, -.23, .8), (.2 + k * .1, -.2, .5)], [.05, .06, .012], (MUS, WIN_L)[k], 4) for k in (0, 1)]
    for s in (-1, 1): plate(B, mirror_pts([(.08, 1.04), (.27, 1.05), (.5, .36), (.34, .44), (.2, .24)], s), -.22, -.18, LTH, None, MUS); plate(B, [(-.18, 1.06), (.18, 1.06), (.34, .3), (.12, .4), (-.06, .2), (-.3, .34)], -.02, .02, LTH, T(s * .27, .03, 0, rz=90, rx=-7 * s), MUS)
    # cloak of black pelt with a long ragged hem
    plate(B, [(-.4, 1.74), (.4, 1.74), (.52, 1.0), (.82, .16), (.5, .32), (.3, .06), (.06, .3), (-.2, .04), (-.4, .3), (-.74, .12), (-.5, 1.0)], .2, .25, OBS, T(rx=7), MUS); R = rnd(8)
    for i in range(26): a = i * 360 / 26; L = R.uniform(.24, .4); plate(B, [(-.1, .03), (.1, .03), (.08, -L * .5), (.0, -L), (-.07, -L * .5)], -.03, .03, (OBS, OBS_L, hexc("55485E"))[i % 3], T(0, .04, 1.84) @ T(rz=a) @ T(0, -.24, 0, rx=-52)) if not 150 > (a + 180) % 360 - 105 > 0 or i % 9 == 0 else None
    # face and hair: narrow jaw and long lashes as for a leading man, colours of his own
    P = Part("h"); p_face(P, sk, hexc("A9C43A"), WIN_D); t = HZ + .42
    loft(P, [(t - .12, .56, .52, 0, .02), (t + .05, .57, .54, 0, .02), (t + .15, .44, .43, 0, .03), (t + .21, .2, .2, 0, .04)], [WIN, WIN, WIN_L], 8); loft(P, [(HZ + .02, .46, .14, 0, .2), (t, .58, .26, 0, .15)], WIN)
    for i in range(12): a = 360 * i / 12 + 8; r = .19; k = R.uniform(.22, .36); loft(P, [(0, .2, .14, 0, 0), (k * .55, .13, .09, .03, 0), (k, .01, .01, .08, 0)], (WIN, WIN_L, WIN)[i % 3], 4, T(math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r + .02, t + .02, rz=a, ry=50))
    for i in range(9): a = i * 40 + 15; plate(P, [(-.07, 0), (.07, 0), (.05, .13), (.1, .29), (-.03, .15)], -.035, .035, (WIN, WIN_L, hexc("A63A55"))[i % 3], T(math.sin(math.radians(a)) * .12 * (i % 3), .04 + math.cos(math.radians(a)) * .11 * (i % 3), t + .1, rz=a, ry=30, rx=-16))
    for x, k, w, lean, c in ((-.27, .46, .1, -.02, WIN), (-.19, .25, .12, -.08, WIN_L), (-.08, .15, .12, -.08, WIN), (.03, .2, .11, .05, WIN_L), (.12, .13, .11, .08, WIN), (.21, .3, .11, .06, WIN_L), (.28, .5, .1, .02, WIN)): plate(P, [(x - w / 2, t + .07), (x + w / 2, t + .07), (x + w * .36 + lean * .5, t - k * .55), (x + lean, t - k), (x - w * .3 + lean * .5, t - k * .5)], -.305, -.245, c)
    for s in (-1, 1):
        for i, (z0, L) in enumerate(((HZ + .2, .34), (HZ + .08, .3), (HZ - .02, .36))): spike(P, (s * .24, .1 + i * .04, z0), (s * (.36 + i * .03), .16 + i * .06, z0 - L), .15, WIN if i % 2 else WIN_L, 5)
    chain(P, [(-.2, .06, t + .1), (-.34, .1, t + .26), (-.38, .02, t + .46), (-.26, -.1, t + .6)], [.13, .11, .08, .006], OBS_L, 6); [loft(P, [(-.02, .13, .13, 0, 0), (.025, .13, .13, 0, 0)], SUNG, 6, T(-.3, .085, t + .2, ry=-34))]; seg(P, (.262, -.02, HZ + .12), (.27, -.02, HZ - .06), .03, .008, SUNG, 4); plate(P, [(.17, HZ + .13), (.2, HZ + .03), (.215, HZ + .13)], -.252, -.2, SUNG)
    H.add(P.v, P.f, P.c, T(0, 0, 1.98 - HZ * 1.06, s=1.06))
    L = Part("HandL", (.38, 0, 1.66)); chain(L, [(.34, 0, 1.68), (.54, .02, 1.36), (.38, -.3, 1.2)], [.18, .16, .12], sk, 6); loft(L, [(-.02, .18, .18, 0, 0), (.16, .15, .15, 0, 0)], LTH, 6, T(.47, -.12, 1.29, rx=60, rz=30)); box(L, (.38, -.32, 1.2), (.13, .13, .13), sk); chain(G, [(.38, -.33, 1.2), (.5, -.5, .84), (.36, -.56, .5), (.52, -.5, .16)], [.03] * 4, SUNG_L, 5)
    A = Part("HandR", (-.38, 0, 1.66)); spine(A, [(-.34, 0, 1.68), (-.58, .02, 1.56), (-.78, -.06, 1.24), (-.82, -.34, 1.04), (-.8, -.5, .98)], [.26, .36, .32, .4, .34], [.26, .38, .34, .4, .28], OBS, 8, OBS_L, OBS_D)         # the beast's arm
    for i, (q, d) in enumerate((((-.56, .04, 1.7), (-.78, .16, 1.98)), ((-.68, .06, 1.56), (-.98, .16, 1.76)), ((-.78, .04, 1.36), (-1.08, .14, 1.46)))): spike(A, q, d, .15, OBS_L if i % 2 else SUNG, 5)
    for i in range(4): x = -.96 + i * .11; chain(A, [(x, -.52, 1.0), (x - .03 + i * .02, -.7, .98), (x - .01 + i * .02, -.82, .84)], [.11, .09, .07], OBS_D, 5); spike(A, (x - .01 + i * .02, -.8, .87), (x + .01 + i * .015, -.9, .64), .07, SUNG, 4)
    for a, b in (((-.5, -.17, 1.6), (-.64, -.2, 1.44)), ((-.64, -.2, 1.44), (-.72, -.24, 1.28)), ((-.72, -.24, 1.28), (-.84, -.36, 1.25)), ((-.7, -.19, 1.42), (-.84, -.2, 1.36))): seg(G, a, b, .045, .03, SUNG, 4)
    BT = [y_boot("FootL", .17, 1.15), y_boot("FootR", -.17, 1.15)]
    for P in BT: P.c = [LTH_D if c == INKC_L else MUS_D if c == BRS else LTH for c in P.c]
    return [B, H, G, L, A] + BT


CUBS = dict(crag=crag_cub, whale=whale_cub, cat=shade_kit, forge=forge_pup, grove=grove_fawn)
GROWN = dict(crag=crag, whale=whale, cat=shade_cat, forge=forge, grove=grove)
FOLK = dict(snare=p_snare, piper=p_piper, lord=p_lord)
