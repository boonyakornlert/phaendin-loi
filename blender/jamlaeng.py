# The shapeshifters (jamlaeng): people of the lotus lakes, each with a second body from Thai legend.
# Runs inside build_assets.py's namespace like undead.py. Design sheet: ChatGPT, 2026-12-31. Beast forms are named b_<unit> in the game
# as "beast..." types: monkey, golden swan (kinnari), golden deer, lotus turtle, crocodile (Chalawan), king cobra, rajasi lion, naga.
SK, SK_D = hexc("EBB588"), hexc("C98D60")
EMER, EMER_D, EMER_L = hexc("1F8A5B"), hexc("135C3E"), hexc("4DBE86")
PEARL, PEARL_D = hexc("F5EEE4"), hexc("D3C6BA")
LOTUS, LOTUS_D, LOTUS_L = hexc("EE7FAE"), hexc("C8487E"), hexc("FBC4DA")
SWAN, SWAN_D = hexc("F6E9C8"), hexc("DDBE85")
FAWN, FAWN_D = hexc("E2A548"), hexc("B47A2C")
TURT, TURT_D, SHELL = hexc("7F8F52"), hexc("5B6A39"), hexc("3F7A4C")
CROC, CROC_D, CROC_L = hexc("5F6B45"), hexc("414B30"), hexc("C9C08C")
COB, COB_D, COB_L = hexc("4B4138"), hexc("2F2823"), hexc("E6CF9A")
MAW, AQUA = hexc("B8343C"), hexc("7FE3E0")
JW, JW_D = hexc("F3E3D6"), hexc("C9A79A")


# ---------------------------------------------------------------- people
def j_body(P, skirt=False, vest=False):
    if skirt: loft(P, [(.08, .54, .44, 0, 0), (.14, .54, .44, 0, 0), (.3, .46, .38, 0, 0), (.5, .4, .32, 0, 0)], [GOLD, EMER_D, EMER]); plate(P, [(-.07, .09), (.07, .09), (.05, .47), (-.05, .47)], -.232, -.14, LOTUS, None, GOLD_D)
    else:
        for s in (-1, 1): loft(P, [(.14, .2, .24, s * .13, 0), (.17, .22, .26, s * .13, 0), (.28, .28, .33, s * .14, 0), (.44, .26, .35, s * .12, 0)], [GOLD, EMER_D, EMER])
        loft(P, [(.38, .48, .37, 0, 0), (.5, .43, .34, 0, 0)], EMER); plate(P, [(-.075, .48), (.075, .48), (.05, .2), (0, .16), (-.05, .2)], -.225, -.15, GOLD, None, GOLD_D)
    loft(P, [(.48, .4, .31, 0, 0), (.68, .45, .34, 0, 0), (.81, .42, .32, 0, 0), (.87, .24, .22, 0, 0)], TEAM)
    loft(P, [(.46, .46, .37, 0, 0), (.53, .45, .36, 0, 0)], GOLD); plate(P, [(0, .43), (.055, .495), (0, .56), (-.055, .495)], -.215, -.17, EMER_L, None, GOLD_D)
    plate(P, [(-.2, .84), (-.09, .85), (.2, .6), (.2, .52)], -.19, -.12, LOTUS_L, None, GOLD_D); loft(P, [(.79, .46, .37, 0, 0), (.845, .36, .3, 0, 0)], GOLD, 8)
    if vest:
        for s in (-1, 1): plate(P, mirror_pts([(.18, .8), (.38, .86), (.43, .97), (.3, .9), (.2, .88)], s), -.12, .12, GOLD, None, GOLD_D)


def j_head(P, z=HZ, soft=False, eye=None):
    loft(P, [(z, .4, .39, 0, 0), (z + .1, .49, .46, 0, 0), (z + .42, .51, .48, 0, 0)], SK)
    for s in (-1, 1):
        box(P, (s * .27, .02, z + .2), (.05, .1, .13), SK_D); box(P, (s * .125, -.243, z + .2), (.1, .03, .135), eye or BLACK); box(P, (s * .105, -.26, z + .235), (.03, .015, .035), WHITE)
        plate(P, mirror_pts([(.04, z + .3), (.2, z + .315 + (0 if soft else .02)), (.21, z + .35), (.05, z + .335)], s), -.27, -.2, HAIR)
        loft(P, [(z + .05, .05, .05, s * .275, .0), (z + .11, .06, .06, s * .275, .0)], GOLD, 6)
        if soft: box(P, (s * .19, -.24, z + .11), (.08, .02, .045), hexc("E98F86"))
    box(P, (0, -.243, z + .075), (.09, .02, .025), LOTUS_D if soft else hexc("8A4A34"))


def j_hair(P, z=HZ, kind="bun", col=None):
    t, c = z + .42, col or HAIR; l = shade(c, 1.45)
    loft(P, [(z + (.02 if kind == "long" else .14), .54, .24, 0, .15), (t - .02, .55, .3, 0, .12)], c); loft(P, [(t - .07, .555, .525, 0, 0), (t + .06, .51, .48, 0, .01), (t + .12, .32, .3, 0, .02)], [c, l])
    if kind == "long":
        for x in (-.15, 0, .15): chain(P, [(x, .24, z + .2), (x * 1.15, .31, z - .12), (x * 1.2, .3, z - .42)], [.19, .17, .05], c, 5)
    if kind in ("bun", "long"): loft(P, [(t + .1, .12, .12, 0, .04), (t + .16, .22, .22, 0, .04), (t + .28, .18, .18, 0, .04), (t + .33, .06, .06, 0, .04)], c, 6); loft(P, [(t + .08, .16, .16, 0, .04), (t + .125, .17, .17, 0, .04)], GOLD, 6)


def band(P, z=HZ, gem=None):
    t = z + .42; loft(P, [(t - .09, .58, .545, 0, 0), (t - .02, .58, .545, 0, 0)], GOLD); plate(P, [(0, t - .13), (.06, t - .05), (0, t + .08), (-.06, t - .05)], -.31, -.26, gem or EMER_L, None, GOLD_D)


def chada(P, z=HZ, h=.62, y=0, k=1.0):
    """tiered dancer's crown with side flares"""
    t = z + .42; band(P, z, LOTUS); loft(P, [(t - .02, .5 * k, .48 * k, 0, y), (t + .06, .44 * k, .42 * k, 0, y), (t + .1, .47 * k, .45 * k, 0, y), (t + .15, .34 * k, .33 * k, 0, y), (t + .2, .36 * k, .35 * k, 0, y), (t + .25, .23 * k, .22 * k, 0, y), (t + .3, .25 * k, .24 * k, 0, y), (t + .35, .13, .13, 0, y), (t + h, .012, .012, 0, y)], [GOLD_D, GOLD, GOLD_D, GOLD, GOLD_D, GOLD, GOLD_D, GOLD], 8)
    for s in (-1, 1): plate(P, mirror_pts([(.27, t - .24), (.35, t - .12), (.42, t + .12), (.32, t + .02), (.27, t - .03)], s), -.06, .0, GOLD, None, GOLD_D)


def j_hand(n, x, y, z, arm=None, acol=None):
    P = Part(n, arm or (x, y, z))
    if arm: seg(P, arm, (x, y + .06, z), .15, .14, acol or TEAM, 4)
    box(P, (x, y, z), (.135, .135, .13), SK); loft(P, [(z + .06, .165, .165, x, y), (z + .115, .165, .165, x, y)], GOLD); return P


def j_foot(n, x, y=-.03):
    P = Part(n, (x, 0, .1)); loft(P, [(0, .19, .29, x, y), (.035, .19, .29, x, y)], COB); loft(P, [(.035, .17, .26, x, y), (.09, .16, .24, x, y), (.16, .13, .14, x, y + .04)], SK); return P


def jp(): return Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ))
def jf(): return [j_foot("FootL", .14), j_foot("FootR", -.14)]


def m_warrior():
    B, H = jp(); j_body(B); j_head(H); j_hair(H); band(H)
    R, L = j_hand("HandR", -.4, -.22, .54, (-.24, 0, .76)), j_hand("HandL", .36, -.12, .44, (.24, 0, .76)); M = T(-.4, -.22, .54, rx=6, ry=-5)
    loft(R, [(-.5, .06, .06, 0, 0), (.72, .06, .06, 0, 0)], hexc("9A5B2E"), 6, M); [loft(R, [(z, .1, .1, 0, 0), (z + .13, .1, .1, 0, 0)], GOLD, 6, M) for z in (-.54, .6)]; loft(R, [(.73, .12, .12, 0, 0), (.8, .06, .06, 0, 0), (.9, .01, .01, 0, 0)], GOLD, 6, M)
    return [B, H, R, L] + jf()


def feathers(P, M, sx, n=5, L=.5, cols=None):
    cols = cols or (LOTUS, SWAN, GOLD)
    for i in range(n): a = 24 + i * 24; k = L * (1 - abs(i - 1.4) * .11); plate(P, mirror_pts([(0, 0), (.05, k * .3), (.055, k * .8), (0, k), (-.045, k * .75), (-.03, k * .3)], sx), -.012 - i * .012, .008 - i * .012, cols[i % len(cols)], M @ T(ry=sx * a), shade(cols[i % len(cols)], .82))


