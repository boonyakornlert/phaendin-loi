# The Nine Seals school (yantra): young sorcerers in ivory and brass whose power is written, woven, folded and rung.
# An original tribe: names, faces, outfits and powers are our own. Owner: everyone young and cool, nobody old.
# Runs inside build_assets.py's namespace like rachan.py. The seals are made-up geometry, never real script.
IV, IV_D, IV_L = hexc("EDE3CD"), hexc("BFB08F"), hexc("FBF6E9")
INKC, INKC_L = hexc("20262E"), hexc("38424E")
BRS, BRS_D, BRS_L = hexc("D9A441"), hexc("95682A"), hexc("F4CF7A")
AQ, AQ_L, AQ_D = hexc("22C7C0"), hexc("A8FFF3"), hexc("0E7F82")
YSK, YSK_D = hexc("D89B6A"), hexc("B0744A")
PAP, PAP_D = hexc("F7F1E1"), hexc("D2C5A5")
COPPER = hexc("B8643A")


def glyph(P, F, s=1.0, col=None, seed=0):
    """nine-point seal: ring, turned square and a centre mark"""
    c = col or AQ
    pts = [(math.cos(math.radians(a * 45)) * .2 * s, math.sin(math.radians(a * 45)) * .2 * s) for a in range(8)]
    for i in range(8): a, b = pts[i], pts[(i + 1) % 8]; seg(P, (a[0], 0, a[1]), (b[0], 0, b[1]), .022 * s, .022 * s, c, 4, F)
    o = seed % 2
    for i in range(4): a, b = pts[(i * 2 + o) % 8], pts[(i * 2 + 2 + o) % 8]; seg(P, (a[0], 0, a[1]), (b[0], 0, b[1]), .016 * s, .016 * s, c, 4, F)
    plate(P, [(0, -.055 * s), (.05 * s, 0), (0, .055 * s), (-.05 * s, 0)], -.014, .014, c, F)


def slip(P, F, w=.1, h=.24, col=None, ink=None):
    """paper seal strip"""
    plate(P, [(-w / 2, 0), (w / 2, 0), (w / 2, h), (0, h + w * .35), (-w / 2, h)], -.008, .008, col or PAP, F, PAP_D)
    k = ink or AQ_D
    for z, q in ((.2, .6), (.42, .36), (.62, .6)): box(P, (0, -.011, h * z), (w * q, .008, h * .07), k, F)
    box(P, (0, -.011, h * .42), (w * .12, .008, h * .62), k, F)


def y_body(P, coat=True, armour=False, sash=None, bare=False):
    """fitted jacket with a high collar over wide trousers; the long coat opens at the front"""
    for s in (-1, 1): loft(P, [(.12, .25, .3, s * .135, 0), (.26, .28, .35, s * .14, 0), (.44, .25, .34, s * .115, 0)], [INKC, INKC_L])
    c = YSK if bare else IV
    loft(P, [(.42, .42, .33, 0, 0), (.6, .44, .33, 0, 0), (.78, .5, .36, 0, 0), (.87, .3, .25, 0, 0)], [c, c, c if bare else IV_L])
    if bare:
        for s in (-1, 1): plate(P, mirror_pts([(.015, .78), (.2, .77), (.19, .67), (.03, .655)], s), -.196, -.13, shade(YSK, 1.09))
        for z in (.52, .58): box(P, (0, -.172, z), (.16, .02, .012), YSK_D)
    else:
        plate(P, [(-.21, .83), (-.1, .86), (.13, .5), (.02, .46)], -.2, -.14, TEAM, None, TEAM_D)
        for i in range(3): box(P, (-.085 + i * .068, -.207, .745 - i * .105), (.05, .02, .022), BRS_L)
    if coat:
        for s in (-1, 1):
            plate(P, mirror_pts([(.07, .46), (.25, .48), (.36, .12), (.2, .08)], s), -.215, -.175, IV, None, TEAM)
            plate(P, [(-.17, .48), (.17, .48), (.23, .1), (-.23, .1)], -.02, .02, IV, T(s * .255, .01, 0, rz=90), TEAM)
        plate(P, [(-.25, .5), (.25, .5), (.37, .1), (.19, .05), (0, .15), (-.19, .05), (-.37, .1)], .175, .215, IV, None, TEAM)
    loft(P, [(.43, .47, .375, 0, 0), (.5, .46, .37, 0, 0)], sash or TEAM_D); loft(P, [(-.02, .1, .1, 0, 0), (.02, .1, .1, 0, 0)], BRS, 8, T(0, -.2, .465, rx=90))
    if armour:
        loft(P, [(.56, .48, .37, 0, 0), (.7, .54, .41, 0, 0), (.82, .48, .36, 0, 0)], [BRS_D, BRS], 8); glyph(P, T(0, -.222, .69), .62)
    if not bare:
        for s in (-1, 1): plate(P, mirror_pts([(.03, .82), (.19, .81), (.25, .98), (.13, .94)], s), -.19, .16, IV_L, None, TEAM)


def y_head(P, z=HZ, skin=None, mark=True, iris=None):
    """sharp jaw, level brows; a small seal under one eye"""
    c = skin or YSK; d = shade(c, .78)
    loft(P, [(z - .02, .3, .32, 0, -.03), (z + .1, .47, .44, 0, -.01), (z + .42, .51, .48, 0, 0)], c)
    for s in (-1, 1):
        box(P, (s * .265, .02, z + .2), (.045, .1, .13), d)
        plate(P, mirror_pts([(.045, z + .15), (.19, z + .17), (.215, z + .25), (.05, z + .225)], s), -.262, -.2, WHITE); plate(P, mirror_pts([(.07, z + .15), (.14, z + .16), (.145, z + .243), (.075, z + .232)], s), -.272, -.2, iris or AQ_D)
        plate(P, mirror_pts([(.03, z + .245), (.225, z + .295), (.23, z + .33), (.035, z + .285)], s), -.28, -.2, HAIR)
    box(P, (0, -.25, z + .13), (.04, .05, .055), d); box(P, (.015, -.235, z + .065), (.1, .02, .016), hexc("7A3F2E"))
    if mark: plate(P, [(.13, z + .13), (.155, z + .095), (.13, z + .06), (.105, z + .095)], -.252, -.2, AQ)


def spikes(P, t, col, seed=1, n=9, L=.2, lean=0):
    """layered blades of hair"""
    R = rnd(seed); loft(P, [(t - .12, .55, .5, 0, .03), (t + .02, .53, .49, 0, .01), (t + .09, .32, .3, 0, .02)], col)
    loft(P, [(t - .3, .5, .16, 0, .2), (t - .05, .55, .22, 0, .16)], col)
    for i in range(n):
        a = 360 * i / n + R.uniform(-9, 9); r = .17; k = L * R.uniform(.8, 1.25)
        loft(P, [(0, .17, .13, 0, 0), (k * .55, .12, .09, .02, 0), (k, .008, .008, .05, 0)], shade(col, R.uniform(.9, 1.5)), 4, T(math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r, t + .0, rz=a, ry=44 + lean))
    for x, k in ((-.17, .16), (-.06, .2), (.06, .15), (.17, .19)): plate(P, [(x - .065, t + .03), (x + .065, t + .03), (x + .03, t - k)], -.285, -.235, shade(col, 1.25))


def y_hand(n, x, y, z, arm=None, sleeve=None, cuff=None, skin=None):
    P = Part(n, arm or (x, y, z))
    if arm: m = ((arm[0] * .45 + x * .55) * 1.06, arm[1] * .5 + y * .5 + .03, arm[2] * .5 + z * .5 - .02); chain(P, [arm, m, (x, y + .04, z + .02)], [.17, .155, .13], sleeve or IV, 5)
    box(P, (x, y, z), (.14, .14, .14), skin or YSK)
    if cuff: loft(P, [(z + .06, .175, .175, x, y), (z + .12, .18, .18, x, y)], cuff)
    return P


def y_foot(n, x, y=-.03):
    P = Part(n, (x, 0, .1)); loft(P, [(0, .2, .31, x, y), (.035, .2, .31, x, y)], BRS_D); loft(P, [(.035, .19, .29, x, y), (.1, .18, .24, x, y + .02), (.2, .19, .2, x, y + .05)], INKC_L); loft(P, [(.15, .21, .22, x, y + .05), (.19, .21, .22, x, y + .05)], BRS); return P


