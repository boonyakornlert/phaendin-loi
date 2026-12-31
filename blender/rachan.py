# The villagers of Bang Rachan (rachan): farmers, hunters and swordsmen who fought with what they had.
# Runs inside build_assets.py's namespace like undead.py. Design sheet: ChatGPT, 2026-12-31. References: Nai Thong Men on his
# buffalo, Nai Chan of the tusked moustache, the cannon cast from the villagers' own metal, the wooden stockade.
TAN, TAN_D = hexc("CE8E55"), hexc("A86C3A")
CLOTH, CLOTH_D = hexc("6B4327"), hexc("4A2D1A")
INDIGO, INDIGO_D = hexc("34507C"), hexc("22375A")
YANT, RED, RED_D = hexc("F4EBD6"), hexc("A93226"), hexc("741E18")
BAMB, BAMB_D, BAMB_L = hexc("D3AE62"), hexc("9E7A3A"), hexc("E9CF8E")
BUF, BUF_D, BUF_L = hexc("454750"), hexc("2F3038"), hexc("5F626D")
HORNC, HORNC_D = hexc("B9AF9C"), hexc("6E675B")
BRONZE, BRONZE_D = hexc("6F7450"), hexc("4A4E36")
EMB, EMB_L = hexc("FF9A2E"), hexc("FFE27A")


def r_body(P, shirt=None, vest=None, belt=None):
    """bare chest or shirt over a chong kraben, the cloth pulled between the legs"""
    for s in (-1, 1): loft(P, [(.13, .22, .26, s * .13, 0), (.24, .27, .33, s * .14, 0), (.42, .27, .36, s * .12, 0)], [TEAM_D, TEAM])
    loft(P, [(.36, .5, .39, 0, 0), (.5, .45, .36, 0, 0)], TEAM); box(P, (0, .2, .34), (.12, .07, .26), TEAM_D); plate(P, [(-.07, .46), (.07, .46), (.04, .24), (-.04, .24)], -.225, -.15, TEAM_D)
    c = shirt or TAN; loft(P, [(.48, .41, .32, 0, 0), (.68, .46, .34, 0, 0), (.8, .42, .32, 0, 0), (.87, .24, .22, 0, 0)], c)
    if not shirt:
        for s in (-1, 1): plate(P, mirror_pts([(.015, .77), (.19, .76), (.18, .67), (.03, .65)], s), -.184, -.12, shade(TAN, 1.08))
        for z in (.55, .61): box(P, (0, -.17, z), (.15, .02, .012), TAN_D)
        box(P, (0, -.168, .58), (.012, .02, .12), TAN_D)
    if vest:
        for s in (-1, 1): plate(P, mirror_pts([(.05, .5), (.235, .5), (.245, .7), (.2, .85), (.09, .84)], s), -.2, .2, vest, None, shade(vest, .75))
    loft(P, [(.45, .47, .38, 0, 0), (.53, .46, .37, 0, 0)], belt or RED); plate(P, [(.08, .5), (.17, .5), (.19, .24), (.12, .2)], -.215, -.18, belt or RED, None, RED_D)


def takrut(P):
    """row of rolled metal amulets on the belt, and a sacred cloth across the chest"""
    for x in (-.17, -.1, -.03, .04): seg(P, (x - .025, -.205, .49), (x + .03, -.205, .49), .035, .035, GOLD, 6)
    chain(P, [(-.17, -.15, .82), (0, -.2, .7), (.17, -.15, .82)], [.02, .02, .02], CLOTH_D, 4); loft(P, [(.64, .02, .02, 0, -.205), (.69, .07, .03, 0, -.205), (.74, .02, .02, 0, -.205)], GOLD, 6)


def r_head(P, z=HZ, tash=None, brow=.02):
    loft(P, [(z, .42, .4, 0, 0), (z + .1, .5, .47, 0, 0), (z + .42, .52, .49, 0, 0)], TAN)
    for s in (-1, 1):
        box(P, (s * .275, .02, z + .2), (.055, .11, .14), TAN_D); box(P, (s * .125, -.247, z + .2), (.1, .03, .13), BLACK); box(P, (s * .105, -.263, z + .235), (.03, .015, .035), WHITE)
        plate(P, mirror_pts([(.035, z + .28), (.215, z + .33), (.22, z + .375), (.04, z + .32 + brow)], s), -.275, -.2, HAIR)
    box(P, (0, -.255, z + .14), (.05, .05, .07), TAN_D)
    if tash == "tusk":                              # Nai Chan's moustache curls up like a boar's tusks
        for s in (-1, 1): chain(P, [(0, -.285, z + .1), (s * .13, -.3, z + .065), (s * .25, -.29, z + .07), (s * .345, -.27, z + .15), (s * .33, -.265, z + .235)], [.07, .075, .06, .045, .008], HAIR, 5)
    elif tash: plate(P, [(-.13, z + .055), (0, z + .1), (.13, z + .055), (.11, z + .11), (0, z + .13), (-.11, z + .11)], -.275, -.2, HAIR)
    else: box(P, (0, -.245, z + .07), (.12, .02, .02), hexc("7A3F2A"))


def r_hair(P, z=HZ, band=None, bun=True):
    t = z + .42
    loft(P, [(z + .16, .54, .24, 0, .15), (t - .02, .56, .3, 0, .12)], HAIR); loft(P, [(t - .07, .565, .535, 0, 0), (t + .06, .52, .49, 0, .01), (t + .12, .34, .32, 0, .02)], [HAIR, shade(HAIR, 1.5)])
    if bun: loft(P, [(t + .1, .13, .13, 0, .05), (t + .15, .2, .2, 0, .05), (t + .25, .17, .17, 0, .05), (t + .29, .07, .07, 0, .05)], HAIR, 6); loft(P, [(t + .09, .16, .16, 0, .05), (t + .125, .16, .16, 0, .05)], band or RED, 6)
    if band:
        loft(P, [(t - .1, .59, .555, 0, 0), (t + .01, .585, .55, 0, 0)], band); box(P, (.08, .3, t - .05), (.13, .07, .11), band)
        for a, L in ((-34, .3), (-8, .36)): plate(P, [(-.045, 0), (.045, 0), (.06, -L), (0, -L + .05), (-.05, -L)], -.012, .012, band, T(.08, .32, t - .06, rx=26, ry=a), shade(band, .8))


