# The undead tribe (phidip): eight different ghosts, a crawling ghoul, and a gothic necropolis.
# Runs inside build_assets.py's namespace (see the exec there), so it shares its helpers and per-tribe palette.
BONE, BONE_D = hexc("EDE4CC"), hexc("BDAF90")
ROT, ROT_D = hexc("93AE7C"), hexc("6B8558")
IRON, IRON_D = hexc("5A6672"), hexc("343D47")
BLOOD, BLOOD_D = hexc("A62F38"), hexc("701E28")
GF, GF_L, GF_D = hexc("63DD9C"), hexc("D2FFE0"), hexc("2FA875")
VOID, PALE = hexc("14171C"), hexc("CBD8C9")
ASH, ASH_D, ASH_L = hexc("A9A693"), hexc("807E70"), hexc("CBC7B3")
SLATE, SLATE_D = hexc("3D4A56"), hexc("28323B")
I4 = Matrix()


def skull(P, M=I4, glow=None, jaw=0):
    """blocky skull, chin at z=0, about .56 tall, facing -Y"""
    glow = glow or GF
    loft(P, [(-jaw, .27, .25, 0, -.06), (.07 - jaw, .32, .3, 0, -.05)], BONE_D, M=M)
    loft(P, [(.05 - jaw, .26, .24, 0, -.04), (.13, .28, .26, 0, -.03)], VOID, M=M)
    loft(P, [(.1, .35, .33, 0, -.04), (.21, .44, .41, 0, -.015)], BONE, M=M)
    loft(P, [(.19, .5, .45, 0, 0), (.29, .55, .5, 0, 0), (.46, .53, .5, 0, 0), (.56, .36, .35, 0, .01)], BONE, M=M)
    for s in (-1, 1):
        plate(P, mirror_pts([(.035, .245), (.17, .21), (.225, .29), (.205, .385), (.05, .355)], s), -.275, -.2, VOID, M)
        box(P, (s * .12, -.275, .295), (.075, .02, .07), glow, M); box(P, (s * .12, -.288, .3), (.035, .012, .035), WHITE, M)
        plate(P, mirror_pts([(.025, .345), (.23, .395), (.24, .445), (.03, .405)], s), -.3, -.2, BONE_D, M)
        for x in (.045, .125): box(P, (s * x, -.21, .115), (.058, .035, .065), WHITE, M)
        for x in (.04, .11): box(P, (s * x, -.21, .06 - jaw), (.05, .03, .045), WHITE, M)
    plate(P, [(-.04, .17), (.04, .17), (0, .25)], -.262, -.2, VOID, M)
    plate(P, [(.1, .56), (.13, .5), (.1, .47), (.14, .43), (.155, .47), (.135, .5), (.16, .54)], -.262, -.2, BONE_D, M)


def rag(P, M, w, h, col, n=3, seed=0, th=.02, edge=None):
    """torn cloth hanging from z=0"""
    R = rnd(seed + 7); b = []
    for i in range(2 * n + 1):
        x = w / 2 - w * i / (2 * n); b.append((x * 1.08, -h * (R.uniform(.92, 1.08) if i % 2 else R.uniform(.6, .76))))
    plate(P, [(-w / 2, 0), (w / 2, 0)] + b, -th, th, col, M, edge or shade(col, .75))


def rags(P, z, w, d, h, col, col2=None, seed=0, lean=8):
    for i, (k, L) in enumerate((("f", w), ("b", w), ("r", d), ("l", d))):
        rag(P, side(I4, k, w, d, z) @ T(rx=-lean), L * 1.04, h, col if i % 2 == 0 else (col2 or col), 3, seed + i)


def ribs(P, z0=.44, z1=.84, w=.42, d=.3, core=None):
    loft(P, [(z0, w * .62, d * .6, 0, 0), (z1, w * .7, d * .62, 0, 0)], core or VOID)
    n = 4
    for i in range(n):
        z = z0 + (z1 - z0) * (i + .2) / n; q = 1 - .1 * (n - 1 - i)
        loft(P, [(z, w * q, d * q, 0, 0), (z + (z1 - z0) / n * .48, w * q * 1.02, d * q * 1.02, 0, 0)], BONE)
    box(P, (0, -d * .52, (z0 + z1) / 2 + .03), (.06, .04, z1 - z0 - .04), BONE_D)
    loft(P, [(z1 - .02, w * 1.12, d * .7, 0, 0), (z1 + .04, w * 1.0, d * .6, 0, 0)], BONE)


def claw(n, x, y, z, col=None, cuff=None, s=.15, arm=None, acol=None):
    """hand with three finger blocks; arm = shoulder point the sleeve starts from"""
    P = Part(n, arm or (x, y, z)); c = col or BONE
    if arm: seg(P, arm, (x, y + .07, z), .17, .19, acol or TEAM, 4)
    box(P, (x, y, z), (s, s * .9, s * .8), c)
    for q in (-1, 0, 1): box(P, (x + q * s * .34, y - s * .62, z - s * .1), (s * .24, s * .5, s * .3), shade(c, .93))
    if cuff: loft(P, [(z + s * .4, s * 1.18, s * 1.1, x, y), (z + s * .72, s * 1.18, s * 1.1, x, y)], cuff)
    return P


def bfoot(n, x, col=None, top=None, y=-.03):
    P = Part(n, (x, 0, .1)); c = col or BONE
    loft(P, [(0, .2, .29, x, y), (.07, .2, .28, x, y), (.13, .13, .15, x, y + .05), (.26, .11, .12, x, y + .04)], [c, c, top or c])
    for q in (-1, 0, 1): box(P, (x + q * .064, y - .15, .03), (.045, .06, .055), shade(c, .9))
    return P


def ember(P, x, y, z, w, h, rx=0, ry=0):
    flame(P, x, y, z, w, h, GF, GF, rx, ry); flame(P, x, y - w * .28, z + h * .02, w * .62, h * .62, GF_L, GF_L, rx, ry)


# ---------------------------------------------------------------- foot soldiers
def u_zombie():
    B, H = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ))
    for s in (-1, 1): box(B, (s * .13, 0, .3), (.21, .28, .26), hexc("5B4A3E"))
    loft(B, [(.36, .5, .38, 0, 0), (.62, .44, .34, 0, 0), (.86, .36, .29, 0, 0)], TEAM)
    rags(B, .42, .52, .4, .2, TEAM, TEAM_D, 3)
    plate(B, [(-.1, .86), (.12, .86), (.16, .56), (.04, .47), (-.04, .6)], -.225, -.13, ROT, None, ROT_D)     # torn shirt
    for z in (.56, .64, .72): box(B, (.055, -.232, z), (.13, .03, .032), BONE)
    loft(B, [(.4, .54, .42, 0, 0), (.455, .54, .42, 0, 0)], hexc("8A6B42")); box(B, (.17, -.22, .43), (.09, .05, .12), hexc("8A6B42"))
    seg(B, (.1, .1, .7), (.24, .46, .86), .025, .025, WOOD, 4)                                               # an old arrow
    for r in (0, 90): plate(B, [(-.05, 0), (.05, 0), (.05, .12), (-.05, .12)], -.006, .006, BLOOD, Matrix.Translation((.215, .4, .835)) @ Vector((.14, .36, .16)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ T(rz=r))
    loft(H, [(HZ - .02, .4, .4, 0, -.02), (HZ + .12, .5, .47, 0, 0), (HZ + .44, .52, .49, 0, 0), (HZ + .5, .4, .38, 0, .01)], ROT)
    for s in (-1, 1): box(H, (s * .275, .02, HZ + .22), (.06, .1, .13), ROT_D)
    # one big yellow eye, one sunken
    box(H, (-.13, -.25, HZ + .27), (.21, .03, .21), ROT_D); box(H, (-.13, -.262, HZ + .27), (.16, .03, .165), hexc("FBF2B4")); box(H, (-.12, -.28, HZ + .26), (.055, .02, .065), VOID)
    box(H, (.13, -.25, HZ + .25), (.16, .03, .13), VOID); box(H, (.125, -.268, HZ + .25), (.055, .02, .05), hexc("FBF2B4"))
    plate(H, [(.04, HZ + .35), (.22, HZ + .31), (.22, HZ + .35), (.04, HZ + .39)], -.275, -.22, ROT_D)
    plate(H, [(-.17, HZ + .04), (.15, HZ + .01), (.19, HZ + .1), (.05, HZ + .135), (-.14, HZ + .12)], -.262, -.2, VOID)
    for x, z in ((-.1, .1), (0, .105), (.11, .09)): box(H, (x, -.268, HZ + z), (.05, .02, .045), BONE)
    box(H, (.05, -.268, HZ + .04), (.05, .02, .045), BONE)
    box(H, (.15, -.24, HZ + .43), (.012, .03, .15), VOID, T(0, 0, 0))                                        # stitched scalp
    for z in (.38, .43, .48): box(H, (.15, -.246, HZ + z), (.07, .025, .014), VOID)
    for x, y, h, a in ((-.17, .02, .17, -24), (-.06, -.06, .2, -8), (.03, .08, .22, 6), (-.12, .14, .16, -14), (.13, .12, .13, 20)):
        flame(H, x, y, HZ + .46, .15, h, HAIR, HAIR, 0, a)
    return [B, H, claw("HandL", .27, -.54, .74, ROT, None, .15, (.23, -.06, .74), TEAM), claw("HandR", -.27, -.48, .6, ROT, None, .15, (-.23, -.06, .7), TEAM),
            bfoot("FootL", .15, ROT), bfoot("FootR", -.15, hexc("5B4A3E"))]


def hood(P, col, z=HZ, k=1.0, tip=.2):
    loft(P, [(z - .06, .56 * k, .5 * k, 0, .09), (z + .3, .66 * k, .56 * k, 0, .1), (z + .56, .5 * k, .46 * k, 0, .1), (z + .72, .14, .16, 0, .16), (z + .74 + tip * .4, .03, .03, 0, .2 + tip)], [col, col, shade(col, .92), shade(col, .85)])
    pts = [(-.24 * k, -.2, z - .05), (-.315 * k, -.225, z + .3), (-.2 * k, -.26, z + .55), (0, -.29, z + .66), (.2 * k, -.26, z + .55), (.315 * k, -.225, z + .3), (.24 * k, -.2, z - .05)]
    chain(P, pts, [.07, .085, .09, .1, .09, .085, .07], shade(col, 1.25), 5)


def u_archer():
    B, H = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ))
    seg(B, (0, .02, .3), (0, .02, .5), .1, .1, BONE_D, 5); ribs(B)
    loft(B, [(.36, .4, .3, 0, 0), (.45, .44, .33, 0, 0)], hexc("7A5A3A")); rags(B, .4, .44, .33, .2, TEAM, TEAM_D, 11)
    plate(B, [(-.23, .82), (-.13, .88), (.22, .52), (.2, .44)], -.2, -.14, hexc("7A5A3A"))
    for a in range(8): rag(B, T(rz=a * 45 + 20) @ T(0, -.2, .9, rx=-32), .24, .2, BLOOD if a % 2 else BLOOD_D, 1, a)
    skull(H, T(0, -.03, HZ)); hood(H, TEAM, tip=.12)
    Q = T(-.1, .25, .62, ry=-22)
    loft(B, [(-.25, .15, .13, 0, 0), (.16, .19, .16, 0, 0)], hexc("7A5A3A"), 6, Q); loft(B, [(.12, .21, .18, 0, 0), (.18, .21, .18, 0, 0)], BONE, 6, Q)
    for x, h in ((-.05, .3), (.01, .37), (.06, .28)):
        loft(B, [(.1, .02, .02, x, 0), (h, .02, .02, x, 0)], BONE_D, 4, Q); plate(B, [(x - .035, h - .06), (x + .035, h - .06), (x + .035, h + .06), (x, h + .1), (x - .035, h + .06)], -.01, .01, BLOOD, Q)
    L, R = claw("HandL", .37, -.36, .56), claw("HandR", -.3, -.26, .56)
    M = T(.37, -.36, .56, rz=-78)
    chain(L, [(-.16, 0, .56), (-.02, 0, .5), (.09, 0, .26), (.04, 0, 0), (.09, 0, -.26), (-.02, 0, -.5), (-.16, 0, -.56)], [.02, .06, .075, .085, .075, .06, .02], BONE, 6, M)
    for z in (-.26, .26): seg(L, (.07, 0, z), (.18, 0, z * 1.35), .06, .008, BONE_D, 5, M)
    seg(L, (-.16, 0, .56), (-.16, 0, -.56), .016, .016, GF, 4, M)
    seg(R, (-.3, -.26, .56), (-.3, -.62, .56), .02, .02, BONE_D, 4); ember(R, -.3, -.6, .56, .1, .22, 90)
    return [B, H, L, R, bfoot("FootL", .13), bfoot("FootR", -.13)]