def yparts(): return Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ))
def yfeet(): return [y_foot("FootL", .15), y_foot("FootR", -.15)]


# ---------------------------------------------------------------- the eight disciplines
def y_warrior():
    """cord boxer: bare chest, brass-bound fists, headband of sacred cord"""
    B, H = yparts(); y_body(B, False, False, TEAM, True); y_head(H); t = HZ + .42; spikes(H, t, HAIR, 3, 9, .17)
    for s in (-1, 1): glyph(B, T(s * .0, .19, .68), .7, AQ_D) if s > 0 else None; plate(B, mirror_pts([(.04, .46), (.18, .46), (.2, .16), (.07, .2)], s), -.215, -.185, TEAM, None, BRS)
    loft(H, [(t - .13, .575, .54, 0, 0), (t - .06, .575, .54, 0, 0)], IV_L); [seg(H, (x, -.28, t - .13), (x + .05, -.28, t - .06), .02, .02, TEAM, 4) for x in (-.2, -.08, .04, .16)]
    for a, L in ((-30, .34), (-6, .42)): plate(H, [(-.03, 0), (.03, 0), (.045, -L), (-.02, -L + .05)], -.012, .012, IV_L, T(.07, .29, t - .1, rx=34, ry=a), TEAM)
    out = []
    for n, s, y, z in (("HandR", -1, -.42, .62), ("HandL", 1, -.28, .74)):
        P = y_hand(n, s * .33, y, z, (s * .27, 0, .76), YSK, None); x = s * .33
        loft(P, [(-.1, .2, .2, 0, 0), (.06, .215, .215, 0, 0), (.13, .17, .17, 0, 0)], BRS, 6, T(x, y, z, rx=90)); [loft(P, [(q, .235, .235, 0, 0), (q + .03, .235, .235, 0, 0)], IV_L, 6, T(x, y, z, rx=90)) for q in (-.07, -.01)]
        glyph(P, T(x, y - .14, z), .42, AQ_L); out.append(P)
    for s in (-1, 1): loft(B, [(.0, .2, .2, 0, 0), (.07, .2, .2, 0, 0)], BRS, 6, T(s * .29, .0, .68, ry=s * 24))
    return [B, H] + out + yfeet()


def y_archer():
    """seal caster: deep hood, half mask, a fan of cards in flight"""
    B, H = yparts(); y_body(B); y_head(H, mark=False); t = HZ + .42
    loft(H, [(HZ - .04, .5, .22, 0, .17), (HZ + .2, .6, .3, 0, .14), (t, .6, .56, 0, .0), (t + .13, .46, .44, 0, .05), (t + .22, .14, .16, 0, .16)], IV); plate(H, [(-.3, t - .1), (0, t + .0), (.3, t - .1), (.25, t + .12), (0, t + .2), (-.25, t + .12)], -.31, -.2, IV, None, TEAM)
    for s in (-1, 1): plate(H, mirror_pts([(.235, HZ + .0), (.31, HZ + .04), (.31, t), (.25, t - .06)], s), -.27, .1, IV, None, TEAM)
    plate(H, [(-.215, HZ + .12), (0, HZ + .145), (.215, HZ + .12), (.13, HZ - .035), (-.13, HZ - .035)], -.285, -.2, INKC, None, BRS); plate(H, [(0, HZ + .01), (.03, HZ + .05), (0, HZ + .09), (-.03, HZ + .05)], -.3, -.2, AQ)
    R, L = y_hand("HandR", -.42, -.32, .72, (-.26, 0, .76), None, TEAM), y_hand("HandL", .36, -.22, .5, (.26, 0, .76), None, TEAM)
    for i in range(5): slip(R, T(-.42, -.36, .76, ry=-52 + i * 26) @ T(0, -.01 * i, .06), .1, .25)
    for i, (x, y, z, a) in enumerate(((.62, -.3, .62, 20), (.7, -.12, .92, -14), (.58, .1, 1.2, 28))): slip(L, T(x, y, z, rz=12, ry=a), .1, .2, None, AQ);
    for x in (-.14, 0, .14): slip(B, T(x, -.235, .22, rx=-6), .09, .18)
    return [B, H, R, L] + yfeet()


def y_defender():
    """living effigy: a tall guard of straw rope and brass plates, one burning seal for a face"""
    B, H = yparts(); K = hexc("C9A55E"); KD = hexc("97763A")
    for s in (-1, 1): loft(B, [(.12, .26, .28, s * .15, 0), (.44, .24, .28, s * .12, 0)], KD, 7)
    for i in range(9): z = .36 + i * .058; w = .5 + .14 * math.sin(i / 8 * 2.2); loft(B, [(z, w, w * .74, 0, 0), (z + .05, w * 1.02, w * .76, 0, 0)], K if i % 2 else shade(K, .86), 9)
    plate(B, [(-.2, .8), (.2, .8), (.24, .55), (0, .42), (-.24, .55)], -.29, -.2, BRS, None, BRS_D); glyph(B, T(0, -.305, .64), .8, AQ_L)
    for s in (-1, 1): loft(B, [(0, .34, .34, 0, 0), (.1, .32, .32, 0, 0), (.18, .16, .16, 0, 0)], [BRS, BRS_D], 7, T(s * .33, 0, .78, ry=s * 30)); [slip(B, T(s * (.3 + k * .07), -.2, .62 - k * .04, rz=s * 20, rx=180), .09, .2) for k in range(2)]
    loft(H, [(HZ, .34, .34, 0, 0), (HZ + .1, .5, .48, 0, 0), (HZ + .36, .5, .48, 0, 0), (HZ + .48, .3, .3, 0, 0)], [K, shade(K, .9), K], 8)
    plate(H, [(-.2, HZ + .06), (.2, HZ + .06), (.23, HZ + .4), (0, HZ + .5), (-.23, HZ + .4)], -.3, -.2, PAP, None, BRS); glyph(H, T(0, -.315, HZ + .26), 1.0, AQ)
    for a in range(-60, 61, 24): loft(H, [(0, .07, .05, 0, 0), (.24, .01, .01, 0, 0)], KD, 4, T(0, .04, HZ + .44, ry=a))
    loft(H, [(HZ + .4, .56, .53, 0, 0), (HZ + .45, .56, .53, 0, 0)], TEAM, 8)
    R, L = Part("HandR", (-.3, 0, .76)), Part("HandL", (.3, 0, .76))
    for P, s in ((R, -1), (L, 1)): chain(P, [(s * .33, 0, .74), (s * .47, -.1, .6), (s * .4, -.34, .5)], [.2, .18, .17], K, 7); loft(P, [(-.05, .21, .21, 0, 0), (.08, .21, .21, 0, 0)], BRS, 7, T(s * .42, -.27, .53, rx=70)); box(P, (s * .39, -.38, .5), (.17, .17, .17), KD)
    F = T(.12, -.52, .5, rz=6); plate(L, [(-.34, -.42), (.34, -.42), (.38, .3), (0, .5), (-.38, .3)], -.04, .04, INKC, F, BRS); plate(L, [(-.27, -.35), (.27, -.35), (.3, .26), (0, .41), (-.3, .26)], -.06, -.03, IV, F, TEAM); glyph(L, F @ T(0, -.075, .0), 1.25, AQ)
    return [B, H, R, L] + [y_foot("FootL", .16), y_foot("FootR", -.16)]


def sealed_blade(P, M, k=1.0):
    """long straight sword wrapped in vow cords, the edge glows where the wrapping is torn"""
    loft(P, [(-.34 * k, .055, .055, 0, 0), (.04 * k, .055, .055, 0, 0)], TEAM_D, 6, M); loft(P, [(-.4 * k, .09, .09, 0, 0), (-.34 * k, .09, .09, 0, 0)], BRS, 6, M)
    loft(P, [(-.02, .2, .2, 0, 0), (.02, .2, .2, 0, 0)], BRS, 8, M @ T(0, 0, .06 * k)); plate(P, [(-.05 * k, .08 * k), (.05 * k, .08 * k), (.065 * k, 1.02 * k), (-.03 * k, 1.24 * k), (-.06 * k, 1.0 * k)], -.022, .022, STEEL, M, AQ_L)
    for i in range(4): loft(P, [((.14 + i * .1) * k, .135 * k, .07, 0, 0), ((.18 + i * .1) * k, .135 * k, .07, 0, 0)], IV_L, 4, M @ T(ry=10 if i % 2 else -10))
    slip(P, M @ T(.0, -.045, .56 * k), .1, .2)