def r_hand(n, x, y, z, cuff=None, arm=None, acol=None):
    P = Part(n, arm or (x, y, z))
    if arm: seg(P, arm, (x, y + .06, z), .15, .15, acol or TAN, 4)
    box(P, (x, y, z), (.145, .145, .14), TAN)
    if cuff: loft(P, [(z + .07, .175, .175, x, y), (z + .13, .175, .175, x, y)], cuff)
    return P


def r_foot(n, x, y=-.03, col=None):
    P = Part(n, (x, 0, .1)); loft(P, [(0, .2, .3, x, y), (.035, .2, .3, x, y)], CLOTH_D); loft(P, [(.035, .18, .27, x, y), (.09, .17, .25, x, y), (.17, .14, .15, x, y + .04)], col or TAN); return P


def dab(P, M, k=1.0):
    """Thai sword: long plain hilt, slim blade that widens towards a swept point"""
    loft(P, [(-.3 * k, .055, .055, 0, 0), (.02 * k, .05, .05, 0, 0)], CLOTH_D, 6, M)
    for z in (-.24, -.15, -.06): loft(P, [(z * k, .064, .064, 0, 0), ((z + .025) * k, .064, .064, 0, 0)], GOLD, 6, M)
    loft(P, [(.02 * k, .13, .1, 0, 0), (.055 * k, .13, .1, 0, 0)], GOLD_D, 6, M)
    plate(P, [(x * k, z * k) for x, z in [(-.045, .055), (.045, .055), (.06, .4), (.1, .72), (.13, .98), (.0, .86), (-.04, .6), (-.05, .3)]], -.026, .026, STEEL, M, STEEL_D)


def bamboo(P, a, b, w=.06, M=None, n=4, col=None):
    a, b = Vector(a), Vector(b); seg(P, a, b, w, w, col or BAMB, 6, M)
    for i in range(1, n): q = a.lerp(b, i / n); d = (b - a).normalized() * .014; seg(P, q - d, q + d, w * 1.28, w * 1.28, BAMB_D, 6, M)


def rparts(): return Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ))
def rfeet(): return [r_foot("FootL", .14), r_foot("FootR", -.14)]


def v_warrior():
    B, H = rparts(); r_body(B); takrut(B); r_head(H); r_hair(H, HZ, YANT, False)
    R, L = r_hand("HandR", -.42, -.24, .52, RED, (-.24, 0, .76)), r_hand("HandL", .36, -.12, .44, RED, (.24, 0, .76)); dab(R, T(-.42, -.24, .52, rx=26, ry=-22) @ Matrix.Scale(-1, 4, (1, 0, 0)))
    return [B, H, R, L] + rfeet()


def ngob_hat(P, z=HZ, w=1.0):
    t = z + .42; loft(P, [(t - .06, .55, .52, 0, 0), (t + .03, .5, .47, 0, 0)], HAIR)
    loft(P, [(t, w, w, 0, 0), (t + .035, w * .99, w * .99, 0, 0), (t + .16, w * .66, w * .66, 0, 0), (t + .27, w * .4, w * .4, 0, 0), (t + .31, w * .3, w * .3, 0, 0)], [STRAW_D, STRAW, shade(STRAW, 1.06), STRAW], 10, caps=(STRAW_D, STRAW))
    for i in range(10): a = 2 * math.pi * i / 10; chain(P, [(math.cos(a) * w * .5, math.sin(a) * w * .5, t + .04), (math.cos(a) * w * .335, math.sin(a) * w * .335, t + .168), (math.cos(a) * w * .2, math.sin(a) * w * .2, t + .282)], [.022, .018, .014], STRAW_D, 4)


def v_archer():
    B, H = rparts(); r_body(B, None, CLOTH); r_head(H); ngob_hat(H, w=.92)
    Q = T(-.08, .26, .62, ry=-20); loft(B, [(-.24, .15, .12, 0, 0), (.16, .19, .15, 0, 0)], CLOTH, 6, Q); loft(B, [(.12, .21, .17, 0, 0), (.17, .21, .17, 0, 0)], RED, 6, Q)
    for x, h in ((-.05, .32), (.01, .4), (.06, .3)): seg(B, (x, 0, .1), (x, 0, h), .02, .02, BAMB_D, 4, Q); plate(B, [(x - .035, h - .06), (x + .035, h - .06), (x + .035, h + .07), (x - .035, h + .07)], -.01, .01, YANT, Q)
    # crossbow held level across the chest
    R, L = r_hand("HandR", -.2, -.34, .56, None, (-.24, 0, .76)), r_hand("HandL", .24, -.5, .58, None, (.24, 0, .76)); M = T(.05, -.46, .64, rz=-14)
    loft(L, [(-.3, .09, .1, 0, 0), (.42, .07, .08, 0, 0)], WOOD, 4, M @ ALONG); plate(L, [(-.03, -.02), (.03, -.02), (.05, -.2), (-.02, -.2)], -.03, .03, WOOD_D, M @ T(0, .22, 0, rz=90))
    chain(L, [(-.52, -.12, .0), (-.3, -.3, .02), (0, -.37, .03), (.3, -.3, .02), (.52, -.12, .0)], [.03, .06, .085, .06, .03], BAMB, 6, M)
    for s in (-1, 1): seg(L, (s * .52, -.12, 0), (0, .08, .06), .012, .012, YANT, 4, M)
    seg(L, (0, .08, .065), (0, -.5, .065), .024, .024, BAMB_D, 4, M); seg(L, (0, -.48, .065), (0, -.62, .065), .06, .006, STEEL, 4, M)
    return [B, H, R, L] + rfeet()


def v_defender():
    B, H = rparts(); r_body(B, None, CLOTH_D); takrut(B); r_head(H, HZ, True); r_hair(H, HZ, RED)
    L, R = r_hand("HandL", .22, -.34, .5), r_hand("HandR", -.43, -.12, .5, None, (-.24, 0, .76)); M = T(.2, -.47, .52, rz=8)
    loft(L, [(-.045, .62, .98, 0, 0), (.0, .66, 1.02, 0, 0)], BAMB_D, 4, M @ T(rx=90)); R_ = rnd(4)      # woven bamboo shield
    for i in range(5):
        for j in range(8):
            x, z = -.26 + i * .13, -.45 + j * .128; f = (i + j) % 2; box(L, (x, -.005 - .05 - f * .008, z), (.125 if f else .1, .03, .1 if f else .122), BAMB if f else shade(BAMB, R_.uniform(.86, .96)), M)
    for z in (-.36, .0, .36): bamboo(L, (-.36, -.09, z), (.36, -.09, z), .05, M, 5)
    for x in (-.32, .32): bamboo(L, (x, -.07, -.52), (x, -.07, .54), .055, M, 5)
    plate(L, [(0, -.17), (.13, 0), (0, .17), (-.13, 0)], -.115, -.08, RED, M, GOLD_D); plate(L, [(0, -.09), (.06, 0), (0, .09), (-.06, 0)], -.13, -.1, GOLD, M)
    S = T(-.43, -.12, .5, rx=4); bamboo(R, (0, 0, -.5), (0, 0, .86), .055, S, 6); loft(R, [(.8, .09, .09, 0, 0), (.86, .09, .09, 0, 0)], RED, 6, S); loft(R, [(.86, .05, .03, 0, 0), (.95, .13, .045, 0, 0), (1.22, .008, .008, 0, 0)], STEEL, 4, S)
    return [B, H, L, R] + rfeet()