def u_coffin():
    """hopping corpse with a paper charm on its brow, its own coffin lid for a shield"""
    B, H = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ))
    loft(B, [(.12, .6, .48, 0, 0), (.2, .58, .46, 0, 0)], GOLD); loft(B, [(.2, .57, .45, 0, 0), (.55, .5, .4, 0, 0), (.86, .4, .32, 0, 0)], TEAM)
    plate(B, [(-.05, .2), (.05, .2), (.05, .84), (-.05, .84)], -.25, -.14, GOLD)
    plate(B, [(-.17, .5), (0, .38), (.17, .5), (.17, .72), (0, .8), (-.17, .72)], -.236, -.14, BLOOD, None, GOLD_D); plate(B, [(0, .47), (.07, .6), (0, .72), (-.07, .6)], -.27, -.2, GOLD)
    loft(B, [(.8, .44, .36, 0, 0), (.88, .4, .33, 0, 0)], GOLD)
    for i in range(5): loft(B, [(.32 + i * .085, .05, .05, .0, .245 - i * .012), (.39 + i * .085, .04, .04, .0, .24 - i * .012)], HAIR, 5)
    loft(H, [(HZ, .42, .4, 0, 0), (HZ + .1, .5, .47, 0, 0), (HZ + .4, .51, .48, 0, 0)], PALE)
    for s in (-1, 1):
        box(H, (s * .165, -.245, HZ + .24), (.13, .03, .11), IRON_D); box(H, (s * .165, -.26, HZ + .235), (.055, .03, .06), GF)
        plate(H, mirror_pts([(.1, HZ + .3), (.24, HZ + .345), (.24, HZ + .375), (.1, HZ + .335)], s), -.27, -.2, HAIR)
        box(H, (s * .19, -.243, HZ + .13), (.08, .02, .05), hexc("C77F86")); plate(H, mirror_pts([(.05, HZ + .08), (.09, HZ + .08), (.07, HZ - .02)], s), -.26, -.22, WHITE)
        box(H, (s * .27, .0, HZ + .2), (.05, .1, .13), PALE)
    box(H, (0, -.242, HZ + .08), (.24, .02, .035), BLOOD_D)
    t = HZ + .38
    loft(H, [(t, .56, .54, 0, 0), (t + .1, .74, .72, 0, 0), (t + .13, .74, .72, 0, 0)], [HAIR, GOLD], 8, caps=(HAIR, HAIR)); loft(H, [(t + .1, .56, .54, 0, 0), (t + .24, .46, .44, 0, 0), (t + .29, .2, .2, 0, 0)], [HAIR, BLOOD], 8)
    loft(H, [(t + .28, .09, .09, 0, 0), (t + .34, .13, .13, 0, 0), (t + .43, .02, .02, 0, 0)], GOLD, 6)
    chain(H, [(.03, .1, t + .27), (.12, .3, t + .33), (.16, .46, t + .2)], [.05, .06, .015], BLOOD, 5)
    F = T(0, -.33, t + .1, rx=-5); plate(H, [(-.085, 0), (.085, 0), (.085, -.36), (.03, -.34), (-.02, -.37), (-.085, -.35)], -.012, .008, hexc("F4CF5C"), F)
    for x, z, w, h in ((0, -.06, .1, .025), (0, -.13, .025, .15), (0, -.17, .1, .02), (-.03, -.24, .025, .08), (.03, -.25, .025, .1)): box(H, (x, -.02, z), (w, .014, h), BLOOD, F)
    L, R = claw("HandL", .22, -.36, .52, PALE, GOLD, .15, (.22, -.08, .72), TEAM), claw("HandR", -.36, -.44, .6, PALE, GOLD, .15, (-.23, -.06, .72), TEAM)
    M = T(.2, -.5, .5, rz=8)
    out = [(-.16, -.5), (.16, -.5), (.33, .24), (.2, .58), (-.2, .58), (-.33, .24)]
    plate(L, out, -.03, .05, hexc("5B3626"), M, GOLD_D); plate(L, [(x * .84, z * .9) for x, z in out], -.06, -.02, hexc("7C4A30"), M, hexc("4A2A1E"))
    for z in (-.28, .02, .3): box(L, (0, -.062, z), (.36 if z > -.1 else .28, .016, .018), hexc("4A2A1E"), M)
    skull(L, M @ T(0, .01, -.12, s=.62)); [box(L, (sx * x, -.066, z), (.04, .03, .04), GOLD, M) for sx in (-1, 1) for x, z in ((.21, .22), (.13, .47), (.1, -.4))]
    return [B, H, L, R, bfoot("FootL", .14, HAIR), bfoot("FootR", -.14, HAIR)]


def armour(P, cape=True):
    for s in (-1, 1): loft(P, [(.14, .2, .24, s * .13, 0), (.36, .22, .27, s * .13, 0)], IRON_D)
    loft(P, [(.34, .52, .4, 0, 0), (.46, .46, .36, 0, 0), (.6, .5, .38, 0, 0), (.86, .42, .32, 0, 0)], [IRON_D, IRON, IRON]); rags(P, .42, .52, .4, .22, TEAM_D, BLOOD_D, 21)
    loft(P, [(.41, .53, .42, 0, 0), (.47, .53, .42, 0, 0)], GOLD); plate(P, [(-.17, .56), (0, .5), (.17, .56), (.2, .8), (0, .72), (-.2, .8)], -.225, -.14, IRON_D, None, GOLD_D)
    skull(P, T(0, -.1, .36, s=.34))
    for s in (-1, 1):
        loft(P, [(.68, .26, .36, s * .33, 0), (.78, .32, .4, s * .34, 0), (.9, .14, .2, s * .3, 0)], [GOLD_D, IRON], 6)
        for y, h in ((-.1, .2), (.04, .27)): seg(P, (s * .36, y, .82), (s * (.46 + h * .3), y, .84 + h), .09, .008, BONE, 5)
    if cape:
        for i, x in enumerate((-.21, 0, .21)): rag(P, T(x, .22, .88, rx=13, rz=x * -30), .26, .74, (BLOOD_D, BLOOD, BLOOD_D)[i], 2, 31 + i, .022)


def runeblade(P, M, k=1.0):
    loft(P, [(-.24, .055, .055, 0, 0), (.08, .06, .06, 0, 0)], HAIR, 6, M); skull(P, M @ T(0, .01, -.36, s=.26))
    plate(P, [(-.22, .06), (-.27, .16), (-.12, .12), (.12, .12), (.27, .16), (.22, .06), (0, .02)], -.045, .045, GOLD, M, GOLD_D)
    plate(P, [(-.09, .12), (.09, .12), (.11, .4), (.17, .47), (.1, .52), (.1, .74), (.15, .81), (.085, .86), (0, 1.12), (-.085, .86), (-.15, .81), (-.1, .74), (-.1, .52), (-.17, .47), (-.11, .4)], -.028, .028, IRON, M, STEEL)
    plate(P, [(0, .16), (.03, .3), (.022, .82), (0, .98), (-.022, .82), (-.03, .3)], -.038, .038, GF, M, GF_L)


