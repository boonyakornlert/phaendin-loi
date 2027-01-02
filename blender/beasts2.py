# Second draft of the beast hunters, 2027-01-02: the owner found the first one weak. Runs after beasts.py and replaces its grown beasts,
# the legend and the lord. Heavier fronts, real paws, flowing manes; every beast has one shape you can tell from its shadow.
NT = [hexc("15163A"), hexc("23235E"), hexc("38348C"), hexc("5A4CB8")]      # night hair, root to tip
NTL = hexc("B9AEFF")
IVO, IVO_D = hexc("F3E8CF"), hexc("C2AA7C")
GLD, GLD_D = hexc("E8AE34"), hexc("8F6118")


def lock(P, a, d, L, w, cols, drop=.35, side=0, n=5, flat=.55):
    """one tuft of hair that leaves along d and falls"""
    a = Vector(a); d = Vector(d).normalized(); pts = [a + d * L * t + Vector((side * L * t * t, 0, -drop * L * t * t)) for t in (0, .3, .62, 1)]
    spine(P, pts, [w * .8, w, w * .66, .012], [w * .8 * flat, w * flat, w * .5 * flat, .01], cols if isinstance(cols, list) else [cols] * 3, n, jit=.1, seed=int(abs(a.x * 91 + a.z * 57)) + 1)


def gem(G, c, r, col=None): loft(G, [(-r, .004, .004, 0, 0), (0, r * 1.1, r * 1.1, 0, 0), (r, .004, .004, 0, 0)], col or SUNG_L, 4, T(*c))


def ball(G, c, r, col, n=10):
    loft(G, [(r * math.sin(a), 2 * r * math.cos(a) + .004, 2 * r * math.cos(a) + .004, 0, 0) for a in [math.radians(q) for q in (-90, -55, -20, 20, 55, 90)]], col, n, T(*c))


def leg(name, pts, ws, col, dark, claw, paw=1.0, back=None, toes=3):
    """muscle, joint, wrist, then a broad paw with separate toes"""
    P = Part(name, pts[0]); cs = col if isinstance(col, list) else [col]; cs = (cs + [cs[-1]] * 9)[:len(pts) - 2] + [dark]; spine(P, pts, ws, [w * 1.18 for w in ws], cs, 8, None, back, jit=.1, seed=int(abs(pts[0][1] * 77)) + 2)
    x, y, z = pts[-1]; w = ws[-1] * 1.25 * paw; loft(P, [(0, w * 1.28, w * 1.3, x, y - w * .1), (w * .3, w * 1.26, w * 1.26, x, y - w * .08), (w * .78, w * .84, w * .88, x, y + w * .05)], dark, 9)
    for i in range(toes):
        k = i - (toes - 1) / 2; bx = x + k * w * .48; a = (bx, y - w * .5, w * .32); b = (bx + k * w * .1, y - w * 1.05, w * .22); spine(P, [a, tuple((Vector(a) + Vector(b)) / 2 + Vector((0, 0, w * .1))), b], [w * .46, w * .48, w * .34], [w * .42, w * .44, w * .3], dark, 6)
        chain(P, [(b[0], b[1] + .02, b[2] + w * .05), (b[0] + k * w * .05, b[1] - w * .3, b[2] + w * .03), (b[0] + k * w * .07, b[1] - w * .55, .01)], [w * .27, w * .2, .006], claw, 5)
    return P


def scaleplate(P, M, w, h, col, edge, th=.07, pts=None):
    """a pointed scale with a raised spine and a coloured rim"""
    q = pts or [(-.5, .36), (-.2, .5), (.2, .5), (.5, .36), (.42, -.12), (0, -.55), (-.42, -.12)]; plate(P, [(x * w, z * h) for x, z in q], -th * .2, th * .5, edge, M); plate(P, [(x * w * .84, z * h * .84 + h * .01) for x, z in q], -th * .55, 0, col, M)
    v = [Vector((0, -th * 1.1, .05 * h)), *[Vector((x * w * .6, -th * .5, z * h * .6)) for x, z in q]]; n = len(q); P.add(v, [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)], [shade(col, 1.18 if i < n / 2 else .9) for i in range(n)], M)


def crack(G, pts, w=.05, col=None): chain(G, pts, [w * .25] + [w * (1.1 if i % 2 else .8) for i in range(len(pts) - 2)] + [w * .15], col or SUNG, 4)


def sunhalo(G, c, r, rays=20, M=None, w=.05, k=1.0):
    M = (M or Matrix()) if M else T(*c)
    chain(G, [M @ Vector((math.cos(a) * r, 0, math.sin(a) * r)) for a in [2 * math.pi * i / 36 for i in range(37)]], [w] * 37, SUNG_L, 5); chain(G, [M @ Vector((math.cos(a) * r * .88, 0, math.sin(a) * r * .88)) for a in [2 * math.pi * i / 36 for i in range(37)]], [w * .35] * 37, SUNG, 4)
    for i in range(rays): L = r * ((1.42, 1.2, 1.3, 1.16)[i % 4] - 1) * k; plate(G, [(-r * .075, r * 1.03), (r * .075, r * 1.03), (r * .035, r * 1.03 + L * .55), (-r * .01, r * 1.03 + L), (-r * .02, r * 1.03 + L * .5)], -.015, .015, SUNG if i % 2 else hexc("FFD978"), M @ T(ry=i * 360 / rays))