def v_swordsman():
    B, H = rparts(); r_body(B, None, None, GOLD_D); takrut(B); r_head(H, HZ, "tusk", .05); r_hair(H, HZ, RED)
    R, L = r_hand("HandR", -.45, -.24, .52, RED, (-.25, 0, .78)), r_hand("HandL", .45, -.24, .52, RED, (.25, 0, .78))
    for P, s in ((R, -1), (L, 1)):
        loft(P, [(.02, .19, .19, 0, 0), (.09, .2, .2, 0, 0)], RED, 4, Matrix.Translation((s * .3, -.05, .69)) @ T(rx=0, ry=s * 40)); plate(P, [(-.03, 0), (.03, 0), (.05, -.2), (-.02, -.17)], -.01, .01, RED, T(s * .34, .06, .7, rz=20 * s), RED_D)
    dab(R, T(-.45, -.24, .52, rx=30, ry=-24) @ Matrix.Scale(-1, 4, (1, 0, 0)), 1.12); dab(L, T(.45, -.24, .52, rx=30, ry=24), 1.12)
    return [B, H, R, L] + rfeet()


# ---------------------------------------------------------------- water buffalo
def buffalo(war=False):
    B, H = Part("MountBody", (0, 0, .5)), Part("MountHead", (0, -.5, .92))
    loft(B, [(-.64, .4, .42, 0, .74), (-.46, .66, .64, 0, .76), (-.05, .72, .68, 0, .73), (.34, .68, .7, 0, .78), (.56, .46, .54, 0, .84)], BUF, 8, ALONG)
    loft(B, [(1.02, .3, .4, 0, -.26), (1.14, .16, .26, 0, -.26)], BUF_L, 6)
    chain(B, [(0, .62, .9), (0, .74, .7), (0, .72, .48)], [.08, .05, .035], BUF_D, 5); loft(B, [(.34, .04, .04, 0, .72), (.42, .09, .09, 0, .72), (.5, .04, .04, 0, .72)], BLACK, 5)
    loft(H, [(.44, .44, .46, 0, .92), (.6, .5, .5, 0, .96), (.8, .42, .4, 0, .92), (1.0, .32, .29, 0, .84), (1.08, .33, .27, 0, .82)], [BUF, BUF, BUF_L, BUF_L], 8, ALONG)
    loft(H, [(1.06, .35, .25, 0, .82), (1.13, .28, .2, 0, .82)], BUF_D, 8, ALONG)
    for s in (-1, 1):
        box(H, (s * .07, -1.135, .85), (.055, .02, .05), BLACK); peye(H, s * .175, -.84, 1.03, .085, rz=s * 34, white=hexc("F3E7C8")); box(H, (s * .18, -.845, 1.09), (.13, .05, .03), BUF_D, None)
        plate(H, mirror_pts([(.22, 1.05), (.36, 1.07), (.5, .98), (.4, .93), (.25, .96)], s), -.66, -.6, BUF_D, None, BUF)
        chain(H, [(s * .17, -.66, 1.15), (s * .4, -.62, 1.2), (s * .62, -.5, 1.28), (s * .68, -.36, 1.44), (s * .58, -.26, 1.58)], [.16, .15, .12, .08, .012], HORNC, 6)
        for a, b in (((s * .27, -.64, 1.172), (s * .31, -.632, 1.18)), ((s * .44, -.6, 1.213), (s * .48, -.58, 1.226))): seg(H, a, b, .168, .164, HORNC_D, 6)
    seg(H, (-.19, -.99, .85), (.19, -.99, .85), .03, .03, RED, 4); [chain(H, [(s * .19, -.99, .86), (s * .26, -.7, .96), (s * .28, -.42, 1.02)], [.025, .025, .025], RED, 4) for s in (-1, 1)]       # nose rope
    if war:
        plate(H, [(-.15, .16), (0, .22), (.15, .16), (.11, -.14), (0, -.3), (-.11, -.14)], -.035, .035, WOOD, T(0, -.9, 1.14, rx=-38), GOLD_D); plate(H, [(0, -.16), (.06, 0), (0, .12), (-.06, 0)], -.055, 0, GOLD, T(0, -.9, 1.14, rx=-38))
        loft(B, [(.36, .78, .76, 0, .78), (.45, .72, .72, 0, .8)], WOOD, 8, ALONG); loft(B, [(.34, .8, .78, 0, .78), (.37, .8, .78, 0, .78)], GOLD_D, 8, ALONG)
        for s in (-1, 1):
            for y in (-.22, 0, .22): plate(B, [(-.1, -.2), (.1, -.2), (.1, .16), (0, .22), (-.1, .16)], -.02, .02, WOOD if y else WOOD_D, T(s * .4, y + .04, .72, rz=90, rx=-4 * s), GOLD_D)
    drape(B, -.28, .3, .4, 1.1, .62, GOLD_D); drape(B, -.24, .26, .42, 1.13, .67, TEAM)
    for s in (-1, 1): plate(B, [(0, -.11), (.11, 0), (0, .11), (-.11, 0)], -.012, .012, YANT, T(s * .43, .01, .85, rz=90))
    return [B, H] + legs4(.21, -.32, .4, .66, .23, BUF, BUF_D, .23, GOLD_D if war else None)


def r_mounted(ps, war):
    ps = lift(ps, .98, .02)
    for s, n in ((1, "FootL"), (-1, "FootR")): f = r_foot(n, 0); M = T(s * .47, -.04, .62); f.v = [M @ v for v in f.v]; f.pivot = M @ f.pivot; ps.append(f)
    return buffalo(war) + ps