def m_archer():
    """kinnari: half dancer, half bird"""
    B, H = jp(); j_body(B, True); j_head(H, HZ, True); j_hair(H, HZ, "long"); chada(H, h=.52)
    for s in (-1, 1): feathers(B, T(s * .12, .19, .7, rz=s * -18, rx=-8), s, 5, .52)
    L, R = j_hand("HandL", .38, -.34, .56, (.23, 0, .76), SK), j_hand("HandR", -.28, -.28, .56, (-.23, 0, .76), SK); M = T(.38, -.34, .56, rz=-78)
    chain(L, [(-.2, 0, .54), (-.06, 0, .5), (.07, 0, .3), (.03, 0, 0), (.07, 0, -.3), (-.06, 0, -.5), (-.2, 0, -.54)], [.015, .05, .06, .07, .06, .05, .015], GOLD, 6, M); seg(L, (-.19, 0, .53), (-.19, 0, -.53), .012, .012, PEARL, 4, M); [plate(L, [(0, -.05), (.05, 0), (0, .05), (-.05, 0)], -.03, .03, LOTUS, M @ T(.05, 0, z)) for z in (-.28, .28)]
    seg(R, (-.28, -.28, .56), (-.28, -.66, .56), .02, .02, GOLD_D, 4); plate(R, [(-.035, 0), (.035, 0), (0, .12)], -.012, .012, LOTUS_L, T(-.28, -.64, .56, rx=90))
    return [B, H, L, R] + [j_foot("FootL", .12), j_foot("FootR", -.12)]


def antlers(P, x, y, z, s, k=1.0, col=None):
    c = col or GOLD; pts = [(x, y, z), (x + s * .1 * k, y + .02, z + .18 * k), (x + s * .24 * k, y + .05, z + .32 * k), (x + s * .22 * k, y + .08, z + .56 * k)]; chain(P, pts, [.075 * k, .065 * k, .05 * k, .01], c, 5)
    for a, b in ((1, (.0, -.1, .16)), (2, (.17, -.03, .14)), (2, (-.02, -.1, .2))): p = pts[a]; seg(P, p, (p[0] + s * b[0] * k, p[1] + b[1] * k, p[2] + b[2] * k), .045 * k, .008, c, 5)


def m_rider():
    B, H = jp(); j_body(B); j_head(H); j_hair(H, HZ, "short"); band(H, HZ, LOTUS); [antlers(H, s * .15, -.02, HZ + .46, s, .92) for s in (-1, 1)]
    loft(B, [(.76, .56, .46, 0, .02), (.86, .5, .42, 0, .02), (.9, .32, .3, 0, .02)], [FAWN, FAWN_D], 8); [box(B, (x, -.215, .81), (.045, .02, .045), PEARL) for x in (-.14, .02, .15)]
    R, L = j_hand("HandR", -.42, -.2, .54, (-.25, 0, .76)), j_hand("HandL", .36, -.14, .44, (.25, 0, .76)); M = T(-.42, -.2, .54, rx=10, ry=-6)
    loft(R, [(-.52, .05, .05, 0, 0), (.74, .05, .05, 0, 0)], WOOD_D, 6, M); loft(R, [(.6, .14, .14, 0, 0), (.7, .05, .05, 0, 0)], LOTUS, 6, M); loft(R, [(.7, .09, .09, 0, 0), (.75, .09, .09, 0, 0)], GOLD, 6, M); loft(R, [(.75, .05, .03, 0, 0), (.86, .15, .05, 0, 0), (1.14, .008, .008, 0, 0)], STEEL, 4, M)
    return [B, H, R, L] + jf()


def shell(P, M, w, d, h, rim=None, top=None):
    loft(P, [(-.05, w * .96, d * .96, 0, 0), (.02, w * 1.06, d * 1.05, 0, 0), (.07, w, d, 0, 0)], rim or GOLD_D, 10, M); loft(P, [(.05, w * .97, d * .97, 0, 0), (h * .5, w * .84, d * .84, 0, 0), (h * .82, w * .56, d * .56, 0, 0), (h, w * .22, d * .22, 0, 0)], [SHELL, shade(SHELL, 1.12), shade(SHELL, 1.24)], 10, M)
    for i in range(10): a = 2 * math.pi * i / 10; p = [(math.cos(a) * w * k / 2, math.sin(a) * d * k / 2, z) for k, z in ((1.0, .06), (.87, h * .5 + .01), (.58, h * .82 + .012), (.24, h + .01))]; chain(P, p, [.035, .032, .028, .02], shade(SHELL, .68), 4, M)


def lotusf(P, x, y, z, s=1.0, M=None):
    M = (M or I4) @ T(x, y, z, s=s)
    for n, r, tilt, L, c in ((8, .1, 52, .26, LOTUS_D), (8, .07, 34, .28, LOTUS), (6, .035, 16, .27, LOTUS_L)):
        for i in range(n): plate(P, [(-.045, 0), (.045, 0), (.085, L * .45), (0, L), (-.085, L * .45)], -.012, .012, c, M @ T(rz=i * 360 / n + (n == 8 and r < .09) * 22) @ T(0, -r, 0, rx=tilt), shade(c, .86))
    loft(P, [(0, .12, .12, 0, 0), (.13, .13, .13, 0, 0)], GOLD, 8, M)


def m_defender():
    """the old turtle-woman: her house on her back, a shell on her arm"""
    B, H = jp(); G = hexc("B9BDC4"); j_body(B, True); j_head(H, HZ, True); j_hair(H, HZ, "bun", G); band(H, HZ, EMER_L)
    for s in (-1, 1): plate(H, mirror_pts([(.04, HZ + .3), (.2, HZ + .3), (.2, HZ + .345), (.05, HZ + .35)], s), -.275, -.25, G)
    shell(B, T(0, .19, .56, rx=-82), .62, .72, .26); L, R = j_hand("HandL", .2, -.34, .5, (.24, 0, .74)), j_hand("HandR", -.42, -.14, .5, (-.24, 0, .74)); M = T(.18, -.42, .52, rz=8, rx=88)
    shell(L, M, .62, .82, .2); lotusf(L, 0, 0, .18, .62, M); S = T(-.42, -.14, .5, rx=4); chain(R, [(0, 0, -.5), (.03, 0, .1), (-.02, 0, .5), (.05, -.02, .74), (.16, -.04, .72)], [.06, .06, .065, .07, .03], WOOD, 6, S); lotusf(R, .03, 0, .72, .5, S)
    return [B, H, L, R] + jf()


def m_swordsman():
    """Chalawan as a man: handsome, crowned with crocodile hide"""
    B, H = jp(); j_body(B, False, True); j_head(H); j_hair(H, HZ, "long"); chada(H, h=.42, k=.98); plate(H, [(-.09, HZ + .06), (0, HZ + .115), (.09, HZ + .06), (.07, HZ + .11), (0, HZ + .14), (-.07, HZ + .11)], -.27, -.2, HAIR)
    for i in range(5): loft(B, [(-.02, .3 - i * .03, .1, 0, 0), (.09, .03, .03, 0, .02)], CROC if i % 2 else CROC_D, 4, T(0, .2 + i * .045, .84 - i * .14, rx=-68))
    plate(B, [(-.25, .86), (.25, .86), (.32, .2), (.12, .08), (0, .14), (-.12, .08), (-.32, .2)], .17, .2, CROC, T(rx=-9, y=.06), CROC_D)
    R, L = j_hand("HandR", -.45, -.24, .54, (-.27, 0, .78)), j_hand("HandL", .43, -.2, .5, (.27, 0, .78)); M = T(-.45, -.24, .54, rx=26, ry=-22) @ Matrix.Scale(-1, 4, (1, 0, 0))
    loft(R, [(-.24, .06, .06, 0, 0), (.05, .055, .055, 0, 0)], EMER_D, 6, M); loft(R, [(.04, .22, .12, 0, 0), (.09, .22, .12, 0, 0)], GOLD, 6, M); loft(R, [(-.3, .1, .1, 0, 0), (-.23, .06, .06, 0, 0)], GOLD, 6, M); plate(R, [(-.05, .09), (.05, .09), (.07, .44), (.17, .8), (.26, 1.02), (.06, .9), (-.05, .56)], -.028, .028, STEEL, M, STEEL_D)
    for i in range(3): plate(R, [(0, 0), (.05, .03), (0, .07)], -.02, .02, GOLD, M @ T(-.045 + i * .02, 0, .3 + i * .17, ry=-90))
    return [B, H, R, L] + jf()


def m_catapult():
    """snake charmer"""
    B, H = jp(); j_body(B); j_head(H, HZ, True); j_hair(H, HZ, "short"); t = HZ + .42
    loft(H, [(t - .1, .62, .59, 0, 0), (t + .0, .7, .66, 0, 0), (t + .1, .6, .56, 0, 0), (t + .19, .34, .32, 0, 0)], [EMER, EMER_L, EMER], 9); loft(H, [(t - .02, .715, .675, 0, 0), (t + .03, .7, .66, 0, 0)], GOLD, 9); chain(H, [(0, -.35, t + .04), (0, -.42, t + .16), (0, -.36, t + .27), (0, -.45, t + .34)], [.07, .08, .1, .04], COB_L, 6); [box(H, (s * .025, -.475, t + .345), (.015, .02, .02), MAW) for s in (-1, 1)]
    R, L = j_hand("HandR", -.12, -.4, .7, (-.24, 0, .76)), j_hand("HandL", .12, -.48, .62, (.24, 0, .76)); chain(L, [(0, -.27, .93), (0, -.42, .74), (0, -.6, .54)], [.035, .05, .05], hexc("9A5B2E"), 6); loft(L, [(-.09, .08, .08, 0, 0), (-.03, .17, .17, 0, 0), (.05, .17, .17, 0, 0), (.1, .06, .06, 0, 0)], GOLD_D, 8, T(0, -.4, .77, rx=40)); loft(L, [(0, .06, .06, 0, 0), (.1, .12, .12, 0, 0)], GOLD, 8, T(0, -.58, .56, rx=140))
    loft(B, [(0, .3, .3, .42, -.2), (.1, .38, .38, .42, -.2), (.22, .32, .32, .42, -.2), (.25, .36, .36, .42, -.2)], [BAMB_D, BAMB, GOLD_D], 9, None, (None, VOID)); chain(B, [(.42, -.2, .2), (.45, -.22, .4), (.4, -.28, .5), (.42, -.38, .52)], [.1, .09, .13, .05], COB, 6); box(B, (.42, -.36, .55), (.09, .03, .02), COB_L)
    return [B, H, R, L] + jf()