def y_swordsman():
    """oath blade: long hair in a high tail, one sleeve off, a sword that is never fully unwrapped"""
    B, H = yparts(); y_body(B, True); y_head(H, mark=True); t = HZ + .42; loft(H, [(t - .12, .55, .52, 0, 0), (t + .03, .52, .49, 0, .01), (t + .1, .3, .3, 0, .04)], HAIR); loft(H, [(HZ + .12, .53, .2, 0, .17), (t, .55, .24, 0, .15)], HAIR)
    for x, k in ((-.2, .3), (-.12, .14), (.02, .12), (.14, .17), (.22, .34)): plate(H, [(x - .05, t + .02), (x + .05, t + .02), (x + .02, t - k)], -.285, -.24, shade(HAIR, 1.3))
    loft(H, [(t + .07, .16, .16, 0, .1), (t + .13, .16, .16, 0, .1)], BRS, 6); chain(H, [(0, .1, t + .12), (.02, .28, t + .2), (.08, .44, t - .02), (.1, .42, t - .36), (.16, .5, t - .62)], [.14, .19, .17, .12, .01], HAIR, 6)
    R, L = y_hand("HandR", -.44, -.26, .54, (-.27, 0, .77), YSK, BRS), y_hand("HandL", .36, -.2, .46, (.27, 0, .77), None, TEAM); [loft(R, [(q, .18, .18, 0, 0), (q + .03, .18, .18, 0, 0)], AQ_D, 6, T(-.36, -.1, .66, ry=40)) for q in (-.05, .03)]
    sealed_blade(R, T(-.44, -.26, .54, rx=34, ry=-26), .98); seg(B, (.1, -.14, .5), (.56, .34, .34), .07, .06, INKC, 6); loft(B, [(0, .09, .09, 0, 0), (.05, .09, .09, 0, 0)], BRS, 6, T(.14, -.12, .49, ry=65))
    return [B, H, R, L] + yfeet()


def y_catapult():
    """resonance player: a tall standing fiddle whose bow throws rings of sound"""
    B, H = yparts(); y_body(B, True, False, TEAM); y_head(H); t = HZ + .42; loft(H, [(t - .1, .55, .52, 0, 0), (t + .04, .52, .49, 0, 0), (t + .11, .3, .3, 0, .02)], INKC_L)
    for s in (-1, 1): chain(H, [(s * .25, .0, t - .02), (s * .31, -.04, HZ + .16), (s * .27, -.1, HZ - .12)], [.15, .15, .03], INKC_L, 5)
    plate(H, [(-.25, t - .0), (-.08, t + .04), (.25, t + .0), (.24, t - .1), (.02, t - .07), (-.24, t - .17)], -.29, -.24, shade(INKC_L, 1.2)); loft(H, [(-.02, .24, .24, 0, 0), (.02, .24, .24, 0, 0)], BRS, 8, T(.27, -.0, t - .0, ry=90)); glyph(H, T(.3, 0, t, rz=90), .45, AQ)
    L, R = y_hand("HandL", .2, -.38, .86, (.26, 0, .77), None, TEAM), y_hand("HandR", -.36, -.42, .5, (-.26, 0, .76), None, TEAM); M = T(.14, -.42, .0, ry=6)
    loft(L, [(.06, .22, .16, 0, 0), (.16, .4, .24, 0, 0), (.34, .42, .24, 0, 0), (.46, .18, .15, 0, 0)], [COPPER, shade(COPPER, 1.15), COPPER], 8, M); loft(L, [(-.01, .2, .2, 0, 0), (.01, .2, .2, 0, 0)], PAP, 10, M @ T(0, -.125, .26, rx=90)); glyph(L, M @ T(0, -.14, .26), .55, AQ_D)
    loft(L, [(.44, .06, .06, 0, 0), (1.42, .05, .05, 0, 0), (1.56, .1, .1, .03, 0), (1.64, .02, .02, .08, 0)], INKC, 6, M); [seg(L, (-.1, 0, z), (.1, 0, z), .03, .03, BRS, 5, M) for z in (1.28, 1.4)]; [seg(L, (x, -.13, .2), (x, -.04, 1.36), .01, .01, AQ_L, 4, M) for x in (-.03, .03)]
    chain(R, [(-.6, -.5, .44), (-.34, -.52, .5), (.3, -.58, .52), (.52, -.52, .46)], [.025, .03, .03, .02], BRS_D, 5); seg(R, (-.58, -.52, .42), (.5, -.55, .44), .012, .012, IV_L, 4)
    for r, x in ((.26, .0), (.4, .12)):
        for a in range(-50, 51, 20): q, w = math.radians(a), math.radians(a + 20); seg(L, (-.45 - x - math.cos(q) * r * .6, -.56, .9 + math.sin(q) * r), (-.45 - x - math.cos(w) * r * .6, -.56, .9 + math.sin(w) * r), .03, .03, AQ, 4)
    return [B, H, L, R] + yfeet()


# ---------------------------------------------------------------- folded beasts: paper lions, creased like origami
def fold(P, pts, tip, col, M=None):
    """sharp faceted pyramid over a polygon"""
    n = len(pts); P.add([*pts, tip], [list(range(n))[::-1]] + [[i, (i + 1) % n, n] for i in range(n)], [PAP_D] + [shade(col, (1.0, .84, 1.06, .9, .97, .8)[i % 6]) for i in range(n)], M)


def paper_lion(war=False):
    B, H = Part("MountBody", (0, 0, .55)), Part("MountHead", (0, -.5, .95)); c = PAP
    loft(B, [(-.56, .3, .38, 0, .8), (-.36, .6, .62, 0, .82), (.1, .44, .48, 0, .74), (.44, .54, .56, 0, .76), (.62, .2, .26, 0, .82)], [c, PAP_D, c, PAP_D], 6, ALONG)
    for s in (-1, 1):
        fold(B, [(s * .2, -.42, .6), (s * .2, -.1, .62), (s * .22, -.12, .98), (s * .2, -.44, 1.0)], (s * .44, -.28, .8), c); fold(B, [(s * .18, .2, .56), (s * .18, .54, .6), (s * .18, .5, .98), (s * .18, .2, .94)], (s * .4, .38, .76), c)
        glyph(B, T(s * .345, .02, .78, rz=s * 90), .6, AQ)
    chain(B, [(0, .58, .9), (0, .84, 1.06), (0, .94, 1.34)], [.09, .07, .05], c, 4); [plate(B, [(-.03, 0), (.05, .1), (.02, .36), (-.08, .12)], -.02, .02, TEAM if i % 2 else AQ_L, T(0, .93, 1.28, rz=90, ry=-30 + i * 30)) for i in range(4)]
    loft(H, [(.42, .44, .46, 0, 1.06), (.64, .52, .5, 0, 1.1), (.84, .34, .32, 0, 1.03), (1.0, .26, .22, 0, .98)], [c, c, PAP_D], 6, ALONG); loft(H, [(.99, .14, .09, 0, 1.03), (1.03, .1, .06, 0, 1.03)], INKC, 4, ALONG)
    for i in range(12):                              # mane: two rows of folded blades
        a = i * 30; r = math.radians(a); M = T(0, -.52, 1.09) @ T(ry=a) @ T(0, 0, .2, rx=34)
        plate(H, [(-.1, 0), (.1, 0), (.05, .22), (0, .36), (-.05, .22)], -.02, .02, TEAM if i % 2 else IV, M, TEAM_D if i % 2 else PAP_D)
        plate(H, [(-.07, 0), (.07, 0), (0, .24)], -.05, -.02, BRS if i % 2 else AQ_D, M)
    for s in (-1, 1): plate(H, mirror_pts([(-.07, -.02), (.07, .03), (.08, .07), (-.05, .05)], s), -.02, .03, AQ, T(s * .15, -.79, 1.14, rz=s * 34)); fold(H, [(s * .1, -.6, 1.3), (s * .25, -.6, 1.26), (s * .2, -.5, 1.28)], (s * .24, -.58, 1.48), c)
    plate(H, [(-.1, 0), (.1, 0), (.06, -.07), (0, -.03), (-.06, -.07)], -.03, .03, IV_L, T(0, -.97, .89))
    drape(B, -.22, .26, .35, 1.06, .7, TEAM, BRS)
    if war:
        plate(H, [(-.12, -.1), (.12, -.1), (.15, .1), (0, .28), (-.15, .1)], -.03, .03, BRS, T(0, -.77, 1.24, rx=-30), BRS_D); glyph(H, T(0, -.81, 1.26, rx=-30), .5, AQ_L)
        for s in (-1, 1):
            for i in range(3): plate(B, [(-.15, -.14), (.15, -.14), (.17, .1), (0, .18), (-.17, .1)], -.02, .02, BRS if i % 2 else INKC, T(s * (.4 - i * .01), -.32 + i * .3, .84, rz=s * 90, rx=-10), BRS_D)
            for i in range(4): plate(B, [(0, 0), (.1, .05), (.18, .42 - i * .05), (.02, .3 - i * .04)], -.014, .014, IV if i % 2 else AQ_L, T(s * .26, .1 + i * .1, 1.0, rz=90 if s > 0 else -90) @ T(ry=14 + i * 16, rx=-26), TEAM)
    L = legs4(.2, -.34, .38, .66, .17, c, None, .2, BRS if war else TEAM)
    for P in L: x, y = P.pivot.x, P.pivot.y; [box(P, (x + d * .06, y - .14, .03), (.035, .07, .05), BRS_D) for d in (-1, 0, 1)]
    return [B, H] + L