def deathhelm(P, z=HZ):
    """iron crown grown together with horns; the tribe's emblem"""
    t = z + .42
    skull(P, T(0, 0, z))
    loft(P, [(z + .06, .56, .12, 0, .21), (t, .6, .14, 0, .22)], IRON_D)
    for s in (-1, 1): plate(P, mirror_pts([(.24, z + .02), (.31, z + .16), (.31, t), (.25, t)], s), -.2, .22, IRON, None, IRON_D)
    loft(P, [(t - .01, .62, .58, 0, 0), (t + .09, .63, .59, 0, 0)], GOLD); loft(P, [(t + .09, .58, .54, 0, 0), (t + .16, .4, .38, 0, .01)], IRON)
    for x, y, h in ((-.24, -.24, .17), (0, -.29, .27), (.24, -.24, .17), (-.29, .06, .15), (.29, .06, .15)): loft(P, [(t + .05, .12, .07, x, y), (t + .12, .13, .07, x, y), (t + .1 + h, .012, .012, x, y)], [GOLD, GOLD_D], 4)
    plate(P, [(0, t - .02), (.05, t + .05), (0, t + .12), (-.05, t + .05)], -.35, -.29, BLOOD)
    for s in (-1, 1): chain(P, [(s * .28, .04, t - .02), (s * .47, .02, t + .02), (s * .58, -.02, t + .2), (s * .52, -.06, t + .42), (s * .41, -.08, t + .53)], [.17, .15, .115, .07, .012], BONE, 6);


def u_knight():
    B, H = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ))
    armour(B); deathhelm(H)
    R, L = claw("HandR", -.45, -.22, .52, IRON_D, GOLD, .17), claw("HandL", .44, -.24, .56, IRON_D, GOLD, .17)
    runeblade(R, T(-.45, -.22, .52, rx=20, ry=-20)); ember(L, .44, -.26, .65, .2, .36)
    return [B, H, R, L, bfoot("FootL", .14, IRON_D), bfoot("FootR", -.14, IRON_D)]


# ---------------------------------------------------------------- cavalry
def bonehorse(war=False):
    B, H = Part("MountBody", (0, 0, .5)), Part("MountHead", (0, -.44, 1.0))
    c = BONE
    loft(B, [(-.4, .22, .3, 0, .78), (.0, .24, .32, 0, .78), (.42, .2, .26, 0, .82)], VOID, 6, ALONG)
    chain(B, [(0, -.44, .98), (0, 0, .95), (0, .46, .99), (0, .58, .9)], [.13, .12, .13, .08], BONE_D, 6)
    for y in (-.36, -.24, -.12, 0, .12): loft(B, [(-y - .035, .5 - abs(y + .2) * .4, .5 - abs(y + .2) * .35, 0, .76), (-y + .035, .5 - abs(y + .2) * .4, .5 - abs(y + .2) * .35, 0, .76)], c, 8, ALONG)
    loft(B, [(-.52, .3, .28, 0, .86), (-.38, .44, .36, 0, .86), (-.3, .3, .26, 0, .86)], c, 6, ALONG)              # hips
    loft(B, [(.3, .3, .34, 0, .82), (.42, .44, .42, 0, .8), (.5, .24, .28, 0, .84)], c, 6, ALONG)                  # shoulders
    for i, (y, z, w, h) in enumerate(((.6, .9, .15, .34), (.68, .84, .17, .4), (.72, .72, .13, .3))): ember(B, 0, y, z, w, h, 105 + i * 18)
    # neck vertebrae and long skull
    chain(H, [(0, -.46, .98), (0, -.62, 1.18), (0, -.7, 1.38)], [.2, .16, .15], BONE_D, 6)
    for i in range(4): q = i / 3; loft(H, [(-.035, .22 - q * .04, .24 - q * .05, 0, 0), (.035, .22 - q * .04, .24 - q * .05, 0, 0)], c, 6, T(0, -.48 - q * .2, 1.02 + q * .32, rx=32))
    K = T(0, -.72, 1.42, rx=20)
    loft(H, [(-.14, .22, .24, 0, 0), (.04, .29, .3, 0, 0), (.2, .24, .24, 0, -.02), (.5, .15, .14, 0, -.05), (.56, .11, .1, 0, -.05)], c, 6, K @ ALONG); loft(H, [(.02, .16, .1, 0, -.17), (.46, .1, .06, 0, -.14)], BONE_D, 5, K @ ALONG)
    for s in (-1, 1):
        E = K @ T(s * .12, -.13, .04, rz=s * 62); plate(H, [(-.07, -.05), (.06, -.06), (.07, .04), (-.05, .06)], -.03, .02, VOID, E); box(H, (0, -.035, 0), (.05, .02, .05), GF, E)
        box(H, (s * .05, -.555, -.04), (.035, .03, .05), VOID, K)
        plate(H, mirror_pts([(.05, .1), (.13, .09), (.13, .28)], s), -.02, .03, c, K @ T(0, .06, 0))
        for i in range(4): box(H, (s * .062, -.3 - i * .055, -.118), (.02, .035, .04), WHITE, K)
    for y, z, h, a in ((-.62, 1.56, .3, 28), (-.55, 1.42, .32, 42), (-.49, 1.26, .32, 55), (-.42, 1.12, .28, 66)): ember(H, 0, y, z, .13, h, -a)
    drape(B, -.18, .22, .29, 1.05, .56, GOLD); drape(B, -.14, .18, .31, 1.08, .6, TEAM)
    for s in (-1, 1):
        plate(B, [(0, -.1), (.1, 0), (0, .1), (-.1, 0)], -.012, .012, BLOOD, T(s * .322, .02, .78, rz=90)); rag(B, T(s * .3, .02, .6, rz=90), .36, .14, TEAM_D, 3, 5 + s)
    if war:
        plate(H, [(-.12, .0), (0, .06), (.12, .0), (.08, -.3), (0, -.42), (-.08, -.3)], -.03, .03, IRON, K @ T(0, -.18, .16, rx=-78), GOLD_D); seg(H, (0, -.2, .15) , (0, -.34, .5), .08, .008, GOLD, 5, K)
        loft(B, [(.34, .56, .54, 0, .78), (.44, .56, .54, 0, .79)], IRON, 8, ALONG); loft(B, [(.32, .58, .56, 0, .78), (.35, .58, .56, 0, .78)], GOLD, 8, ALONG)
        for s in (-1, 1): seg(B, (s * .22, -.42, .92), (s * .4, -.6, 1.02), .09, .008, BONE, 5)
    legs = []
    for nm, sx, y, k in (("LegFL", 1, -.34, .05), ("LegFR", -1, -.34, .05), ("LegBL", 1, .42, -.07), ("LegBR", -1, .42, -.07)):
        P = Part(nm, (sx * .17, y, .68)); x = sx * .17
        chain(P, [(x, y, .76), (x, y - k, .42), (x, y + k * .4, .12)], [.13, .085, .075], c, 6); loft(P, [(.37, .13, .13, x, y - k), (.42, .16, .16, x, y - k), (.48, .12, .12, x, y - k)], BONE_D, 6)
        loft(P, [(0, .17, .19, x, y), (.12, .12, .13, x, y)], VOID, 6)
        for a in (40, 160, 280): q = math.radians(a); flame(P, x + math.cos(q) * .07, y + math.sin(q) * .08, .07, .07, .19, GF, GF_L)
        legs.append(P)
    return [B, H] + legs


def mounted(parts, war, seat=.84, fx=.36, fz=.46, fcol=None):
    ps = lift(parts, seat, .04)
    for s, n in ((1, "FootL"), (-1, "FootR")):
        f = bfoot(n, 0, fcol or IRON_D); M = T(s * fx, -.02, fz); f.v = [M @ v for v in f.v]; f.pivot = M @ f.pivot; ps.append(f)
    return bonehorse(war) + ps


def u_headless():
    B, H = Part("Body", (0, 0, .2)), Part("Head", (0, 0, .86))
    loft(B, [(.17, .56, .44, 0, 0), (.45, .46, .37, 0, 0), (.84, .42, .33, 0, 0)], TEAM); rags(B, .32, .54, .42, .2, TEAM_D, TEAM, 41)
    loft(B, [(.42, .5, .4, 0, 0), (.48, .49, .39, 0, 0)], hexc("7A5A3A")); box(B, (0, -.2, .45), (.1, .04, .09), GOLD)
    plate(B, [(-.13, .84), (.13, .84), (.05, .5), (-.05, .5)], -.205, -.14, CREAM)
    for z in (.58, .68, .78):
        for s in (-1, 1): box(B, (s * (.07 + (z - .5) * .22), -.206, z), (.035, .03, .035), GOLD)
    for i, x in enumerate((-.19, 0, .19)): rag(B, T(x, .2, .86, rx=20, rz=x * -30), .24, .6, (BLOOD_D, BLOOD, BLOOD_D)[i], 2, 51 + i, .022)
    for a in range(8):                                                       # high collar around nothing
        plate(B, [(-.105, -.02), (.105, -.02), (.12, .2), (0, .25), (-.12, .2)], -.018, .018, BLOOD if a % 2 else TEAM, T(rz=a * 45) @ T(0, -.19, .84, rx=17))
    ember(H, 0, 0, .84, .26, .62); ember(H, -.1, .04, .86, .14, .38, 0, -20); ember(H, .1, .04, .86, .14, .34, 0, 20)
    R, L = claw("HandR", -.42, -.2, .56, IRON_D, GOLD, .15), claw("HandL", .5, -.26, .6, IRON_D, GOLD, .15, (.25, .0, .74), TEAM)
    M = T(-.42, -.2, .56, rx=20, ry=-24) @ Matrix.Scale(-1, 4, (1, 0, 0))
    loft(R, [(-.16, .05, .05, 0, 0), (.1, .05, .05, 0, 0)], HAIR, 6, M); loft(R, [(.07, .2, .12, 0, 0), (.12, .2, .12, 0, 0)], GOLD, 6, M)
    plate(R, [(-.05, .12), (.05, .12), (.1, .45), (.22, .82), (.3, .98), (.08, .84), (-.02, .5)], -.026, .026, STEEL, M, STEEL_D)
    skull(L, T(.52, -.3, .17, rz=22, s=.7)); seg(L, (.52, -.27, .5), (.5, -.26, .6), .16, .06, HAIR, 5)                                   # it carries its own head
    return mounted([B, H, R, L], False)