def m_knight():
    B, H = jp(); j_body(B, False, True); j_head(H); chada(H, h=.6); mane(H, T(0, .06, HZ + .16), .37, 9, .26)
    for s in (-1, 1): loft(B, [(.7, .24, .32, s * .32, 0), (.82, .28, .36, s * .33, 0), (.92, .12, .18, s * .29, 0)], [GOLD_D, GOLD], 6)
    for i, x in enumerate((-.18, 0, .18)): plate(B, [(-.1, 0), (.1, 0), (.12, -.62), (0, -.68), (-.12, -.62)], -.012, .012, (EMER, LOTUS_D, EMER)[i], T(x, .2, .86, rx=16, rz=x * -30), GOLD)
    R, L = j_hand("HandR", -.46, -.22, .56, (-.27, 0, .78)), j_hand("HandL", .42, -.18, .48, (.27, 0, .78)); M = T(-.46, -.22, .56, rx=14, ry=-10)
    loft(R, [(-.56, .055, .055, 0, 0), (.62, .055, .055, 0, 0)], EMER_D, 6, M); loft(R, [(.56, .13, .13, 0, 0), (.64, .11, .11, 0, 0)], GOLD, 6, M); plate(R, [(-.05, .64), (.06, .64), (.14, .84), (.27, 1.1), (.2, 1.22), (.02, 1.06), (-.1, .84)], -.03, .03, STEEL, M, GOLD_D); plate(R, [(.1, .7), (.24, .72), (.16, .8)], -.03, .03, GOLD, M)
    return [B, H, R, L] + jf()


def mane(P, M, r, n, L, cols=None):
    """ring of kranok flames"""
    for i in range(n):
        a = 200 * (i / (n - 1)) - 100; k = L * (.8 + .35 * math.cos(math.radians(a))); c = (cols or (GOLD, LOTUS, GOLD_D))[i % 3]; plate(P, [(-.09, 0), (.09, 0), (.1, k * .45), (.02, k), (.02, k * .6), (-.07, k * .5)], -.035, .035, c, M @ T(ry=a) @ T(0, 0, r * .72), shade(c, .8))


def m_giant():
    """naga princess, regal and tall"""
    B, H = Part("Body", (0, 0, .3)), Part("Head", (0, 0, 1.36)); S = T(s=1.62)
    q = Part("q"); j_body(q, True, True); B.add([S @ v for v in q.v], q.f, q.c)
    loft(B, [(.02, 1.3, 1.1, 0, .12), (.13, 1.02, .84, 0, .06), (.26, .9, .74, 0, 0)], EMER, 9); [loft(B, [(z, w, w * .84, 0, .1), (z + .025, w, w * .84, 0, .1)], GOLD, 9) for z, w in ((.02, 1.33), (.12, 1.07))]
    chain(B, [(.3, .5, .08), (.72, .5, .1), (.96, .16, .12), (.8, -.2, .14), (.9, -.38, .3)], [.24, .2, .16, .11, .02], EMER, 7)          # her tail shows under the silk
    q = Part("q"); j_head(q, HZ, True, EMER_D); j_hair(q, HZ, "long"); chada(q, h=.86, k=1.04); K = T(s=1.62); H.add([K @ v for v in q.v], q.f, q.c); mane(H, T(0, .1, 1.62), .62, 7, .5, (EMER_L, GOLD, EMER))
    for s in (-1, 1): chain(B, [(s * .34, .12, 1.32), (s * .72, .34, .9), (s * .62, .5, .34), (s * .92, .44, .1)], [.1, .13, .16, .03], LOTUS, 4)
    out = [B, H]
    for n, s in (("HandL", 1), ("HandR", -1)):
        P = Part(n, (s * .4, 0, 1.24)); x, y, z = s * .72, -.36, .92; seg(P, (s * .4, 0, 1.24), (x, y + .1, z), .25, .22, SK, 4); box(P, (x, y, z), (.22, .22, .21), SK); [loft(P, [(zz, .27, .27, x, y + .02), (zz + .05, .27, .27, x, y + .02)], GOLD) for zz in (.99, 1.07)]; out.append(P)
    M = T(-.72, -.36, .92, rx=6, ry=-5); loft(out[-1], [(-.88, .09, .09, 0, 0), (.72, .085, .085, 0, 0)], GOLD_D, 8, M); chain(out[-1], [(0, 0, .7), (.13, 0, .84), (.14, 0, 1.02), (0, 0, 1.13)], [.09, .1, .08, .03], EMER, 6, M); chain(out[-1], [(0, 0, .7), (-.13, 0, .84), (-.14, 0, 1.02), (0, 0, 1.13)], [.09, .1, .08, .03], GOLD, 6, M); crystal(out[-1], 0, 0, 0, .19, .44, AQUA, n=6) if False else loft(out[-1], [(.8, .1, .1, 0, 0), (.98, .2, .2, 0, 0), (1.3, .01, .01, 0, 0)], AQUA, 6, M)
    loft(out[2], [(0, .06, .06, .72, -.4), (.03, .2, .2, .72, -.4)], GOLD, 8, T(0, 0, 1.02)); lotusf(out[2], .72, -.4, 1.04, 1.05)
    return out


# ---------------------------------------------------------------- beasts
def paws(x, yf, yb, h, w, col, dark, band_=None):
    return legs4(x, yf, yb, h, w, col, dark, w * 1.12, band_)


def b_warrior():
    """white monkey of the forest, ready to spring"""
    B, H = Part("Body", (0, .05, .4)), Part("Head", (0, -.34, .86)); W, D, F = hexc("F4F1EA"), hexc("CFC8BC"), hexc("E08F7E")
    loft(B, [(-.4, .3, .32, 0, .5), (-.2, .46, .46, 0, .55), (.12, .42, .42, 0, .62), (.34, .34, .34, 0, .74)], W, 8, ALONG @ T(rx=0)); chain(B, [(0, .38, .5), (0, .66, .46), (0, .82, .7), (0, .7, .96), (0, .5, .94), (0, .52, .82)], [.1, .09, .08, .07, .06, .02], W, 6)
    loft(B, [(.27, .5, .48, 0, .7), (.36, .46, .44, 0, .74)], GOLD, 8, ALONG); plate(B, [(0, -.14), (.09, 0), (0, .1), (-.09, 0)], -.03, .03, LOTUS, T(0, -.42, .66, rx=-20), GOLD_D); drape(B, .02, .3, .25, .82, .46, EMER, GOLD)
    z = .84; loft(H, [(z - .04, .34, .34, 0, -.4), (z + .1, .5, .46, 0, -.4), (z + .32, .48, .44, 0, -.38), (z + .42, .28, .28, 0, -.36)], W, 6); plate(H, [(-.17, z + .04), (.17, z + .04), (.21, z + .2), (.12, z + .32), (0, z + .28), (-.12, z + .32), (-.21, z + .2)], -.65, -.55, F); loft(H, [(z - .02, .26, .16, 0, -.63), (z + .1, .24, .14, 0, -.63)], shade(F, 1.12), 6); box(H, (0, -.715, z + .035), (.15, .02, .02), MAW); [box(H, (s * .025, -.715, z + .085), (.02, .02, .02), VOID) for s in (-1, 1)]
    for s in (-1, 1): box(H, (s * .095, -.655, z + .2), (.075, .03, .08), WHITE); box(H, (s * .085, -.67, z + .195), (.04, .02, .055), BLACK); loft(H, [(-.02, .18, .18, 0, 0), (.03, .15, .15, 0, 0)], F, 8, T(s * .28, -.36, z + .18, ry=s * 82)); plate(H, mirror_pts([(.03, z + .26), (.18, z + .28), (.17, z + .32), (.04, z + .29)], s), -.67, -.6, D)
    loft(H, [(z + .33, .5, .46, 0, -.38), (z + .39, .48, .44, 0, -.38)], GOLD, 6); [loft(H, [(z + .38, .11, .07, x, -.38 - (.2 - abs(x))), (z + .38 + h, .01, .01, x, -.38 - (.2 - abs(x)))], GOLD, 4) for x, h in ((-.14, .13), (0, .22), (.14, .13))]
    out = [B, H]
    for n, s in (("HandL", 1), ("HandR", -1)): P = Part(n, (s * .2, -.24, .66)); chain(P, [(s * .19, -.24, .66), (s * .31, -.3, .36), (s * .27, -.46, .08)], [.17, .13, .12], W, 6); box(P, (s * .27, -.52, .06), (.15, .2, .1), F); loft(P, [(.15, .17, .17, s * .28, -.42), (.21, .17, .17, s * .285, -.4)], GOLD, 6); out.append(P)
    for n, s in (("FootL", 1), ("FootR", -1)): P = Part(n, (s * .2, .24, .4)); chain(P, [(s * .18, .24, .48), (s * .34, .1, .34), (s * .28, .3, .1)], [.24, .19, .13], W, 6); box(P, (s * .28, .2, .05), (.15, .26, .09), F); out.append(P)
    return out


