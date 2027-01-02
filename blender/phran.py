# The beast hunters (phran): soldiers, city and woods. Beasts, legend and lord come from beasts.py and beasts2.py.
# Runs inside build_assets.py's namespace. A camp of hide and bone under red maples; our own design.
HID, HID_D, HID_L = hexc("C79A63"), hexc("8F6539"), hexc("E3C08C")
TIM, TIM_D = hexc("6B4630"), hexc("45291C")
GLW = hexc("FFD873")
WLF, WLF_D, WLF_L = hexc("77808C"), hexc("4C5560"), hexc("B9C2CB")
SAB, SAB_D, SAB_L = hexc("B9793E"), hexc("7C4A25"), hexc("E8C896")


# ---------------------------------------------------------------- soldiers
def p_archer():
    """fang archer: long ponytail, feathered hood, a bow made of two ribs"""
    B, H = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ)); p_body(B, False); hc = hexc("8E3B2A"); p_face(H, hexc("DDA47A"), hexc("3E8FA8"), hexc("5A241A")); t = HZ + .42; spikes(H, t, hc, 6, 9, .15)
    chain(H, [(0, .2, t + .08), (.04, .38, t + .12), (.1, .5, t - .12), (.06, .48, t - .46)], [.15, .19, .15, .01], hc, 6); loft(H, [(-.03, .17, .17, 0, 0), (.03, .17, .17, 0, 0)], MUS, 6, T(0, .26, t + .1, rx=70))
    for i, a in enumerate((-20, 4, 28)): plate(H, [(-.035, 0), (.035, 0), (.05, .2), (0, .36), (-.05, .2)], -.01, .01, (WHITE, MUS, LEF_L)[i], T(.27, .04, t - .05, ry=34 + a, rx=-18), CRU)
    R, L = p_hand("HandR", -1, (-.42, -.08, .6), (-.16, -.34, .74), None, hexc("DDA47A")), p_hand("HandL", 1, (.4, -.2, .72), (.34, -.5, .78), None, hexc("DDA47A")); M = T(.34, -.52, .78, rz=-6)
    for s in (-1, 1): chain(L, [(0, 0, s * .06), (0, -.1, s * .3), (0, .02, s * .58), (0, -.1, s * .74)], [.07, .065, .05, .012], BNE, 6, M); loft(L, [(-.03, .1, .1, 0, 0), (.03, .1, .1, 0, 0)], MUS, 6, M @ T(0, -.05, s * .16))
    for s in (-1, 1): seg(L, (.34, -.6, .78 + s * .7), (-.14, -.38, .75), .012, .012, WHITE, 4)
    seg(R, (-.14, -.38, .75), (.42, -.86, .8), .022, .022, TIM, 5); spike(R, (.38, -.82, .795), (.52, -.95, .81), .07, WHITE, 5); seg(B, (.14, .24, .34), (-.2, .26, .86), .17, .15, LTH_L, 7); [seg(B, (-.2 + k * .05, .26, .86), (-.26 + k * .06, .28, 1.06), .02, .02, TIM, 4) for k in range(3)]; [plate(B, [(-.03, 0), (.03, 0), (.03, .1), (-.03, .1)], -.006, .006, LEF_L, T(-.255 + k * .06, .28, .98, ry=-14)) for k in range(3)]
    return [B, H, R, L] + p_feet()


def p_defender():
    """shell bearer: broad lad behind a horned beast shell as tall as he is"""
    B, H = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ)); p_body(B, True); p_face(H, hexc("C98A5C"), hexc("7FA23A"), hexc("2B2228")); t = HZ + .42; spikes(H, t, hexc("4A332A"), 9, 8, .12); horns_band(H, t, .8, ROCK_L)
    R, L = p_hand("HandR", -1, (-.44, -.06, .58), (-.42, -.28, .48)), p_hand("HandL", 1, (.36, -.2, .6), (.16, -.38, .6)); F = T(.1, -.5, .58, rz=8)
    loft(L, [(-.04, .94, 1.02, 0, 0), (.06, .88, .96, 0, 0), (.15, .58, .66, 0, 0), (.2, .2, .26, 0, 0)], [CRU, CRU_L, LTH_L], 8, F @ T(rx=90)); loft(L, [(-.055, 1.0, 1.08, 0, 0), (.0, 1.0, 1.08, 0, 0)], MUS, 8, F @ T(rx=90))
    for a in range(0, 360, 60): q = math.radians(a + 30); spike(L, F @ Vector((math.cos(q) * .33, -.1, math.sin(q) * .36)), F @ Vector((math.cos(q) * .5, -.26, math.sin(q) * .54)), .13, BNE, 5)
    plate(L, [(0, -.16), (.1, -.04), (.16, .1), (.05, .07), (0, .16), (-.05, .07), (-.16, .1), (-.1, -.04)], -.25, -.17, MUS, F, MUS_D); seg(R, (-.42, -.3, .14), (-.42, -.28, .94), .05, .05, TIM, 6); [spike(R, (-.42, -.28, .9), (-.42 + s * .14, -.3, 1.16), .09, BNE, 5) for s in (-1, 0, 1)]
    return [B, H, R, L] + p_feet()