def y_mounted(ps, war):
    ps = lift(ps, .86, .04)
    for s, n in ((1, "FootL"), (-1, "FootR")): f = y_foot(n, 0); M = T(s * .42, -.02, .56); f.v = [M @ v for v in f.v]; f.pivot = M @ f.pivot; ps.append(f)
    return paper_lion(war) + ps


def y_rider():
    B, H = yparts(); y_body(B, False, False, TEAM); y_head(H); spikes(H, HZ + .42, hexc("4A3A34"), 8, 8, .16, 12)
    plate(H, [(-.27, 0), (.27, 0), (.25, .1), (0, .07), (-.25, .1)], -.02, .02, BRS, T(0, -.3, HZ + .38, rx=-10), BRS_D); [loft(H, [(-.02, .15, .15, 0, 0), (.025, .15, .15, 0, 0)], AQ, 8, T(s * .11, -.315, HZ + .43, rx=80)) for s in (-1, 1)]       # goggles pushed up
    R, L = y_hand("HandR", -.42, -.2, .56, (-.26, 0, .77), None, TEAM), y_hand("HandL", .28, -.34, .46, (.26, 0, .77), None, TEAM); M = T(-.42, -.2, .56, rx=30, ry=-14)
    loft(R, [(-.5, .045, .045, 0, 0), (.6, .05, .05, 0, 0)], INKC, 6, M); [plate(R, [(0, .56), (s * .05, .6), (s * .16, .8), (s * .05, .76), (0, 1.06)], -.02, .02, STEEL if s > 0 else STEEL_D, M, AQ_L) for s in (-1, 1)]; plate(R, [(0, .5), (-.3, .46), (-.24, .36), (-.34, .28), (0, .3)], -.008, .008, TEAM, M @ T(rz=60), BRS)
    return y_mounted([B, H, R, L], False)


def y_knight():
    B, H = yparts(); y_body(B, False, True); y_head(H); t = HZ + .42; loft(H, [(t - .1, .58, .55, 0, 0), (t + .0, .58, .55, 0, 0)], BRS); loft(H, [(t, .55, .52, 0, 0), (t + .12, .46, .44, 0, .02), (t + .2, .2, .2, 0, .04)], [INKC, INKC_L]); loft(H, [(HZ + .02, .56, .14, 0, .22), (t, .58, .16, 0, .2)], INKC)
    for s in (-1, 1): plate(H, mirror_pts([(.0, 0), (.1, .04), (.2, .3), (.34, .46), (.14, .36), (.02, .16)], s), -.02, .02, BRS, T(s * .2, -.16, t, rz=s * 16), BRS_L)
    plate(H, [(-.08, t - .1), (0, t - .15), (.08, t - .1), (0, t + .16)], -.33, -.27, AQ, None, BRS_L); chain(H, [(0, .12, t + .16), (0, .34, t + .22), (0, .52, t - .06), (0, .5, t - .4)], [.1, .15, .12, .01], TEAM, 5)
    for s in (-1, 1): [plate(B, [(-.15, .06), (.15, .06), (.17, -.08), (-.17, -.08)], -.02, .02, BRS if i % 2 else INKC, T(s * (.29 + i * .05), 0, .84 - i * .08, rz=90, rx=-34 * s), BRS_D) for i in range(3)]
    plate(B, [(-.24, .8), (.24, .8), (.42, .06), (.16, .16), (0, .0), (-.16, .16), (-.42, .06)], -.015, .015, TEAM, T(0, .24, 0, rx=12), BRS)
    R, L = y_hand("HandR", -.46, -.22, .58, (-.28, 0, .78), INKC, BRS), y_hand("HandL", .28, -.34, .46, (.28, 0, .78), INKC, BRS); sealed_blade(R, T(-.46, -.22, .58, rx=26, ry=-20), 1.12)
    return y_mounted([B, H, R, L], True)


# ---------------------------------------------------------------- the two masters
def y_legs(P, top=.95, w=.27, x=.19):
    for s in (-1, 1): loft(P, [(.16, w * .8, w * .9, s * x, 0), (.5, w * .95, w * 1.1, s * x, -.02), (top, w * 1.1, w * 1.25, s * x * .8, 0)], [INKC_L, INKC], 6)


def y_boot(n, x, k=1.3):
    P = y_foot(n, 0); M = T(x, 0, 0, s=k); P.v = [M @ v for v in P.v]; P.pivot = M @ P.pivot; return P


def loom_blade(P, M, k=1.0):
    """heddle blade: long curved brass wing with a glowing warp of threads"""
    o = [(0, 0), (.1, .1), (.2, .55), (.18, 1.0), (.02, 1.5), (.04, 1.0), (.02, .5)]; plate(P, [(x * k, z * k) for x, z in o], -.022, .022, BRS, M, BRS_L)
    plate(P, [(x * k, z * k) for x, z in ((.05, .2), (.13, .52), (.12, .94), (.06, 1.2), (.075, .9), (.05, .5))], -.034, .034, AQ_L, M, AQ); loft(P, [(-.06, .12, .12, 0, 0), (.05, .15, .15, 0, 0)], INKC, 6, M)