def b_archer():
    """golden swan with a flame crest"""
    B, H = Part("Body", (0, .05, .55)), Part("Head", (0, -.3, .9)); G = hexc("F2B632")
    loft(B, [(-.56, .1, .1, 0, .78), (-.36, .36, .34, 0, .66), (0, .54, .5, 0, .58), (.28, .44, .46, 0, .6), (.42, .22, .28, 0, .68)], [SWAN_D, SWAN, SWAN, SWAN], 8, ALONG)
    for i, (x, r) in enumerate(((-.14, -26), (0, 0), (.14, 26), (-.07, -12), (.07, 12))): plate(B, [(-.06, 0), (.06, 0), (.08, .3), (0, .5 - abs(x) * .6), (-.08, .3)], -.015, .015, (LOTUS, GOLD, LOTUS, SWAN, SWAN)[i], T(x * .8, .46, .72 + (i > 2) * .03, rx=-52, ry=r), GOLD_D)
    loft(B, [(.24, .52, .52, 0, .6), (.32, .46, .48, 0, .62)], GOLD, 8, ALONG); plate(B, [(0, -.15), (.09, 0), (0, .1), (-.09, 0)], -.03, .03, EMER_L, T(0, -.4, .56, rx=-14), GOLD_D)
    chain(H, [(0, -.32, .72), (0, -.52, .96), (0, -.46, 1.2), (0, -.42, 1.42)], [.3, .2, .17, .18], SWAN, 7); K = T(0, -.46, 1.52); loft(H, [(-.14, .2, .2, 0, 0), (.02, .3, .28, 0, 0), (.16, .24, .22, 0, -.01), (.2, .16, .14, 0, -.03)], SWAN, 7, K @ ALONG); loft(H, [(.17, .15, .1, 0, -.02), (.32, .13, .065, 0, -.04), (.42, .05, .03, 0, -.05)], G, 6, K @ ALONG); box(H, (0, -.3, -.065), (.1, .2, .015), MAW, K)
    for s in (-1, 1): peye(H, s * .115, -.56, 1.565, .07, rz=s * 48); plate(H, mirror_pts([(0, 0), (.02, .06), (.12, .1), (.07, .02)], s), -.02, .02, GOLD, T(s * .13, -.42, 1.54, rz=s * 70))
    for x, h, r in ((0, .42, 0), (-.05, .26, -22), (.05, .26, 22)): plate(H, [(-.05, 0), (.05, 0), (.07, h * .4), (.0, h), (.01, h * .6), (-.05, h * .5)], -.03, .03, GOLD, T(x, -.42, 1.62, rx=-14, ry=r), GOLD_D)
    out = [B, H]
    for n, sx in (("WingL", 1), ("WingR", -1)):
        P = Part(n, (sx * .22, -.02, .74)); W = T(sx * .22, .0, .74, rz=sx * 14, ry=-sx * 8); chain(P, [(0, 0, 0), (sx * .28, 0, .3), (sx * .6, 0, .5)], [.17, .13, .06], SWAN, 6, W)
        for i in range(8): t = i / 7; ox, oz = .08 + .5 * t, .08 + .4 * t; L = .42 + .26 * math.sin(math.pi * min(1, t * .8 + .15)); plate(P, mirror_pts([(-.055, 0), (.055, 0), (.075, -L * .7), (0, -L), (-.06, -L * .72)], sx), -.012 + i * .004, .012 + i * .004, (SWAN, LOTUS, GOLD)[i % 3] if i > 1 else SWAN, W @ T(sx * ox, .015, oz, ry=-sx * (12 + 62 * t)), shade(SWAN_D, .9))
        for i in range(5): t = i / 4; plate(P, mirror_pts([(-.06, .02), (.06, .02), (.07, -.16), (0, -.25), (-.06, -.17)], sx), -.05, -.02, LOTUS_L if i % 2 else SWAN, W @ T(sx * (.08 + .44 * t), 0, .1 + .34 * t, ry=-sx * (8 + 50 * t)), GOLD_D)
        out.append(P)
    for n, s in (("FootL", 1), ("FootR", -1)): P = Part(n, (s * .13, .02, .38)); chain(P, [(s * .12, .04, .42), (s * .14, .08, .2), (s * .14, .0, .05)], [.14, .06, .055], G, 6); loft(P, [(.13, .1, .1, s * .14, .05), (.18, .1, .1, s * .14, .06)], GOLD_D, 6); [seg(P, (s * .14, .0, .04), (s * .14 + q, -.2, .02), .06, .03, G, 5) for q in (-.09, 0, .09)]; out.append(P)
    return out


def b_rider():
    """golden deer"""
    B, H = Part("MountBody", (0, 0, .6)), Part("MountHead", (0, -.4, 1.0))
    loft(B, [(-.5, .22, .24, 0, .86), (-.34, .42, .42, 0, .84), (0, .42, .4, 0, .8), (.3, .42, .44, 0, .86), (.44, .28, .32, 0, .94)], FAWN, 8, ALONG); loft(B, [(-.3, .3, .1, 0, .63), (.26, .3, .1, 0, .63)], PEARL, 6, ALONG); plate(B, [(-.06, 0), (.06, 0), (.04, .17), (-.04, .17)], -.03, .03, PEARL, T(0, .5, .88, rx=-30), FAWN_D)
    for x, y, z in ((.19, .1, .95), (.2, .26, .88), (.19, -.06, .93), (.21, .02, .82), (.2, .18, .78)): [box(B, (s * x, y, z), (.05, .05, .05), PEARL) for s in (-1, 1)]
    chain(H, [(0, -.38, .96), (0, -.52, 1.22), (0, -.58, 1.46)], [.3, .21, .19], FAWN, 7); loft(H, [(.38, .34, .36, 0, 1.0), (.46, .28, .3, 0, 1.04)], GOLD, 8, ALONG @ T(0, 0, 0)); K = T(0, -.64, 1.56, rx=10); loft(H, [(-.12, .24, .24, 0, 0), (.06, .3, .28, 0, 0), (.22, .2, .19, 0, -.03), (.4, .15, .13, 0, -.06), (.44, .12, .1, 0, -.06)], [FAWN, FAWN, FAWN, PEARL], 7, K @ ALONG); box(H, (0, -.45, -.03), (.08, .03, .05), BLACK, K)
    for s in (-1, 1): peye(H, s * .125, -.76, 1.585, .08, rz=s * 40); plate(H, mirror_pts([(.0, 0), (.12, .08), (.27, .05), (.14, -.05)], s), -.02, .03, FAWN, T(s * .1, -.56, 1.64), FAWN_D); antlers(H, s * .07, -.6, 1.68, s, 1.12)
    plate(H, [(0, -.14), (.07, 0), (0, .1), (-.07, 0)], -.02, .02, LOTUS, T(0, -.79, 1.72, rx=-50), GOLD_D); drape(B, -.14, .2, .24, 1.05, .74, GOLD); drape(B, -.1, .16, .255, 1.07, .78, TEAM); [plate(B, [(0, -.09), (.07, 0), (0, .09), (-.07, 0)], -.012, .012, EMER_L, T(s * .265, .03, .88, rz=90)) for s in (-1, 1)]
    return [B, H] + legs4(.13, -.3, .34, .82, .12, FAWN, FAWN_D, .13, GOLD)


def b_defender():
    """giant turtle, a lotus growing on its shell"""
    B, H = Part("MountBody", (0, 0, .4)), Part("MountHead", (0, -.6, .5)); shell(B, T(0, .02, .34), 1.24, 1.34, .6); loft(B, [(.22, 1.0, 1.1, 0, .02), (.34, 1.08, 1.2, 0, .02)], CROC_L, 10); lotusf(B, 0, .02, .9, 1.35); lotusf(B, .36, -.26, .74, .5); lotusf(B, -.38, .3, .72, .5)
    chain(B, [(0, .66, .34), (0, .84, .24), (0, .94, .16)], [.18, .1, .02], TURT, 6); chain(H, [(0, -.52, .42), (0, -.74, .5)], [.34, .3], TURT_D, 7); loft(H, [(.7, .3, .28, 0, .54), (.84, .42, .38, 0, .58), (1.02, .38, .34, 0, .56), (1.14, .22, .2, 0, .5)], TURT, 7, ALONG); box(H, (0, -1.06, .45), (.26, .16, .02), TURT_D)
    for s in (-1, 1): peye(H, s * .165, -.95, .66, .09, rz=s * 36); plate(H, mirror_pts([(.08, .72), (.26, .7), (.25, .75), (.09, .77)], s), -.99, -.9, TURT_D); box(H, (s * .04, -1.145, .53), (.025, .02, .025), VOID)
    loft(H, [(.6, .42, .42, 0, .48), (.67, .4, .4, 0, .5)], GOLD, 8, ALONG); return [B, H] + legs4(.44, -.42, .44, .36, .27, TURT, CROC_L, .31, GOLD)