def horn_blade(P, M, k=1.0):
    """two-handed sword sawn from one horn, its edge still glowing like amber"""
    loft(P, [(-.3 * k, .055, .055, 0, 0), (.08 * k, .055, .055, 0, 0)], LTH_L, 6, M); spike(P, M @ Vector((0, 0, -.28 * k)), M @ Vector((.02, 0, -.44 * k)), .09, BNE, 5); loft(P, [(-.02, .26, .12, 0, 0), (.03, .26, .12, 0, 0)], MUS, 6, M @ T(0, 0, .1 * k))
    plate(P, [(x * k, z * k) for x, z in ((-.07, .13), (.09, .13), (.15, .55), (.1, .95), (-.06, 1.34), (.0, .9), (-.03, .5))], -.035, .035, BNE, M, ABR); plate(P, [(x * k, z * k) for x, z in ((.0, .2), (.05, .22), (.08, .56), (.05, .86), (.03, .55))], -.045, .045, ABR_L, M)


def p_swordsman():
    """horn blade: a tall young woman with a wolf-tail of dark hair and one armoured shoulder"""
    B, H = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ)); p_body(B, False); hc = hexc("2E2A3A"); p_face(H, hexc("E8B48A"), hexc("C8452F"), hc); t = HZ + .42; spikes(H, t, hc, 12, 10, .17); chain(H, [(.1, .2, t + .05), (.2, .4, t + .02), (.26, .5, t - .3), (.2, .5, t - .68)], [.16, .2, .16, .01], hc, 6)
    plate(H, [(-.29, t - .07), (.29, t - .07), (.27, t + .0), (-.27, t + .0)], -.3, -.26, LEF, None, MUS); [spike(H, (x, -.3, t - .04), (x, -.33, t + .1), .05, BNE, 4) for x in (-.14, 0, .14)]
    scaleplate(B, T(-.32, 0, .84, rz=-80, rx=-40), .4, .36, CRU_L, MUS, .09); scaleplate(B, T(-.37, 0, .72, rz=-82, rx=-20), .34, .32, CRU, MUS_D, .08); [spike(B, (-.3 - i * .07, .0, .92 - i * .05), (-.38 - i * .1, .03, 1.1 - i * .05), .08, BNE, 5) for i in range(2)]
    R, L = p_hand("HandR", -1, (-.46, -.08, .6), (-.4, -.32, .58), None, hexc("E8B48A")), p_hand("HandL", 1, (.4, -.1, .58), (.38, -.22, .46), None, hexc("E8B48A")); horn_blade(R, T(-.4, -.34, .58, rx=30, ry=-24), 1.0)
    return [B, H, R, L] + p_feet()