def v_rider():
    B, H = rparts(); r_body(B, INDIGO); r_head(H, HZ, True); ngob_hat(H, w=.96); box(B, (0, -.178, .7), (.03, .02, .24), INDIGO_D)
    R, L = r_hand("HandR", -.42, -.2, .56, None, (-.25, 0, .76), INDIGO), r_hand("HandL", .3, -.32, .44, None, (.25, 0, .76), INDIGO); M = T(-.42, -.2, .56, rx=14, ry=-12)
    loft(R, [(-.34, .05, .05, 0, 0), (.62, .055, .055, 0, 0)], WOOD, 6, M); loft(R, [(.4, .1, .1, 0, 0), (.6, .1, .1, 0, 0)], STEEL_D, 6, M); plate(R, [(-.03, .42), (-.16, .38), (-.3, .3), (-.34, .46), (-.3, .62), (-.14, .6), (-.03, .56)], -.03, .03, STEEL, M, STEEL_D)
    return r_mounted([B, H, R, L], False)


def yant(P, F, s=1.0, col=None):
    """protective diagram: nested diamonds and loops, never real script"""
    c = col or EMB_L
    for k in (.16, .095): q = k * s; [seg(P, a, b, .02 * s, .02 * s, c, 4, F) for a, b in (((0, 0, q), (q, 0, 0)), ((q, 0, 0), (0, 0, -q)), ((0, 0, -q), (-q, 0, 0)), ((-q, 0, 0), (0, 0, q)))]
    box(P, (0, 0, 0), (.035 * s, .02 * s, .035 * s), c, F)
    for x, z in ((0, .2), (0, -.2), (.2, 0), (-.2, 0)): box(P, (x * s, 0, z * s), (.045 * s, .02 * s, .045 * s), c, F)


def v_knight():
    B, H = rparts(); r_body(B, INDIGO_D); r_head(H, HZ, "tusk", .05); r_hair(H, HZ, RED)
    loft(B, [(.52, .47, .37, 0, 0), (.7, .5, .39, 0, 0), (.83, .42, .33, 0, 0)], WOOD); [box(B, (0, -.2 + .006 * i, .56 + i * .08), (.42 - .02 * i, .03, .02), GOLD_D) for i in range(4)]
    for s in (-1, 1):
        for i in range(3): plate(B, [(-.13 + i * .01, .05), (.13 - i * .01, .05), (.14 - i * .01, -.05), (-.14 + i * .01, -.05)], -.018, .018, WOOD if i % 2 else CLOTH, T(s * (.27 + i * .045), 0, .83 - i * .07, rz=90, rx=-34 * s), GOLD_D)
    R, L = r_hand("HandR", -.46, -.22, .56, GOLD_D, (-.27, 0, .78), INDIGO_D), r_hand("HandL", .3, -.32, .44, GOLD_D, (.27, 0, .78), INDIGO_D); M = T(-.46, -.22, .56, rx=20, ry=-14)
    loft(R, [(-.55, .055, .055, 0, 0), (.62, .055, .055, 0, 0)], WOOD_D, 6, M); loft(R, [(.58, .12, .1, 0, 0), (.66, .1, .09, 0, 0)], GOLD, 6, M); loft(R, [(.48, .14, .14, 0, 0), (.58, .05, .05, 0, 0)], RED, 6, M)
    plate(R, [(-.05, .66), (.05, .66), (.1, .86), (.22, 1.14), (.02, 1.04), (-.09, .82)], -.03, .03, STEEL, M, STEEL_D)
    F = T(.12, .27, .5); bamboo(B, (0, 0, 0), (0, 0, 1.5), .05, F, 6); loft(B, [(1.5, .08, .08, 0, 0), (1.64, .01, .01, 0, 0)], GOLD, 5, F)                                      # white cloth with a yantra
    W = F @ T(0, .0, 0, rz=62); plate(B, [(.03, .96), (.3, .99), (.62, .93), (.54, 1.06), (.7, 1.17), (.54, 1.28), (.64, 1.42), (.3, 1.46), (.03, 1.45)], -.012, .012, YANT, W, GOLD_D); [yant(B, W @ T(.3, y, 1.21), .85, RED) for y in (-.02, .02)]
    return r_mounted([B, H, R, L], True)


# ---------------------------------------------------------------- the village cannon
def v_cannon():
    F, A = Part("Frame", (0, 0, .3)), Part("Arm", (0, .1, .62))
    for s in (-1, 1):
        W = T(s * .42, -.06, .36, ry=90); N = 10
        for i in range(N):
            a, b = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N; p, q = (math.cos(a) * .33, math.sin(a) * .33, 0), (math.cos(b) * .33, math.sin(b) * .33, 0); seg(F, p, q, .085, .085, WOOD if i % 2 else WOOD_D, 4, W); seg(F, (0, 0, 0), p, .045, .04, WOOD, 4, W)
        loft(F, [(-.08, .14, .14, 0, 0), (.08, .14, .14, 0, 0)], IRON_D, 8, W)
        loft(F, [(.34, .11, .8, s * .24, .12), (.5, .1, .62, s * .24, .02)], WOOD); chain(F, [(s * .22, .42, .38), (s * .13, .78, .12), (s * .12, .92, .1)], [.12, .11, .1], WOOD, 4)
    seg(F, (-.5, -.06, .36), (.5, -.06, .36), .08, .08, IRON_D, 6)
    for y, z in ((.3, .4), (-.2, .44), (.8, .13)): box(F, (0, y, z), (.5 if y < .7 else .34, .09, .08), WOOD_D)
    M = T(0, .1, .66, rx=-12); rings = [(-.42, .2, .2, 0, 0), (-.36, .34, .34, 0, 0), (-.2, .37, .37, 0, 0), (.1, .33, .33, 0, 0), (.55, .27, .27, 0, 0), (.74, .26, .26, 0, 0)]
    loft(A, rings, [BRONZE_D, BRONZE, BRONZE, BRONZE, shade(BRONZE, 1.1)], 9, M @ ALONG)
    for a, w in ((-.24, .41), (.08, .37), (.42, .315)): loft(A, [(a, w, w, 0, 0), (a + .055, w, w, 0, 0)], shade(BRONZE, 1.25), 9, M @ ALONG)
    loft(A, [(.72, .3, .3, 0, 0), (.8, .38, .38, 0, 0), (.86, .34, .34, 0, 0)], shade(BRONZE, 1.2), 9, M @ ALONG, (None, BLACK)); loft(A, [(.855, .22, .22, 0, 0), (.865, .22, .22, 0, 0)], BLACK, 9, M @ ALONG)
    loft(A, [(-.5, .13, .13, 0, 0), (-.42, .08, .08, 0, 0)], BRONZE_D, 7, M @ ALONG); seg(A, (-.32, 0, 0), (.32, 0, 0), .09, .09, BRONZE_D, 7, M)
    chain(A, [(.04, -.5, .15), (.1, -.36, .125), (.03, -.24, .165), (.11, -.12, .14), (.05, .02, .175)], [.012, .028, .03, .026, .01], EMB, 4, M)                                                 # the crack that ended the story
    for z in (.2, .3): loft(A, [(z, .385, .385, 0, 0), (z + .04, .385, .385, 0, 0)], BAMB_D, 9, M @ ALONG)                                                                                      # rope binding it together
    for x, y in ((-.16, .52), (.02, .56), (-.07, .46)): loft(F, [(.0, .08, .08, x, y), (.07, .15, .15, x, y), (.14, .08, .08, x, y)], IRON, 7)
    return [F, A]