def y_giant():
    """the Weaver: tall young duellist, silver-teal braid, six loom blades spread behind her like wings"""
    B, H = Part("Body", (0, 0, .9)), Part("Head", (0, 0, 1.86)); HB, HBL = hexc("1B5D66"), hexc("2F8B92"); y_legs(B)
    loft(B, [(.86, .46, .36, 0, 0), (1.08, .38, .3, 0, 0), (1.34, .54, .38, 0, 0), (1.62, .56, .36, 0, 0), (1.78, .26, .24, 0, 0)], [INKC, IV, IV, IV_L], 6)
    plate(B, [(-.2, 1.7), (-.08, 1.74), (.17, 1.12), (.04, 1.06)], -.25, -.16, TEAM, None, BRS); loft(B, [(1.04, .46, .37, 0, 0), (1.18, .43, .345, 0, 0)], TEAM_D, 6); loft(B, [(-.02, .17, .17, 0, 0), (.03, .17, .17, 0, 0)], BRS, 8, T(0, -.19, 1.11, rx=90)); glyph(B, T(0, -.225, 1.11), .42, AQ_L)
    for s in (-1, 1):
        plate(B, mirror_pts([(.06, 1.1), (.26, 1.12), (.56, .3), (.36, .18), (.24, .34)], s), -.26, -.215, IV, None, TEAM); plate(B, [(-.19, 1.12), (.19, 1.12), (.36, .26), (.1, .16), (-.3, .24)], -.022, .022, IV, T(s * .3, .03, 0, rz=90, rx=-9 * s), TEAM)
        plate(B, mirror_pts([(.1, 1.7), (.3, 1.66), (.46, 1.98), (.24, 1.9)], s), -.16, .2, IV_L, None, TEAM); loft(B, [(0, .34, .32, 0, 0), (.1, .3, .28, 0, 0), (.22, .1, .1, 0, 0)], [BRS, BRS_D], 6, T(s * .36, 0, 1.58, ry=s * 52))
    plate(B, [(-.28, 1.14), (.28, 1.14), (.58, .24), (.3, .32), (.0, .12), (-.3, .32), (-.58, .24)], .2, .245, IV, T(rx=4), TEAM); glyph(B, T(0, .24, .74, rx=4), 1.5, AQ)
    # the frame that carries the blades
    loft(B, [(-.03, .5, .5, 0, 0), (.03, .5, .5, 0, 0)], INKC, 9, T(0, .3, 1.42, rx=90)); loft(B, [(-.045, .3, .3, 0, 0), (.045, .3, .3, 0, 0)], BRS, 9, T(0, .3, 1.42, rx=90))
    for s in (-1, 1):
        for a, k in ((34, 1.0), (72, 1.08), (112, .94)): loom_blade(B, T(0, .36, 1.42) @ T(ry=s * a) @ T(0, 0, .34) @ (Matrix.Identity(4) if s > 0 else Matrix.Scale(-1, 4, (1, 0, 0))), k)
        for r in (.72, 1.0, 1.28):
            pts = [(s * math.sin(math.radians(a)) * r, .36, 1.42 + math.cos(math.radians(a)) * r) for a in (36, 74, 114)]; chain(B, pts, [.014] * 3, AQ_L, 4)        # threads strung between them
    # head
    M0 = T(0, 0, 1.86 - HZ * 1.12, s=1.12); P = Part("h"); y_head(P, iris=AQ); t = HZ + .42; loft(P, [(t - .12, .55, .52, 0, 0), (t + .03, .52, .5, 0, .01), (t + .11, .3, .3, 0, .03)], [HB, HBL]); loft(P, [(HZ + .06, .5, .16, 0, .2), (t, .56, .22, 0, .16)], HB)
    for x, k in ((-.24, .38), (-.15, .2), (-.04, .11), (.1, .16), (.19, .26), (.25, .4)): plate(P, [(x - .055, t + .04), (x + .055, t + .04), (x + .02, t - k)], -.288, -.238, HBL)
    plate(P, [(-.24, t - .02), (0, t + .02), (.24, t - .02), (.3, t + .18), (.13, t + .1), (0, t + .34), (-.13, t + .1), (-.3, t + .18)], -.315, -.275, BRS, None, BRS_L); plate(P, [(0, t + .03), (.04, t + .1), (0, t + .19), (-.04, t + .1)], -.33, -.3, AQ_L)
    H.add(P.v, P.f, P.c, M0)
    bp = [(0, .22, 2.28), (.1, .46, 2.2), (.26, .6, 1.8), (.3, .62, 1.3), (.42, .66, .8), (.5, .72, .5)]; chain(H, bp, [.16, .2, .19, .17, .13, .02], HB, 6); [loft(H, [(-.035, .21, .21, 0, 0), (.035, .21, .21, 0, 0)], BRS, 6, T(*p)) for p in (bp[2], bp[3], bp[4])]
    R, L = Part("HandR", (-.36, 0, 1.56)), Part("HandL", (.36, 0, 1.56))
    for P, s, e, w in ((R, -1, (-.56, -.06, 1.24), (-.6, -.44, 1.42)), (L, 1, (.56, -.04, 1.2), (.46, -.42, 1.02))):
        chain(P, [(s * .36, 0, 1.56), e, w], [.2, .17, .13], IV, 6); box(P, w, (.15, .15, .15), YSK); loft(P, [(-.06, .2, .2, 0, 0), (.06, .2, .2, 0, 0)], BRS, 6, T(*[(a * .25 + b * .75) for a, b in zip(e, w)], rx=70)); [seg(P, (w[0] + k * .045, w[1] - .06, w[2] + .02), (w[0] + k * .1, w[1] - .2, w[2] + .1 - abs(k) * .02), .035, .025, YSK, 4) for k in (-1, 0, 1)]
    for a, b in (((-.7, -.64, 1.52), (.36, -.62, 1.12)), ((-.6, -.64, 1.54), (.46, -.62, 1.13)), ((-.5, -.64, 1.52), (.56, -.62, 1.12))): seg(R, a, b, .012, .012, AQ_L, 4)      # cat's cradle
    return [B, H, R, L, y_boot("FootL", .2), y_boot("FootR", -.2)]


def bell(P, M, w, h, col=None, n=10):
    c = col or BRS; loft(P, [(0, w, w, 0, 0), (h * .08, w * .98, w * .98, 0, 0), (h * .2, w * .84, w * .84, 0, 0), (h * .7, w * .7, w * .7, 0, 0), (h * .9, w * .48, w * .48, 0, 0), (h, w * .2, w * .2, 0, 0)], [BRS_L, c, c, c, BRS_D], n, M, (INKC, None))
    for z in (.3, .62): loft(P, [(h * z, w * .84, w * .84, 0, 0), (h * (z + .05), w * .83, w * .83, 0, 0)], BRS_D, n, M)
    loft(P, [(h, w * .1, w * .1, 0, 0), (h * 1.1, w * .2, w * .2, 0, 0), (h * 1.2, w * .08, w * .08, 0, 0)], BRS_D, 6, M)


NIGHT, NIGHT_L, NIGHT_D = hexc("26305E"), hexc("46559A"), hexc("171D3D")
AMB, AMB_L = hexc("E8932A"), hexc("FFE0A0")
FAIR, FAIR_D = hexc("EBBE98"), hexc("C98F68")


def y_idol(P, z=HZ):
    """the leading man's face: narrow jaw, long amber eyes with lashes, a mole under the left one"""
    loft(P, [(z - .05, .2, .24, 0, -.07), (z + .05, .36, .36, 0, -.035), (z + .16, .46, .44, 0, -.01), (z + .42, .5, .48, 0, 0)], FAIR)
    for s in (-1, 1):
        box(P, (s * .248, .02, z + .2), (.04, .09, .13), FAIR_D)
        plate(P, mirror_pts([(.04, z + .165), (.1, z + .148), (.18, z + .165), (.225, z + .232), (.13, z + .252), (.045, z + .222)], s), -.256, -.2, WHITE)
        plate(P, mirror_pts([(.075, z + .158), (.105, z + .15), (.15, z + .16), (.155, z + .24), (.12, z + .248), (.078, z + .235)], s), -.266, -.2, AMB); box(P, (s * .115, -.268, z + .198), (.032, .012, .05), BLACK); box(P, (s * .098, -.274, z + .224), (.022, .01, .022), WHITE)
        plate(P, mirror_pts([(.035, z + .222), (.13, z + .25), (.215, z + .236), (.262, z + .275), (.2, z + .268), (.12, z + .275), (.04, z + .245)], s), -.276, -.2, NIGHT_D)          # upper lash, flicked at the corner
        plate(P, mirror_pts([(.05, z + .296), (.14, z + .318), (.235, z + .306), (.14, z + .334), (.05, z + .309)], s), -.272, -.2, NIGHT_D)
    plate(P, [(0, z + .19), (.022, z + .115), (0, z + .1), (-.022, z + .115)], -.285, -.2, FAIR_D); plate(P, [(-.055, z + .052), (.03, z + .046), (.075, z + .066), (.0, z + .06)], -.247, -.18, hexc("A8524A")); box(P, (.165, -.245, z + .118), (.02, .03, .02), NIGHT_D)