# ================================================================ the sun eater
def eclipse():
    """Khlon Tawan, second form: a hill of obsidian wolf and dragon. The sun it stole burns behind its ribs; its mane is the night that followed"""
    B, H, G, TL = Part("Body", (0, 0, 1.5)), Part("Head", (0, -1.0, 2.5)), Part("fxCore"), Part("Tail", (0, 1.0, 1.5)); R = rnd(12)
    path = [(0, 1.08, 1.5), (0, .82, 1.56), (0, .3, 1.46), (0, -.3, 1.72), (0, -.72, 1.9), (0, -.98, 2.28), (0, -1.1, 2.62)]; spine(B, path, [.4, .92, .78, 1.3, 1.18, .74, .5], [.42, .94, .8, 1.34, 1.24, .8, .54], OBS_L, 10, OBS, OBS_D, seed=8)
    for i in range(6):                               # plates down the back, each with a fin
        y = -.34 + i * .26; z = (2.4, 2.24, 2.04, 1.98, 2.02, 1.96)[i]; scaleplate(B, T(0, y, z, rx=-96 + i * 4, rz=180), .74 - i * .05, .46, OBS, GLD_D, .1); chain(B, [(0, y - .04, z), (0, y + .12, z + .26 - i * .02), (0, y + .32, z + .36 - i * .03)], [.19, .12, .008], OBS_L, 5)
    for s in (-1, 1):
        for y, z, w, h, a in ((-.5, 1.96, .78, .86, -16), (.72, 1.66, .62, .74, -12)): scaleplate(B, T(s * (.66 if y < 0 else .48), y, z, rz=s * 90) @ T(rx=a), w, h, OBS_L, GLD, .13)      # shoulder and hip shields
        for y, z in ((-.06, 1.6), (.16, 1.52), (.38, 1.5)): crack(G, [(s * (.6 - (y + .06) * .5), y - .05, z + .3), (s * (.645 - (y + .06) * .5), y + .03, z + .1), (s * (.63 - (y + .06) * .5), y - .05, z - .06), (s * (.5 - (y + .06) * .4), y + .02, z - .28)], .07)
        crack(G, [(s * .74, -.86, 2.16), (s * .82, -.62, 2.02), (s * .84, -.48, 1.8), (s * .8, -.58, 1.62)], .07); crack(G, [(s * .56, .5, 1.9), (s * .62, .7, 1.74), (s * .62, .84, 1.5)], .06)
    # the stolen sun in a cage of ribs
    c = (0, -1.16, 1.6); ball(G, c, .3, [hexc("FF7A1A"), hexc("FFA726"), hexc("FFCF4A"), hexc("FFA726"), hexc("FF7A1A")], 12); [spike(G, (math.sin(a) * .22, -1.2, 1.6 + math.cos(a) * .22), (math.sin(a) * (.44 + .08 * (i % 2)), -1.24, 1.6 + math.cos(a) * (.4 + .08 * (i % 2))), .11, hexc("FF8A1F"), 4) for i, a in enumerate([k * .628 for k in range(10)])]; loft(B, [(-.3, .5, .5, 0, 0), (.05, .96, .94, 0, 0), (.22, .9, .86, 0, 0)], OBS_D, 10, T(0, -1.0, 1.62, rx=90))
    for s in (-1, 1):
        for i, (z, w) in enumerate(((1.98, .44), (1.8, .5), (1.6, .52), (1.4, .46))): chain(B, [(s * w, -.82, z + .05), (s * w * 1.0, -1.2, z + .01), (s * w * .62, -1.5, z - .06), (s * .07, -1.5 + abs(i - 1.5) * .03, z - .15)], [.1, .11, .09, .035], IVO if i % 2 == 0 else IVO_D, 6)
    chain(B, [(0, -1.3, 2.06), (0, -1.5, 1.8), (0, -1.53, 1.5), (0, -1.34, 1.2)], [.11, .1, .09, .02], IVO, 6)
    # mane: four collars of falling night, stars caught in it
    for j, (y, z, r, L, n) in enumerate(((-.36, 2.02, .52, .86, 13), (-.62, 2.2, .5, .8, 13), (-.86, 2.44, .42, .7, 12), (-1.02, 2.66, .32, .56, 11))):
        for i in range(n):
            a = math.radians(-128 + 256 * i / (n - 1)); rx, rz = math.sin(a), math.cos(a); p = (rx * r * 1.05, y + .05, z + rz * r * .78); k = R.uniform(.82, 1.18); lock(B, p, (rx * .75, .78, rz * .55 + .12), L * k, .3, [NT[0], NT[1 + (i + j) % 2], NT[2 + (i * j) % 2]], .55, rx * .1)
            if (i + j) % 2 == 0: q = Vector(p) + Vector((rx * .46, .5, rz * .3 - .0)) * L * k; gem(G, q + Vector((rx * .09, 0, .09)), R.uniform(.022, .05), hexc("FFF6D8") if i % 3 else NTL)
    for i in range(7): a = math.radians(-60 + 20 * i); lock(B, (math.sin(a) * .3, -1.18 - math.cos(a) * .04, 2.34), (math.sin(a) * .7, -.5, -.9), .46 + .08 * (i % 2), .22, [NT[0], NT[1], NT[2]], .1)      # beard over the breastbone
    # head: ivory mask over a black trophy, jaws a little open on gold light
    spine(H, [(0, -1.06, 2.72), (0, -1.28, 2.84), (0, -1.56, 2.74), (0, -1.86, 2.58), (0, -2.04, 2.53)], [.5, .6, .44, .28, .2], [.5, .5, .36, .22, .16], OBS, 8, OBS_D, OBS_L)
    spine(H, [(0, -1.24, 2.94), (0, -1.42, 2.95), (0, -1.62, 2.83), (0, -1.9, 2.66), (0, -2.1, 2.58), (0, -2.14, 2.5)], [.4, .56, .44, .3, .22, .12], [.2, .3, .28, .2, .16, .08], IVO, 8, IVO_D, hexc("FFF8E6"), seed=3)
    spine(H, [(0, -1.2, 2.56), (0, -1.5, 2.42), (0, -1.8, 2.28), (0, -1.96, 2.25)], [.42, .34, .23, .12], [.2, .15, .12, .07], OBS_L, 8); spine(G, [(0, -1.22, 2.66), (0, -1.5, 2.55), (0, -1.78, 2.42)], [.34, .27, .1], [.16, .12, .04], SUNG_L, 7)
    plate(G, [(0, -.15), (.045, .0), (0, .17), (-.045, .0)], -.03, .0, SUNG, T(0, -1.44, 3.105, rx=-64)); box(H, (0, -2.13, 2.59), (.13, .08, .07), OBS_D)
    for s in (-1, 1):
        M = T(s * .25, -1.56, 2.83, rz=s * 46, rx=-8, s=1.25); plate(H, mirror_pts([(-.15, -.05), (-.02, -.085), (.15, .05), (.05, .09), (-.1, .06)], s), -.06, .02, OBS_D, M); plate(G, mirror_pts([(-.1, -.02), (-.01, -.045), (.11, .04), (.0, .035)], s), -.08, -.03, SUNG_L, M)
        plate(H, mirror_pts([(-.17, .05), (.0, .07), (.2, .18), (.1, .2), (-.12, .13)], s), -.1, .03, IVO, M); crack(G, [(s * .17, -1.68, 2.84), (s * .13, -1.82, 2.74), (s * .15, -1.94, 2.64)], .035)
        for i in range(5): spike(H, (s * (.165 - i * .02), -1.6 - i * .11, 2.63 - i * .038), (s * (.165 - i * .02), -1.63 - i * .11, (2.46 if i != 3 else 2.36) - i * .036), .065 if i != 3 else .085, WHITE, 5); spike(H, (s * (.145 - i * .02), -1.56 - i * .095, 2.42 - i * .04), (s * (.145 - i * .02), -1.57 - i * .095, 2.55 - i * .045), .05, WHITE, 4)
        chain(H, [(s * .22, -1.2, 3.02), (s * .4, -1.08, 3.24), (s * .52, -.8, 3.44), (s * .5, -.46, 3.54), (s * .38, -.2, 3.72)], [.19, .17, .13, .085, .008], OBS_L, 7); chain(H, [(s * .29, -1.14, 2.88), (s * .5, -1.02, 2.96), (s * .68, -.78, 2.98), (s * .74, -.54, 3.1)], [.14, .11, .07, .006], OBS_L, 6)
        for q0, q1, w in (((.33, -1.13, 3.15), (.37, -1.1, 3.2), .2), ((.44, -1.0, 3.3), (.47, -.94, 3.34), .175)): a, b = Vector((s * q0[0], *q0[1:])), Vector((s * q1[0], *q1[1:])); seg(H, a, b, w, w, GLD, 7)
        plate(H, mirror_pts([(-.07, 0), (.12, .03), (.3, .34), (.08, .24)], s), -.035, .035, OBS, T(s * .24, -1.16, 2.94, rx=16, rz=s * -28), GLD)
        for i in range(3): lock(H, (s * .27, -1.34 + i * .1, 2.72 - i * .05), (s * .8, .7, -.1 - i * .25), .46, .2, [NT[0], NT[1], NT[3]], .3)
    for s in (-1, 1): crack(G, [(s * .9, -.3, 1.5), (s * .92, -.44, 1.34), (s * .9, -.34, 1.16)], .05); crack(G, [(s * .78, .7, 1.24), (s * .8, .56, 1.06), (s * .74, .66, .88), (s * .7, .84, .7)], .05)
    sunhalo(G, (0, -.2, 3.08), 1.08, 24, T(0, -.16, 3.12, rx=-10), .065, 1.15)
    L = [leg("LegFL", [(.5, -.5, 1.78), (.66, -.5, 1.24), (.64, -.52, .8), (.66, -.66, .36), (.66, -.74, .12)], [.56, .52, .36, .33, .32], [OBS_L, OBS_L, OBS], OBS_D, GLD, 1.02, OBS_L), leg("LegFR", [(-.5, -.5, 1.78), (-.66, -.66, 1.3), (-.64, -.92, .9), (-.66, -1.1, .42), (-.66, -1.2, .12)], [.56, .52, .36, .33, .32], [OBS_L, OBS_L, OBS], OBS_D, GLD, 1.02, OBS_L),
         leg("LegBL", [(.38, .78, 1.5), (.56, .54, 1.02), (.54, .78, .68), (.54, 1.0, .46), (.54, .86, .12)], [.6, .56, .34, .28, .3], [OBS_L, OBS_L, OBS], OBS_D, GLD, 1.05, OBS_L), leg("LegBR", [(-.38, .82, 1.5), (-.56, .74, 1.0), (-.54, 1.06, .68), (-.54, 1.3, .46), (-.54, 1.18, .12)], [.6, .56, .34, .28, .3], [OBS_L, OBS_L, OBS], OBS_D, GLD, 1.05, OBS_L)]
    for P, y in zip(L[:2], (-.56, -.96)):
        s = 1 if P.pivot.x > 0 else -1; scaleplate(P, T(s * .66, y - .2, .84, rx=10 if y > -.7 else 22), .46, .7, OBS_L, GLD, .1); scaleplate(P, T(s * .86, y + .02, 1.2, rz=s * 76, rx=-6), .5, .56, OBS, GLD_D, .09); crack(G, [(s * .9, y + .1, 1.0), (s * .86, y - .0, .8), (s * .88, y + .02, .6), (s * .84, y - .1, .4)], .055)
    # tail: a comet of the same night
    tp = [(0, 1.0, 1.55), (.06, 1.36, 1.46), (.26, 1.76, 1.24), (.6, 2.1, 1.14), (.98, 2.22, 1.36), (1.2, 2.1, 1.74), (1.16, 1.9, 2.06)]; spine(TL, tp, [.34, .46, .56, .54, .42, .26, .01], [.34, .46, .54, .5, .38, .24, .01], [NT[0], NT[0], NT[1], NT[1], NT[2], NT[3]], 8, NT[0])
    for i in range(1, 6):
        d = (Vector(tp[i + 1]) - Vector(tp[i])).normalized()
        for k in range(7): a = k * .9 + i; u = Vector((math.cos(a), 0, math.sin(a))); p = Vector(tp[i]) + u * .17; lock(TL, p, d + u * .45, .58, .21, [NT[i // 3], NT[1 + i // 3], NT[2 + (k % 2)]], -.1 if i > 3 else .2); gem(G, p + (d + u * .6) * .3, R.uniform(.02, .045), hexc("FFF6D8") if k % 2 else NTL) if k % 2 else None
    return [B, H, G, TL] + L


# ================================================================ Ratti, second form
def p_lord():
    """Ratti, heir of the sun eater: bare-chested under an open black coat, hair turning into night, two of the beast's own claws circling him"""
    B, H, G = Part("Body", (0, 0, 1.2)), Part("Head", (0, 0, 2.2)), Part("fxCore"); sk = hexc("E4B088"); up = .22; M0 = T(0, 0, up); R = rnd(8); BK, BK_L = hexc("1D1926"), hexc("332C42")
    for s in (-1, 1): spine(B, [(s * .13, 0, 1.3), (s * .17, -.03, .9), (s * .15, .03, .5), (s * .13, .08, .22)], [.3, .26, .2, .13], [.32, .28, .22, .14], BK, 7)
    loft(B, [(1.0, .43, .31, 0, 0), (1.16, .36, .26, 0, 0), (1.34, .41, .28, 0, 0), (1.56, .6, .36, 0, 0), (1.72, .66, .35, 0, 0), (1.84, .28, .23, 0, 0)], [BK, sk, sk, sk, sk], 8, M0); loft(B, [(1.8, .175, .175, 0, 0), (1.99, .165, .17, 0, -.01)], sk, 7, M0)
    for s in (-1, 1):
        plate(B, mirror_pts([(.012, 1.7), (.2, 1.73), (.27, 1.64), (.22, 1.52), (.03, 1.5)], s), -.205, -.12, shade(sk, 1.06), M0); [plate(B, mirror_pts([(.012, z), (.1, z + .01), (.11, z - .075), (.012, z - .085)], s), -.17, -.1, shade(sk, 1.05), M0) for z in (1.45, 1.35, 1.25)]
        plate(B, mirror_pts([(.13, 1.44), (.17, 1.48), (.16, 1.2), (.11, 1.14)], s), -.15, -.08, shade(sk, .9), M0); chain(B, [(s * .02, -.17, 1.77 + up), (s * .16, -.16, 1.82 + up), (s * .28, -.08, 1.84 + up)], [.02, .03, .02], shade(sk, 1.1), 4)
        # coat: high collar, sharp shoulders, gold hem
        plate(B, mirror_pts([(.19, 1.82), (.31, 1.84), (.4, 1.7), (.34, 1.3), (.3, 1.0), (.2, 1.06), (.26, 1.4)], s), -.225, -.16, BK, M0, GLD); plate(B, mirror_pts([(.0, 0), (.16, .0), (.24, .36), (.06, .3)], s), -.025, .025, BK, T(s * .12, .06, 1.82 + up, rx=-8, rz=s * 52), GLD)
        scaleplate(B, T(s * .4, .0, 1.78 + up, rz=s * 78, rx=-44), .46, .46, BK_L, GLD, .1); scaleplate(B, T(s * .47, .0, 1.66 + up, rz=s * 80, rx=-22), .4, .4, BK, GLD, .08)
    # mark of the eclipse over the heart
    Mk = T(0, -.215, 1.615 + up, rx=-4); loft(B, [(-.01, .12, .12, 0, 0), (.02, .12, .12, 0, 0)], BLACK, 14, Mk @ T(rx=90)); loft(G, [(-.012, .165, .165, 0, 0), (.006, .165, .165, 0, 0)], SUNG_L, 14, Mk @ T(rx=90)); [plate(G, [(-.014, .09), (.014, .09), (0, .18 if i % 2 else .135)], -.006, .006, SUNG, Mk @ T(ry=i * 30)) for i in range(12)]
    for s in (-1, 1): crack(G, [(s * .1, -.214, 1.66 + up), (s * .2, -.208, 1.71 + up), (s * .28, -.19, 1.67 + up)], .024); crack(G, [(s * .05, -.19, 1.53 + up), (s * .09, -.185, 1.42 + up), (s * .05, -.18, 1.3 + up)], .022)
    loft(B, [(.98, .48, .36, 0, 0), (1.1, .44, .32, 0, 0)], GLD, 8, M0); loft(B, [(1.0, .49, .37, 0, 0), (1.03, .49, .37, 0, 0)], GLD_D, 8, M0); loft(B, [(-.03, .22, .22, 0, 0), (.03, .18, .18, 0, 0)], GLD_D, 8, T(0, -.2, 1.04 + up, rx=90)); gem(G, (0, -.25, 1.04 + up), .06)
    # long split robe blown to one side
    for i in range(14):
        a = math.radians(-155 + 310 * i / 13); x, y = math.sin(a), math.cos(a); L = .98 + .24 * abs(math.sin(i * 1.9)); c = Vector((x * .2, y * .15, 1.04 + up)); e = c + Vector((x * .38 + .12, y * .34 + .12, -L)); m = (c + e) / 2 + Vector((x * .1, y * .1, .06)); t = Vector((y, -x, 0)) * .13; V = [c - t * .75, c + t * .75, m + t * 1.15, e + t * .9 + Vector((0, 0, .17)), e, e - t * 1.1 + Vector((0, 0, .1)), m - t * 1.15]; o = Vector((x, y, 0)) * .012
        B.add([v + o for v in V] + [v - o for v in V], [[0, 1, 2, 6], [6, 2, 3, 4, 5], [13, 9, 8, 7], [12, 11, 10, 9, 13]], [BK if i % 2 else BK_L, BK if i % 2 else BK_L, WIN, WIN]); chain(B, [V[3] + o, V[4] + o, V[5] + o], [.026] * 3, GLD, 4); chain(B, [V[2] + o * 1.5, V[3] + o * 1.5], [.018] * 2, GLD, 4)
    for s, L in ((-1, .86), (1, 1.0)): chain(B, [(s * .07, -.22, 1.06 + up), (s * .12 + .03, -.33, .7 + up), (s * .1 + .1, -.3, 1.04 + up - L)], [.07, .09, .015], GLD if s < 0 else WIN_L, 4)
    # face, then hair in layers: short fringe, long back that becomes night
    P = Part("h"); p_face(P, sk, hexc("F2B62C"), hexc("17142B")); t = HZ + .42; HB = [hexc("191730"), hexc("25224A")]
    loft(P, [(t - .12, .54, .5, 0, .04), (t + .04, .57, .54, 0, .03), (t + .15, .46, .45, 0, .04), (t + .21, .2, .2, 0, .05)], HB[0], 11); loft(P, [(HZ + .0, .4, .16, 0, .2), (t, .54, .26, 0, .16)], HB[0], 8)
    for i, (x, k, lean, w, q) in enumerate(((-.25, .6, -.08, .13, 0), (-.19, .4, -.14, .15, 1), (-.1, .24, -.15, .15, 0), (-.01, .14, -.08, .12, 1), (.06, .22, .11, .14, 0), (.14, .32, .15, .15, 1), (.22, .44, .1, .14, 0), (.27, .64, .05, .12, 1))): spine(P, [(x * .75, -.14, t + .13), (x + lean * .1, -.262, t + .05), (x + lean * .55, -.3, t - k * .5), (x + lean * .8, -.285, t - k)], [w, w * 1.15, w * .8, .01], [.07, .07, .05, .01], [HB[q], HB[q], HB[1]], 5)
    for i in range(11): a = math.radians(-150 + i * 30); lock(P, (math.sin(a) * .16, .05 - math.cos(a) * .13, t + .14), (math.sin(a), -math.cos(a) * .8 + .2, .55), .34 + .06 * (i % 3), .17, [HB[0], HB[1], NT[2]], .9)
    H.add(P.v, P.f, P.c, T(0, 0, 2.0 - HZ * 1.04 + up, s=1.04)); z0 = 2.0 + up
    for i in range(15):
        a = math.radians(-78 + i * 11.2); x = math.sin(a); k = 1.25 + .4 * abs(math.sin(i * 2.3)); p0 = (x * .27, .2 + math.cos(a) * .1, z0 + .2 + .1 * math.cos(a)); lock(H, p0, (x * .42 + .14, .5, -.62), k, .22, [HB[i % 2], NT[1], NT[2 + i % 2]], .18, .16); gem(G, Vector(p0) + Vector((x * .42 + .2, .62, -.66)) * k * R.uniform(.5, .75), R.uniform(.018, .036), hexc("FFF6D8") if i % 2 else NTL)
    for s in (-1, 1):
        chain(H, [(s * .2, -.02, z0 + .47), (s * .36, .04, z0 + .58), (s * .48, .16, z0 + .7), (s * .46, .32, z0 + .86), (s * .34, .42, z0 + 1.02)], [.12, .12, .095, .06, .006], OBS_L, 7); seg(H, (s * .31, .02, z0 + .545), (s * .35, .035, z0 + .572), .135, .135, GLD, 7); seg(H, (s * .275, -.02, z0 + .14), (s * .285, -.02, z0 - .1), .035, .006, SUNG, 4)
    # arms: the left raises a small black sun, the right hangs open
    L = Part("HandL", (.4, 0, 1.72 + up)); spine(L, [(.38, 0, 1.72 + up), (.62, .0, 1.4 + up), (.7, -.1, 1.26 + up), (.92, -.4, 1.42 + up)], [.2, .2, .17, .12], [.2, .2, .17, .12], [BK, BK, sk], 7); seg(L, (.73, -.14, 1.285 + up), (.87, -.33, 1.385 + up), .19, .16, GLD, 7); seg(L, (.745, -.16, 1.295 + up), (.855, -.31, 1.375 + up), .2, .175, BK_L, 7); box(L, (.95, -.44, 1.45 + up), (.13, .13, .06), sk)
    for i in range(4): a = -50 + i * 34; chain(L, [(.95 + math.sin(math.radians(a)) * .05, -.45 - math.cos(math.radians(a)) * .05, 1.47 + up), (.95 + math.sin(math.radians(a)) * .11, -.45 - math.cos(math.radians(a)) * .11, 1.54 + up)], [.04, .025], sk, 5)
    sun(G, L, (.95, -.46, 1.78 + up), .11, 1.1)
    A = Part("HandR", (-.4, 0, 1.72 + up)); spine(A, [(-.38, 0, 1.72 + up), (-.62, .02, 1.36 + up), (-.74, -.1, 1.0 + up), (-.75, -.15, .9 + up)], [.2, .2, .14, .11], [.2, .2, .14, .11], [BK, BK, sk], 7); seg(A, (-.64, 0, 1.3 + up), (-.72, -.08, 1.06 + up), .19, .155, GLD, 7); seg(A, (-.65, -.01, 1.27 + up), (-.71, -.07, 1.09 + up), .2, .17, BK_L, 7); [chain(A, [(-.75 + i * .035 - .05, -.15, .9 + up), (-.77 + i * .045 - .06, -.2, .81 + up), (-.76 + i * .04 - .05, -.24, .74 + up)], [.04, .035, .02], sk, 5) for i in range(4)]
    # the beast's claws, as big as he is
    CL = []; K = Part("fxClaw")
    for s, c, rz in ((-1, (-1.42, -.1, 1.9), -14), (1, (1.52, .1, 2.3), 20)):
        P = Part("ClawL" if s > 0 else "ClawR", c); M = T(*c, rz=rz, ry=s * 8, s=.95); CL.append(P); spine(P, [(s * .1, .24, .62), (s * .06, .14, .36), (0, .02, .06), (0, -.06, -.14)], [.1, .34, .46, .42], [.1, .3, .36, .28], OBS_L, 8, OBS, OBS_D, M=M); scaleplate(P, M @ T(0, -.2, .1, rx=6), .46, .56, OBS_L, GLD, .1); scaleplate(P, M @ T(s * .04, -.06, .42, rx=18), .36, .44, OBS, GLD, .09)
        for i in range(5):
            x = (-.24, -.09, .07, .22, s * -.34)[i]; th = i == 4; a = Vector((x * (1 if not th else .7), -.08, -.14 if not th else .06)); pts = [a, a + Vector((x * .55, -.2, -.16)), a + Vector((x * .8, -.42, -.34)), a + Vector((x * .6, -.5, -.62))]; pts = [M @ q for q in pts]; chain(P, pts[:3], [.16, .145, .12], OBS, 6); seg(P, pts[1].lerp(pts[0], .15), pts[1].lerp(pts[2], .15), .165, .165, GLD, 6); chain(P, [pts[2], pts[2].lerp(pts[3], .5) + Vector((0, -.04, 0)), pts[3]], [.115, .08, .005], GLD if i % 2 else SUNG, 5)
        for q in (-.12, .12): chain(K, [M @ Vector((q, -.24, .3)), M @ Vector((q * .6, -.265, .12)), M @ Vector((q * 1.2, -.24, -.04))], [.012, .045, .01], SUNG, 4)
        for i in range(5): gem(K, M @ Vector((R.uniform(-.4, .4), R.uniform(-.1, .4), .55 + i * .11)), .03)
    sunhalo(G, None, .88, 24, T(0, .42, 2.3 + up, rx=-4), .055, 1.2)
    F = [y_boot("FootL", .15, 1.0), y_boot("FootR", -.15, 1.0)]
    for P in F: P.c = [BK if c == INKC_L else GLD if c == BRS else BK_L for c in P.c]; P.v = [v + Vector((0, .06, .1)) for v in P.v]
    return [B, H, G, L, A] + CL + [K] + F


# ================================================================ the five
def crag():
    """Phupha: a mountain that stood up. Ape shoulders, boar's head, two fists like boulders"""
    B, H, G = Part("MountBody", (0, 0, 1.2)), Part("MountHead", (0, -.6, 1.5)), Part("fxCore"); R = rnd(5); RK = [ROCK_D, ROCK, hexc("8C8792")]
    spine(B, [(0, .62, .72), (0, .46, .9), (0, .16, 1.22), (0, -.18, 1.58), (0, -.42, 1.72), (0, -.6, 1.66)], [.5, .86, 1.12, 1.66, 1.56, .8], [.5, .74, .96, 1.06, .9, .6], ROCK, 9, hexc("8D7F78"), ROCK_D, seed=3, jit=.12)
    def peak(x, y, z, w, h, rx, ry, k):
        M = T(x, y, z, rx=rx, ry=ry, rz=k * 40); loft(B, [(-.2, w * 1.15, w * 1.05, 0, 0), (h * .28, w * .84, w * .74, .03, 0), (h * .58, w * .5, w * .46, -.03, .01)], [ROCK_D, RK[1 + k % 2]], 7, M); loft(B, [(h * .53, w * .6, w * .55, -.03, .01), (h * .74, w * .33, w * .3, .0, 0), (h, .015, .015, .02, 0)], [hexc("DDE6EE"), WHITE], 7, M)
        for i in range(4): a = i * 90 + 30; plate(B, [(-.05 * w, .0), (.07 * w, .0), (.01, -h * .22)], -w * .31, -w * .2, WHITE, M @ T(z=h * .56, rz=a) @ T(rx=-12))
    for k, q in enumerate(((0, .08, 1.86, .92, 1.24, -10, 0), (.62, -.12, 1.84, .76, .96, -4, 20), (-.64, -.1, 1.84, .8, 1.06, -4, -18), (.36, .44, 1.5, .64, .72, -34, 14), (-.34, .46, 1.5, .62, .7, -34, -14), (.98, -.24, 1.66, .46, .56, 0, 42), (-1.0, -.22, 1.66, .46, .6, 0, -42))): peak(*q, k)
    for x, y, z, s in ((.34, -.5, 2.0, 1.1), (-.3, -.48, 2.02, 1.25), (-.08, -.52, 2.04, .9), (.86, -.42, 1.86, .95), (-.92, -.46, 1.84, 1.05), (.5, .3, 1.84, 1), (-.52, .28, 1.86, 1.1)): pine(B, x, y, z, s * 1.05)
    # chest: amber seam under cracked stone
    for x, z, w, a in ((-.36, 1.5, .5, 8), (.36, 1.5, .5, -8), (-.22, 1.16, .38, 4), (.22, 1.16, .38, -4)): loft(B, [(-.1, w, .46, 0, 0), (.05, w * .82, .38, 0, 0), (.1, w * .5, .2, 0, 0)], RK[2], 6, T(x, -.5 + (1.5 - z) * .75, z, rx=78, rz=a))
    crack(G, [(0, -.62, 1.66), (.05, -.64, 1.46), (-.05, -.5, 1.3), (.03, -.32, 1.02)], .13, ABR); [crystal(G, s * x, y, z, .13, h, ABR if i % 2 else ABR_L, rx, s * ry) for s in (-1, 1) for i, (x, y, z, h, rx, ry) in enumerate(((.66, .22, 1.44, .4, -30, 50), (.56, .36, 1.3, .34, -50, 40), (.76, .06, 1.5, .28, -10, 64)))]
    # boar's head low between the shoulders
    spine(H, [(0, -.5, 1.54), (0, -.76, 1.54), (0, -1.0, 1.4), (0, -1.22, 1.24), (0, -1.3, 1.2)], [.66, .74, .56, .42, .36], [.66, .7, .54, .38, .3], ROCK, 8, hexc("8D7F78"), ROCK_D, seed=8); loft(H, [(0, .38, .3, 0, 0), (.07, .31, .24, 0, 0)], hexc("A77E7A"), 7, T(0, -1.3, 1.2, rx=80)); [box(H, (s * .075, -1.375, 1.21), (.055, .03, .1), CRU_D) for s in (-1, 1)]
    plate(H, [(-.42, .04), (-.16, .13), (.16, .13), (.42, .04), (.22, -.12), (0, -.06), (-.22, -.12)], -.16, .1, ROCK_L, T(0, -.94, 1.72, rx=-28))
    for s in (-1, 1):
        plate(H, mirror_pts([(-.1, -.06), (.1, 0), (.1, .07), (-.1, .05)], s), -.03, .02, CRU_D, T(s * .29, -.96, 1.52, rz=s * 50)); plate(G, mirror_pts([(-.08, -.03), (.08, .01), (.06, .05), (-.07, .02)], s), -.05, -.02, ABR_L, T(s * .29, -.96, 1.52, rz=s * 50))
        chain(H, [(s * .2, -1.08, 1.12), (s * .44, -1.28, 1.02), (s * .6, -1.52, 1.16), (s * .56, -1.62, 1.5), (s * .42, -1.58, 1.78)], [.22, .22, .18, .11, .008], BNE, 7); seg(H, (s * .37, -1.22, 1.05), (s * .44, -1.29, 1.03), .25, .25, MUS, 7); plate(H, mirror_pts([(0, 0), (.16, .04), (.36, .24), (.1, .2)], s), -.035, .035, ROCK, T(s * .3, -.64, 1.76, rz=s * -18), hexc("B98A86"))
    L = []
    for s, n in ((1, "LegFL"), (-1, "LegFR")):
        P = Part(n, (s * .86, -.3, 1.68)); f = -.66 if s > 0 else -.82; spine(P, [(s * .78, -.26, 1.72), (s * 1.12, -.3, 1.44), (s * 1.24, -.4, 1.0), (s * 1.16, f, .56)], [.66, .62, .46, .5], [.66, .62, .5, .54], [ROCK_D, ROCK, ROCK_L], 8, jit=.14, seed=4)
        loft(P, [(0, .62, .68, 0, 0), (.16, .86, .88, 0, 0), (.42, .84, .84, 0, 0), (.62, .5, .56, 0, 0)], [ROCK_D, ROCK, RK[2]], 8, T(s * 1.16, f - .08, 0, rz=12 * s)); [loft(P, [(-.13, .17, .26, 0, 0), (.1, .19, .28, 0, 0), (.16, .12, .18, 0, 0)], RK[2] if i % 2 else ROCK_L, 6, T(s * 1.16 + (i - 1.5) * .2, f - .5, .25, rx=-8)) for i in range(4)]
        scaleplate(P, T(s * 1.42, -.34, 1.26, rz=s * 84, rx=-10), .58, .62, ROCK_L, MOSS, .14); plate(P, [(-.26, .1), (.26, .1), (.2, -.12), (.07, -.05), (-.02, -.2), (-.16, -.08)], -.08, .1, MOSS_L, T(s * 1.08, -.42, 1.82, rz=s * 30, rx=-62)); crack(G, [(s * 1.44, f + .12, .86), (s * 1.5, f, .62), (s * 1.58, f - .04, .42), (s * 1.52, f - .1, .2)], .07, ABR); L.append(P)
    L += [leg(n, [(s * .36, .52, .86), (s * .5, .38, .56), (s * .5, .5, .3), (s * .5, .46, .12)], [.5, .46, .4, .38], ROCK, ROCK_D, ROCK_L, .95) for n, s in (("LegBL", 1), ("LegBR", -1))]; return [B, H, G] + L


def whale():
    """Mekha: half whale, half river dragon. A lit belly, gold crest, ribbons for fins; it coils over its own weather"""
    B, H, G, CD = Part("Body", (0, 0, 1.5)), Part("Head", (0, -.9, 2.1)), Part("fxCore"), Part("Cloud"); R = rnd(3); AQS = hexc("6FC0DE")
    p = [(0, -1.24, 2.16), (0, -1.02, 2.2), (0, -.66, 2.12), (0, -.34, 1.78), (.04, -.06, 1.34), (.18, .34, 1.12), (.3, .8, 1.3), (.14, 1.16, 1.74), (-.18, 1.3, 2.2), (-.42, 1.2, 2.6)]
    spine(B, p, [.5, .74, .86, .92, .98, .84, .6, .4, .26, .12], [.3, .54, .72, .86, .9, .76, .54, .36, .22, .1], [SEA_L, SEA_L, SEA, SEA, SEA, SEA, SEA_D, SEA_D, SEA], 11, None, SEA_D, seed=4)
    fr = [(Vector(p[i]), (Vector(p[min(i + 1, 9)]) - Vector(p[i - 1])).normalized()) for i in range(1, 9)]
    for i in range(13):                              # pale belly scales with lantern light between them
        u = i / 12 * 5.2; j = int(u); q = fr[j][0].lerp(fr[min(j + 1, 7)][0], u - j); d = fr[j][1].lerp(fr[min(j + 1, 7)][1], u - j).normalized(); s = Vector((1, 0, 0)); n = d.cross(s).normalized(); n = -n if n.z > 0 and i > 5 or n.y > 0 and i <= 5 else n; r = (.27, .34, .4, .44, .44, .38, .28, .2)[j]; w = (.5, .6, .66, .68, .64, .52, .38, .3)[j]; w *= .72; M = Matrix.Translation(q + n * r * .93) @ Matrix((s, -n, s.cross(-n))).transposed().to_4x4()
        plate(B, [(-w / 2, .05), (w / 2, .05), (w * .4, -.1), (-w * .4, -.1)], -.05, .06, BEL if i % 2 else hexc("DDE7EA"), M); plate(G, [(-w * .38, -.005), (w * .38, -.005), (w * .3, -.04), (-w * .3, -.04)], -.066, .0, ABR_L if i % 2 else SUNG_L, M @ T(z=-.085))
    for i in range(1, 8):                            # crest along the spine
        q, d = fr[i][0], fr[i][1]; n = Vector((1, 0, 0)).cross(d).normalized(); n = -n if (n.y < 0 and i < 4) or (n.z < 0 and i > 4) else n; r = (.3, .36, .42, .43, .38, .27, .18, .1)[i]; a = q + n * r * .8; lock(B, a, n * .9 + d * .7, .56 - i * .03, .2, [MUS_D, GLD, SUNG], 0, 0, 5, .4)
    # broad whale head, dragon crown
    spine(H, [(0, -.92, 2.24), (0, -1.14, 2.34), (0, -1.44, 2.26), (0, -1.74, 2.12), (0, -1.88, 2.08)], [.7, .84, .74, .5, .28], [.5, .5, .4, .26, .16], SEA, 9, SEA_D, SEA_L, seed=2); spine(H, [(0, -.94, 2.04), (0, -1.2, 1.98), (0, -1.5, 1.94), (0, -1.76, 1.97)], [.66, .76, .6, .3], [.34, .32, .22, .12], BEL, 9, hexc("D5E1E6")); [chain(H, [(x, -1.0, 1.84 + abs(x) * .2), (x * .95, -1.3, 1.81 + abs(x) * .2), (x * .6, -1.64, 1.89)], [.018, .03, .01], hexc("9FB4C2"), 4) for x in (-.24, -.12, 0, .12, .24)]
    for s in (-1, 1):
        plate(H, mirror_pts([(-.14, -.04), (.02, -.07), (.14, .05), (-.04, .07)], s), -.03, .03, SEA_D, T(s * .375, -1.34, 2.24, rz=s * 64)); plate(G, mirror_pts([(-.09, -.02), (.02, -.04), (.1, .035), (-.02, .035)], s), -.05, .0, SUNG_L, T(s * .385, -1.34, 2.24, rz=s * 64)); plate(H, mirror_pts([(-.18, .05), (.16, .09), (.14, .17), (-.14, .12)], s), -.07, .04, SEA_L, T(s * .37, -1.33, 2.24, rz=s * 64))
        chain(H, [(s * .22, -1.06, 2.5), (s * .36, -.88, 2.76), (s * .4, -.56, 2.94), (s * .28, -.26, 3.14)], [.13, .12, .08, .006], GLD, 6); chain(H, [(s * .36, -.86, 2.76), (s * .56, -.74, 2.9), (s * .62, -.54, 3.08)], [.08, .06, .005], GLD, 5); [lock(H, (s * .36, -1.04 + i * .06, 2.3 - i * .13), (s * .9, .6, .35 - i * .4), .54 - i * .05, .2, [SEA_L, AQS, hexc("BFE9F2")], .2, 0, 5, .3) for i in range(4)]
        chain(H, [(s * .2, -1.78, 2.06), (s * .46, -1.96, 1.98), (s * .66, -1.82, 1.7), (s * .58, -1.72, 1.36), (s * .78, -1.78, 1.08)], [.06, .05, .04, .03, .004], GLD, 5)
        # wing fins that run out into ribbons
        a = [Vector((s * .4, -.5, 1.72)), Vector((s * .98, -.58, 2.06)), Vector((s * 1.5, -.3, 2.2)), Vector((s * 1.86, .14, 2.02)), Vector((s * 2.02, .6, 1.66)), Vector((s * 2.3, .98, 1.6))]; b = [Vector((s * .4, .04, 1.4)), Vector((s * .84, .02, 1.66)), Vector((s * 1.22, .12, 1.8)), Vector((s * 1.58, .38, 1.76)), Vector((s * 1.86, .7, 1.56)), a[5]]; o = Vector((0, 0, .03))
        for i in range(5): B.add([a[i] + o, a[i + 1] + o, b[i + 1] + o, b[i] + o, a[i] - o, a[i + 1] - o, b[i + 1] - o, b[i] - o], [[0, 1, 2, 3], [7, 6, 5, 4]], [(SEA, SEA_L, AQS, hexc("9CD9E8"), hexc("CDF0F5"))[i], (BEL, BEL, hexc("CFE6EE"), hexc("CDF0F5"), WHITE)[i]])
        chain(B, a, [.1, .09, .07, .05, .035, .004], GLD, 5); [chain(B, [a[i], b[i] + (b[i] - a[i]) * .1], [.05, .015], SEA_L, 4) for i in (1, 2, 3)]
        for q, k in ((a[2], .9),): seg(B, q, q - Vector((0, 0, .26)), .014, .014, MUS_D, 4); ball(G, q - Vector((0, 0, .38)), .1, ABR_L, 7); loft(B, [(-.27, .17, .17, 0, 0), (-.21, .04, .04, 0, 0)], GLD, 6, Matrix.Translation(q))
        for i in range(7): u = i * .9; j = int(u); q = fr[j + 0][0].lerp(fr[min(j + 1, 7)][0], u - j); gem(G, (q.x + s * (.4, .45, .49, .5, .44, .32, .22)[j], q.y, q.z + .06), .035, hexc("DDF6FF"))
        for k in range(4): lock(B, p[9], (s * (.5 + k * .3), -.2 + k * .2, 1.0 - k * .35), 1.02 - k * .14, .24, [SEA_L, AQS, hexc("CDF0F5")], .1, s * .2, 5, .25)
    for i in range(17): a = i * 2.4; r = .25 + .06 * i; w = R.uniform(.46, .78) * (1.15 - i * .02); x, y = math.cos(a) * r * .9 + .1, math.sin(a) * r * 1.05 + .15; z = .1 + .1 * math.cos(r * 2); loft(CD, [(z, w * .6, w * .6, x, y), (z + .13, w, w, x, y), (z + .3, w * .78, w * .78, x, y), (z + .4, w * .3, w * .3, x, y)], [hexc("B4C3E0"), hexc("E4ECFA"), WHITE], 7)
    for s in (0, 1): plate(G, [(0, 0), (.1, .02), (.02, -.16), (.1, -.15), (-.06, -.42), (-.01, -.2), (-.08, -.2)], -.015, .015, SUNG_L, T(.5 - s * .9, -.3 + s * .5, .36, rz=s * 60))
    return [B, H, G, CD]


def shade_cat():
    """Ngao: a panther already leaning into the leap. Bone mask, a mane of violet smoke, three scythes for a tail"""
    B, H, G = Part("MountBody", (0, 0, 1.0)), Part("MountHead", (0, -.9, 1.3)), Part("fxCore"); R = rnd(7); PK, PK_L = hexc("1F1B2C"), hexc("37304C"); SM = [hexc("261B40"), hexc("4A2F86"), VIO, VIO_L]
    spine(B, [(0, .98, 1.2), (0, .76, 1.28), (0, .3, 1.1), (0, -.2, 1.12), (0, -.56, 1.2), (0, -.84, 1.3), (0, -1.02, 1.42)], [.3, .7, .58, .84, .86, .6, .44], [.34, .76, .6, .84, .9, .68, .48], PK_L, 9, PK, hexc("2A243A"), seed=6)
    for s in (-1, 1):
        for y, z, k in ((-.3, 1.24, 1.2), (-.06, 1.16, 1.1), (.16, 1.14, 1), (.38, 1.18, .9), (.62, 1.34, .9)): x = (.43, .41, .345, .33, .35)[(-.3, -.06, .16, .38, .62).index(y)]; crack(G, [(s * (x - .05), y - .03, z + .28 * k), (s * (x + .01), y + .03, z + .1 * k), (s * x, y - .03, z - .06 * k), (s * (x - .08), y + .03, z - .26 * k)], .05, VIO)
    for j, (y, z, r, L) in enumerate(((-.44, 1.34, .38, .72), (-.68, 1.44, .36, .66), (-.9, 1.54, .3, .54))):
        for i in range(12):
            a = math.radians(-125 + 250 * i / 11); rx, rz = math.sin(a), math.cos(a); k = R.uniform(.8, 1.3); lock(B, (rx * r, y, z + rz * r * .85), (rx * .8, .75, rz * .7 + .25), L * k, .22, [SM[0], SM[i % 2], SM[2] if (i + j) % 3 else SM[3]], -.12, rx * .1)
    for i in range(3): s = i - 1; lock(B, (s * .1, -.96, 1.3), (s * .6, -.3, -1), .36, .2, [SM[0], SM[0], SM[1]], 0)
    for s, a1, a2, a3 in ((-1, (-.42, 1.46, 1.66), (-.9, 1.5, 2.1), (-1.1, 1.14, 2.5)), (0, (.0, 1.6, 1.9), (.06, 1.6, 2.5), (.02, 1.16, 2.9)), (1, (.5, 1.46, 1.56), (1.02, 1.42, 1.9), (1.24, 1.04, 2.24))):
        spine(B, [(0, .94, 1.26), a1, a2, a3], [.2, .17, .14, .09], [.2, .17, .14, .09], PK, 7); v = Vector(a3); d = Vector((v.x * .12, -1, -.05)).normalized(); M = Matrix.Translation(v) @ T(rz=90 + s * 14, ry=0)
        plate(G, [(.12, -.05), (-.08, .12), (-.44, .2), (-.86, .06), (-1.16, -.26), (-.82, -.08), (-.44, .0), (-.12, -.08)], -.014, .014, VIO_L, M @ T(rz=180) @ T(ry=180) if 0 else Matrix.Translation(v) @ T(rz=90 + s * 14)); plate(B, [(.14, -.08), (-.06, .15), (-.44, .24), (-.84, .12), (-.44, .13), (-.1, .03)], -.035, .035, IVO, Matrix.Translation(v) @ T(rz=90 + s * 14), IVO_D); seg(B, v + Vector((0, .05, -.05)), v + Vector((0, -.04, .04)), .15, .15, GLD, 6)
    spine(H, [(0, -.92, 1.48), (0, -1.14, 1.54), (0, -1.38, 1.44), (0, -1.6, 1.34)], [.5, .6, .44, .26], [.5, .54, .38, .22], PK, 8, PK_L, hexc("2A243A")); spine(H, [(0, -1.16, 1.3), (0, -1.4, 1.22), (0, -1.58, 1.19)], [.36, .28, .14], [.14, .12, .07], PK_L, 7); spine(G, [(0, -1.16, 1.36), (0, -1.4, 1.3), (0, -1.54, 1.26)], [.28, .22, .06], [.1, .08, .03], VIO, 6)
    spine(H, [(0, -1.08, 1.74), (0, -1.28, 1.7), (0, -1.46, 1.55), (0, -1.68, 1.4), (0, -1.72, 1.32)], [.36, .56, .42, .26, .12], [.14, .26, .26, .2, .08], IVO, 8, IVO_D, hexc("FFF8E6")); plate(G, [(0, -.16), (.04, .02), (0, .2), (-.04, .02)], -.03, .0, VIO, T(0, -1.35, 1.81, rx=-52))
    for s in (-1, 1):
        M = T(s * .215, -1.4, 1.6, rz=s * 48, rx=-12); plate(H, mirror_pts([(-.13, -.05), (.0, -.08), (.15, .06), (-.04, .07)], s), -.05, .02, BLACK, M); plate(G, mirror_pts([(-.09, -.02), (.0, -.045), (.11, .045), (-.02, .03)], s), -.07, -.02, VIO_L, M); plate(H, mirror_pts([(-.15, .05), (.02, .07), (.22, .22), (.06, .18)], s), -.09, .03, IVO, M)
        chain(H, [(s * .17, -1.2, 1.78), (s * .36, -1.14, 1.98), (s * .4, -1.26, 2.24), (s * .3, -1.44, 2.4)], [.12, .11, .07, .005], IVO, 6); plate(H, mirror_pts([(-.1, 0), (.12, .02), (.2, .42), (.03, .26)], s), -.035, .035, PK, T(s * .24, -1.04, 1.68, rx=22, ry=s * 12), VIO)
        for i in range(4): spike(H, (s * (.13 - i * .02), -1.46 - i * .06, 1.33 - i * .02), (s * (.13 - i * .02), -1.48 - i * .06, 1.12 if i == 2 else 1.22), .055, WHITE, 4)
        for i in range(2): crack(G, [(s * .2, -1.5, 1.5 - i * .06), (s * .16, -1.58, 1.46 - i * .05), (s * .12, -1.64, 1.42 - i * .04)], .022, VIO)
    L = [leg("LegFL", [(.34, -.56, 1.12), (.44, -.6, .8), (.42, -.84, .5), (.42, -1.06, .24), (.42, -1.14, .09)], [.38, .34, .24, .21, .21], PK_L, PK, IVO, 1.2), leg("LegFR", [(-.34, -.54, 1.12), (-.44, -.42, .78), (-.42, -.42, .46), (-.42, -.52, .22), (-.42, -.6, .09)], [.38, .34, .24, .21, .21], PK_L, PK, IVO, 1.2),
         leg("LegBL", [(.3, .74, 1.22), (.44, .44, .88), (.42, .7, .54), (.42, .92, .36), (.42, .78, .09)], [.46, .44, .24, .19, .2], PK_L, PK, IVO, 1.15), leg("LegBR", [(-.3, .78, 1.22), (-.44, .7, .84), (-.42, 1.0, .54), (-.42, 1.24, .36), (-.42, 1.12, .09)], [.46, .44, .24, .19, .2], PK_L, PK, IVO, 1.15)]
    for P in L:
        x, y = P.pivot.x, P.pivot.y; s = 1 if x > 0 else -1
        if y < 0: [lock(P, (s * .46, y - (.1 if s > 0 else -.14), .56), (s * .5, .8, .1 + k * .3), .3, .13, [SM[0], SM[1], SM[2]], -.2) for k in range(3)]
    return [B, H, G] + L


def forge():
    """Tao Fai: a walking volcano. Crater plates on its back, an open furnace for a chest, a jaw that is half of it"""
    B, H, G = Part("MountBody", (0, 0, .9)), Part("MountHead", (0, -.8, 1.3)), Part("fxCore"); R = rnd(9); HT = hexc("FF9A33")
    path = [(.66, 2.0, .34), (.42, 1.72, .36), (.12, 1.34, .52), (0, .9, .82), (0, .4, 1.02), (0, -.14, 1.18), (0, -.54, 1.26), (0, -.84, 1.3)]; spine(B, path, [.1, .28, .5, .86, 1.2, 1.44, 1.3, .8], [.1, .26, .46, .78, 1.0, 1.1, 1.0, .7], CRU_L, 10, hexc("7A3A22"), CRU_D, seed=5, jit=.12)
    # furnace chest
    spine(G, [(0, -1.02, 1.1), (0, -.98, .86), (0, -.66, .68), (0, -.1, .6)], [.7, .96, .84, .4], [.2, .3, .26, .1], [LAV_L, HT, LAV], 9); [chain(B, [(s * (.52 - i * .05), -.74 + i * .1, 1.18 - i * .17), (s * .3, -1.05 + i * .1, 1.04 - i * .15), (s * .03, -1.1 + i * .12, .98 - i * .14)], [.13, .11, .05], CRU_D, 6) for s in (-1, 1) for i in range(4)]
    for i in range(6):                               # rows of crater plates
        y = -.5 + i * .3; w = (1.3, 1.42, 1.3, 1.06, .82, .56)[i]; z = (1.68, 1.64, 1.5, 1.28, 1.04, .8)[i]
        for s in (-1, 1): scaleplate(B, T(s * w * .4, y, z - w * .15, rz=s * 90, rx=-44) @ T(ry=s * 6), .42, .6 * w / 1.2, CRU_L if i % 2 else CRU, CRU_D, .15); crack(G, [(s * w * .5, y - .17, z - w * .2), (s * w * .535, y - .14, z - w * .36), (s * w * .5, y - .17, z - w * .52)], .075, LAV)
    for x, y, z, w, h, a in ((0, -.34, 1.62, .78, .46, 0), (.44, .06, 1.44, .52, .36, 30), (-.46, .0, 1.46, .56, .4, -30), (0, .36, 1.4, .62, .4, 0), (.02, .84, 1.12, .44, .3, 0)):
        M = T(x, y, z, rx=-14, ry=a); loft(B, [(-.14, w * 1.5, w * 1.5, 0, 0), (h * .45, w * 1.0, w * 1.0, 0, 0), (h * .9, w * .72, w * .72, 0, 0), (h, w * .82, w * .8, 0, 0)], [CRU_D, CRU, CRU_L], 8, M); loft(G, [(h - .04, w * .62, w * .62, 0, 0), (h + .03, w * .5, w * .5, 0, 0)], LAV_L, 8, M)
        for k in range(4): t = k * 1.57 + x * 3; crack(G, [M @ Vector((math.cos(t) * w * .36, math.sin(t) * w * .36, h * .98)), M @ Vector((math.cos(t + .15) * w * .47, math.sin(t + .15) * w * .47, h * .55)), M @ Vector((math.cos(t) * w * .66, math.sin(t) * w * .66, h * .12))], .085, LAV)
        q = M @ Vector((0, 0, h)); [lock(G, q + Vector((math.cos(k * 2.1) * w * .14, math.sin(k * 2.1) * w * .14, -.03)), (math.cos(k * 2.1) * .35, .35, 1), w * (.95, .62, .5, .7)[k], w * .36, [LAV, HT, LAV_L] if k else [HT, LAV_L, SUNG_L], -.1, 0, 5, .9) for k in range(4)]; [gem(G, q + Vector((R.uniform(-.14, .2), R.uniform(0, .3), .45 + k * .18)), .03, LAV_L) for k in range(2)]
    # head: anvil brow, huge under-jaw
    spine(H, [(0, -.7, 1.5), (0, -1.0, 1.58), (0, -1.34, 1.48), (0, -1.66, 1.34), (0, -1.78, 1.3)], [.76, .94, .8, .6, .4], [.54, .54, .42, .3, .2], CRU_L, 9, CRU_D, CRU, seed=9); spine(H, [(0, -.72, 1.14), (0, -1.04, 1.02), (0, -1.42, .9), (0, -1.74, .88), (0, -1.84, .92)], [.74, .98, .92, .68, .4], [.36, .36, .28, .22, .14], CRU, 9, CRU_D, CRU_L); spine(G, [(0, -.8, 1.3), (0, -1.16, 1.2), (0, -1.56, 1.1)], [.64, .74, .44], [.34, .28, .12], [LAV_L, HT], 8)
    plate(H, [(-.5, .1), (-.2, .05), (0, .12), (.2, .05), (.5, .1), (.34, -.14), (0, -.2), (-.34, -.14)], -.14, .1, CRU_D, T(0, -1.22, 1.78, rx=-58), CRU_L)
    for s in (-1, 1):
        M = T(s * .37, -1.36, 1.56, rz=s * 44); plate(H, mirror_pts([(-.17, -.09), (.05, -.06), (.2, .1), (-.06, .03)], s), -.05, .02, BLACK, M); plate(G, mirror_pts([(-.13, -.065), (.04, -.04), (.15, .07), (-.04, .01)], s), -.08, -.02, LAV_L, M); crack(G, [(s * .26, -1.72, 1.42), (s * .32, -1.54, 1.48), (s * .42, -1.2, 1.5)], .05, LAV)
        for i in range(6): a = (.4 - i * .035, -1.2 - i * .1); big = i in (1, 4); spike(H, (s * (a[0] + .02), a[1] - .02, .98 - i * .006), (s * (a[0] + .05), a[1] - .06, 1.34 if big else 1.16), .13 if big else .09, IVO, 5); spike(H, (s * (a[0] - .05), a[1] + .04, 1.36 - i * .02), (s * (a[0] - .05), a[1] + .02, 1.18 - i * .02), .08, IVO, 5)
        chain(H, [(s * .38, -.98, 1.7), (s * .66, -.94, 1.86), (s * .84, -1.14, 2.06), (s * .8, -1.38, 2.22)], [.24, .2, .13, .006], CRU_D, 7); chain(G, [(s * .79, -1.08, 2.0), (s * .84, -1.22, 2.12), (s * .8, -1.4, 2.25)], [.11, .09, .005], LAV, 6); [spike(H, (s * .4, -.84 + i * .1, 1.5 - i * .15), (s * (.86 - i * .06), -.6 + i * .12, 1.56 - i * .22), .2, CRU, 5) for i in range(3)]; box(H, (s * .11, -1.76, 1.39), (.08, .05, .04), BLACK)
    L = [leg(n, [(s * .58, y, 1.12), (s * .9, y - .02, .84), (s * .92, y - .1, .5), (s * .92, y - .2, .14)], [.62, .58, .44, .42], [CRU, CRU_L], CRU_D, HT, 1.12) for n, s, y in (("LegFL", 1, -.48), ("LegFR", -1, -.6))] + [leg(n, [(s * .4, y, .88), (s * .72, y - .06, .66), (s * .72, y + .06, .38), (s * .72, y - .02, .13)], [.58, .54, .38, .36], [CRU, CRU_L], CRU_D, HT, 1.08) for n, s, y in (("LegBL", 1, .74), ("LegBR", -1, .86))]
    for P in L: x, y = P.pivot.x, P.pivot.y; s = 1 if x > 0 else -1; q = .92 if y < 0 else .72; scaleplate(P, T(s * (q + .24), y - .06, .8 if y < 0 else .64, rz=s * 78, rx=-8), .54, .56, CRU_L, CRU_D, .13); crack(G, [(s * (q + .2), y - .16, .58), (s * (q + .24), y - .2, .42), (s * (q + .2), y - .24, .26)], .075, LAV)
    for i in range(5): u = Vector(path[2]).lerp(Vector(path[0]), i / 4); spike(B, u + Vector((0, 0, .1)), u + Vector((.04, .16, .42 - i * .06)), .2 - i * .025, CRU_L, 5); gem(G, u + Vector((.16, 0, .05)), .04, LAV)
    return [B, H, G] + L


def maple(P, x, y, z, r, seed, n=16):
    """a cloud of separate leaves round a small dark core"""
    R = rnd(seed); loft(P, [(z - r * .5, r * .7, r * .7, x, y), (z, r * 1.5, r * 1.5, x, y), (z + r * .55, r * .6, r * .6, x, y)], LEF_D, 7)
    for i in range(n): a = i * 2.4; e = math.asin(-.6 + 1.55 * i / (n - 1)) if n > 1 else 0; d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); M = Matrix.Translation(Vector((x, y, z)) + d * r * .62) @ (d * .55 + Vector((math.cos(a) * .5, math.sin(a) * .5, .35))).to_track_quat("Z", "Y").to_matrix().to_4x4() @ T(rz=R.uniform(-60, 60)); k = r * R.uniform(.7, .95); c = (LEF, LEF_L, hexc('E0522F'), hexc('F58B45'), LEF_D)[R.randrange(5)]; v = [(0, -.1), (.5, .0), (.42, .58), (.2, .46), (0, .98), (-.2, .46), (-.42, .58), (-.5, .0)]; P.add([M @ Vector((x * k, q, z * k)) for q in (-.005, .005) for x, z in v], [list(range(8)), list(range(15, 7, -1))], [c, shade(c, .85)])


def grove():
    """Phruek: king of the red wood. A white stag built like a war horse, gold mask, a whole maple for a crown, leaves for a cape"""
    B, H, G = Part("MountBody", (0, 0, 1.4)), Part("MountHead", (0, -.9, 2.1)), Part("fxCore"); R = rnd(2); WH, WH_D, HF, BR = hexc("F2ECDD"), hexc("C9BDA4"), hexc("4A3830"), hexc("6A4C38")
    spine(B, [(0, .92, 1.5), (0, .74, 1.56), (0, .28, 1.44), (0, -.24, 1.46), (0, -.58, 1.6), (0, -.8, 1.92), (0, -.94, 2.26)], [.3, .68, .62, .78, .72, .46, .32], [.34, .7, .66, .84, .84, .56, .36], WH, 9, WHITE, WH_D, seed=7, jit=.05)
    for i in range(12): a = math.radians(-150 + 300 * i / 11); lock(B, (math.sin(a) * .25, -.72 - math.cos(a) * .17, 1.86), (math.sin(a) * .6, -math.cos(a) * .5, -.9), .62 + .1 * (i % 3), .2, [WHITE, WH, WH_D], .1)      # winter ruff
    for j in range(5):                               # cape of leaves, moss underneath
        y = -.5 + j * .3
        for i in range(9): a = math.radians(-96 + 192 * i / 8); r = (.48, .47, .41, .4, .4)[j]; z = (1.62, 1.54, 1.5, 1.56, 1.58)[j]; M = T(math.sin(a) * r, y, z + math.cos(a) * r * 1.02) @ T(ry=math.degrees(a)) @ T(rx=-106 + R.uniform(-9, 9), rz=180 + R.uniform(-16, 16)); k = .34 if abs(i - 4) < 4 else .42; c = (MOSS, MOSS_L, hexc("55752F"), LEF, LEF_L)[R.choice((0, 1, 2, 0, 1, 3, 4) if j < 3 else (0, 3, 4, 1, 3, 4))]; plate(B, [(0, k * .5), (.34 * k, .2 * k), (.5 * k, -.16 * k), (.2 * k, -.22 * k), (0, -.72 * k), (-.2 * k, -.22 * k), (-.5 * k, -.16 * k), (-.34 * k, .2 * k)], -.014, .014, c, M, shade(c, .75))
    chain(B, [(-.4, -.6, 1.98), (-.3, -.98, 1.72), (0, -1.08, 1.6), (.3, -.98, 1.72), (.4, -.6, 1.98)], [.07] * 5, GLD, 6); gem(G, (0, -1.15, 1.54), .11, hexc("FFE9B0")); loft(B, [(-.03, .25, .25, 0, 0), (.03, .22, .22, 0, 0)], GLD_D, 8, T(0, -1.07, 1.54, rx=80))
    spine(H, [(0, -.88, 2.26), (0, -1.08, 2.36), (0, -1.32, 2.24), (0, -1.56, 2.06), (0, -1.66, 2.02)], [.32, .4, .32, .21, .17], [.36, .4, .32, .2, .15], WH, 8, WHITE, WH_D); box(H, (0, -1.685, 2.05), (.13, .06, .07), HF); spine(H, [(0, -1.06, 2.56), (0, -1.24, 2.48), (0, -1.42, 2.28), (0, -1.6, 2.13)], [.22, .36, .24, .1], [.08, .16, .14, .08], GLD, 8, GLD_D, SUNG)
    plate(G, [(0, -.1), (.035, .02), (0, .14), (-.035, .02)], -.03, .0, hexc("FFF4C8"), T(0, -1.3, 2.525, rx=-46))
    for s in (-1, 1):
        plate(H, mirror_pts([(-.09, -.03), (.02, -.05), (.1, .04), (-.02, .05)], s), -.03, .02, HF, T(s * .172, -1.27, 2.34, rz=s * 62)); plate(G, mirror_pts([(-.06, -.01), (.01, -.03), (.07, .025), (-.01, .025)], s), -.05, -.01, hexc("FFE9B0"), T(s * .172, -1.27, 2.34, rz=s * 62)); plate(H, mirror_pts([(0, 0), (.16, .0), (.4, .14), (.14, .16)], s), -.025, .025, WH, T(s * .16, -1.0, 2.44, rz=s * -18), hexc("D9A08A"))
        A = [(s * .1, -1.04, 2.5), (s * .3, -.94, 2.8), (s * .62, -.84, 3.04), (s * .94, -.84, 3.34), (s * 1.06, -.94, 3.74)]; chain(H, A, [.14, .14, .12, .09, .02], BR, 7)
        tw = ((A[1], (s * .36, -1.3, 3.06), .1), (A[1], (s * .2, -.72, 3.24), .1), (A[2], (s * 1.06, -1.16, 3.12), .09), (A[2], (s * .6, -.6, 3.5), .09), (A[3], (s * 1.36, -.7, 3.52), .075), ((s * .2, -.72, 3.24), (s * .3, -.78, 3.66), .06))
        for a, b, w in tw: chain(H, [a, (Vector(a) + Vector(b)) / 2 + Vector((s * .03, 0, -.05)), b], [w, w * .8, .025], BR, 5)
        for i, (x, y, z, r) in enumerate(((.38, -1.32, 3.12, .2), (1.1, -1.18, 3.2, .22), (.6, -.6, 3.58, .28), (1.08, -.94, 3.78, .28), (1.4, -.68, 3.58, .22), (.3, -.78, 3.76, .25), (.84, -.86, 3.5, .2), (.72, -1.04, 3.26, .15))): maple(H, s * x, y, z, r, i * 5 + s + 40, 15)
        for x, y, z in ((1.08, -1.18, 2.92), (.4, -1.32, 2.84), (1.38, -.68, 3.28)): seg(H, (s * x, y, z + .14), (s * x, y, z), .012, .012, GLD_D, 4); gem(G, (s * x, y, z - .07), .075, SUNG_L)
    L = [leg("LegFL", [(.26, -.5, 1.44), (.3, -.52, 1.04), (.28, -.46, .66), (.28, -.5, .3), (.28, -.52, .14)], [.38, .28, .17, .14, .17], WH, HF, HF, .8, None, 2), leg("LegFR", [(-.26, -.5, 1.44), (-.3, -.78, 1.16), (-.28, -.98, .92), (-.28, -.76, .62), (-.28, -.66, .5)], [.38, .28, .17, .14, .16], WH, HF, HF, .8, None, 2), leg("LegBL", [(.26, .72, 1.5), (.34, .56, 1.08), (.3, .82, .7), (.3, .8, .32), (.3, .76, .14)], [.44, .36, .18, .14, .17], WH, HF, HF, .8, None, 2), leg("LegBR", [(-.26, .76, 1.5), (-.34, .74, 1.06), (-.3, 1.04, .7), (-.3, 1.04, .32), (-.3, 1.0, .14)], [.44, .36, .18, .14, .17], WH, HF, HF, .8, None, 2)]
    for v in range(len(L[1].v)): pass
    P = L[1]; low = [i for i, v in enumerate(P.v) if v.z < .36]
    for i in low: P.v[i] = P.v[i] + Vector((0, 0, .36))                       # the raised hoof
    for q in (L[0], L[2], L[3]): x = .28 if q.pivot.x > 0 else -.28; y = -.52 if q.pivot.y < 0 else (.76 if x > 0 else 1.0); [lock(q, (x + math.cos(a) * .06, y + math.sin(a) * .06, .36), (math.cos(a) * .6, math.sin(a) * .6, -.8), .26, .11, [WHITE, WH, WH_D], .1) for a in (.4, 1.6, 2.8, 4.0, 5.2)]
    for i in range(6): lock(B, (0, .92, 1.56), (math.sin(i * 1.05) * .4, .9, math.cos(i * 1.05) * .35), .5, .18, [WHITE, LEF_L, LEF] if i % 2 else [WHITE, WH, LEF_L], .5)
    return [B, H, G] + L


def maw():
    """the sun eater's true size: only its head fits on the screen. Faces -y like every model; Upper and Lower turn on the same hinge"""
    U, W, E, TH, N = Part("Upper", (0, .1, 0)), Part("Lower", (0, .1, 0)), Part("fxEye", (0, .1, 0)), Part("fxThroat", (0, .1, 0)), Part("Neck", (0, .1, 0)); R = rnd(4)
    spine(U, [(0, .5, .16), (0, .2, .3), (0, -.2, .34), (0, -.6, .25), (0, -1.0, .15), (0, -1.28, .1)], [.6, .9, .86, .64, .46, .24], [.5, .56, .44, .32, .24, .14], OBS_L, 10, WIN_D, OBS, seed=3); spine(U, [(0, .1, .58), (0, -.12, .6), (0, -.44, .5), (0, -.8, .36), (0, -1.16, .25), (0, -1.36, .17), (0, -1.38, .06)], [.5, .88, .8, .58, .42, .28, .12], [.14, .26, .28, .22, .2, .16, .08], IVO, 10, IVO_D, hexc("FFF8E6"), seed=5)
    spine(W, [(0, .4, -.12), (0, .1, -.24), (0, -.3, -.27), (0, -.75, -.2), (0, -1.12, -.12), (0, -1.26, -.09)], [.56, .82, .76, .56, .38, .2], [.34, .36, .28, .22, .18, .1], OBS_L, 10, OBS_D, WIN_D, seed=7); [scaleplate(W, T(0, -.1 - i * .3, -.44 + i * .05, rx=82, rz=0), .5 - i * .08, .36, OBS, GLD, .05) for i in range(3)]
    for s in (-1, 1):
        for i in range(9):
            y = .0 - i * .145; x = (.4, .41, .4, .36, .32, .28, .24, .2, .13)[i]; big = i in (2, 5, 7); L = .4 if big else .22 + .04 * (i % 2); b = .16 - i * .01; chain(U, [(s * x, y, b + .06), (s * x * 1.02, y - .02, b - L * .5), (s * x * .92, y + .03, b - L)], [.15 if big else .11, .1 if big else .07, .004], WHITE if i % 2 else IVO, 6); chain(W, [(s * (x - .05), y - .06, -.14 + i * .006), (s * (x - .04), y - .08, .02), (s * (x - .09), y - .04, .2 if big else .1)], [.13, .09, .004], IVO if i % 2 else WHITE, 6)
        M = T(s * .405, -.34, .5, rz=s * 64, rx=-8, s=1.5); plate(U, mirror_pts([(-.16, -.06), (.0, -.1), (.17, .07), (-.04, .08)], s), -.05, .03, OBS_D, M); plate(E, mirror_pts([(-.12, -.03), (.0, -.065), (.13, .05), (-.02, .04)], s), -.07, -.01, SUNG_L, M); plate(U, mirror_pts([(-.2, .05), (.0, .08), (.26, .26), (.06, .2)], s), -.1, .03, IVO, M)
        for k in range(3): crack(E, [(s * (.33 - k * .045), -.6 - k * .17, .46 - k * .065), (s * (.31 - k * .04), -.68 - k * .17, .38 - k * .06), (s * (.33 - k * .05), -.76 - k * .17, .32 - k * .055)], .04)
        chain(U, [(s * .3, .1, .66), (s * .52, .36, .92), (s * .62, .8, 1.1), (s * .52, 1.26, 1.14), (s * .36, 1.6, 1.3)], [.26, .24, .18, .11, .008], OBS_L, 8); chain(U, [(s * .42, .16, .42), (s * .7, .4, .5), (s * .86, .8, .48), (s * .84, 1.14, .6)], [.2, .17, .11, .006], OBS_L, 7); [seg(U, a, b, w, w, GLD, 8) for a, b, w in (((s * .41, .23, .79), (s * .46, .29, .85), .275), ((s * .56, .54, 1.0), (s * .58, .62, 1.04), .235))]
        for i in range(6): lock(U, (s * .42, .22 + i * .05, .5 - i * .11), (s * .7, 1, .25 - i * .1), .9, .26, [NT[0], NT[1], NT[2 + i % 2]], .0)
    ball(TH, (0, .1, .03), .3, [LAV, SUNG, SUNG_L, SUNG, LAV], 12); spine(TH, [(0, .0, .03), (0, -.3, .03), (0, -.5, .03)], [.5, .3, .04], [.26, .12, .02], SUNG, 8)
    spine(N, [(0, .3, .05), (0, .9, .06), (0, 1.6, .0), (0, 2.6, -.1)], [.8, .9, 1.0, 1.1], [.76, .86, .96, 1.0], OBS_L, 10, OBS, OBS_D)
    for j in range(5):
        for i in range(11): a = math.radians(-150 + 30 * i); lock(N, (math.sin(a) * .4, .46 + j * .3, .06 + math.cos(a) * .4), (math.sin(a) * .7, 1, math.cos(a) * .7), .7 * R.uniform(.8, 1.2), .28, [NT[0], NT[1], NT[2 + (i + j) % 2]], .0); gem(E, (math.sin(a) * .62, .8 + j * .3, .06 + math.cos(a) * .62), .022, hexc("FFF6D8"))
    return [U, W, E, TH, N]


def night_claw():
    """one of Ratti's claws on its own, centred"""
    P = next(p for p in p_lord() if p.name == "ClawL"); c = Vector(P.pivot); P.v = [v - c for v in P.v]; P.pivot = Vector((0, 0, 0)); return [P]


GROWN.update(maw=maw, claw=night_claw, crag=crag, whale=whale, cat=shade_cat, forge=forge, grove=grove); FOLK["lord"] = p_lord