# ---------------------------------------------------------------- khwai thanu: the charm buffalo of bamboo and clay
def v_giant():
    B, H = Part("Body", (0, .1, .9)), Part("Head", (0, -.78, 1.36)); K = hexc("8A5A34"); KD = hexc("5E3A20")
    loft(B, [(-.86, .7, .74, 0, 1.24), (-.6, 1.06, 1.06, 0, 1.22), (-.1, 1.16, 1.1, 0, 1.16), (.44, 1.04, 1.02, 0, 1.16), (.78, .66, .74, 0, 1.2)], KD, 8, ALONG @ T(0, 0, 0))
    ring = ((-.86, .7, .74, 1.24), (-.6, 1.06, 1.06, 1.22), (-.1, 1.16, 1.1, 1.16), (.44, 1.04, 1.02, 1.16), (.78, .66, .74, 1.2))
    R_ = rnd(8)
    for i in range(15):                              # woven slats wrap the clay body
        y = .8 - i * .112; k = max(j for j in range(4) if ring[j][0] <= -y); a, b = ring[k], ring[k + 1]; f = (-y - a[0]) / (b[0] - a[0]); w, h, z = [p + (q - p) * f for p, q in zip(a[1:], b[1:])]
        loft(B, [(-y - .045, w * 1.045, h * 1.045, 0, z), (-y + .045, w * 1.045, h * 1.045, 0, z)], shade(BAMB, R_.uniform(.8, 1.05)) if i % 2 else shade(BAMB_D, R_.uniform(.95, 1.15)), 8, ALONG)
    for x, z in ((-.5, 1.42), (-.3, 1.68), (0, 1.77), (.3, 1.68), (.5, 1.42), (-.6, 1.12), (.6, 1.12)): bamboo(B, (x, -.74, z), (x * .98, .62, z - .02), .085, None, 7, shade(BAMB, R_.uniform(.92, 1.08)))
    for y in (-.5, .1, .56): seg_ = [(-.62, y, 1.1), (-.54, y, 1.44), (-.32, y, 1.73), (0, y, 1.83), (.32, y, 1.73), (.54, y, 1.44), (.62, y, 1.1)]; chain(B, seg_, [.05] * 7, RED, 5)       # sacred thread
    loft(B, [(1.7, .52, .7, 0, -.44), (1.92, .3, .4, 0, -.42), (2.02, .1, .16, 0, -.4)], [K, BAMB_D], 6)
    for s in (-1, 1): F = T(s * .625, -.16, 1.36, rz=s * 90); plate(B, [(0, -.27), (.24, 0), (0, .27), (-.24, 0)], -.02, .02, KD, F); yant(B, F @ T(0, -.035, 0), 1.35)
    chain(B, [(0, .8, 1.36), (0, 1.02, 1.12), (0, 1.0, .72)], [.13, .09, .06], BAMB_D, 6); flame(B, 0, 1.0, .5, .17, .3, EMB, EMB_L, 180)
    # head
    loft(H, [(.66, .74, .74, 0, 1.42), (.9, .8, .78, 0, 1.44), (1.14, .66, .62, 0, 1.34), (1.42, .5, .44, 0, 1.18), (1.52, .5, .4, 0, 1.15)], [K, K, BAMB_D, BAMB], 8, ALONG); loft(H, [(1.5, .52, .36, 0, 1.15), (1.6, .42, .28, 0, 1.15)], KD, 8, ALONG)
    for y, w, h, z in ((-.78, .8, .8, 1.43), (-.96, .8, .78, 1.42), (-1.12, .7, .66, 1.36), (-1.28, .61, .56, 1.26)): loft(H, [(-y - .035, w, h, 0, z), (-y + .035, w, h, 0, z)], BAMB if y != -.96 else shade(BAMB, .85), 8, ALONG)
    for s in (-1, 1):
        box(H, (s * .11, -1.6, 1.2), (.09, .03, .08), EMB)
        E = T(s * .29, -1.17, 1.5, rz=s * 32); plate(H, mirror_pts([(-.15, -.02), (-.02, -.08), (.13, .0), (.08, .08), (-.11, .06)], s), -.05, .03, BLACK, E); plate(H, mirror_pts([(-.1, -.01), (0, -.05), (.09, .01), (.05, .05), (-.07, .035)], s), -.07, 0, EMB, E); box(H, (0, -.075, 0), (.06, .015, .04), EMB_L, E); chain(H, [(s * .06, -1.24, 1.55), (s * .24, -1.2, 1.63), (s * .4, -1.02, 1.6)], [.07, .09, .05], KD, 4)
        chain(H, [(s * .28, -.92, 1.72), (s * .62, -.88, 1.78), (s * .96, -.74, 1.92), (s * 1.08, -.56, 2.18), (s * .94, -.42, 2.46)], [.27, .25, .2, .13, .015], BAMB_L, 7)
        for i, (a, b) in enumerate((((.4, -.905, 1.74), (.46, -.9, 1.752)), ((.7, -.848, 1.813), (.76, -.823, 1.838)), ((.98, -.71, 1.963), (1.0, -.68, 2.006)))): seg(H, (s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), .28 - i * .045, .275 - i * .045, RED, 7)
        plate(H, mirror_pts([(.36, 1.6), (.58, 1.62), (.76, 1.46), (.6, 1.4), (.4, 1.46)], s), -.9, -.83, BAMB_D, None, KD)
    F = T(0, -1.3, 1.63, rx=-52); plate(H, [(0, -.26), (.19, 0), (0, .26), (-.19, 0)], -.03, .03, KD, F); yant(H, F @ T(0, -.045, 0), 1.1)
    legs = []
    for nm, sx, y in (("LegFL", 1, -.46), ("LegFR", -1, -.46), ("LegBL", 1, .48), ("LegBR", -1, .48)):
        P = Part(nm, (sx * .36, y, .92)); x = sx * .36; loft(P, [(0, .32, .36, x, y - .02), (.14, .32, .36, x, y - .02), (.2, .27, .3, x, y), (.6, .3, .34, x, y), (1.0, .42, .46, x, y)], [KD, KD, K, K], 7)
        for a in range(6): q = 2 * math.pi * (a + .5) / 6; bamboo(P, (x + math.cos(q) * .15, y + math.sin(q) * .165, .2), (x + math.cos(q) * .2, y + math.sin(q) * .22, .92), .075, None, 4, shade(BAMB, .85 + (a % 3) * .1))
        for z in (.26, .66): loft(P, [(z, .4 + z * .1, .44 + z * .1, x, y), (z + .06, .4 + z * .1, .44 + z * .1, x, y)], RED, 7)
        legs.append(P)
    return [B, H] + legs