def y_mane(P, z=HZ):
    """midnight hair to the waist, half tied, one golden lock; long fringe parted to the side"""
    t = z + .42; loft(P, [(t - .1, .56, .52, 0, .02), (t + .04, .56, .54, 0, .02), (t + .14, .45, .44, 0, .03), (t + .21, .26, .26, 0, .04), (t + .235, .08, .08, 0, .04)], [NIGHT, NIGHT, NIGHT_L, NIGHT_L], 8); [plate(P, [(-.05, .0), (.05, .0), (.03, .14), (.07, .27), (-.03, .15)], -.03, .03, NIGHT_L if a % 2 else NIGHT, T(math.sin(a * 1.05) * .13, .05 + math.cos(a * 1.05) * .1, t + .12, rz=a * 60, ry=24)) for a in range(5)]; loft(P, [(z - .02, .46, .14, 0, .2), (z + .2, .55, .2, 0, .18), (t, .57, .26, 0, .15)], NIGHT)
    for x, k, w, lean, c in ((-.26, .5, .1, -.03, NIGHT), (-.19, .32, .11, -.06, NIGHT_L), (-.1, .17, .12, -.07, NIGHT), (.02, .11, .1, -.06, NIGHT_L), (.1, .15, .11, .07, NIGHT), (.18, .3, .1, .07, BRS_L), (.25, .54, .1, .03, NIGHT)):
        plate(P, [(x - w / 2, t + .05), (x + w / 2, t + .07), (x + w * .36 + lean * .5, t - k * .55), (x + lean, t - k), (x - w * .3 + lean * .5, t - k * .5)], -.3, -.245, c)
    for s in (-1, 1): chain(P, [(s * .26, -.1, t - .1), (s * .3, -.13, z + .06), (s * .26, -.15, z - .26), (s * .3, -.14, z - .42)], [.1, .1, .08, .01], NIGHT if s < 0 else NIGHT_L, 5)
    loft(P, [(-.03, .17, .17, 0, 0), (.04, .17, .17, 0, 0)], BRS, 7, T(0, .2, t + .1, rx=-40)); seg(P, (-.24, .25, t + .02), (.24, .2, t + .22), .022, .03, BRS_L, 5); loft(P, [(-.05, .09, .09, 0, 0), (.03, .05, .05, 0, 0)], BRS, 7, T(.26, .2, t + .17))
    for k, (dx, c) in enumerate(((-.16, NIGHT), (0, NIGHT_L), (.16, NIGHT), (.07, BRS))): w = .2 if k < 3 else .06; chain(P, [(dx * .5, .24, t + .06), (dx, .36 + .02 * k, z + .12), (dx * 1.25 + .05, .38 + .03 * k, z - .34), (dx * 1.6 + .12, .5, z - .74)], [w * .8, w, w * .85, .01], c, 5)


def y_giant2():
    """the Moon Bell prince: tall, slender, unhurried. An original lead: half-tied midnight hair, amber eyes, a bell staff and a gold crescent behind him"""
    B, H = Part("Body", (0, 0, 1.0)), Part("Head", (0, 0, 2.0))
    for s in (-1, 1): loft(B, [(.16, .17, .2, s * .15, 0), (.55, .22, .25, s * .15, -.01), (1.04, .25, .3, s * .12, 0)], [INKC, INKC_L], 6)
    loft(B, [(1.0, .44, .32, 0, 0), (1.2, .37, .28, 0, 0), (1.5, .54, .35, 0, 0), (1.72, .6, .34, 0, 0), (1.84, .26, .23, 0, 0)], [INKC, INKC, NIGHT_D, NIGHT_D], 6); loft(B, [(1.8, .17, .17, 0, 0), (1.98, .16, .17, 0, -.01)], FAIR, 6)
    plate(B, [(-.1, 1.83), (.1, 1.83), (.055, 1.56), (0, 1.43), (-.055, 1.56)], -.205, -.12, FAIR); plate(B, [(-.006, 1.68), (.006, 1.68), (.006, 1.5), (-.006, 1.5)], -.212, -.15, FAIR_D); chain(B, [(-.1, -.19, 1.8), (0, -.225, 1.6), (.1, -.19, 1.8)], [.016, .016, .016], BRS_L, 4); loft(B, [(1.53, .1, .07, 0, -.235), (1.6, .05, .04, 0, -.23)], BRS, 7)
    for s in (-1, 1): plate(B, mirror_pts([(.09, 1.86), (.24, 1.82), (.16, 1.52), (.03, 1.38)], s), -.225, -.17, IV_L, None, BRS)
    loft(B, [(1.08, .43, .325, 0, 0), (1.2, .4, .305, 0, 0)], TEAM, 6); loft(B, [(1.12, .445, .335, 0, 0), (1.155, .44, .33, 0, 0)], BRS, 6); glyph(B, T(0, -.2, 1.14), .48, AQ_L); [chain(B, [(.14, -.19, 1.1), (.19 + k * .05, -.22, .84), (.2 + k * .07, -.2, .58)], [.045, .05, .012], (TEAM, IV_L)[k], 4) for k in (0, 1)]
    # long open coat, worn off the shoulders and caught by the wind
    for s in (-1, 1):
        plate(B, mirror_pts([(.2, 1.76), (.33, 1.72), (.37, 1.2), (.62, .34), (.44, .22), (.27, .5), (.22, 1.15)], s), -.215, -.17, IV_L, None, TEAM); plate(B, [(-.17, 1.5), (.17, 1.5), (.3, .5), (.5, .24), (.1, .18), (-.22, .3)], -.02, .02, IV, T(s * .33, .03, 0, rz=90, rx=-9 * s), TEAM)
        loft(B, [(0, .31, .29, 0, 0), (.07, .28, .26, 0, 0), (.13, .1, .1, 0, 0)], [BRS, IV_L], 7, T(s * .34, 0, 1.68, ry=s * 48)); plate(B, mirror_pts([(.1, 1.84), (.26, 1.8), (.37, 2.04), (.22, 1.98)], s), -.1, .2, IV_L, None, BRS)
    plate(B, [(-.33, 1.72), (.33, 1.72), (.4, 1.1), (.8, .24), (.44, .36), (.2, .14), (-.06, .34), (-.36, .12), (-.66, .3), (-.4, 1.1)], .2, .24, IV_L, T(rx=5), TEAM); glyph(B, T(0, .24, 1.18, rx=5), 1.7, BRS, 1)
    # crescent of gold with small bells, floating behind the shoulders
    O = T(0, .44, 1.94, ry=-24); pts = [math.radians(d) for d in range(-136, 137, 16)]; n = len(pts) - 1
    for i in range(n):
        q, w = pts[i], pts[i + 1]; u = lambda a, j: (math.sin(a) * (.94 - .17 * math.cos(math.pi * (j / n - .5))), math.cos(a) * (.94 - .17 * math.cos(math.pi * (j / n - .5)))); v = lambda a: (math.sin(a) * .97, math.cos(a) * .97)
        plate(B, [v(q), v(w), u(w, i + 1), u(q, i)], -.03, .03, BRS if i % 2 else BRS_L, O, AMB_L)
    for i, d in enumerate((-118, -74, -30, 14, 58, 102)): x, z = math.sin(math.radians(d)) * 1.0, math.cos(math.radians(d)) * 1.0; p = O @ Vector((x, 0, z)); seg(B, p, (p.x, p.y, p.z - .1), .012, .012, BRS_D, 4); bell(B, T(p.x, p.y, p.z - .27), .17, .16, BRS if i % 2 else AQ, 7)
    P = Part("h"); y_idol(P); y_mane(P)
    for s in (-1, 1): seg(P, (s * .262, -.02, HZ + .13), (s * .266, -.02, HZ - .01), .01, .01, BRS, 4); bell(P, T(s * .266, -.02, HZ - .1), .075, .09, BRS_L, 6)
    H.add(P.v, P.f, P.c, T(0, 0, 1.98 - HZ * 1.06, s=1.06))
    R, L = Part("HandR", (-.38, 0, 1.66)), Part("HandL", (.38, 0, 1.66))
    for P, s, e, w in ((R, -1, (-.52, -.04, 1.34), (-.56, -.38, 1.3)), (L, 1, (.55, .0, 1.34), (.44, -.36, 1.56))):
        chain(P, [(s * .36, 0, 1.66), e, tuple(a * .35 + b * .65 for a, b in zip(e, w))], [.19, .2, .26], IV_L, 6); loft(P, [(-.03, .29, .29, 0, 0), (.02, .29, .29, 0, 0)], TEAM, 6, T(*[a * .35 + b * .65 for a, b in zip(e, w)], rx=76)); box(P, w, (.12, .13, .13), FAIR)
    for k in (-1, 0): seg(L, (.43 + k * .035, -.4, 1.61), (.41 + k * .035, -.42, 1.79), .034, .024, FAIR, 4)      # two fingers raised: the sign that opens the domain
    glyph(L, T(.4, -.47, 1.98), .62, AQ_L); Q = T(-.56, -.4, 1.3, rx=4, ry=-7)
    loft(R, [(-1.2, .05, .05, 0, 0), (.9, .055, .055, 0, 0)], NIGHT_D, 6, Q); [loft(R, [(z, .085, .085, 0, 0), (z + .05, .085, .085, 0, 0)], BRS, 6, Q) for z in (-1.2, -.2, .2, .84)]
    for i in range(10): a, b = math.radians(-30 + i * 27), math.radians(-3 + i * 27); seg(R, (math.cos(a) * .24, 0, 1.13 + math.sin(a) * .24), (math.cos(b) * .24, 0, 1.13 + math.sin(b) * .24), .055 - abs(i - 4.5) * .006, .055 - abs(i - 3.5) * .006, BRS_L, 5, Q)
    bell(R, Q @ T(0, 0, .96), .24, .26, BRS, 8); glyph(R, Q @ T(0, -.12, 1.07), .36, AQ_L); chain(R, [(.02, 0, .9), (.13, -.02, .66), (.1, 0, .4)], [.05, .06, .01], TEAM, 4, Q)
    return [B, H, R, L, y_boot("FootL", .16, 1.15), y_boot("FootR", -.16, 1.15)]