def p_mount(war=False):
    """grey wolf, or for the captain a sabre-toothed cat in bone plate"""
    B, H = Part("MountBody", (0, 0, .6)), Part("MountHead", (0, -.55, .98)); c, d, l = (SAB, SAB_D, SAB_L) if war else (WLF, WLF_D, WLF_L); R = rnd(5)
    spine(B, [(0, .66, .8), (0, .5, .84), (0, .14, .74), (0, -.24, .78), (0, -.5, .84), (0, -.66, .96)], [.2, .46, .42, .56, .52, .36], [.24, .5, .44, .6, .56, .4], c, 8, l, d, seed=4)
    for j in range(2):
        for i in range(9): a = math.radians(-115 + 230 * i / 8); lock(B, (math.sin(a) * .25, -.4 - j * .16, .9 + j * .06 + math.cos(a) * .22), (math.sin(a) * .7, .75, math.cos(a) * .6), .34 * R.uniform(.8, 1.2), .17, [d, c, l if (i + j) % 2 else c], .1)
    spine(H, [(0, -.56, 1.04), (0, -.72, 1.1), (0, -.94, 1.02), (0, -1.12, .94), (0, -1.18, .92)], [.38, .46, .32, .22, .17], [.38, .42, .28, .18, .13], c, 8, l, d); box(H, (0, -1.21, .96), (.1, .06, .07), CRU_D)
    for s in (-1, 1):
        slit(H, s * .18, -.88, 1.12, .06, .06, ABR, 50, 0, d); plate(H, mirror_pts([(-.1, 0), (.1, .02), (.06, .28)], s), -.03, .03, c, T(s * .17, -.66, 1.24, rx=10, ry=s * 14), d); spike(H, (s * .08, -1.1, .88), (s * .08, -1.14, .52 if war else .78), .08 if war else .05, WHITE, 5)
    tp = [(0, .64, .84), (.02, .86, .92), (.08, 1.08, 1.02 if war else .82), (.1, 1.22, 1.3 if war else .62)]; spine(B, tp, [.1, .12, .1, .05] if war else [.14, .26, .24, .03], [.1, .12, .1, .05] if war else [.14, .26, .24, .03], [c, c, d if war else l], 7)
    drape(B, -.2, .26, .32, 1.02, .66, LTH if not war else LEF, MUS)
    if war:
        scaleplate(H, T(0, -.86, 1.24, rx=-62), .34, .42, BNE, MUS, .07); [scaleplate(B, T(s * .3, -.34 + i * .3, .84, rz=s * 90, rx=-14), .32, .4, BNE if i % 2 else CRU_L, MUS, .07) for s in (-1, 1) for i in range(3)]; [spike(B, (0, .36 + i * .1, .98), (0, .46 + i * .1, 1.16), .08, BNE, 5) for i in range(3)]
    return [B, H] + [leg(n, [(s * .2, y, .72), (s * .25, y + b, .46), (s * .24, y + e, .24), (s * .24, y + e - .04, .08)], [.26, .2, .14, .14], c, d, WHITE if war else CRU_D, 1.1) for n, s, y, b, e in (("LegFL", 1, -.4, -.04, -.1), ("LegFR", -1, -.38, .02, -.02), ("LegBL", 1, .46, -.08, .1), ("LegBR", -1, .5, -.04, .16))]


def p_mounted(ps, war):
    ps = lift(ps, .74, .06)
    for s, n in ((1, "FootL"), (-1, "FootR")): f = p_foot(n, 0); M = T(s * .38, 0, .5); f.v = [M @ v for v in f.v]; f.pivot = M @ f.pivot; ps.append(f)
    return p_mount(war) + ps


def p_rider():
    B, H = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ)); p_body(B, True, False); hc = hexc("D9C7A0"); p_face(H, HTAN, hexc("4A8FC0"), hexc("8A734A")); t = HZ + .42; spikes(H, t, hc, 15, 10, .2, -8); loft(H, [(t - .13, .57, .54, 0, 0), (t - .07, .57, .54, 0, 0)], LEF); [plate(H, [(-.03, 0), (.03, 0), (.05, -.34), (-.02, -.28)], -.012, .012, LEF, T(.06 + k * .06, .28, t - .1, rx=40, ry=k * 20), MUS) for k in (0, 1)]
    R, L = p_hand("HandR", -1, (-.44, -.02, .66), (-.42, -.26, .62)), p_hand("HandL", 1, (.38, -.14, .58), (.2, -.36, .5)); M = T(-.42, -.28, .62, rx=34, ry=-10); loft(R, [(-.5, .045, .045, 0, 0), (.56, .05, .05, 0, 0)], TIM, 6, M); plate(R, [(-.06, .52), (.06, .52), (.09, .72), (0, 1.02), (-.09, .72)], -.025, .025, BNE, M, ABR); loft(R, [(.48, .1, .1, 0, 0), (.56, .1, .1, 0, 0)], MUS, 6, M); plate(R, [(0, .46), (-.2, .38), (-.16, .28), (-.26, .18), (0, .26)], -.008, .008, LEF, M @ T(rz=70), MUS)
    return p_mounted([B, H, R, L], False)