RACHAN = dict(warrior=v_warrior, archer=v_archer, rider=v_rider, defender=v_defender, swordsman=v_swordsman, catapult=v_cannon, knight=v_knight, giant=v_giant)


# ================================================================ the stockade village
THATCH, THATCH_D = hexc("C9A45C"), hexc("9C7838")
PLANK, PLANK_D = hexc("9A6B40"), hexc("6A4526")
LATER = hexc("B5593A")


def thatch(P, M, L, W, H, rows=4):
    """steep nipa-palm roof: shaggy courses, crossed poles at the ridge"""
    tileroof(P, M, L, W, H, THATCH, THATCH_D, 1.0, rows, 5, .055, gable=BAMB_D, tb=.04); R_ = rnd(int(L * 100 + H * 37))
    for s in (-1, 1):
        for i in range(int(L / .07)): y = -L / 2 + L * (i + .5) / int(L / .07); plate(P, [(-.03, .02), (.03, .02), (.02, -R_.uniform(.035, .075)), (-.02, -.04)], -.012, .012, shade(THATCH, R_.uniform(.75, 1.05)), M @ T(s * W / 2, y, .01, rz=90 * s))
    for y in (-L / 2 + .06, 0, L / 2 - .06):
        for s in (-1, 1): seg(P, (s * -.03, y, H - .03), (s * .07, y, H + .12), .025, .02, BAMB_D, 4, M)
    seg(P, (0, -L / 2 - .02, H + .055), (0, L / 2 + .02, H + .055), .04, .04, BAMB, 5, M)


def stilts(P, M, w, d, h):
    for a in (-1, 0, 1):
        for b in (-1, 1): loft(P, [(0, .055, .055, a * w * .42, b * d * .42), (h, .045, .045, a * w * .42, b * d * .42)], PLANK_D, 5, M)


def weave(P, F, w, h):
    """bamboo mat wall panel"""
    box(P, (0, -.008, h / 2), (w, .016, h), BAMB_D, F); n, m = max(2, int(w / .055)), max(2, int(h / .05))
    for i in range(n):
        for j in range(m):
            if (i + j) % 2: box(P, (-w / 2 + w * (i + .5) / n, -.018, h * (j + .5) / m), (w / n * .96, .014, h / m * .8), BAMB, F)


def stair(P, M, y, h, n=4, w=.17):
    for i in range(n): box(P, (0, y - .045 * (i + 1), h * (1 - (i + 1) / (n + 1))), (w, .035, .02), PLANK, M)
    for s in (-1, 1): seg(P, (s * w / 2, y, h), (s * w / 2, y - .045 * (n + 1), .0), .028, .028, PLANK_D, 4, M)


def pot(P, x, y, s=1.0): loft(P, [(0, .07 * s, .07 * s, x, y), (.06 * s, .13 * s, .13 * s, x, y), (.12 * s, .09 * s, .09 * s, x, y), (.15 * s, .11 * s, .11 * s, x, y)], LATER, 8, caps=(None, BLACK))


def haystack(P, x, y, s=1.0): seg(P, (x, y, 0), (x, y, .52 * s), .03, .025, PLANK_D, 4); loft(P, [(0, .26 * s, .26 * s, x, y), (.14 * s, .32 * s, .32 * s, x, y), (.32 * s, .2 * s, .2 * s, x, y), (.46 * s, .03, .03, x, y)], [STRAW_D, STRAW, STRAW], 9)


def flagpole(P, x, y, h, c=None, rz=40):
    bamboo(P, (x, y, 0), (x, y, h), .03, None, 5); plate(P, [(.015, h - .24), (.24, h - .2), (.18, h - .13), (.26, h - .05), (.015, h - .02)], -.007, .007, c or YANT, T(x, y, 0, rz=rz), GOLD_D); box(P, (.1, -.009, h - .13), (.05, .006, .05), RED, T(x, y, 0, rz=rz) @ T(0, 0, 0))


def b1(P):       # farmhouse on stilts, mat walls, open porch, pots under the floor
    M = T(0, .04, 0); stilts(P, M, .56, .6, .24); box(P, (0, -.02, .25), (.64, .74, .035), PLANK, M)
    for k, L in (("f", .46), ("b", .46), ("r", .46), ("l", .46)): weave(P, side(M @ T(0, .08, 0), k, .46, .46, .265), L, .24)
    door(P, side(M @ T(0, .08, 0), "f", .46, .46, .265), .12, .19, PLANK_D, PLANK); window(P, side(M @ T(0, .08, 0), "r", .46, .46, .4), .11, .09, PLANK_D, LIT)
    thatch(P, M @ T(0, .03, .5), .82, .74, .44); stair(P, M, -.38, .25)
    for x in (-.28, .28): bamboo(P, (x, -.36, .27), (x, -.36, .5), .03, M, 3)
    pot(P, -.12, -.02, .8); pot(P, .06, .06, .65); haystack(P, .42, -.34, .55)