YANTRA = dict(warrior=y_warrior, archer=y_archer, rider=y_rider, defender=y_defender, swordsman=y_swordsman, catapult=y_catapult, knight=y_knight, giant=y_giant, giant2=y_giant2)


# ================================================================ the school in the mist: ink roofs, moon gates, hanging seals
YW, YW_D = hexc("EFE8D8"), hexc("B9AD95")
YR, YR_L = hexc("2C3A47"), hexc("425566")
GLOW = hexc("B9FFF2")


def y_roof(P, M, w, h, tiers=1, n=8, col=None):
    """swept many-sided roof with a bright edge, rising to a point"""
    c = col or YR
    for i in range(tiers):
        k = 1 - i * .3; z = i * h * .62; q = w * k
        loft(P, [(z - .03, q * .97, q * .97, 0, 0), (z + .012, q * 1.03, q * 1.03, 0, 0)], TEAM, n, M)
        loft(P, [(z + .012, q, q, 0, 0), (z + h * .22, q * .68, q * .68, 0, 0), (z + h * .55, q * .4, q * .4, 0, 0), (z + h, q * .1, q * .1, 0, 0)], [c, YR_L, c], n, M)
        for a in range(n):
            r = math.radians(360 * (a + .5) / n); R = q / 2 / math.cos(math.pi / n); u = (math.cos(r), math.sin(r)); chain(P, [(u[0] * R * .68, u[1] * R * .68, z + h * .24), (u[0] * R * 1.03, u[1] * R * 1.03, z + .02), (u[0] * R * 1.16, u[1] * R * 1.16, z + .09)], [.022, .03, .008], BRS, 4, M)
    z = (tiers - 1) * h * .62 + h; loft(P, [(z - .02, .07, .07, 0, 0), (z + .04, .1, .1, 0, 0), (z + .09, .035, .035, 0, 0), (z + .2, .006, .006, 0, 0)], BRS, 6, M)


def eave_slips(P, M, w, z, n=8, h=.13):
    for a in range(n): slip(P, M @ T(rz=360 * a / n) @ T(0, -w / 2, z, rx=180) @ Matrix.Rotation(math.pi, 4, "Z"), .055, h)


def moon_door(P, F, r=.13):
    """round doorway"""
    O = F @ T(0, 0, r); loft(P, [(-.01, r * 2.3, r * 2.3, 0, 0), (.03, r * 2.3, r * 2.3, 0, 0)], BRS, 12, O @ T(rx=90)); loft(P, [(.0, r * 1.95, r * 1.95, 0, 0), (.036, r * 1.95, r * 1.95, 0, 0)], GLOW, 12, O @ T(rx=90))
    for s in (-1, 1): box(P, (s * r * .5, -.042, 0), (.014, .012, r * 1.6), INKC, O)
    box(P, (0, -.042, 0), (r * 1.8, .012, .014), INKC, O)


def y_wall(P, M, w, h, n=8, z=0):
    loft(P, [(z, w * 1.06, w * 1.06, 0, 0), (z + .05, w * 1.04, w * 1.04, 0, 0)], YW_D, n, M); loft(P, [(z + .05, w, w, 0, 0), (z + h, w * .97, w * .97, 0, 0)], YW, n, M)
    for a in range(n): r = math.radians(360 * (a + .5) / n); R = w / 2 / math.cos(math.pi / n); box(P, (math.cos(r) * R * .98, math.sin(r) * R * .98, z + h / 2 + .02), (.035, .035, h - .02), INKC, M)


def halo(P, M, r, n=9, s=.5, tilt=0):
    """floating ring of seals"""
    Q = M @ T(rx=tilt); pts = [(math.cos(2 * math.pi * i / 24) * r, math.sin(2 * math.pi * i / 24) * r, 0) for i in range(25)]; chain(P, pts, [.018] * 25, AQ_L, 4, Q)
    for i in range(n): glyph(P, Q @ T(rz=360 * i / n) @ T(0, -r, 0), s, AQ, i)


def y1(P):       # practice hall: one broad roof, moon door, striking post in the yard
    M = T(0, .05, 0); y_wall(P, M, .64, .34); moon_door(P, M @ T(0, -.315, .05)); y_roof(P, M @ T(0, 0, .36), .98, .42); eave_slips(P, M, .86, .36)
    for a in (90, -90): window(P, M @ T(rz=a) @ T(0, -.31, .21), .1, .12, INKC, GLOW)
    seg(P, (-.36, -.36, 0), (-.36, -.36, .3), .07, .06, WOOD_D, 6); [loft(P, [(z, .1, .1, -.36, -.36), (z + .05, .1, .1, -.36, -.36)], IV_L, 6) for z in (.12, .21)]


def y2(P):       # the weavers' house: an open loom as tall as the roof
    M = T(-.16, .1, 0); y_wall(P, M, .5, .32, 6); moon_door(P, M @ T(rz=0) @ T(0, -.25, .05), .1); y_roof(P, M @ T(0, 0, .34), .78, .4, 1, 6)
    for s in (-1, 1): seg(P, (.34, .1 + s * .3, 0), (.34, .1 + s * .24, .78), .055, .045, INKC, 5); loft(P, [(.77, .08, .08, .34, .1 + s * .24), (.84, .02, .02, .34, .1 + s * .24)], BRS, 5)
    for z in (.12, .72): seg(P, (.34, -.22, z), (.34, .42, z), .045, .045, BRS, 6)
    for i in range(9): y = -.13 + i * .058; seg(P, (.34, y, .12), (.34, y, .72), .012, .012, AQ_L, 4)
    box(P, (.335, .1, .24), (.02, .5, .2), TEAM); [box(P, (.335, .1, z), (.026, .5, .02), IV_L) for z in (.2, .28)]
    for i, c in enumerate((TEAM, BRS, IV_L)): loft(P, [(0, .1, .1, -.3 + i * .15, -.34), (.1, .1, .1, -.3 + i * .15, -.34)], c, 7, caps=(None, INKC))


def y3(P):       # bell pavilion on six dark pillars
    loft(P, [(0, .84, .84, 0, 0), (.06, .8, .8, 0, 0), (.06, .68, .68, 0, 0), (.11, .66, .66, 0, 0)], [YW_D, YW, YW_D], 6)
    for a in range(6): r = math.radians(a * 60 + 30); seg(P, (math.cos(r) * .29, math.sin(r) * .29, .1), (math.cos(r) * .29, math.sin(r) * .29, .62), .05, .045, INKC, 6)
    y_roof(P, T(0, 0, .62), .9, .4, 1, 6); bell(P, T(0, 0, .2), .32, .32); glyph(P, T(0, -.155, .32), .42, AQ_L); eave_slips(P, Matrix(), .74, .62, 6, .11); seg(P, (.2, -.3, .3), (.46, -.42, .34), .06, .06, WOOD_D, 6)


def y4(P):       # the scriptorium: three storeys, each turned against the one below
    z = 0
    for i, (w, h) in enumerate(((.56, .3), (.46, .26), (.36, .24))):
        M = T(0, 0, z, rz=i * 15); y_wall(P, M, w, h, 6)
        if i == 0: moon_door(P, T(0, -.28, .04), .1)
        else: [window(P, M @ T(rz=a) @ T(0, -w / 2 + .005, h * .55), .09, .1, INKC, GLOW) for a in (0, 120, 240)]
        y_roof(P, M @ T(0, 0, h + .01), w * 1.46, .2 if i < 2 else .42, 1, 6); z += h + .09
    plate(P, [(-.07, 0), (.07, 0), (.07, -.56), (0, -.62), (-.07, -.56)], -.01, .01, TEAM, T(.0, -.3, .92, rx=4), BRS); glyph(P, T(0, -.33, .7), .42, AQ_L)