def scythe(P, M):
    chain(P, [(0, 0, -.62), (.03, 0, 0), (0, 0, .82)], [.045, .055, .05], WOOD_D, 6, M)
    for z in (-.3, .3): loft(P, [(z, .08, .08, .02, 0), (z + .05, .08, .08, .02, 0)], GOLD, 6, M)
    skull(P, M @ T(0, .02, .72, s=.36))
    plate(P, [(-.05, .84), (.06, .9), (.3, .98), (.56, .92), (.78, .72), (.9, .44), (.7, .62), (.46, .74), (.22, .77), (.04, .74)], -.028, .028, STEEL, M, GF_L)
    plate(P, [(.05, .87), (.3, .945), (.55, .885), (.75, .7), (.55, .82), (.3, .885)], -.036, .036, IRON_D, M)
    plate(P, [(-.02, .8), (-.2, .92), (-.26, 1.04), (-.08, .96)], -.026, .026, STEEL, M, STEEL_D)


def u_reaper():
    B, H = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ))
    k = shade(TEAM_D, .72)
    loft(B, [(.12, .66, .54, 0, .02), (.45, .52, .42, 0, 0), (.86, .42, .34, 0, 0)], k); rags(B, .3, .64, .52, .32, k, TEAM_D, 61, 4)
    plate(B, [(-.09, .84), (.09, .84), (.06, .5), (-.06, .5)], -.215, -.13, VOID)
    for z in (.56, .65, .74): box(B, (0, -.222, z), (.17, .03, .035), BONE)
    loft(B, [(.43, .55, .45, 0, 0), (.48, .54, .44, 0, 0)], GOLD)
    for s in (-1, 1):
        loft(B, [(.7, .26, .36, s * .3, .02), (.8, .3, .4, s * .32, .02), (.9, .14, .22, s * .27, .02)], [GOLD_D, TEAM_D], 6)
    for i, x in enumerate((-.21, 0, .21)): rag(B, T(x, .24, .88, rx=24, rz=x * -36), .27, .82, (k, BLOOD_D, k)[i], 2, 71 + i, .024)
    skull(H, T(0, -.04, HZ - .01), BLOOD if False else GF); hood(H, k, HZ - .01, 1.08, .26)
    R, L = claw("HandR", -.46, -.22, .56, BONE, GOLD, .15, (-.27, .02, .76), k), claw("HandL", .38, -.3, .44, BONE, GOLD, .15, (.27, .02, .74), k)
    scythe(R, T(-.46, -.22, .56, rx=12, ry=-10, rz=0))
    return mounted([B, H, R, L], True, .84, .36, .46, BONE)


# ---------------------------------------------------------------- krasue: a lovely face, and everything below it is missing
FAIR = hexc("F3E3CF")


def u_khead():
    """the head on its nightly flight"""
    B, H = Part("Body", (0, 0, .8)), Part("Head", (0, 0, 1.0))
    lung, gut = hexc("C96F6C"), hexc("D98E7E")
    chain(B, [(0, .02, 1.04), (0, .0, .84), (.01, .0, .66)], [.17, .1, .08], gut, 6)
    for s in (-1, 1): loft(B, [(.52, .1, .12, s * .15, .0), (.62, .22, .22, s * .15, .0), (.8, .18, .18, s * .12, .0), (.9, .06, .06, s * .07, .0)], [shade(lung, .85), lung, lung], 6)
    loft(B, [(.52, .05, .05, .0, -.1), (.62, .2, .18, .0, -.11), (.72, .15, .14, .0, -.1), (.77, .05, .05, .0, -.1)], [GF_D, GF, GF_L], 6)          # the light people see at night
    chain(B, [(0, 0, .58), (.14, .02, .5), (.1, .04, .4), (-.1, .04, .42), (-.15, .02, .34), (-.02, .04, .27), (.1, .08, .24), (.08, .16, .14), (-.04, .24, .1), (-.14, .34, .17)], [.09, .11, .11, .11, .11, .1, .1, .085, .07, .015], gut, 6)
    khead(H, 1.0)
    O = Part("Orbit", (0, 0, .7))
    for a in (20, 140, 260): q = math.radians(a); ember(O, math.cos(q) * .62, math.sin(q) * .62, .5 + (a % 7) * .03, .13, .3)
    return [B, H, O]


def khead(H, z):
    f = FAIR
    loft(H, [(z, .34, .34, 0, -.02), (z + .1, .47, .44, 0, 0), (z + .42, .52, .48, 0, 0), (z + .5, .44, .42, 0, 0)], f)
    for s in (-1, 1):
        box(H, (s * .13, -.243, z + .25), (.15, .03, .15), WHITE); box(H, (s * .12, -.258, z + .24), (.085, .03, .12), GF_D); box(H, (s * .12, -.274, z + .24), (.04, .02, .075), VOID); box(H, (s * .1, -.28, z + .275), (.025, .02, .025), WHITE)
        plate(H, mirror_pts([(.04, z + .32), (.2, z + .335), (.265, z + .39), (.19, z + .365), (.04, z + .35)], s), -.275, -.2, HAIR)               # lashes
        box(H, (s * .19, -.24, z + .13), (.09, .02, .05), hexc("E79A8C")); plate(H, mirror_pts([(.022, z + .075), (.05, z + .075), (.036, z + .02)], s), -.27, -.2, WHITE)
        chain(H, [(s * .27, -.02, z + .14), (s * .28, -.02, z + .04)], [.05, .035], GOLD, 5); loft(H, [(z - .03, .02, .02, s * .28, -.02), (z + .01, .08, .08, s * .28, -.02), (z + .05, .02, .02, s * .28, -.02)], BLOOD, 5)
    plate(H, [(-.062, z + .085), (-.025, z + .112), (0, z + .1), (.025, z + .112), (.062, z + .085), (.03, z + .05), (-.03, z + .05)], -.258, -.2, BLOOD); box(H, (0, -.25, z + .175), (.04, .035, .05), shade(f, .9))
    hc = hexc("1F1B26"); hl = hexc("3A3347")
    loft(H, [(z + .06, .58, .3, 0, .16), (z + .4, .62, .42, 0, .1), (z + .56, .52, .5, 0, .03), (z + .64, .26, .26, 0, .06)], [hc, hc, hl], 6)
    for s in (-1, 1): plate(H, mirror_pts([(0, z + .56), (.27, z + .5), (.3, z + .3), (.21, z + .4), (0, z + .47)], s), -.28, -.1, hc, None, hl)                    # centre parting
    for x, y, zz, dx, dy, c in ((-.29, .02, .32, -.12, .06, hc), (.29, .02, .32, .12, .06, hc), (-.2, .24, .2, -.1, .16, hl), (.2, .24, .2, .1, .16, hl), (0, .3, .16, 0, .24, hc)):
        chain(H, [(x, y, z + zz + .1), (x + dx * .6, y + dy * .4, z - .06), (x + dx * 1.5, y + dy, z - .3), (x + dx * .9, y + dy * 1.7, z - .5)], [.15, .15, .11, .012], c, 5)
    # gold headpiece
    loft(H, [(z + .5, .5, .49, 0, .02), (z + .56, .5, .48, 0, .02)], GOLD, 6); plate(H, [(-.13, z + .5), (0, z + .45), (.13, z + .5), (.07, z + .6), (0, z + .78), (-.07, z + .6)], -.3, -.24, GOLD, None, GOLD_D); plate(H, [(0, z + .5), (.04, z + .56), (0, z + .64), (-.04, z + .56)], -.325, -.29, BLOOD)
    loft(H, [(z + .6, .2, .2, 0, .08), (z + .72, .26, .26, 0, .08), (z + .84, .1, .1, 0, .08)], hc, 6); loft(H, [(z + .82, .13, .13, 0, .08), (z + .88, .13, .13, 0, .08), (z + 1.02, .01, .01, 0, .08)], GOLD, 6)


def kbody(headless):
    """her daytime body: silk skirt, shoulder cloth, gold belt"""
    B = Part("Body", (0, 0, .2)); f = FAIR; silk, silk_d = BLOOD, BLOOD_D
    loft(B, [(.1, .6, .48, 0, 0), (.17, .59, .47, 0, 0), (.21, .58, .46, 0, 0), (.27, .57, .455, 0, 0), (.5, .43, .35, 0, 0)], [GOLD, silk_d, GOLD, silk])
    plate(B, [(-.07, .12), (.07, .12), (.05, .5), (-.05, .5)], -.26, -.16, silk_d, None, GOLD_D)
    for z in (.3, .39): plate(B, [(0, z - .04), (.035, z), (0, z + .04), (-.035, z)], -.272, -.2, GOLD)
    loft(B, [(.48, .46, .38, 0, 0), (.55, .45, .37, 0, 0)], GOLD); box(B, (0, -.2, .515), (.11, .04, .1), GOLD_D); box(B, (0, -.222, .515), (.05, .02, .05), GF)
    loft(B, [(.55, .38, .3, 0, 0), (.7, .42, .33, 0, 0), (.78, .42, .3, 0, 0)], TEAM); loft(B, [(.78, .4, .28, 0, 0), (.84, .3, .24, 0, 0)], f)
    plate(B, [(-.22, .58), (-.17, .5), (.2, .8), (.1, .84)], -.2, -.12, TEAM_D, None, GOLD_D); rag(B, T(.13, .15, .84, rx=10), .2, .6, TEAM, 2, 91)          # sash over one shoulder, falling behind
    loft(B, [(.8, .26, .22, 0, 0), (.85, .24, .2, 0, 0)], GOLD, 8)
    def hands(up):
        out = []
        for n, s in (("HandL", 1), ("HandR", -1)):
            y, z = (-.46, .66) if up else (-.3, .46); P = claw(n, s * (.34 if up else .3), y, z, f, None, .13, (s * .22, -.0, .74), f); loft(P, [(z - .07, .16, .16, s * (.34 if up else .3), y + .09), (z + .07, .16, .16, s * (.34 if up else .3), y + .09)], GOLD, 6); out.append(P)
        return out
    ft = [bfoot("FootL", .13, f), bfoot("FootR", -.13, f)]
    if headless:
        N = Part("Head", (0, 0, .84)); loft(N, [(.82, .2, .18, 0, 0), (.9, .19, .17, 0, 0)], f, 7); loft(N, [(.9, .2, .18, 0, 0), (.925, .15, .13, 0, 0)], BLOOD, 7); chain(N, [(0, .02, .9), (.01, .02, .97), (-.01, .01, 1.03)], [.07, .06, .05], BONE, 6); ember(N, 0, 0, .95, .15, .36)
        return [B, N] + hands(True) + ft
    H = Part("Head", (0, 0, .86)); khead(H, .88); loft(H, [(.84, .23, .2, 0, 0), (.9, .22, .19, 0, 0)], f, 7); loft(H, [(.862, .245, .215, 0, 0), (.88, .245, .215, 0, 0)], BLOOD, 7)      # the seam
    L, R = hands(False); ember(L, .3, -.32, .54, .15, .3)
    return [B, H, L, R] + ft