def b2(P):       # rice barn and an open threshing shed under one yard
    M = T(-.2, .1, 0); stilts(P, M, .38, .42, .2); box(P, (0, 0, .21), (.44, .48, .03), PLANK, M)
    loft(P, [(.22, .32, .36, 0, 0), (.46, .42, .46, 0, 0)], PLANK, M=M); [box(P, (0, -.185 - (i * .012), .26 + i * .055), (.36 + i * .02, .02, .012), PLANK_D, M) for i in range(4)]; box(P, (0, -.212, .38), (.1, .02, .1), PLANK_D, M)
    thatch(P, M @ T(0, 0, .46), .62, .6, .36, 3)
    N = T(.32, .06, 0, rz=90); [bamboo(P, (a * .2, b * .15, 0), (a * .2, b * .15, .34), .035, N, 4) for a in (-1, 1) for b in (-1, 1)]; thatch(P, N @ T(0, 0, .33), .56, .46, .22, 3)
    loft(P, [(0, .1, .1, .3, .02), (.1, .16, .16, .3, .02)], PLANK, 7, caps=(None, STRAW)); seg(P, (.3, .02, .08), (.36, -.06, .3), .03, .03, PLANK_D, 5)
    haystack(P, -.02, -.32, .8); pot(P, .32, -.3, .8); pot(P, .2, -.36, .6)


def b3(P):       # village forge: where the pots and ploughs went into the cannon
    [loft(P, [(0, .05, .05, a * .26, b * .22), (.36, .045, .045, a * .26, b * .22)], PLANK_D, 5) for a in (-1, 1) for b in (-1, 1)]; thatch(P, T(0, 0, .35), .66, .74, .34)
    loft(P, [(0, .3, .26, -.06, .1), (.16, .26, .22, -.06, .1), (.24, .14, .12, -.06, .12)], hexc("8C5A40"), 7); box(P, (-.06, -.03, .08), (.12, .03, .09), EMB); flame(P, -.06, .1, .22, .11, .2, EMB, EMB_L)
    loft(P, [(0, .1, .1, .14, -.1), (.09, .12, .12, .14, -.1)], PLANK, 7); loft(P, [(.09, .08, .06, .14, -.1), (.14, .16, .08, .14, -.1)], IRON)
    seg(P, (-.36, -.26, .07), (-.06, -.34, .1), .1, .075, BRONZE, 8); box(P, (-.22, -.3, .02), (.2, .16, .04), PLANK_D)
    for i in range(3): dab_ = T(.3, -.2 + i * .05, .02, rx=-14); plate(P, [(-.014, 0), (.014, 0), (.03, .28), (-.008, .24)], -.006, .006, STEEL, dab_)


def b4(P):       # watchtower of lashed trunks with a gong and a thatched cap
    for a in (-1, 1):
        for b in (-1, 1): bamboo(P, (a * .25, b * .25, 0), (a * .15, b * .15, .86), .06, None, 6, PLANK)
    for z, w in ((.24, .46), (.54, .38)):
        for a in range(4): seg(P, (-w / 2, -w / 2, z), (w / 2, -w / 2, z), .032, .032, BAMB, 5, T(rz=a * 90)); seg(P, (-w / 2, -w / 2, z), (w / 2 * .86, -w / 2 * .86, z + .28), .024, .024, BAMB_D, 4, T(rz=a * 90))
    box(P, (0, 0, .84), (.5, .5, .035), PLANK)
    for a in range(4): weave(P, side(T(rz=a * 90), "f", .46, .46, .855), .46, .11); bamboo(P, (.21, .21, .85), (.21, .21, 1.16), .035, T(rz=a * 90), 3)
    thatch(P, T(0, 0, 1.14), .66, .66, .34, 3); loft(P, [(-.012, .15, .15, 0, 0), (.012, .15, .15, 0, 0)], GOLD, 10, T(0, -.24, 1.06, rx=90)); loft(P, [(.012, .05, .05, 0, 0), (.03, .04, .04, 0, 0)], GOLD_D, 8, T(0, -.24, 1.06, rx=90)); flagpole(P, .2, .2, 1.72, RED)
    for i in range(9): box(P, (0, -.3 + i * .012, .08 + i * .09), (.13, .03, .018), BAMB)


def b_hall(P):   # headman's hall: three gables on a common platform
    M = T(0, .06, 0); stilts(P, M, .86, .74, .24); box(P, (0, 0, .25), (.96, .86, .04), PLANK, M)
    for x, k in ((-.24, 1), (.24, 1)):
        N = M @ T(x, .1, .0); [weave(P, side(N, q, .4, .52, .27), .4 if q in "fb" else .52, .25) for q in "fbrl"]; thatch(P, N @ T(0, 0, .51), .8, .56, .48); window(P, side(N, "f", .4, .52, .4), .12, .1, PLANK_D, LIT)
    window(P, side(M @ T(.24, .1, 0), "r", .4, .52, .4), .14, .1, PLANK_D, LIT)
    for s in (-1, 1): bamboo(P, (s * .42, -.4, .27), (s * .42, -.4, .52), .034, M, 3)
    for x0, x1 in ((-.42, -.12), (.12, .42)): [seg(P, (x0, -.4, z), (x1, -.4, z), .022, .022, BAMB, 4, M) for z in (.36, .43)]
    stair(P, M, -.43, .25, 4, .2); flagpole(P, .0, .5, 1.36); pot(P, -.3, -.46); pot(P, .32, -.48, .8); loft(P, [(.27, .16, .16, 0, -.2), (.33, .2, .2, 0, -.2), (.42, .2, .2, 0, -.2), (.46, .15, .15, 0, -.2)], [RED_D, RED, RED_D], 9, M, (None, YANT))