def b_swordsman():
    """Chalawan the crocodile"""
    B, H = Part("MountBody", (0, .1, .35)), Part("MountHead", (0, -.5, .46)); loft(B, [(-.56, .3, .26, 0, .3), (-.3, .6, .42, 0, .36), (.1, .68, .46, 0, .38), (.42, .56, .42, 0, .4), (.58, .44, .34, 0, .42)], CROC, 8, ALONG); loft(B, [(-.4, .44, .1, 0, .16), (.5, .48, .1, 0, .17)], CROC_L, 6, ALONG)
    chain(B, [(0, .5, .32), (.06, .82, .24), (.26, 1.04, .18), (.52, 1.04, .15), (.68, .88, .13)], [.32, .24, .17, .1, .015], CROC, 7)
    for i in range(6):
        y = -.42 + i * .17; [loft(B, [(0, .13, .12, 0, 0), (.13 - .008 * i, .015, .015, 0, .03)], CROC_D if i % 2 else shade(CROC, .8), 4, T(s * .13, y, .57 - max(0, i - 3) * .035)) for s in (-1, 1)]; box(B, (0, y + .03, .58 - max(0, i - 3) * .03), (.13, .12, .03), CROC_D)
    for x, y, z, s_ in ((.03, .7, .34, .12), (.12, .9, .28, .1), (.28, 1.05, .24, .08)): loft(B, [(0, s_, s_, x, y), (.13, .01, .01, x, y + .02)], CROC_D, 4, T(0, 0, z - .03))
    K = T(0, -.58, .5, rx=-9); J = T(0, -.58, .4, rx=15); loft(H, [(-.1, .46, .3, 0, .04), (.08, .54, .32, 0, .05), (.26, .42, .22, 0, .02), (.6, .3, .15, 0, .0), (.76, .32, .16, 0, .01), (.82, .22, .1, 0, .0)], [CROC, CROC, CROC, CROC, shade(CROC, .9)], 7, K @ ALONG); loft(H, [(-.04, .48, .13, 0, -.02), (.26, .4, .11, 0, 0), (.62, .27, .09, 0, 0), (.76, .2, .07, 0, .01)], CROC_L, 7, J @ ALONG); loft(H, [(.0, .38, .1, 0, .04), (.56, .2, .06, 0, .035)], MAW, 6, J @ ALONG)
    for s in (-1, 1):
        for i in range(7): t = i / 6; x, y = s * (.235 - .1 * t), -.16 - .56 * t; loft(H, [(0, .055, .055, 0, 0), (-.12 + (i % 2) * .04, .008, .008, 0, 0)], WHITE, 4, K @ T(x, y, -.05)); loft(H, [(0, .045, .045, 0, 0), (.1 - (i % 2) * .03, .008, .008, 0, 0)], WHITE, 4, J @ T(x * .93, y + .04, .045))
        loft(H, [(.14, .16, .17, s * .15, -.04), (.24, .14, .15, s * .15, -.04), (.29, .07, .07, s * .15, -.03)], CROC_D, 6, K); E = K @ T(s * .19, -.115, .215, rz=s * 30); box(H, (0, 0, 0), (.1, .03, .09), hexc("FFD34E"), E); box(H, (0, -.015, 0), (.03, .03, .08), BLACK, E); loft(H, [(.05, .08, .08, s * .07, -.74), (.11, .05, .05, s * .07, -.74)], CROC_D, 6, K)
    for i in range(9): a = math.pi * (i / 8) * 1.15 - .24; box(B, (math.cos(a) * .3, -.5, .36 + math.sin(a) * .24 - .02), (.09, .09, .09), GOLD if i % 2 else GOLD_D)          # gold chain
    plate(B, [(0, -.12), (.09, 0), (0, .1), (-.09, 0)], -.03, .03, LOTUS, T(0, -.6, .14, rx=-30), GOLD_D)
    legs = []
    for nm, sx, y in (("LegFL", 1, -.26), ("LegFR", -1, -.26), ("LegBL", 1, .38), ("LegBR", -1, .38)): P = Part(nm, (sx * .26, y, .32)); chain(P, [(sx * .26, y, .34), (sx * .48, y + .03, .26), (sx * .5, y - .08, .08)], [.22, .17, .14], CROC, 6); box(P, (sx * .5, y - .13, .045), (.2, .2, .08), CROC_D); [seg(P, (sx * .5 + q, y - .22, .05), (sx * .5 + q * 1.2, y - .32, .02), .05, .01, CROC_L, 4) for q in (-.07, 0, .07)]; legs.append(P)
    return [B, H] + legs


def coils(P, r, w, z, col, belly, n=16, turns=1.6):
    pts = []; N = int(n * turns)
    for i in range(N + 1): a = 2 * math.pi * i / n + .6; k = 1 - .3 * i / N; pts.append((math.cos(a) * r * k, math.sin(a) * r * k, z + (w * .74) * max(0, i - n * .55) / n * 1.05))
    ws = [w * min(1, .12 + i / N * 2.6) for i in range(N + 1)]; chain(P, pts, ws, col, 7); return pts[-1]


def b_catapult():
    """king cobra, hood spread, about to spit"""
    B, H = Part("Body", (0, .1, .3)), Part("Head", (0, -.12, 1.2)); coils(B, .46, .27, .14, COB, COB_L)
    chain(B, [(.1, .28, .36), (.0, .16, .58), (0, .06, .84), (0, -.04, 1.08)], [.27, .27, .25, .22], COB, 8); [box(B, (0, y, z), (.2 - i * .008, .05, .075), COB_L if i % 2 else shade(COB_L, .88), T(0, 0, 0)) for i, (y, z) in enumerate(((.05, .5), (.01, .59), (-.02, .68), (-.05, .77), (-.075, .86), (-.1, .95)))]
    hood = [(0, .72), (.2, .8), (.38, 1.02), (.4, 1.26), (.26, 1.46), (0, 1.54)]; pts = hood + mirror_pts(hood[1:-1], -1)[::-1]; F = T(0, -.06, 0); plate(H, pts, -.02, .08, COB, F, COB_D); plate(H, [(x * .82, 1.12 + (z - 1.12) * .84) for x, z in pts], -.05, .0, COB_L, F, LOTUS_D)
    for i in range(6): z = .86 + i * .1; box(H, (0, -.085, z), (.2 - abs(i - 2.5) * .02, .05, .075), shade(COB_L, 1.08) if i % 2 else shade(COB_L, .84), F)
    for s in (-1, 1): plate(H, mirror_pts([(.14, 1.02), (.27, 1.12), (.28, 1.28), (.2, 1.36), (.14, 1.26), (.2, 1.18)], s), -.07, -.03, LOTUS, F); [plate(H, mirror_pts([(.0, 0), (.05, .07), (.0, .16), (-.05, .07)], s), .08, .1, GOLD, F @ T(s * (.13 + .1 * i), 0, 1.0 + i * .14)) for i in range(2)]
    K = T(0, -.16, 1.5, rx=6); loft(H, [(-.08, .3, .22, 0, 0), (.1, .36, .25, 0, 0), (.28, .28, .18, 0, -.02), (.38, .16, .1, 0, -.03)], COB, 7, K @ ALONG); J = T(0, -.18, 1.42, rx=24); loft(H, [(0, .3, .08, 0, 0), (.26, .2, .06, 0, 0)], COB_L, 6, J @ ALONG); loft(H, [(.02, .2, .05, 0, .05), (.2, .13, .04, 0, .045)], MAW, 6, J @ ALONG)
    for s in (-1, 1): loft(H, [(0, .04, .04, 0, 0), (-.14, .006, .006, 0, 0)], WHITE, 4, K @ T(s * .07, -.29, -.07)); E = K @ T(s * .145, -.17, .045, rz=s * 48); box(H, (0, 0, 0), (.1, .03, .07), hexc("FFC93A"), E); box(H, (0, -.016, 0), (.025, .02, .06), BLACK, E); plate(H, mirror_pts([(.04, .09), (.17, .1), (.16, .14), (.05, .13)], s), -.25, -.12, COB_D, K)
    chain(H, [(0, -.3, .06), (0, -.46, .04), (.05, -.56, .06)], [.03, .025, .006], MAW, 4, J); seg(H, (0, -.46, .04), (-.05, -.56, .06), .022, .006, MAW, 4, J); loft(H, [(.7, .34, .3, 0, .0), (.77, .34, .3, 0, -.01)], GOLD, 8); plate(H, [(0, .62), (.07, .72), (0, .8), (-.07, .72)], -.21, -.17, EMER_L, None, GOLD_D)
    return [B, H]