def p_knight():
    B, H = Part("Body", (0, 0, .2)), Part("Head", (0, 0, HZ)); p_body(B, True, False); hc = hexc("3A2030"); p_face(H, hexc("D99C6E"), hexc("E0A030"), hc); t = HZ + .42; spikes(H, t, hc, 4, 9, .14); horns_band(H, t, 1.15); plate(H, [(-.14, t - .1), (0, t - .15), (.14, t - .1), (.1, t + .08), (0, t + .2), (-.1, t + .08)], -.34, -.28, BNE, None, MUS)
    scaleplate(B, T(0, -.2, .72), .44, .4, CRU_L, MUS, .09); plate(B, [(-.25, .84), (.25, .84), (.46, .02), (.2, .16), (0, -.04), (-.2, .16), (-.46, .02)], -.015, .015, LEF, T(0, .25, 0, rx=12), MUS); [scaleplate(B, T(s * .33, 0, .82, rz=s * 80, rx=-40), .36, .34, BNE, MUS, .08) for s in (-1, 1)]
    R, L = p_hand("HandR", -1, (-.48, -.04, .66), (-.46, -.26, .62)), p_hand("HandL", 1, (.38, -.14, .58), (.2, -.36, .5)); horn_blade(R, T(-.46, -.28, .62, rx=26, ry=-18), 1.12); return p_mounted([B, H, R, L], True)


PHRAN = dict(warrior=p_snare, archer=p_archer, rider=p_rider, defender=p_defender, swordsman=p_swordsman, catapult=p_piper, knight=p_knight, giant=p_lord, eclipse=eclipse, maw=maw, claw=night_claw,
             **{"k" + k: f for k, f in CUBS.items()}, **{"g" + k: f for k, f in GROWN.items() if k in CUBS})


# ================================================================ the camp: hide roofs on bone ribs, amber lamps, one enormous trophy
def hide_wall(P, M, w, h, n=8, z=0):
    loft(P, [(z, w * 1.08, w * 1.08, 0, 0), (z + .06, w * 1.05, w * 1.05, 0, 0)], ROCK, n, M); loft(P, [(z + .06, w, w, 0, 0), (z + h, w * .94, w * .94, 0, 0)], HID_L, n, M)
    for a in range(n): r = math.radians(360 * (a + .5) / n); R = w / 2 / math.cos(math.pi / n); seg(P, (math.cos(r) * R, math.sin(r) * R, z), (math.cos(r) * R * .95, math.sin(r) * R * .95, z + h + .03), .045, .035, TIM, 5, M)
    chain(P, [(math.cos(math.radians(a)) * w * .5, math.sin(math.radians(a)) * w * .5, z + h * .62) for a in range(0, 361, 45)], [.022] * 9, MUS, 4, M)


def hide_roof(P, M, w, h, n=8, ribs=True, cols=None):
    """stitched hides pulled over ribs that cross at the top like tusks"""
    c = cols or (HID, HID_D, LEF)
    for i in range(n):
        a0, a1 = math.radians(360 * i / n + 180 / n), math.radians(360 * (i + 1) / n + 180 / n); am = (a0 + a1) / 2; q = lambda a, r, z: (math.cos(a) * r, math.sin(a) * r, z); R = w / 2
        v = [q(a0, R, .02), q(am, R * .93, -.05), q(a1, R, .02), q(a1, R * .55, h * .5), q(a0, R * .55, h * .5), q(a1, R * .12, h), q(a0, R * .12, h)]; k = c[2] if i % 4 == 1 else c[i % 2]; P.add(v, [[0, 1, 2, 3, 4], [4, 3, 5, 6], [4, 3, 2, 1, 0]], [k, shade(k, 1.12), TIM_D], M)
        if ribs and i % 2 == 0: chain(P, [q(a0, R * 1.06, -.04), q(a0, R * .6, h * .5), q(a0, R * .1, h * .98), q(a0 + math.pi, R * .22, h * 1.3)], [.055, .05, .045, .006], BNE, 5, M)