def u_krasue(): return kbody(False)
def u_husk(): return kbody(True)


# ---------------------------------------------------------------- the bone dragon
HORN, HORN_D = hexc("4A3F45"), hexc("2A242B")


def u_dragon():
    """bone wyrm rearing up: vast torn wings, an open ribcage with a burning heart, fire in its throat"""
    B, H = Part("Body", (0, .3, .7)), Part("Head", (0, -.36, 1.62)); c = BONE
    V = lambda a, d, k: tuple(Vector(a) + Vector(d) * k)
    turn = lambda a, d: Matrix.Translation(a) @ Vector(d).to_track_quat("Z", "Y").to_matrix().to_4x4()

    def spine(P, pts, w0, w1, n, spike, up=(0, 0, 1)):
        """vertebrae strung on a curve, each with a dorsal blade"""
        L = [(Vector(q) - Vector(r)).length for q, r in zip(pts[1:], pts)]; tot = sum(L)
        for i in range(n):
            t = tot * (i + .5) / n; k = 0
            while t > L[k]: t -= L[k]; k += 1
            u = Vector(pts[k + 1]) - Vector(pts[k]); q = Vector(pts[k]) + u * (t / L[k]); f = i / max(1, n - 1); w = w0 + (w1 - w0) * f; h = tot / n
            loft(P, [(-h * .4, w * .72, w * .72, 0, 0), (-h * .08, w, w, 0, 0), (h * .3, w * .78, w * .78, 0, 0)], c if i % 2 else shade(c, .93), 6, turn(q, u))
            if spike:
                nrm = u.normalized().cross(Vector((1, 0, 0))); nrm = nrm if nrm.dot(Vector(up)) >= 0 else -nrm; z = spike * (1 - .55 * abs(f - .35))
                seg(P, q + nrm * w * .3, q + nrm * (w * .4 + z) + u.normalized() * -z * .45, w * .5, .008, BONE_D if i % 2 else c, 4)
        chain(P, pts, [w0 * .55 + (w1 - w0) * .55 * i / (len(pts) - 1) for i in range(len(pts))], BONE_D, 5)
    back = [(0, .42, .74), (0, .2, .98), (0, -.08, 1.22), (0, -.32, 1.38)]
    spine(B, back, .22, .25, 7, .26, (0, 1, 1))
    loft(B, [(-.14, .2, .2, 0, 0), (0, .42, .3, 0, 0), (.14, .22, .2, 0, 0)], c, 6, T(0, .4, .74, rx=40))                               # pelvis
    n = Vector((0, -.66, -.75))
    for i in range(6):                                       # ribs curve round and leave the chest open
        f = i / 5; q = Vector((0, .2, .98)).lerp(Vector((0, -.32, 1.36)), f); w = .24 + .1 * math.sin(math.pi * (.25 + f * .6)); d = .34 + .16 * f
        for sx in (-1, 1):
            chain(B, [tuple(q), V(q + n * .03, (sx, 0, 0), w * .8), V(q + n * d * .5, (sx, 0, 0), w * 1.12), V(q + n * d * .86, (sx, 0, 0), w * .74), V(q + n * d, (sx, 0, 0), .07)], [.085, .085, .08, .065, .035], c if i % 2 else shade(c, .92), 5)
    chain(B, [V((0, .06, 1.08), n, .4), V((0, -.32, 1.36), n, .5)], [.06, .1], BONE_D, 5)
    hp = Vector((0, -.12, 1.2)) + n * .24
    crystal(B, hp.x, hp.y, hp.z - .22, .26, .46, GF, n=6); crystal(B, hp.x, hp.y - .06, hp.z - .16, .17, .32, GF_L, n=6)                 # burning heart
    for sx in (-1, 1): seg(B, V((0, -.3, 1.34), (sx, 0, 0), .05), (sx * .32, -.26, 1.3), .15, .13, BONE_D, 6)                             # collar
    tail = [(0, .46, .72), (.02, .76, .46), (.12, 1.0, .26), (.34, 1.16, .17), (.6, 1.12, .19), (.8, .94, .3), (.86, .72, .46)]
    spine(B, tail, .2, .07, 13, .17)
    for q in ((-.1, .15), (0, .3), (.1, .15)): seg(B, (.86, .74, .44), (.86 + q[0], .62 - q[1] * .3, .5 + q[1]), .08, .008, HORN_D, 4)       # tail blade
    # --- neck and head
    spine(H, [(0, -.32, 1.38), (0, -.45, 1.6), (0, -.42, 1.86), (0, -.5, 2.08), (0, -.7, 2.17)], .23, .18, 8, .2, (0, 1, .3))
    K = T(0, -.8, 2.12, rx=17, s=1.16); J = K @ T(0, .02, -.1, rx=25)
    loft(H, [(-.16, .26, .2, 0, .02), (.0, .5, .3, 0, .0), (.16, .4, .27, 0, -.01), (.36, .24, .17, 0, -.03), (.58, .19, .13, 0, -.04), (.7, .1, .07, 0, -.05)], [BONE_D, c, c, c, shade(c, .95)], 6, K @ ALONG)
    loft(H, [(-.04, .34, .09, 0, -.02), (.3, .22, .075, 0, -.02), (.56, .13, .06, 0, .0), (.62, .07, .04, 0, .02)], BONE_D, 5, J @ ALONG)
    loft(H, [(-.02, .26, .12, 0, .03), (.36, .12, .06, 0, .02)], GF_D, 5, J @ ALONG)
    for y, z, w, h in ((-.16, -.12, .16, .3), (-.32, -.14, .13, .34), (-.5, -.16, .1, .34)): M = K @ T(0, y, z, rx=78); flame(H, 0, 0, 0, w, h, GF_L, GF_L) if False else loft(H, [(0, w * .4, w * .4, 0, 0), (h * .3, w, w, 0, 0), (h, .01, .01, 0, 0)], GF if y < -.4 else GF_L, 5, M)
    plate(H, [(0, .16), (.12, .13), (.36, .08), (.6, .035), (.6, 0), (0, .05)], -.03, .03, c, K @ T(0, 0, 0, rz=-90))                      # keel along the snout
    seg(H, (0, -.56, .04), (0, -.6, .22), .08, .008, HORN, 5, K)                                                                          # nose horn
    for sx in (-1, 1):
        E = K @ T(sx * .19, -.13, .055, rz=sx * 56, ry=sx * -14)
        plate(H, mirror_pts([(-.13, .02), (-.02, -.085), (.12, -.04), (.13, .045), (.0, .06)], sx), -.045, .03, VOID, E); plate(H, mirror_pts([(-.08, .012), (0, -.05), (.08, -.02), (.08, .025)], sx), -.06, .0, GF, E); box(H, (.0, -.062, -.008), (.05, .015, .032), WHITE, E)
        chain(H, [(sx * .05, -.34, .07), (sx * .2, -.2, .17), (sx * .3, -.02, .2), (sx * .36, .16, .28)], [.05, .11, .1, .01], shade(c, .9), 4, K)      # scowling brow that runs into a spike
        box(H, (sx * .055, -.655, .0), (.04, .05, .035), VOID, K)
        for i in range(6):
            t = i / 5; y = -.1 - .54 * t; x = sx * (.185 - .115 * t); L = (.15, .1, .09, .1, .12, .16)[i]
            seg(H, (x, y, -.07), (x * 1.04, y - .02, -.07 - L), .052, .008, WHITE, 4, K); seg(H, (x * .84, y + .04, .02), (x * .86, y + .03, .02 + L * .72), .042, .008, WHITE, 4, J)
        for (y0, z0, w), pts in (((.0, .13, .15), ((.2, .1, .26), (.3, .36, .42), (.33, .66, .46), (.27, .92, .62))), ((.0, .06, .12), ((.28, .12, .1), (.42, .34, .14), (.5, .58, .2))), ((-.02, -.04, .1), ((.3, .1, -.06), (.42, .28, -.1), (.47, .42, -.06)))):
            q = [(sx * .13, y0, z0)] + [(sx * x, y, z) for x, y, z in pts]; m = len(q); chain(H, q, [w] + [w * (1 - .92 * (i + 1) / (m - 1)) for i in range(m - 1)], HORN, 6, K)
            loft(H, [(-.02, w * 1.15, w * 1.15, 0, 0), (.05, w * 1.05, w * 1.05, 0, 0)], c, 6, K @ turn(q[1], Vector(q[1]) - Vector(q[0])) @ T(0, 0, -.06))
        for i, (y, z) in enumerate(((.06, .2), (.12, .12))): seg(H, (sx * .05, y, .1), (sx * .1, y + .26, .2 + z), .07, .008, HORN_D, 4, K)
    out = [B, H]
    # --- wings
    for nm, sx in (("WingL", 1), ("WingR", -1)):
        o = (sx * .24, -.16, 1.34); P = Part(nm, o); W = T(*o, ry=-sx * 6, rz=sx * 20)
        el, wr = (.46, .42), (.72, 1.1)
        mids, tips = [(1.24, 1.46), (1.34, 1.06), (1.22, .66), (.94, .4)], [(1.92, 1.36), (1.9, .72), (1.56, .14), (1.02, -.2)]
        pt = lambda q, y=0: (sx * q[0], y, q[1]); mix = lambda q, r, t: (q[0] + (r[0] - q[0]) * t, q[1] + (r[1] - q[1]) * t)
        for i in range(3):                                   # skin between the fingers, bitten away along the edge
            e = mix(tips[i], tips[i + 1], .5); deep = mix(e, wr, .34 if i != 1 else .5)
            plate(P, mirror_pts([wr, mids[i], tips[i], mix(mix(tips[i], e, .5), wr, .14), deep, mix(mix(e, tips[i + 1], .5), wr, .1), tips[i + 1], mids[i + 1]], sx), .0, .022, (BLOOD, BLOOD_D, BLOOD)[i], W, BLOOD_D)
        plate(P, mirror_pts([wr, mids[3], tips[3], (.74, .12), (.56, .2)], sx), .0, .022, BLOOD_D, W); plate(P, mirror_pts([wr, el, (.28, .1), (.4, .2), (.52, .34)], sx), .0, .022, BLOOD, W, BLOOD_D)
        chain(P, [pt((0, 0)), pt(el), pt(wr)], [.2, .13, .12], c, 6, W); seg(P, pt((.06, -.06)), pt(el, .03), .07, .06, BONE_D, 5, W)
        for m, t in zip(mids, tips): chain(P, [pt(wr), pt(m), pt(t)], [.095, .065, .012], c, 5, W); loft(P, [(-.04, .06, .06, 0, 0), (0, .1, .1, 0, 0), (.04, .06, .06, 0, 0)], BONE_D, 5, W @ T(sx * m[0], 0, m[1]))
        for q, r in ((el, .2), (wr, .21)): loft(P, [(-.09, r * .6, r * .6, 0, 0), (0, r, r, 0, 0), (.09, r * .6, r * .6, 0, 0)], BONE_D, 6, W @ T(sx * q[0], 0, q[1]))
        chain(P, [pt(wr), pt((.68, 1.34), -.06), pt((.8, 1.5), -.14)], [.11, .08, .008], HORN, 5, W); seg(P, pt(el), pt((.36, .62), .06), .09, .008, HORN, 5, W); out.append(P)
    # --- raised foreclaws
    for nm, sx in (("HandL", 1), ("HandR", -1)):
        P = Part(nm, (sx * .3, -.26, 1.28)); chain(P, [(sx * .3, -.26, 1.28), (sx * .5, -.3, 1.0), (sx * .42, -.62, .96)], [.13, .1, .09], c, 6)
        loft(P, [(-.06, .1, .1, 0, 0), (0, .17, .17, 0, 0), (.06, .1, .1, 0, 0)], BONE_D, 6, T(sx * .5, -.3, 1.0)); box(P, (sx * .42, -.66, .95), (.15, .12, .1), c)
        for q in (-.075, 0, .075): chain(P, [(sx * .42 + q, -.7, .97), (sx * .42 + q * 1.7, -.82, .98), (sx * .42 + q * 1.9, -.9, .86)], [.055, .05, .008], c if q else c, 4); seg(P, (sx * .42 + q * 1.7, -.82, .98), (sx * .42 + q * 1.9, -.91, .84), .055, .008, HORN_D, 4)
        out.append(P)
    # --- haunches
    for nm, sx in (("LegBL", 1), ("LegBR", -1)):
        P = Part(nm, (sx * .2, .4, .74)); chain(P, [(sx * .18, .4, .76), (sx * .42, .1, .56), (sx * .4, .36, .27), (sx * .42, .16, .08)], [.19, .15, .11, .11], c, 6)
        for q, r in (((sx * .42, .1, .56), .24), ((sx * .4, .36, .27), .18)): loft(P, [(-.08, r * .6, r * .6, 0, 0), (0, r, r, 0, 0), (.08, r * .6, r * .6, 0, 0)], BONE_D, 6, T(*q))
        seg(P, (sx * .4, .38, .28), (sx * .42, .56, .2), .07, .008, HORN, 4)
        for q in (-.12, 0, .12): chain(P, [(sx * .42 + q * .5, .12, .08), (sx * .42 + q * 1.1, -.08, .1), (sx * .42 + q * 1.25, -.2, .05)], [.1, .09, .06], c, 5); seg(P, (sx * .42 + q * 1.25, -.18, .07), (sx * .42 + q * 1.4, -.35, .01), .075, .008, HORN_D, 4)
        out.append(P)
    return out