def b_knight():
    """rajasi: the lion of the Himmaphan forest, mane like flames"""
    B, H = Part("MountBody", (0, 0, .55)), Part("MountHead", (0, -.42, 1.02)); C, CD = hexc("F4DDB0"), hexc("CFA868")
    loft(B, [(-.56, .32, .36, 0, .74), (-.38, .54, .54, 0, .74), (0, .48, .46, 0, .74), (.3, .6, .62, 0, .8), (.48, .42, .48, 0, .88)], C, 8, ALONG)
    chain(B, [(0, .52, .8), (0, .74, .84), (0, .82, 1.06), (0, .74, 1.2)], [.11, .09, .08, .07], C, 6); [plate(B, [(-.07, 0), (.07, 0), (.09, .13), (.0, .34), (.01, .18), (-.07, .15)], -.03, .03, (GOLD, LOTUS, GOLD)[i], T(0, .74, 1.18, rz=90, ry=(i - 1) * 34), GOLD_D) for i in range(3)]
    for y, z in ((-.3, .98), (-.12, 1.0), (.06, .98)): [plate(B, mirror_pts([(0, 0), (.08, .04), (.02, .14), (.0, .07)], s), -.02, .02, LOTUS, T(s * .27, y, z - .22, rz=s * 90)) for s in (-1, 1)]
    loft(B, [(.3, .68, .7, 0, .82), (.39, .62, .64, 0, .84)], GOLD, 8, ALONG); plate(B, [(0, -.17), (.11, 0), (0, .12), (-.11, 0)], -.035, .03, EMER_L, T(0, -.47, .7, rx=-14), GOLD_D); drape(B, -.12, .24, .29, 1.04, .6, GOLD); drape(B, -.08, .2, .305, 1.06, .64, TEAM)
    for r, n, L, y in ((.4, 13, .34, -.42), (.34, 11, .26, -.54)):
        for i in range(n): a = 250 * i / (n - 1) - 125; c = (GOLD, LOTUS, GOLD_D)[(i + n) % 3]; plate(H, [(-.085, 0), (.085, 0), (.1, L * .45), (.03, L), (.02, L * .62), (-.07, L * .52)], -.04, .04, c, T(0, y, 1.14) @ T(ry=a) @ T(0, 0, r * .62), shade(c, .8))
    loft(H, [(.4, .44, .46, 0, 1.08), (.56, .54, .54, 0, 1.14), (.74, .5, .46, 0, 1.14), (.82, .4, .34, 0, 1.1)], C, 8, ALONG); loft(H, [(.78, .34, .17, 0, 1.1), (.96, .28, .14, 0, 1.08)], C, 7, ALONG); loft(H, [(.74, .3, .1, 0, .93), (.92, .23, .08, 0, .9)], CD, 7, ALONG); loft(H, [(.76, .24, .1, 0, .985), (.9, .18, .06, 0, .965)], MAW, 6, ALONG); box(H, (0, -.97, 1.13), (.13, .05, .07), LOTUS_D)
    for s in (-1, 1):
        E = T(s * .15, -.8, 1.24, rz=s * 20); box(H, (0, 0, 0), (.13, .03, .1), WHITE, E); box(H, (-s * .015, -.015, 0), (.06, .03, .08), EMER_D, E); plate(H, mirror_pts([(.03, 1.29), (.24, 1.35), (.27, 1.44), (.17, 1.37), (.04, 1.34)], s), -.86, -.76, GOLD, None, GOLD_D); [loft(H, [(0, .045, .045, 0, 0), (d, .006, .006, 0, 0)], WHITE, 4, T(s * .095, -.93, z)) for z, d in ((1.03, -.1), (.93, .09))]
        plate(H, mirror_pts([(.14, 1.34), (.27, 1.32), (.29, 1.48), (.2, 1.46)], s), -.62, -.55, C, None, LOTUS)
    loft(H, [(1.36, .3, .28, 0, -.6), (1.42, .24, .22, 0, -.6), (1.46, .27, .25, 0, -.6), (1.51, .13, .12, 0, -.6), (1.74, .01, .01, 0, -.6)], [GOLD, GOLD_D, GOLD, GOLD], 7)
    return [B, H] + legs4(.19, -.32, .38, .7, .19, C, GOLD_D, .24, GOLD)


def b_giant():
    """the naga king of the lake: coils, a burning golden crest, jaws wide open"""
    B, H = Part("Body", (0, .2, .5)), Part("Head", (0, -.36, 2.0)); V = Vector
    pts = []
    for i in range(27): a = 2 * math.pi * i / 16 + 2.0; k = 1 - .012 * i; pts.append((math.cos(a) * .82 * k, .12 + math.sin(a) * .74 * k, .2 + max(0, i - 8) * .034))
    ws = [.05 + .4 * min(1, i / 9) for i in range(27)]; chain(B, pts, ws, EMER, 8); [plate(B, [(-.06, 0), (.06, 0), (.07, .1), (0, .26), (-.05, .12)], -.03, .03, GOLD if i % 2 else LOTUS, Matrix.Translation(V(pts[i]) + V((0, 0, ws[i] * .46))) @ T(rz=math.degrees(2 * math.pi * i / 16 + 2.0) + 90)) for i in range(6, 27)]
    for i in range(0, 5): plate(B, [(-.08, 0), (.08, 0), (0, .3 - i * .03)], -.03, .03, GOLD, Matrix.Translation(pts[0]) @ T(ry=-60 + i * 30))
    neck = [pts[-1], (.36, .56, 1.12), (.1, .46, 1.38), (0, .16, 1.62), (0, -.12, 1.8)]; nw = [.45, .47, .46, .44, .42]; chain(B, neck, nw, EMER, 9)
    neck2 = [(0, -.06, 1.76), (0, -.3, 2.02), (0, -.3, 2.36), (0, -.38, 2.6)]; chain(H, neck2, [.43, .42, .38, .36], EMER, 9)
    for i in range(7): t = i / 6; p = V(neck[3]).lerp(V(neck2[1]), min(1, t * 2)) if t < .5 else V(neck2[1]).lerp(V(neck2[3]), t * 2 - 1); box(H if i > 1 else B, (0, p.y - .2, p.z - .03), (.3 - abs(t - .4) * .08, .09, .1), CROC_L if i % 2 else shade(CROC_L, .86))
    for P, L in ((B, neck[1:]), (H, neck2)):
        for a, b in zip(L, L[1:]):
            for t in (.2, .7): p = V(a).lerp(V(b), t); plate(P, [(-.02, -.07), (.24, -.02), (.4, .16), (.2, .1), (-.02, .1)], -.03, .03, GOLD, Matrix.Translation(p + V((0, .16, .06))) @ T(rz=90), GOLD_D)
    [loft(H, [(-.04, .47, .47, 0, 0), (.05, .47, .47, 0, 0)], GOLD, 9, T(0, -.24, 1.95, rx=42)), plate(H, [(0, -.2), (.12, 0), (0, .15), (-.12, 0)], -.04, .04, LOTUS, T(0, -.5, 1.9, rx=-36), GOLD_D)]
    K = T(0, -.5, 2.68, rx=12, s=1.18); J = K @ T(0, .0, -.12, rx=27)
    loft(H, [(-.16, .36, .34, 0, .02), (.04, .52, .42, 0, .03), (.26, .42, .3, 0, .0), (.5, .33, .22, 0, -.02), (.66, .34, .25, 0, .02), (.74, .2, .14, 0, .02)], [EMER, EMER, EMER, EMER, EMER_L], 8, K @ ALONG); loft(H, [(-.02, .42, .13, 0, -.02), (.3, .33, .11, 0, -.01), (.56, .23, .09, 0, .01), (.64, .12, .05, 0, .03)], CROC_L, 7, J @ ALONG); loft(H, [(0, .32, .1, 0, .06), (.46, .18, .05, 0, .06)], MAW, 6, J @ ALONG)
    chain(H, [(0, -.3, .09), (0, -.56, .13), (0, -.72, .22)], [.08, .06, .02], LOTUS, 5, J)
    for s in (-1, 1):
        for i in range(6): t = i / 5; x, y = s * (.19 - .06 * t), -.16 - .5 * t; d = (.2, .11, .1, .11, .12, .19)[i]; loft(H, [(0, .055, .055, 0, 0), (-d, .008, .008, 0, 0)], WHITE, 4, K @ T(x, y, -.08)); loft(H, [(0, .045, .045, 0, 0), (d * .75, .008, .008, 0, 0)], WHITE, 4, J @ T(x * .92, y + .05, .05))
        E = K @ T(s * .2, -.2, .13, rz=s * 48); plate(H, mirror_pts([(-.13, -.04), (.1, -.05), (.13, .05), (-.08, .06)], s), -.05, .03, VOID, E); plate(H, mirror_pts([(-.09, -.025), (.07, -.03), (.09, .03), (-.05, .035)], s), -.065, 0, hexc("FFD34E"), E); box(H, (0, -.072, 0), (.03, .015, .055), BLACK, E)
        chain(H, [(s * .06, -.4, .14), (s * .2, -.24, .25), (s * .33, -.02, .3), (s * .42, .2, .44)], [.07, .11, .1, .01], GOLD, 5, K); chain(H, [(s * .1, -.66, .02), (s * .3, -.78, -.02), (s * .42, -.7, .12), (s * .52, -.76, .2)], [.05, .04, .03, .006], GOLD, 5, K); loft(H, [(.08, .09, .09, s * .08, -.66), (.17, .05, .05, s * .09, -.65)], GOLD, 6, K)
        for i, (r, L, z) in enumerate(((64, .46, .16), (92, .5, .02), (122, .42, -.12), (40, .4, .24))): c = (GOLD, LOTUS, GOLD, EMER_L)[i]; plate(H, mirror_pts([(-.08, 0), (.08, 0), (.1, L * .42), (.02, L), (.0, L * .6), (-.07, L * .5)], s), -.03, .03, c, K @ T(s * .2, .06, z, ry=s * r, rz=s * -22), shade(c, .8))
    for y, L, w, c in ((-.3, .34, .13, GOLD), (-.18, .56, .17, GOLD), (-.04, .8, .21, GOLD), (.12, .62, .19, LOTUS), (.26, .44, .16, GOLD)): plate(H, [(-w / 2, 0), (w / 2, 0), (w * .62, L * .34), (w * .12, L), (w * .1, L * .6), (-w * .5, L * .5)], -.045, .045, c, K @ T(0, y, .2, rz=90, ry=0) @ T(ry=14), GOLD_D)
    return [B, H]