def trophy(P, M, k=1.0, horn=1.0, eye=None):
    """the trophy over every important door"""
    spine(P, [(0, .1 * k, .12 * k), (0, -.06 * k, .15 * k), (0, -.26 * k, .07 * k), (0, -.42 * k, -.02 * k), (0, -.47 * k, -.05 * k)], [.3 * k, .36 * k, .26 * k, .17 * k, .12 * k], [.22 * k, .26 * k, .2 * k, .12 * k, .08 * k], BNE, 8, BNE_D, WHITE, M=M)
    for s in (-1, 1):
        plate(P, mirror_pts([(-.05 * k, -.03 * k), (.05 * k, -.01 * k), (.04 * k, .05 * k), (-.04 * k, .04 * k)], s), -.03 * k, .02 * k, eye or CRU_D, M @ T(s * .145 * k, -.16 * k, .14 * k, rz=s * 46)); [spike(P, M @ Vector((s * (.09 - i * .015) * k, (-.26 - i * .07) * k, (.0 - i * .03) * k)), M @ Vector((s * (.09 - i * .015) * k, (-.27 - i * .07) * k, (-.12 - i * .02) * k)), .04 * k, WHITE, 4) for i in range(3)]
        chain(P, [(s * .14 * k, .02 * k, .22 * k), (s * .36 * k * horn, .06 * k, .28 * k), (s * .52 * k * horn, .0, .42 * k), (s * .5 * k * horn, -.1 * k, .64 * k)], [.11 * k, .1 * k, .07 * k, .006], BNE_D, 6, M)


def flap_door(P, F, w=.18, h=.26):
    plate(P, [(-w * .6, 0), (w * .6, 0), (w * .5, h * .8), (0, h * 1.08), (-w * .5, h * .8)], -.02, .02, TIM_D, F); plate(P, [(-w * .36, 0), (w * .36, 0), (w * .3, h * .74), (0, h * .96), (-w * .3, h * .74)], -.03, .0, GLW, F); [plate(P, mirror_pts([(w * .1, h * .94), (w * .42, h * .74), (w * .56, 0), (w * .34, .0)], s), -.05, -.02, LEF, F, MUS) for s in (-1, 1)]


def totem_flag(P, x, y, h, c=None): seg(P, (x, y, 0), (x, y, h), .045, .035, TIM, 5); spike(P, (x, y, h - .02), (x, y, h + .14), .07, BNE, 5); plate(P, [(0, h - .03), (.24, h - .07), (.2, h - .15), (.28, h - .26), (0, h - .22)], -.01, .01, c or TEAM, T(x, y, 0, rz=-36), TEAM_D)


def q1(P):       # round hide house
    M = T(0, .04, 0); hide_wall(P, M, .66, .28); flap_door(P, M @ T(0, -.345, .02)); hide_roof(P, M @ T(0, 0, .29), .9, .44); trophy(P, M @ T(0, -.34, .37), .42); seg(P, (.4, -.32, 0), (.4, -.32, .32), .035, .03, TIM, 5); loft(P, [(.3, .05, .05, .4, -.32), (.36, .11, .11, .4, -.32), (.43, .05, .05, .4, -.32)], GLW, 6)


def q2(P):       # smokehouse and drying rack
    M = T(-.18, .12, 0); hide_wall(P, M, .5, .32, 6); flap_door(P, M @ T(0, -.25, .02), .15, .24); hide_roof(P, M @ T(0, 0, .33), .72, .52, 6)
    for s in (-1, 1): [seg(P, (.36 + k * .09, .1 + s * .3, 0), (.36 - k * .02, .1 + s * .3, .52), .04, .035, TIM, 5) for k in (-1, 1)]
    seg(P, (.36, -.26, .5), (.36, .46, .5), .04, .04, TIM_D, 5); [plate(P, [(-.09, .5), (.09, .5), (.11, .2), (.03, .13), (-.05, .18), (-.11, .22)], -.012, .012, (HID, LEF, WLF)[i], T(.36, -.1 + i * .2, 0, rz=90), HID_D) for i in range(3)]; loft(P, [(0, .24, .24, -.3, -.38), (.05, .2, .2, -.3, -.38)], ROCK_D, 7); flame(P, -.3, -.38, .04, .13, .24, LAV, LAV_L)