def u_ghoul():
    """what is left of a bitten enemy, dragging itself along"""
    B, H = Part("Body", (0, .1, .25)), Part("Head", (0, -.2, .46))
    M = T(0, .02, .12, rx=62)
    loft(B, [(.0, .3, .24, 0, 0), (.2, .38, .28, 0, 0), (.42, .4, .28, 0, 0)], hexc("6B5A48"), M=M); rag(B, M @ T(0, .15, .1, rx=180), .36, .2, TEAM_D, 3, 81)
    plate(B, [(-.13, .1), (.02, .06), (.1, .34), (-.1, .36)], .1, .16, ROT, M)
    for z in (.14, .22, .3): box(B, (-.02, .165, z), (.16, .03, .035), BONE, M)
    chain(B, [(0, .06, .16), (.04, .3, .12), (-.02, .46, .07), (.06, .6, .06)], [.12, .1, .08, .03], BONE, 6)
    for y in (.2, .32, .43): loft(B, [(-.03, .15, .15, 0, 0), (.03, .15, .15, 0, 0)], BONE_D, 6, T(.02, y, .12 - (y - .2) * .2) @ ALONG)
    K = T(0, -.36, .36, rx=-6, s=.92)
    loft(H, [(0, .36, .36, 0, 0), (.12, .46, .43, 0, 0), (.4, .48, .45, 0, 0), (.47, .34, .33, 0, 0)], ROT, M=K)
    for s in (-1, 1): box(H, (s * .12, -.225, .25), (.15, .03, .14), VOID, K); box(H, (s * .115, -.243, .25), (.07, .02, .065), GF, K)
    plate(H, [(-.14, .02), (.14, .02), (.16, .13), (-.16, .13)], -.225, -.17, VOID, K)
    for x in (-.1, 0, .1): box(H, (x, -.232, .115), (.055, .02, .045), BONE, K); box(H, (x + .04, -.232, .035), (.045, .02, .04), BONE, K)
    plate(H, [(.02, .47), (.22, .42), (.2, .3), (.1, .36)], -.24, .06, BONE, K); [flame(H, *p) for p in ((-.12, -.3, .76, .14, .18, HAIR, HAIR, 10, -20), (-.02, -.26, .78, .13, .16, HAIR, HAIR, -10, 4))]
    return [B, H, claw("HandL", .34, -.62, .1, ROT, None, .15, (.2, -.26, .36), hexc("6B5A48")), claw("HandR", -.36, -.46, .12, ROT, None, .15, (-.2, -.24, .36), hexc("6B5A48"))]


UNDEAD = dict(warrior=u_zombie, archer=u_archer, rider=u_headless, defender=u_coffin, swordsman=u_knight, catapult=u_krasue, knight=u_reaper, giant=u_dragon, spirit=u_ghoul, head=u_khead, husk=u_husk)


# ================================================================ the necropolis
def lancet(P, F, w=.1, h=.22, glow=None, fr=None):
    """pointed window or doorway; F origin is the sill"""
    o = lambda k, e: [(-w / 2 * k, -e), (w / 2 * k, -e), (w / 2 * k, h * .62), (w * .3 * k, h * .84), (0, h + e), (-w * .3 * k, h * .84), (-w / 2 * k, h * .62)]
    plate(P, o(1.45, .022), -.028, .01, fr or ASH_L, F); plate(P, o(1, 0), -.036, .0, glow or GF_L, F)
    if glow != VOID: box(P, (0, -.04, h * .32), (.012, .012, h * .64), SLATE_D, F); [box(P, (0, -.04, h * q), (w, .012, .012), SLATE_D, F) for q in (.3, .64)]


def pin(P, x, y, z, w, h, col=None, M=I4, stem=.0):
    """pinnacle: square shaft, little gablets, needle"""
    if stem: loft(P, [(z, w, w, x, y), (z + stem, w * .92, w * .92, x, y)], ASH, 4, M)
    q = z + stem; loft(P, [(q, w * 1.35, w * 1.35, x, y), (q + w * .3, w * 1.35, w * 1.35, x, y)], ASH_L, 4, M); loft(P, [(q + w * .3, w * 1.05, w * 1.05, x, y), (q + h, .008, .008, x, y)], col or TEAM, 4, M)
    loft(P, [(q + h * .9, .012, .012, x, y), (q + h * .95, .05, .05, x, y), (q + h * 1.05, .008, .008, x, y)], GOLD, 4, M)


def groundstone(P, M, w, d, h, z=0, col=None, seed=1):
    """ashlar wall with offset darker blocks"""
    c = col or ASH; loft(P, [(z, w, d, 0, 0), (z + h, w * .985, d * .985, 0, 0)], c, M=M); R = rnd(seed)
    for k, L in (("f", w), ("b", w), ("r", d), ("l", d)):
        for i in range(max(2, int(L * h * 26))): b = R.uniform(.07, .12); box(P, (R.uniform(-L / 2 + .08, L / 2 - .08), .0, R.uniform(.04, h - .04)), (b, .014, .045), shade(c, R.choice((.82, .9, 1.12))), side(M, k, w, d, z))


def slates(P, M, L, W, H, rows=4, cols=4, gable=None, trim=None):
    tileroof(P, M, L, W, H, TEAM, trim or ASH_L, 1.0, rows, cols, .035, gable=gable or ASH, tb=.045)
    for i in range(int(L / .13)): y = -L / 2 + L * (i + .5) / int(L / .13); plate(P, [(-.03, 0), (.03, 0), (0, .09)], -.008, .008, GOLD_D, M @ T(0, y, H + .035, rz=90))