JAMLAENG = dict(warrior=m_warrior, archer=m_archer, rider=m_rider, defender=m_defender, swordsman=m_swordsman, catapult=m_catapult, knight=m_knight, giant=m_giant,
                bwarrior=b_warrior, barcher=b_archer, brider=b_rider, bdefender=b_defender, bswordsman=b_swordsman, bcatapult=b_catapult, bknight=b_knight, bgiant=b_giant)


# ================================================================ the lotus city
TEALR, TEALR_D = hexc("2E9C84"), hexc("1D6B5C")


def jroof(P, M, w, h, col=None, n=8, petals=True):
    """lotus-bud roof: ribbed bell over a ring of upturned petals"""
    c = col or TEAM
    if petals: [plate(P, [(-w * .19, 0), (w * .19, 0), (w * .2, h * .2), (0, h * .46), (-w * .2, h * .2)], -.014, .014, LOTUS if i % 2 else LOTUS_L, M @ T(rz=i * 360 / n) @ T(0, -w * .49, 0, rx=24), GOLD_D) for i in range(n)]
    loft(P, [(0, w * 1.02, w * 1.02, 0, 0), (h * .08, w * .98, w * .98, 0, 0), (h * .3, w * .8, w * .8, 0, 0), (h * .55, w * .46, w * .46, 0, 0), (h * .75, w * .18, w * .18, 0, 0), (h * .8, w * .22, w * .22, 0, 0), (h * .85, w * .1, w * .1, 0, 0), (h * 1.12, .008, .008, 0, 0)], [GOLD, c, shade(c, 1.08), c, GOLD_D, GOLD, GOLD], n, M)
    for i in range(n): a = 2 * math.pi * i / n; chain(P, [(math.cos(a) * w * k / 2, math.sin(a) * w * k / 2, h * z) for k, z in ((1.03, .07), (.84, .3), (.5, .55), (.2, .75))], [.022, .02, .016, .012], GOLD_D, 4, M)


def jcap(P, M, h, gate): loft(P, [(h, .3, .3, 0, 0), (h + .05, .34, .34, 0, 0)], GOLD, 8, M); jroof(P, M @ T(0, 0, h + .05), .3, .42, TEALR if gate else TEAM)


def drum(P, M, w, h, z=0, n=8, col=None, doors=(0,), wins=(2, 6)):
    """round pavilion wall with columns, arched door and lattice windows"""
    loft(P, [(z, w, w, 0, 0), (z + h, w * .97, w * .97, 0, 0)], col or JW, n, M)
    for i in range(n): a = 2 * math.pi * (i + .5) / n; r = w / 2 / math.cos(math.pi / n); loft(P, [(z, .045, .045, 0, 0), (z + h, .04, .04, 0, 0)], TEALR if i % 2 else EMER, 6, M @ T(math.cos(a) * r, math.sin(a) * r, 0))
    for i in doors: F = M @ T(rz=i * 360 / n) @ T(0, -w / 2, z); jarch(P, F, w * .27, h * .74, EMER_D)
    for i in wins: F = M @ T(rz=i * 360 / n) @ T(0, -w / 2, z + h * .3); jarch(P, F, w * .2, h * .46, LIT)


def jarch(P, F, w, h, glow):
    o = lambda k, e: [(-w / 2 * k, -e), (w / 2 * k, -e), (w / 2 * k, h * .6), (w * .22 * k, h * .82), (0, h + e * 2), (-w * .22 * k, h * .82), (-w / 2 * k, h * .6)]
    plate(P, o(1.4, .015), -.022, .01, GOLD, F, GOLD_D); plate(P, o(1, 0), -.032, 0, glow, F)


def deck(P, w, h=.1, n=8): loft(P, [(0, w * .96, w * .96, 0, 0), (h * .5, w, w, 0, 0), (h * .7, w, w, 0, 0), (h, w * .96, w * .96, 0, 0)], [JW_D, TEALR, JW], n)


def pads(P, L, z=.012):
    for x, y, r, f in L:
        loft(P, [(z, r * 2, r * 2, x, y), (z + .016, r * 1.9, r * 1.9, x, y)], EMER_L if f % 2 else hexc("5DB57A"), 8)
        if f > 1: lotusf(P, x, y, z + .015, .34 * f / 2)


def j1(P):       # one lotus pavilion on its own little pond deck
    loft(P, [(0, .86, .82, 0, 0), (.02, .82, .78, 0, 0)], hexc("6CCAD0"), 9); deck(P, .62, .12); drum(P, T(0, 0, .12), .42, .24); jroof(P, T(0, 0, .36), .6, .5); pads(P, ((-.33, -.2, .08, 2), (.33, -.2, .07, 1), (.28, .27, .08, 2), (-.3, .26, .06, 1)))
    for i in range(3): box(P, (0, -.33 - i * .05, .1 - i * .035), (.18, .06, .03), GOLD_D)


def j2(P):       # twin pavilions joined by an arched bridge
    loft(P, [(0, 1.0, .74, 0, 0), (.02, .96, .7, 0, 0)], hexc("6CCAD0"), 10)
    for x, y, s, c in ((-.27, .08, .82, TEAM), (.28, -.02, .72, TEALR)): M = T(x, y, 0, s=s); loft(P, [(0, .5, .5, 0, 0), (.1, .52, .52, 0, 0)], [JW_D], 8, M, (None, JW)); drum(P, M @ T(0, 0, .1), .36, .24, wins=(2, 6)); jroof(P, M @ T(0, 0, .34), .52, .46, c)
    for i in range(6): t = i / 5; box(P, (-.1 + .22 * t, .0 - .02 * t, .09 + math.sin(math.pi * t) * .06), (.055, .12, .025), GOLD_D if i % 2 else hexc("C98A5A"))
    pads(P, ((0, -.27, .09, 3), (-.18, -.29, .06, 1), (.06, .29, .07, 2)))


def j3(P):       # shell house: a turtle's back with a door
    shell(P, T(0, .04, .1), .74, .78, .44, GOLD); loft(P, [(0, .72, .76, 0, .04), (.12, .74, .78, 0, .04)], JW_D, 10); F = T(0, -.33, 0); box(P, (0, .06, .15), (.26, .2, .3), JW, F); jarch(P, F @ T(0, -.04, .02), .14, .22, EMER_D); plate(P, [(-.19, .28), (.19, .28), (0, .46)], -.08, .16, TEAM, F, GOLD)
    for s in (-1, 1): jarch(P, T(s * .33, .04, .16, rz=s * 90), .1, .13, LIT)
    lotusf(P, 0, .04, .52, .62); pads(P, ((-.36, -.34, .07, 2), (.36, -.36, .06, 1)))


def j4(P):       # two-tier lotus tower
    deck(P, .6, .1); drum(P, T(0, 0, .1), .4, .26, wins=(2, 6)); [plate(P, [(-.09, 0), (.09, 0), (.1, .06), (0, .16), (-.1, .06)], -.014, .014, LOTUS if i % 2 else LOTUS_L, T(rz=i * 45) @ T(0, -.25, .35, rx=38), GOLD_D) for i in range(8)]
    loft(P, [(.35, .52, .52, 0, 0), (.39, .52, .52, 0, 0)], GOLD, 8); drum(P, T(0, 0, .39), .3, .24, wins=(2, 6), doors=(0,)); jroof(P, T(0, 0, .63), .46, .56, TEALR); [ulampj(P, s * .24, -.27) for s in (-1, 1)]


def ulampj(P, x, y, h=.2): loft(P, [(0, .06, .06, x, y), (.02, .025, .025, x, y), (h, .022, .022, x, y)], GOLD_D, 5); lotusf(P, x, y, h, .3); loft(P, [(h + .03, .04, .04, x, y), (h + .1, .01, .01, x, y)], LIT, 5)


def nagarail(P, pts, w=.06, head=True, col=None):
    """balustrade that ends in a rearing naga"""
    c = col or EMER; chain(P, pts, [w] * len(pts), c, 6)
    if head: (x, y, z), (px, py, _) = pts[-1], pts[-2]; d = Vector((x - px, y - py, 0)).normalized(); q = [(x, y, z), (x + d.x * .06, y + d.y * .06, z + .1), (x + d.x * .04, y + d.y * .04, z + .22), (x + d.x * .13, y + d.y * .13, z + .25)]; chain(P, q, [w, w * 1.2, w * 1.4, w * .5], c, 6); r = math.degrees(math.atan2(d.y, d.x)); [plate(P, [(-.03, 0), (.03, 0), (.035, .05), (0, .13 - abs(i) * .02), (-.02, .06)], -.012, .012, GOLD, T(x + d.x * .03, y + d.y * .03, z + .24, rz=r + 90, ry=i * 34)) for i in (-1, 0, 1)]