def q3(P):       # the nursery: a pen with somebody small asleep in it
    for a in range(0, 360, 30):
        if a in (270,): continue
        x, y = math.cos(math.radians(a)) * .46, math.sin(math.radians(a)) * .46; seg(P, (x, y, 0), (x * 1.06, y * 1.06, .28 + .04 * (a % 60 == 0)), .06, .03, BNE if a % 60 else TIM, 5)
    chain(P, [(math.cos(math.radians(a)) * .47, math.sin(math.radians(a)) * .47, .17) for a in range(-60, 241, 30)], [.03] * 11, TIM_D, 4); M = T(.02, .24, 0); loft(P, [(.0, .52, .34, .02, .26), (.3, .5, .32, .02, .26)], HID_L, 6); hide_roof(P, T(.02, .24, .28), .72, .34, 6); loft(P, [(.0, .44, .36, 0, -.1), (.05, .36, .3, 0, -.1)], hexc("E0C070"), 8)
    Q = T(0, -.12, .05, rz=40, s=.42); ps = crag_cub() if False else shade_kit(); [P.add(q.v, q.f, q.c, Q) for q in ps]


def q4(P):       # lookout in a living maple
    chain(P, [(0, .05, 0), (.04, .05, .36), (-.03, .05, .74), (.03, .05, 1.1)], [.26, .19, .16, .11], TIM, 7); [chain(P, [(0, .05, .08), (math.cos(a) * .2, .05 + math.sin(a) * .2, .03), (math.cos(a) * .36, .05 + math.sin(a) * .36, .0)], [.13, .08, .01], TIM_D, 5) for a in (.5, 2.4, 3.9, 5.4)]
    loft(P, [(.52, .62, .62, 0, .05), (.58, .66, .66, 0, .05)], HID_D, 8); M = T(0, .05, .58); loft(P, [(.0, .44, .44, 0, 0), (.24, .42, .42, 0, 0)], HID_L, 6, M); flap_door(P, M @ T(0, -.215, .0), .12, .19); hide_roof(P, M @ T(0, 0, .25), .66, .34, 6, False); [seg(P, (math.cos(a) * .3, .05 + math.sin(a) * .3, .58), (math.cos(a) * .3, .05 + math.sin(a) * .3, .7), .03, .025, BNE, 4) for a in [k * .785 for k in range(8)]]
    for i, (x, y, z, r) in enumerate(((.24, .2, 1.1, .22), (-.26, .1, 1.06, .2), (0, .0, 1.26, .24), (.06, .34, 1.0, .18))): maple(P, x, y, z, r, i + 60, 9)
    for i in range(5): seg(P, (-.09, -.27 - i * .018, .08 + i * .1), (.09, -.27 - i * .018, .08 + i * .1), .025, .025, BNE_D, 4)


def q_hall(P):   # longhouse in the ribcage of something very large
    M = T(0, .12, 0); loft(P, [(0, 1.2, .78, 0, 0), (.06, 1.14, .72, 0, 0)], ROCK, 8, M); box(P, (0, 0, .2), (.94, .48, .3), HID_L, M); [box(P, (x, -.245, .2), (.035, .03, .32), TIM, M) for x in (-.45, -.22, .22, .45)]
    for i, (z, w) in enumerate(((.34, .7), (.52, .46), (.66, .2))):
        for s in (-1, 1): plate(P, [(-.56, 0), (-.28, -.05), (0, .01), (.28, -.05), (.56, 0), (.54, .24), (-.54, .24)], -.02, .02, (HID, HID_D, LEF)[i], M @ T(0, s * w * .55, z - .03, rx=s * 46, rz=0 if s < 0 else 0), TIM_D)
    for i in range(5):
        x = -.5 + i * .25
        for s in (-1, 1): chain(P, [(x, s * .44, .0), (x, s * .5, .34), (x, s * .36, .7), (x, s * .04, .9)], [.07, .07, .055, .03], BNE, 6, M)
    chain(P, [(-.64, 0, .86), (-.2, 0, .95), (.3, 0, .94), (.66, 0, .82)], [.05, .09, .09, .03], BNE, 6, M); flap_door(P, M @ T(0, -.26, .04), .22, .3); trophy(P, M @ T(0, -.4, .58), .66, 1.1, GLW); [totem_flag(P, s * .62, -.5, .62, LEF if s > 0 else None) for s in (-1, 1)]