def tomb(P, x, y, s=1.0, kind=0, rz=0, ry=0):
    M = T(x, y, 0, rz=rz, ry=ry, s=s)
    box(P, (0, 0, .02), (.2, .12, .04), ASH_D, M)
    if kind == 0: plate(P, [(-.075, .03), (.075, .03), (.075, .2), (.045, .26), (0, .28), (-.045, .26), (-.075, .2)], -.025, .025, ASH, M, ASH_D); box(P, (0, -.028, .17), (.07, .012, .014), SLATE_D, M); box(P, (0, -.028, .13), (.09, .012, .014), SLATE_D, M)
    elif kind == 1: loft(P, [(.03, .1, .1, 0, 0), (.3, .06, .06, 0, 0), (.36, .008, .008, 0, 0)], ASH_L, 4, M)
    else: plate(P, [(-.09, .03), (.09, .03), (.07, .19), (0, .3), (-.07, .19)], -.03, .03, ASH_L, M, ASH_D); skull(P, M @ T(0, -.0, .08, s=.2))


def redtree(P, x, y, s=1.0, leaves=True, seed=1):
    R = rnd(seed); k = hexc("3B2E32"); chain(P, [(x, y, 0), (x + .04 * s, y, .2 * s), (x - .03 * s, y, .42 * s)], [.13 * s, .085 * s, .06 * s], k, 6)
    for a in (R.uniform(0, 60), 130, 215, 300):
        q = math.radians(a); r = R.uniform(.16, .24) * s; ez = R.uniform(.5, .72) * s; ex, ey = x + math.cos(q) * r, y + math.sin(q) * r
        chain(P, [(x - .02 * s, y, .36 * s), (x + math.cos(q) * r * .7, y + math.sin(q) * r * .7, .44 * s), (ex, ey, ez)], [.05 * s, .035 * s, .012], k, 4)
        if leaves: w = R.uniform(.2, .3) * s; loft(P, [(ez - .07 * s, w * .5, w * .5, ex, ey), (ez, w, w, ex, ey), (ez + .1 * s, w * .7, w * .7, ex, ey), (ez + .16 * s, .02, .02, ex, ey)], [BLOOD_D, BLOOD, hexc("C4474A")], 6)


def lily(P, x, y, s=1.0):
    loft(P, [(0, .014, .014, x, y), (.13 * s, .012, .012, x, y)], hexc("5F7A4A"), 4)
    for a in range(0, 360, 60): plate(P, [(0, 0), (.035, .035), (.07, .03), (.085, .075), (.05, .055)], -.012, .012, hexc("D23B40"), T(x, y, .12 * s, rz=a, s=s))


def ulamp(P, x, y, h=.3):
    loft(P, [(0, .08, .08, x, y), (.03, .035, .035, x, y), (h, .03, .03, x, y)], IRON_D, 5); loft(P, [(h, .07, .07, x, y), (h + .1, .09, .09, x, y), (h + .15, .015, .015, x, y)], [GF_L, IRON_D], 4)


def n1(P):       # family mausoleum: steps, columns, pediment with a skull
    box(P, (0, 0, .03), (.76, .8, .06), ASH_D); box(P, (0, -.02, .08), (.66, .7, .05), ASH)
    groundstone(P, T(0, .07, 0), .5, .46, .34, .1, None, 3); lancet(P, T(0, -.165, .1), .17, .27, VOID); box(P, (0, -.2, .2), (.012, .02, .2), GOLD_D); [box(P, (x, -.2, .2), (.01, .018, .2), GOLD_D) for x in (-.045, .045)]
    for s in (-1, 1):
        loft(P, [(.1, .1, .1, s * .22, -.28), (.13, .07, .07, s * .22, -.28), (.39, .06, .06, s * .22, -.28), (.42, .1, .1, s * .22, -.28)], ASH_L, 6); lancet(P, side(T(0, .07, 0), "r" if s > 0 else "l", .5, .46, .17), .09, .19)
    box(P, (0, -.03, .455), (.62, .7, .05), ASH_L); slates(P, T(0, -.03, .48), .76, .7, .34, 4, 4); skull(P, T(0, -.335, .5, s=.36))
    for s in (-1, 1): pin(P, s * .3, -.34, .46, .07, .24); pin(P, s * .3, .28, .46, .07, .24)
    for i in range(2): box(P, (0, -.4 - i * .06, .06 - i * .03), (.3, .07, .04), ASH_L)


def n2(P):       # a row of vaults, an open grave and its coffin
    box(P, (0, .16, .03), (.9, .44, .06), ASH_D)
    for i, x in enumerate((-.28, 0, .28)):
        h = .26 + (i == 1) * .08; M = T(x, .18, 0); groundstone(P, M, .25, .34, h, .06, ASH if i != 1 else ASH_L, 5 + i); lancet(P, T(x, .01, .07), .11, h * .72, VOID if i != 1 else GF_L)
        gable(P, x, .18, h + .06, .31, .4, .13, ASH_L, ASH_D); pin(P, x, .0, h + .15, .035, .14)
    box(P, (.05, -.2, .012), (.42, .2, .03), hexc("4B4038")); box(P, (.05, -.2, .03), (.34, .13, .01), VOID)
    for x, y, w in ((-.2, -.12, .12), (.3, -.13, .13), (-.18, -.26, .1)): loft(P, [(0, w * 1.3, w * 1.3, x, y), (.08, w * .4, w * .4, x, y)], hexc("6A5A4B"), 6)
    C = T(.02, -.3, .1, rx=-72, rz=8, ry=0); o = [(-.06, -.2), (.06, -.2), (.12, .08), (.075, .2), (-.075, .2), (-.12, .08)]; plate(P, o, -.03, .03, hexc("7C4A30"), T(.32, -.3, .0, rz=-24) @ T(rx=-84) @ T(0, -.06, 0), GOLD_D)
    tomb(P, -.32, -.3, .9, 0, 10, 5); tomb(P, -.38, -.12, .75, 2)


def n3(P):       # gravekeeper's timber house, everything a little askew
    M = I4; k, w1 = hexc("33291F"), hexc("8C8272"); box(P, (0, 0, .03), (.64, .62, .06), ASH_D)
    groundstone(P, M, .5, .48, .22, .05, None, 9); door(P, side(M, "f", .5, .48, .05, -.08), .12, .18, BLOOD_D, k, ASH_D); lancet(P, side(M, "r", .5, .48, .09), .09, .15, LIT)
    K = T(.02, 0, .27, ry=-5); box(P, (0, 0, 0), (.62, .6, .04), k, K); frame_walls(P, K, .56, .54, .22, w1, k, .02, 4)
    for kk in "fr": window(P, side(K, kk, .56, .54, .13), .12, .11, k, LIT)
    slates(P, K @ T(0, 0, .23), .8, .78, .62, 5, 4, w1, k); D = K @ T(.18, 0, .42, rz=90); tileroof(P, D @ T(0, -.06, 0), .3, .24, .2, TEAM, k, 1, 2, 2, gable=w1, tb=.03)
    chimney_ = [(-.2, .14, .4), (-.22, .14, .74), (-.17, .14, .98)]; chain(P, chimney_, [.13, .12, .11], ASH_D, 4); loft(P, [(.96, .15, .15, -.17, .14), (1.0, .15, .15, -.17, .14)], ASH_L); ember(P, -.17, .14, 1.0, .11, .26)
    tomb(P, .3, -.36, .7, 0, -14); ulamp(P, -.3, -.34, .28)


def n4(P):       # bell tower
    box(P, (0, 0, .03), (.62, .62, .06), ASH_D); groundstone(P, I4, .44, .44, .42, .05, None, 13); lancet(P, side(I4, "f", .44, .44, .06), .15, .25, VOID); lancet(P, side(I4, "r", .44, .44, .14), .1, .22)
    for a in range(4): loft(P, [(0, .13, .13, .23, .23), (.3, .1, .1, .22, .22), (.4, .05, .05, .19, .19)], ASH_D, 4, T(rz=a * 90))
    box(P, (0, 0, .485), (.52, .52, .04), ASH_L); groundstone(P, I4, .38, .38, .3, .5, None, 14)
    for q in "fr":
        F = side(I4, q, .38, .38, .66); loft(P, [(-.02, .2, .2, 0, 0), (.02, .2, .2, 0, 0)], GOLD, 10, F @ T(rx=90)); loft(P, [(0, .16, .16, 0, 0), (.03, .16, .16, 0, 0)], CREAM, 10, F @ T(rx=90)); box(P, (0, -.036, .025), (.014, .01, .06), VOID, F); box(P, (.02, -.036, 0), (.05, .01, .014), VOID, F)
    box(P, (0, 0, .82), (.48, .48, .04), ASH_L)
    for a in range(4): box(P, (.16, .16, .95), (.08, .08, .24), ASH, T(rz=a * 90)); pin(P, .2, .2, 1.05, .06, .24, None, T(rz=a * 90))
    loft(P, [(.88, .2, .2, 0, 0), (.92, .16, .16, 0, 0), (1.0, .11, .11, 0, 0), (1.04, .03, .03, 0, 0)], GOLD, 8); box(P, (0, 0, 1.08), (.44, .44, .04), ASH_L)
    loft(P, [(1.1, .42, .42, 0, 0), (1.2, .3, .3, 0, 0), (1.78, .012, .012, 0, 0)], [TEAM_D, TEAM], 4); loft(P, [(1.7, .02, .02, 0, 0), (1.76, .07, .07, 0, 0), (1.9, .01, .01, 0, 0)], GOLD, 4)


def rose(P, F, r):
    loft(P, [(0, r * 2.3, r * 2.3, 0, 0), (.03, r * 2.3, r * 2.3, 0, 0)], ASH_L, 12, F @ T(rx=90)); loft(P, [(.02, r * 1.9, r * 1.9, 0, 0), (.04, r * 1.9, r * 1.9, 0, 0)], GF_L, 12, F @ T(rx=90))
    for a in range(0, 180, 45): box(P, (0, -.045, 0), (r * 1.9, .012, .014), SLATE_D, F @ T(ry=a))
    loft(P, [(.03, r * .7, r * .7, 0, 0), (.055, r * .7, r * .7, 0, 0)], BLOOD, 8, F @ T(rx=90))