def j_hall(P):   # lake pavilion with three lotus roofs and naga stairs
    loft(P, [(0, 1.1, 1.06, 0, 0), (.02, 1.06, 1.02, 0, 0)], hexc("6CCAD0"), 10); deck(P, .92, .13, 10); drum(P, T(0, .03, .13), .54, .3, n=8, wins=(1, 2, 6, 7)); jroof(P, T(0, .03, .43), .78, .66)
    for s in (-1, 1): drum(P, T(s * .33, -.12, .13), .2, .22, n=6, wins=(), doors=(0,)); jroof(P, T(s * .33, -.12, .35), .3, .34, TEALR, 6)
    for i in range(4): box(P, (0, -.47 - i * .045, .115 - i * .03), (.22, .055, .03), JW)
    [nagarail(P, [(s * .15, -.4, .19), (s * .15, -.64, .07)], .05) for s in (-1, 1)]; pads(P, ((-.42, -.36, .08, 2), (.43, -.38, .07, 1), (-.4, .38, .08, 3), (.42, .36, .07, 2)))


def j_castle(P): # the naga palace: a great lotus on a stepped island, the serpent wound round it
    loft(P, [(0, 1.3, 1.3, 0, 0), (.02, 1.26, 1.26, 0, 0)], hexc("6CCAD0"), 12)
    for i, w in enumerate((1.08, .92)): loft(P, [(i * .1, w, w, 0, 0), (i * .1 + .06, w * 1.02, w * 1.02, 0, 0), (i * .1 + .1, w * .97, w * .97, 0, 0)], [JW_D, GOLD if i else TEALR], 10, None, (None, JW))
    [plate(P, [(-.14, 0), (.14, 0), (.17, .13), (0, .34), (-.17, .13)], -.02, .02, (LOTUS, LOTUS_L)[i % 2], T(rz=i * 30 + 15) @ T(0, -.44, .2, rx=30 if i % 2 else 42), GOLD_D) for i in range(12) if i not in (11, 0)]
    drum(P, T(0, 0, .2), .62, .4, n=10, wins=(1, 2, 3, 7, 8, 9)); jroof(P, T(0, 0, .6), .86, .5, TEALR, 10); drum(P, T(0, 0, .86), .4, .24, n=8, wins=(2, 6), doors=(0,)); jroof(P, T(0, 0, 1.1), .58, .5); drum(P, T(0, 0, 1.36), .17, .12, n=6, wins=(), doors=()); jroof(P, T(0, 0, 1.46), .26, .52, GOLD, 6, False)
    for a in (45, 135, 225, 315): M = T(rz=a) @ T(0, -.46, .1); drum(P, M, .16, .3, n=6, wins=(), doors=()); jroof(P, M @ T(0, 0, .3), .25, .36, TEAM, 6)
    pts = [(math.cos(math.radians(a)) * .57, math.sin(math.radians(a)) * .57, .07 + (a + 70) * .00035) for a in range(-66, 236, 14)]; chain(P, pts, [.03 + .1 * min(1, i / 8) for i in range(len(pts))], EMER, 7); [plate(P, [(-.03, 0), (.03, 0), (0, .09)], -.012, .012, GOLD, T(p[0], p[1], p[2] + .055, rz=i * 14 + 24)) for i, p in enumerate(pts) if i > 3]
    x, y, z = pts[-1]; chain(P, [(x, y, z), (x + .02, y - .1, z + .16), (x + .03, y - .1, z + .36), (x + .06, y - .24, z + .42)], [.13, .14, .15, .06], EMER, 7); [plate(P, [(-.05, 0), (.05, 0), (.06, .08), (0, .26 - abs(i) * .05), (-.04, .1)], -.018, .018, GOLD if i % 2 == 0 else LOTUS, T(x + .03, y - .1, z + .4, ry=i * 30, rx=-14)) for i in (-2, -1, 0, 1, 2)]; [box(P, (x + .045 + s * .04, y - .22, z + .45), (.025, .025, .025), LIT) for s in (-1, 1)]
    for i in range(4): box(P, (0, -.47 - i * .05, .19 - i * .045), (.24, .06, .04), JW)
    pads(P, ((-.5, .5, .08, 2), (.54, .46, .08, 3), (.55, -.42, .07, 2)))


def j_tower(P):  # crystal shrine on a naga pillar
    loft(P, [(0, .42, .42, 0, 0), (.04, .38, .38, 0, 0)], hexc("6CCAD0"), 9); loft(P, [(.02, .26, .26, 0, 0), (.1, .24, .24, 0, 0), (.14, .13, .13, 0, 0), (.62, .11, .11, 0, 0), (.68, .24, .24, 0, 0)], [JW_D, GOLD, JW, GOLD], 8)
    chain(P, [(math.cos(a * .9) * .09, math.sin(a * .9) * .09, .14 + a * .055) for a in range(10)], [.03 + .045 * min(1, i / 4) for i in range(10)], EMER, 6); [plate(P, [(-.06, 0), (.06, 0), (.07, .08), (0, .2), (-.07, .08)], -.012, .012, LOTUS if i % 2 else LOTUS_L, T(rz=i * 45) @ T(0, -.1, .68, rx=30), GOLD_D) for i in range(8)]; crystal(P, 0, 0, .7, .15, .42, AQUA, n=6)


def j_garden(P):
    loft(P, [(.0, .62, .44, .02, -.8), (.02, .58, .4, .02, -.8)], hexc("6CCAD0"), 9); pads(P, ((-.1, -.76, .08, 3), (.14, -.86, .07, 2), (.06, -.7, .05, 1)), .02); c = hexc("E9D9C6"); paving(P, [(.95, -.42), (.35, -.3), (-.1, .1)], c, 3); paving(P, [(.35, -.3), (.5, .3)], c, 4); paving(P, [(.35, -.3), (-.4, -.42)], c, 5)
    for x, y, s in ((-1.0, -.98, .9), (1.0, 1.0, 1.05), (-1.0, 1.0, .85)): jtree(P, x, y, s, 3)
    ulampj(P, .62, .06, .24); ulampj(P, .96, -.2, .24); nagarail(P, [(.98, .2, .07), (.98, .5, .07), (.98, .62, .07)], .06); bush(P, .72, .92, .07, hexc("4FB07C"), None, LOTUS)


def jtree(P, x, y, s=1.0, seed=1):
    """makkaliphon tree: turquoise crown, pink blossoms"""
    R_ = rnd(seed); k = hexc("8A5E4A"); chain(P, [(x, y, 0), (x + .04 * s, y, .2 * s), (x - .02 * s, y, .42 * s)], [.12 * s, .08 * s, .06 * s], k, 6)
    for dx, dy, z, w in ((0, 0, .58, .46), (.16, -.06, .46, .3), (-.16, .06, .48, .32)):
        X, Y = x + dx * s, y + dy * s; loft(P, [((z - .15) * s, w * .6 * s, w * .6 * s, X, Y), (z * s, w * s, w * s, X, Y), ((z + .14) * s, w * .58 * s, w * .58 * s, X, Y), ((z + .2) * s, .04, .04, X, Y)], [hexc("2F9A80"), hexc("45B394"), hexc("6CCBA8")], 7)
        for _ in range(3): a = R_.uniform(0, 6.28); r = w * .45 * s; loft(P, [(-.035, .02, .02, 0, 0), (0, .075 * s, .075 * s, 0, 0), (.035, .02, .02, 0, 0)], LOTUS if _ % 2 else LOTUS_L, 5, T(X + math.cos(a) * r, Y + math.sin(a) * r, (z + R_.uniform(-.08, .1)) * s))


# ---------------------------------------------------------------- the mirror lakes of Himmaphan
def jamlaeng_env(new, beast, mountain):
    P = new("forest_jamlaeng")
    for i, (x, y, s) in enumerate(scatter(7, 57, .78, .5)):
        jtree(P, x, y, 1.05 * s, i + 5)
    for x, y in ((-.2, -.8), (.7, -.55), (-.75, .25)): lotusf(P, x, y, .0, .5); loft(P, [(.0, .22, .22, x + .14, y + .05), (.015, .2, .2, x + .14, y + .05)], EMER_L, 8)
    mountain("mountain_jamlaeng", hexc("8FA8A6"), hexc("6D8A8C"), hexc("F3C6D8"), 8, 1.2)
    P = new("fruit_jamlaeng")                       # rose apples
    for i, (x, y, s) in enumerate(scatter(3, 18, .5, .58)):
        loft(P, [(0, .3, .3, x, y), (.07, .36, .36, x, y), (.22, .28, .28, x, y), (.36, .1, .1, x, y)], [LOTUS_D, LOTUS_D, LOTUS], 8); loft(P, [(-.01, .14, .14, x, y), (.03, .16, .16, x, y)], EMER, 6); chain(P, [(x, y, .34), (x + .03, y, .44)], [.04, .03], hexc("6B4A34"), 4); plate(P, [(0, 0), (.13, .08), (.24, .02), (.12, -.03)], -.03, .03, EMER_L, T(x + .02, y, .41, rz=40 + i * 100))

    def ant(Q, s, y, z, h, M): chain(Q, [(s * .06, y, z + h * .4), (s * .14, y + .02, z + h * .9), (s * .24, y, z + h * 1.35)], [.055, .045, .01], GOLD, 5, M); seg(Q, (s * .14, y + .02, z + h * .9), (s * .06, y - .04, z + h * 1.3), .04, .01, GOLD, 5, M)
    beast("animal_jamlaeng", hexc("F2D9E2"), hexc("D7A9BC"), .4, .3, .54, .25, ant, .32)          # pink fawn