def q_castle(P): # the Den: a fortress grown round the trophy of the first beast, the black sun hanging between its horns
    for i, (w, h) in enumerate(((1.34, .1), (1.18, .1), (1.02, .1))): loft(P, [(i * .1, w, w, 0, .04), (i * .1 + h, w * .96, w * .96, 0, .04)], (ROCK_D, ROCK, ROCK_L)[i], 9)
    M = T(0, .14, .28); hide_wall(P, M, .84, .36, 8); hide_roof(P, M @ T(0, 0, .37), 1.14, .42, 8); N = M @ T(0, .04, .7); hide_wall(P, N, .48, .26, 8); hide_roof(P, N @ T(0, 0, .27), .7, .5, 8, True, (HID_D, HID, MUS))
    for s in (-1, 1): Q = T(s * .5, .12, .28); hide_wall(P, Q, .3, .46, 6); hide_roof(P, Q @ T(0, 0, .47), .46, .38, 6)
    trophy(P, T(0, -.26, .62), 1.3, 1.25, GLW); flap_door(P, T(0, -.52, .1), .3, .36)
    for s in (-1, 1): chain(P, [(s * .24, -.62, .06), (s * .46, -.68, .2), (s * .54, -.6, .5), (s * .4, -.52, .76)], [.13, .12, .085, .006], BNE, 6)           # tusks by the stairs
    O = T(0, .1, 1.94); loft(P, [(-.03, .4, .4, 0, 0), (.03, .4, .4, 0, 0)], BLACK, 16, O @ T(rx=90)); loft(P, [(-.02, .48, .48, 0, 0), (.02, .48, .48, 0, 0)], SUNG_L, 16, O @ T(rx=90)); [plate(P, [(-.035, .22), (.035, .22), (0, .36 if i % 2 else .31)], -.012, .012, SUNG, O @ T(ry=i * 30)) for i in range(12)]
    for s in (-1, 1): chain(P, [(s * .1, .14, 1.5), (s * .32, .12, 1.64), (s * .38, .1, 1.94), (s * .22, .08, 2.26)], [.11, .1, .07, .006], BNE_D, 6)
    for i in range(3): box(P, (0, -.66 - i * .05, .2 - i * .075), (.34, .07, .08), ROCK_L)
    for x, y, r, k in ((-.66, .5, .2, 1), (.68, .44, .22, 2)): chain(P, [(x, y, 0), (x + .03, y, .3), (x, y, .56)], [.11, .08, .05], TIM, 5); maple(P, x, y, .72, r * 1.3, k + 30, 11)


def q_tower(P):  # tusk tower with a fire basket
    [chain(P, [(math.cos(a) * .22, math.sin(a) * .22, 0), (math.cos(a) * .2, math.sin(a) * .2, .4), (math.cos(a) * .07, math.sin(a) * .07, .86)], [.11, .09, .05], BNE, 6) for a in (.5, 2.1, 3.67, 5.24)]; loft(P, [(.38, .4, .4, 0, 0), (.43, .42, .42, 0, 0)], HID_D, 6); [loft(P, [(z, .34 - z * .2, .34 - z * .2, 0, 0), (z + .03, .34 - z * .2, .34 - z * .2, 0, 0)], TIM, 6) for z in (.18, .66)]
    loft(P, [(.84, .16, .16, 0, 0), (.94, .3, .3, 0, 0)], CRU_L, 6); flame(P, 0, 0, .92, .2, .36, LAV, LAV_L); plate(P, [(-.09, 0), (.09, 0), (.09, -.3), (0, -.38), (-.09, -.3)], -.01, .01, TEAM, T(0, -.21, .4, rx=3), TEAM_D)


def q_garden(P):
    c = hexc("B9A98C"); paving(P, [(.95, -.95), (.35, -.35), (-.1, .1)], c, 3); paving(P, [(.35, -.35), (.5, .3)], c, 4); paving(P, [(.35, -.35), (-.4, -.45)], c, 5)
    for a in range(0, 360, 45): loft(P, [(0, .1, .1, .28 + math.cos(math.radians(a)) * .15, -.28 + math.sin(math.radians(a)) * .15), (.06, .06, .06, .28 + math.cos(math.radians(a)) * .15, -.28 + math.sin(math.radians(a)) * .15)], ROCK_L if a % 90 else ROCK, 5)
    flame(P, .28, -.28, .02, .17, .32, LAV, LAV_L); flame(P, .31, -.25, .02, .1, .2, LAV_L, SUNG_L); [chain(P, [(x, y, 0), (x + .04 * s, y, .2), (x - .05 * s, y, .38)], [.09, .07, .006], BNE, 5) for x, y, s in ((-.96, -.94, 1), (.98, .98, -1), (-.72, -.98, -1), (.98, .74, 1))]
    totem_flag(P, -.98, .98, .6); totem_flag(P, .1, -.98, .5, LEF); red_tree(P, -.96, .2, .8, 3); red_tree(P, .98, .34, .72, 4)