def b_castle(P): # the ordination hall of Wat Pho Kao Ton behind its sacred bo trees: brick base, white walls, old tiled roofs
    BR, BRD = hexc("B0654A"), hexc("8A4A36")
    for i, w in enumerate((1.12, .98)): box(P, (0, .02, .04 + i * .08), (w, w * 1.04, .08), (BRD, BR)[i])
    M = T(0, .06, .16); box(P, (0, 0, .2), (.52, .76, .4), PLASTER, M); box(P, (0, 0, .02), (.56, .8, .05), BR, M)
    for s in (-1, 1):
        for y in (-.24, 0, .24): plate(P, [(-.045, 0), (.045, 0), (.045, .14), (0, .2), (-.045, .14)], -.02, .01, PLANK_D, side(M, "r" if s > 0 else "l", .52, .76, .12, y * s)); plate(P, [(-.028, .01), (.028, .01), (.028, .13), (0, .17), (-.028, .13)], -.026, .0, LIT, side(M, "r" if s > 0 else "l", .52, .76, .12, y * s))
        for y in (-.36, -.12, .12, .36): box(P, (s * .275, y, .2), (.05, .06, .4), shade(PLASTER, .92), M)
        for y in (-.5, ): loft(P, [(0, .08, .08, s * .22, y), (.4, .065, .065, s * .22, y), (.44, .1, .1, s * .22, y)], PLASTER, 6, M)
    door(P, side(M, "f", .52, .76), .16, .28, RED, GOLD)
    tileroof(P, M @ T(0, -.04, .4), 1.12, .84, .3, LATER, GOLD_D, 1.4, 3, 6, gable=PLASTER, finial="thai"); tileroof(P, M @ T(0, 0, .56), .84, .58, .42, LATER, GOLD, 1.5, 4, 5, gable=RED, finial="thai", rowcols=[hexc("4F7A4A"), LATER, LATER, LATER])
    plate(P, [(0, .02), (.12, .1), (0, .3), (-.12, .1)], -.455, -.4, GOLD, M @ T(0, .04, .58), GOLD_D)
    for i in range(2): box(P, (0, -.56 - i * .05, .11 - i * .05), (.24, .06, .05), BR)
    for x, y, s in ((-.52, .5, 1.0), (.54, .5, .9)):                                    # bo trees wrapped in cloth
        chain(P, [(x, y, 0), (x + .03, y, .28 * s), (x - .02, y, .56 * s)], [.15, .1, .07], PLANK_D, 6); loft(P, [(.14, .15, .15, x + .015, y), (.24, .14, .14, x + .02, y)], hexc("E8912E"), 6)
        for dx, dy, z, w in ((0, 0, .72, .42), (.15, -.06, .6, .28), (-.15, .05, .62, .3)): loft(P, [((z - .16) * s, w * .6, w * .6, x + dx, y + dy), (z * s, w, w, x + dx, y + dy), ((z + .16) * s, w * .5, w * .5, x + dx, y + dy)], hexc("6E9A45") if dx else hexc("82AD50"), 7)
    for s in (-1, 1): flagpole(P, s * .46, -.52, .74, YANT if s > 0 else RED, 30)
    seg(P, (.36, -.5, .24), (.36, -.76, .3), .12, .09, BRONZE, 8); box(P, (.36, -.56, .18), (.17, .24, .05), PLANK_D)


def b_tower(P): b4(P)


def b_garden(P):
    c = hexc("C2A272"); paving(P, [(.95, -.95), (.35, -.35), (-.1, .1)], c, 3); paving(P, [(.35, -.35), (.5, .3)], c, 4); paving(P, [(.35, -.35), (-.4, -.45)], c, 5)
    for x, y, s in ((-1.0, -.98, 1.0), (1.0, 1.0, 1.1), (-1.0, 1.0, .9)):          # sugar palms
        chain(P, [(x, y, 0), (x + .02, y, .32 * s), (x + .03, y, .62 * s)], [.09, .065, .06], PLANK_D, 6)
        for a in range(0, 360, 45): plate(P, [(0, 0), (.07, .07), (.19, .06), (.22, -.03), (.09, -.03)], -.03, .03, hexc("7C9E3E") if a % 90 else hexc("5F8334"), T(x + .03, y, .62 * s, rz=a, ry=-18))
    haystack(P, -.12, -.9, .75); pot(P, .1, -.95); pot(P, .2, -.88, .8); haystack(P, .9, .1, .5)
    for i in range(5): x = .55 + i * .1; [seg(P, (x, .62 - x * .0 + q * .05, 0), (x, .62 - q * .05, .17), .022, .012, BAMB, 4) for q in (-1, 1)]          # crossed stakes


# ---------------------------------------------------------------- dry-season paddies of the central plain
def rachan_env(new, beast, mountain):
    P = new("forest_rachan")
    for i, (x, y, s) in enumerate(scatter(8, 41, .8, .46)):
        if i % 3 == 0:                          # bamboo clump
            for k in range(6): a = k * 1.05; ex, ey = x + math.cos(a) * .2, y + math.sin(a) * .2; bamboo(P, (x + math.cos(a) * .05, y + math.sin(a) * .05, 0), (ex, ey, .66 * s), .035, None, 5, hexc("A9B356")); [plate(P, [(0, 0), (.07, .03), (.17, -.02), (.07, -.02)], -.02, .02, hexc("7FA03C") if q % 2 else hexc("95B34C"), T(ex, ey, (.46 + q * .07) * s, rz=q * 130 + k * 40)) for q in range(3)]
        elif i % 3 == 1:                        # sugar palm
            chain(P, [(x, y, 0), (x + .03, y, .4 * s), (x + .03, y, .74 * s)], [.1, .07, .065], PLANK_D, 6)
            for a in range(0, 360, 45): plate(P, [(0, 0), (.08, .08), (.22, .07), (.25, -.03), (.1, -.03)], -.035, .035, hexc("7C9E3E") if a % 90 else hexc("5F8334"), T(x + .03, y, .74 * s, rz=a, ry=-16))
        else:
            chain(P, [(x, y, 0), (x + .03, y, .26 * s)], [.11, .08], PLANK_D, 5); loft(P, [(.2 * s, .28 * s, .28 * s, x, y), (.36 * s, .46 * s, .46 * s, x, y), (.56 * s, .32 * s, .32 * s, x, y), (.66 * s, .06, .06, x, y)], hexc("8AA446") if i % 2 else hexc("A0B252"), 7)
    mountain("mountain_rachan", hexc("A08B72"), hexc("7F6B55"), hexc("B9B45C"), 7, .94)
    P = new("fruit_rachan")                         # jackfruit and coconuts
    for i, (x, y, s) in enumerate(scatter(3, 14, .5, .58)):
        loft(P, [(0, .16, .16, x, y), (.12, .3, .27, x, y), (.28, .24, .22, x, y), (.37, .08, .08, x, y)], [hexc("A8A83E"), hexc("BDBB4A"), hexc("A8A83E")], 8); R_ = rnd(i + 2)
        for _ in range(12): a, z = R_.uniform(0, 6.28), R_.uniform(.06, .28); box(P, (x + math.cos(a) * .135, y + math.sin(a) * .125, z), (.04, .04, .04), hexc("8C8C30"))
        plate(P, [(0, 0), (.13, .07), (.22, .01), (.11, -.02)], -.03, .03, hexc("5F8334"), T(x, y, .36, rz=30 + i * 90))

    def horns(Q, s, y, z, h, M): chain(Q, [(s * .07, y + .02, z + h * .34), (s * .22, y + .05, z + h * .42), (s * .3, y + .1, z + h * .8)], [.07, .06, .012], HORNC, 5, M)
    beast("animal_rachan", hexc("9A6A44"), hexc("6E4629"), .38, .36, .58, .27, horns, .27)          # young wild ox