def nave(P, w, d, h, y=0, z=.1, n=3):
    """hall church body with stepped buttresses between lancets"""
    M = T(0, y, 0); groundstone(P, M, w, d, h, z, None, 17)
    for s in (-1, 1):
        for i in range(n): lancet(P, side(M, "r" if s > 0 else "l", w, d, z + h * .22, (-d / 2 + d * (i + .5) / n) * s), .1, h * .62)
        for i in range(n + 1):
            yy = y - d / 2 + d * i / n; loft(P, [(.04, .16, .09, s * (w / 2 + .05), yy), (z + h * .55, .14, .085, s * (w / 2 + .04), yy), (z + h * .86, .04, .08, s * (w / 2 + .01), yy)], ASH_L); pin(P, s * (w / 2 + .05), yy, z + h * .5, .05, .2)


def n_hall(P):   # gothic chapel with a front steeple
    box(P, (0, 0, .03), (.86, 1.06, .06), ASH_D); box(P, (0, 0, .08), (.76, .96, .05), ASH)
    nave(P, .5, .72, .36, .08); slates(P, T(0, .08, .46), .84, .66, .5, 5, 5)
    groundstone(P, T(0, -.32, 0), .3, .24, .74, .1, ASH_L, 19); lancet(P, T(0, -.44, .1), .16, .28, VOID); rose(P, T(0, -.445, .53), .085); lancet(P, side(T(0, -.32, 0), "r", .3, .24, .56), .08, .18)
    box(P, (0, -.32, .85), (.38, .32, .04), ASH_L)
    for a in (-1, 1):
        for b in (-1, 1): pin(P, a * .15, -.32 + b * .12, .86, .05, .22)
    loft(P, [(.87, .28, .24, 0, -.32), (1.42, .01, .01, 0, -.32)], TEAM); loft(P, [(1.36, .02, .02, 0, -.32), (1.41, .06, .06, 0, -.32), (1.52, .01, .01, 0, -.32)], GOLD, 4)
    for s in (-1, 1): ulamp(P, s * .3, -.48, .3); rag(P, T(s * .2, -.29, .42), .1, .26, BLOOD, 1, 3 + s)


def n_castle(P): # cathedral of the dead: skull gate, transept, flying buttresses, one tall spire
    for i, (w, c) in enumerate(((1.18, ASH_D), (1.06, ASH))): box(P, (0, 0, .035 + i * .06), (w, w, .07), c)
    nave(P, .56, .92, .46, .04, .12, 4); slates(P, T(0, .04, .58), 1.0, .72, .52, 5, 6)
    groundstone(P, I4, .94, .34, .46, .12, None, 23); slates(P, T(0, 0, .58, rz=90), 1.02, .46, .46, 4, 6)
    for s in (-1, 1): F = side(I4, "r" if s > 0 else "l", .94, .34, .2); lancet(P, F, .16, .3)
    rose(P, T(.475, 0, .72, rz=90), .085)
    for s in (-1, 1):                              # twin front towers
        M = T(s * .3, -.42, 0); groundstone(P, M, .24, .24, .86, .12, ASH_L, 25 + s); lancet(P, side(M, "f", .24, .24, .62), .09, .24); lancet(P, side(M, "r", .24, .24, .62), .09, .24); lancet(P, side(M, "f", .24, .24, .24), .08, .2); box(P, (0, 0, .99), (.31, .31, .04), ASH, M)
        for a in range(4): pin(P, .12, .12, 1.0, .045, .18, None, M @ T(rz=a * 90))
        loft(P, [(1.0, .22, .22, 0, 0), (1.52, .01, .01, 0, 0)], TEAM, 4, M); loft(P, [(1.46, .02, .02, 0, 0), (1.51, .06, .06, 0, 0), (1.6, .01, .01, 0, 0)], GOLD, 4, M)
        for y in (.1, .34): chain(P, [(s * .52, y, .34), (s * .44, y, .52), (s * .3, y, .62)], [.06, .055, .05], ASH_L, 4); loft(P, [(.1, .12, .1, s * .54, y), (.42, .09, .08, s * .54, y)], ASH); pin(P, s * .54, y, .4, .06, .24)
    groundstone(P, T(0, -.44, 0), .36, .14, .52, .12, None, 29)
    skull(P, T(0, -.47, .3, s=.82), GF); lancet(P, T(0, -.525, .1), .18, .23, VOID)       # you walk in through its mouth
    groundstone(P, I4, .36, .36, .3, .98, ASH_L, 31)                                     # crossing tower
    for q in "frbl": lancet(P, side(I4, q, .36, .36, 1.04), .12, .2)
    box(P, (0, 0, 1.3), (.44, .44, .04), ASH_L); [pin(P, .18, .18, 1.31, .06, .3, None, T(rz=a * 90)) for a in range(4)]
    loft(P, [(1.32, .34, .34, 0, 0), (1.42, .27, .27, 0, 0), (2.16, .012, .012, 0, 0)], [TEAM_D, TEAM], 8); ember(P, 0, 0, 2.08, .14, .34)
    for i in range(2): box(P, (0, -.6 - i * .05, .07 - i * .04), (.32, .08, .05), ASH_L)
    for x in (-.5, .5): ulamp(P, x, -.53, .34)


def n_tower(P):  # soul beacon: claws of bone holding a ghost fire
    loft(P, [(0, .38, .38, 0, 0), (.08, .34, .34, 0, 0)], ASH_D, 8); loft(P, [(.08, .24, .24, 0, 0), (.6, .17, .17, 0, 0), (.64, .3, .3, 0, 0), (.7, .3, .3, 0, 0)], [ASH, ASH_L, GOLD_D], 4)
    for a in range(4): lancet(P, side(T(rz=a * 90), "f", .2, .2, .22), .06, .24); chain(P, [(0, -.13, .7), (0, -.24, .86), (0, -.2, 1.06), (0, -.09, 1.2)], [.07, .06, .05, .01], BONE, 5, T(rz=a * 90 + 45))
    ember(P, 0, 0, .72, .24, .54)


def n_garden(P):
    c = hexc("8E8B7C"); paving(P, [(.95, -.95), (.35, -.35), (-.1, .1)], c, 3); paving(P, [(.35, -.35), (.5, .3)], c, 4); paving(P, [(.35, -.35), (-.4, -.45)], c, 5)
    redtree(P, -1.0, -.98, .95, True, 2); redtree(P, 1.0, 1.0, 1.1, True, 5); redtree(P, -1.0, 1.0, .85, False, 7)
    for x, y, s, k, a in ((-.14, -.88, .8, 0, 8), (.08, -.95, .7, 1, 0), (.02, -.72, .75, 2, -8), (.86, .02, .8, 0, 80)): tomb(P, x, y, s, k, a, 4 if k == 0 else 0)
    for x, y in ((-.72, -.97), (-.62, -1.0), (-.8, -.86), (.97, .72), (.88, .8), (.66, -.06), (.72, -.14), (-.3, -.98)): lily(P, x, y)
    ulamp(P, .62, .06, .3)
    for i in range(7):                             # wrought-iron fence along the path
        x = .5 + i * .075; box(P, (1.0, x - .75 + .0, .1), (.018, .018, .2), IRON_D); plate(P, [(-.02, 0), (.02, 0), (0, .05)], -.008, .008, GOLD_D, T(1.0, x - .75, .2, rz=90))
    for z in (.06, .16): box(P, (1.0, -.025, z), (.014, .5, .016), IRON_D)


# ---------------------------------------------------------------- land of the dead
def undead_env(new, beast, mountain):
    P = new("forest_phidip")
    for i, (x, y, s) in enumerate(scatter(7, 25, .78, .5)): redtree(P, x, y, 1.05 * s, i % 4 != 3, i + 3)
    tomb(P, -.72, .1, 1.0, 0, 12, 6); tomb(P, .2, -.8, 1.0, 2); tomb(P, .66, .28, .9, 1)
    [lily(P, x, y, 1.3) for x, y in ((-.5, -.72), (-.38, -.8), (.8, -.3), (.05, .1))]
    mountain("mountain_phidip", hexc("8A9090"), hexc("6B7376"), hexc("D9D6C4"), 6, 1.16)
    P = new("fruit_phidip")                         # pumpkins, one of them carved
    for i, (x, y, s) in enumerate(scatter(3, 12, .5, .58)):
        for a in range(0, 360, 60): q = math.radians(a); loft(P, [(0, .1, .1, x + math.cos(q) * .07, y + math.sin(q) * .07), (.12, .2, .2, x + math.cos(q) * .1, y + math.sin(q) * .1), (.24, .09, .09, x + math.cos(q) * .06, y + math.sin(q) * .06)], hexc("E8872E") if a % 120 else hexc("D06F1F"), 6)
        chain(P, [(x, y, .2), (x + .02, y, .31), (x + .08, y, .35)], [.07, .05, .03], hexc("5F7A4A"), 5)
        if i == 0:
            F = T(x, y - .2, .12); [plate(P, mirror_pts([(.03, .02), (.1, .03), (.05, .085)], s_), -.02, .03, VOID, F) for s_ in (-1, 1)]; plate(P, [(-.1, -.02), (-.04, -.06), (.04, -.06), (.1, -.02), (.04, -.03), (0, -.015), (-.04, -.03)], -.02, .03, VOID, F)

    def horns(Q, s, y, z, h, M): chain(Q, [(s * .08, y + .02, z + h * .4), (s * .18, y + .1, z + h * .85), (s * .26, y + .18, z + h * .7), (s * .27, y + .12, z + h * .3)], [.09, .08, .06, .015], BONE, 5, M)
    beast("animal_phidip", hexc("3A3842"), hexc("26252D"), .38, .34, .56, .27, horns, .28)          # black goat
    P = new("grave")                                # where a fallen ghost waits to climb out again
    loft(P, [(0, .62, .86, 0, -.06), (.1, .46, .68, 0, -.06), (.13, .3, .5, 0, -.06)], hexc("5C4C3F"), 7); tomb(P, 0, .42, 1.9, 2)
    ember(P, .0, -.1, .1, .16, .34); ember(P, .24, .1, .06, .1, .22); lily(P, -.36, -.1, 1.5); lily(P, -.3, .12, 1.3)