def red_tree(P, x, y, s, k=0):
    chain(P, [(x, y, 0), (x + .03 * s, y, .22 * s), (x - .02 * s, y, .46 * s)], [.1 * s, .075 * s, .05 * s], TIM, 5); q = [(LEF, 1), (LEF_L, 1), (hexc("E89A3A"), 1)][k % 3][0]
    for dx, dy, z, w, f in ((.11, .03, .42, .32, .88), (-.11, -.03, .5, .34, 1.0), (.01, .02, .68, .36, 1.14)): loft(P, [((z - .06) * s, w * .6 * s, w * .6 * s, x + dx * s, y + dy * s), ((z + .03) * s, w * s, w * s, x + dx * s, y + dy * s), ((z + .16) * s, w * .66 * s, w * .66 * s, x + dx * s, y + dy * s), ((z + .24) * s, .03, .03, x + dx * s, y + dy * s)], shade(q, f), 7)
    for i in range(4): a = i * 1.6 + k; plate(P, [(0, -.05), (.06, 0), (.03, .09), (0, .05), (-.03, .09), (-.06, 0)], -.006, .006, shade(q, 1.25), T(x + math.cos(a) * .24 * s, y + math.sin(a) * .24 * s, .02, rx=80, rz=a * 50))


def phran_env(new, beast, mountain):
    P = new("forest_phran")
    for i, (x, y, s) in enumerate(scatter(8, 44, .8, .46)): red_tree(P, x, y, s * 1.12, i)
    mountain("mountain_phran", hexc("8C7468"), hexc("66534D"), hexc("D9B36A"), 15, 1.08)
    P = new("fruit_phran")                          # amber pumpkins
    for i, (x, y, s) in enumerate(scatter(3, 27, .5, .58)):
        for a in range(0, 360, 60): loft(P, [(0, .1, .1, x + math.cos(math.radians(a)) * .1, y + math.sin(math.radians(a)) * .1), (.1, .2, .2, x + math.cos(math.radians(a)) * .1, y + math.sin(math.radians(a)) * .1), (.22, .09, .09, x + math.cos(math.radians(a)) * .07, y + math.sin(math.radians(a)) * .07)], hexc("F08A2A") if a % 120 else hexc("FFB13D"), 5)
        chain(P, [(x, y, .2), (x + .02, y, .3), (x + .09, y, .33)], [.05, .04, .02], hexc("5E7A34"), 4)
    def tines(Q, s, y, z, h, M): chain(Q, [(s * .05, y + .02, z + h * .34), (s * .2, y + .08, z + h * .8), (s * .22, y + .0, z + h * 1.3)], [.05, .04, .008], BNE_D, 4, M); seg(Q, (s * .18, y + .07, z + h * .74), (s * .32, y, z + h), .03, .006, BNE_D, 4, M)
    beast("animal_phran", hexc("B0693A"), hexc("7C4526"), .3, .32, .52, .32, tines, .26)          # russet roe

    P = new("rockwall")                             # thrown up by the mountain boar, stands for two turns
    R = rnd(9)
    for x, y, w, h in ((0, 0, .62, 1.25), (-.5, .2, .48, .9), (.48, .26, .5, 1.0), (.3, -.46, .44, .7), (-.4, -.46, .46, .78), (.0, .6, .42, .74)): M = T(x, y, 0, rx=R.uniform(-12, 12), ry=R.uniform(-12, 12), rz=R.uniform(0, 60)); loft(P, [(-.1, w * 1.25, w * 1.2, 0, 0), (h * .55, w * .8, w * .74, 0, 0), (h, .03, .03, .05, 0)], [ROCK_D, ROCK], 6, M)
    for x, y, h, a in ((.18, -.2, .5, 24), (-.2, .3, .46, -26), (.6, -.1, .4, 40), (-.64, -.16, .38, -38)): crystal(P, x, y, .1, .15, h, ABR, 0, a); crystal(P, x + .06, y - .05, .05, .09, h * .7, ABR_L, 14, a)