def y_ring_gate(P, M, r=.24):
    loft(P, [(-.05, .2, .2, -r * .7, 0), (.08, .16, .16, -r * .7, 0)], YW_D, 5, M); loft(P, [(-.05, .2, .2, r * .7, 0), (.08, .16, .16, r * .7, 0)], YW_D, 5, M)
    chain(P, [(math.sin(math.radians(a)) * r, 0, r * 1.05 + .02 - math.cos(math.radians(a)) * r) for a in range(36, 325, 24)], [.06] * 13, INKC, 6, M); chain(P, [(math.sin(math.radians(a)) * r, -.02, r * 1.05 + .02 - math.cos(math.radians(a)) * r) for a in range(36, 325, 24)], [.034] * 13, AQ_L, 4, M)


def y_hall(P):   # great hall with two wings and a ring gate
    M = T(0, .12, 0); loft(P, [(0, 1.1, 1.0, 0, 0), (.07, 1.04, .94, 0, 0)], YW_D, 8, M)
    for s in (-1, 1): N = M @ T(s * .36, .06, .06); y_wall(P, N, .36, .28, 6); y_roof(P, N @ T(0, 0, .3), .56, .32, 1, 6); window(P, N @ T(0, -.18, .16), .1, .12, INKC, GLOW)
    N = M @ T(0, 0, .06); y_wall(P, N, .54, .44); moon_door(P, N @ T(0, -.265, .03), .14); y_roof(P, N @ T(0, 0, .46), .86, .46, 2); eave_slips(P, N, .74, .46); y_ring_gate(P, T(0, -.56, .02), .2)


def y_castle(P): # the Tower of Nine Seals: turning storeys, a great bell in the open crown and seals in orbit
    for i, w in enumerate((1.22, 1.06, .92)): loft(P, [(i * .07, w, w, 0, 0), (i * .07 + .07, w * .985, w * .985, 0, 0)], (YW_D, YW, YW_D)[i], 8)
    for a in (45, 135, 225, 315): M = T(rz=a) @ T(0, -.52, .07); loft(P, [(0, .15, .15, 0, 0), (.3, .11, .11, 0, 0)], YW, 6, M); loft(P, [(.3, .17, .17, 0, 0), (.35, .17, .17, 0, 0), (.48, .01, .01, 0, 0)], [BRS, YR], 6, M); box(P, (0, -.06, .18), (.05, .02, .12), GLOW, M)
    z = .21
    for i, (w, h) in enumerate(((.72, .36), (.58, .3), (.46, .26))):
        M = T(0, 0, z, rz=i * 22.5); y_wall(P, M, w, h)
        if i == 0: moon_door(P, T(0, -.355, z + .03), .15)
        else: [window(P, M @ T(rz=a) @ T(0, -w / 2 + .005, h * .55), .09, .12, INKC, GLOW) for a in range(0, 360, 90)]
        y_roof(P, M @ T(0, 0, h + .01), w * 1.5, .2); eave_slips(P, M, w * 1.3, h + .0, 8, .11); z += h + .09
    loft(P, [(z - .04, .36, .36, 0, 0), (z + .03, .34, .34, 0, 0)], BRS, 8)
    for a in range(4): r = math.radians(a * 90 + 45); seg(P, (math.cos(r) * .15, math.sin(r) * .15, z), (math.cos(r) * .15, math.sin(r) * .15, z + .36), .035, .035, INKC, 5)
    bell(P, T(0, 0, z + .06), .2, .22); y_roof(P, T(0, 0, z + .36), .5, .5); halo(P, T(0, 0, z + .2), .52, 9, .46, 9); halo(P, T(0, 0, .86), .68, 6, .5, -7)
    for s in (-1, 1): plate(P, [(-.055, 0), (.055, 0), (.055, -.42), (0, -.48), (-.055, -.42)], -.01, .01, TEAM, T(s * .27, -.4, .62, rx=5), BRS)
    for i in range(3): box(P, (0, -.6 - i * .05, .11 - i * .045), (.28, .06, .05), YW)


def y_tower(P):  # seal needle: a split obelisk with light in the crack
    loft(P, [(0, .36, .36, 0, 0), (.09, .32, .32, 0, 0)], YW_D, 6)
    for s in (-1, 1): plate(P, [(.02, .09), (.14, .09), (.1, .78), (.02, 1.06)] if s > 0 else [(-.02, .09), (-.14, .09), (-.1, .7), (-.02, .9)], -.09, .09, YR, None, YR_L)
    box(P, (0, 0, .48), (.035, .1, .78), GLOW); halo(P, T(0, 0, .66), .25, 4, .4, 12); loft(P, [(.3, .31, .24, 0, 0), (.34, .31, .24, 0, 0)], BRS, 4)


def y_garden(P):
    c = hexc("C9C3B2"); paving(P, [(.95, -.95), (.35, -.35), (-.1, .1)], c, 3); paving(P, [(.35, -.35), (.5, .3)], c, 4); paving(P, [(.35, -.35), (-.4, -.45)], c, 5)
    for r in (.2, .3): chain(P, [(.28 + math.cos(math.radians(a)) * r, -.28 + math.sin(math.radians(a)) * r, .03) for a in range(0, 361, 30)], [.022] * 13, AQ, 4)
    for x, y in ((-.95, -.95), (.98, .98), (-.98, .98), (.1, -.98)):
        loft(P, [(0, .13, .13, x, y), (.05, .09, .09, x, y), (.22, .07, .07, x, y)], YW_D, 6); loft(P, [(.22, .12, .12, x, y), (.32, .12, .12, x, y)], GLOW, 6); loft(P, [(.32, .2, .2, x, y), (.42, .02, .02, x, y)], YR, 6)
    for x, y, s in ((-.96, .2, .9), (.98, .34, .8)): mist_tree(P, x, y, s)


def mist_tree(P, x, y, s, k=0):
    """white-barked tree in layered clouds of blue-green leaves, seals tied to the branches"""
    chain(P, [(x, y, 0), (x + .05 * s, y, .22 * s), (x - .03 * s, y, .46 * s), (x + .03 * s, y, .66 * s)], [.09 * s, .07 * s, .055 * s, .04 * s], IV, 5)
    for dx, dy, z, w, c in ((.14, .0, .42, .32, "5FA79B"), (-.14, .05, .54, .34, "7FC0AE"), (.03, -.02, .72, .4, "4C9189")):
        loft(P, [((z - .04) * s, w * .7 * s, w * .7 * s, x + dx * s, y + dy * s), ((z + .03) * s, w * s, w * s, x + dx * s, y + dy * s), ((z + .13) * s, w * .5 * s, w * .5 * s, x + dx * s, y + dy * s)], shade(hexc(c), 1 + (k % 3) * .07), 7)
    slip(P, T(x + .14 * s, y - .14 * s, .39 * s, rx=180), .05, .12)


def yantra_env(new, beast, mountain):
    P = new("forest_yantra")
    for i, (x, y, s) in enumerate(scatter(8, 52, .8, .46)): mist_tree(P, x, y, s * 1.05, i)
    mountain("mountain_yantra", hexc("7E919C"), hexc("5C6E7A"), hexc("DDEBE6"), 12, 1.06)
    P = new("fruit_yantra")                         # star gourds on low vines
    for i, (x, y, s) in enumerate(scatter(3, 23, .5, .58)):
        loft(P, [(0, .16, .16, x, y), (.1, .32, .32, x, y), (.22, .28, .28, x, y), (.3, .06, .06, x, y)], [hexc("E0B54A"), hexc("F0CB62"), hexc("E0B54A")], 5); chain(P, [(x, y, .29), (x + .03, y, .38), (x + .1, y, .4)], [.04, .03, .02], hexc("4C8A6A"), 4)
        for a in (20, 150, 270): plate(P, [(0, 0), (.1, .06), (.21, .0), (.1, -.03)], -.03, .03, hexc("5FA084"), T(x, y, .05, rz=a + i * 40) @ T(.13, 0, 0))

    def horns(Q, s, y, z, h, M): chain(Q, [(s * .05, y + .02, z + h * .34), (s * .13, y + .06, z + h * .9), (s * .25, y + .02, z + h * 1.35)], [.045, .035, .008], BRS, 4, M); seg(Q, (s * .12, y + .05, z + h * .85), (s * .1, y - .08, z + h * 1.25), .03, .006, BRS, 4, M)
    beast("animal_yantra", hexc("E9EDE6"), hexc("B4C4BE"), .28, .3, .5, .36, horns, .26)          # pale mist deer