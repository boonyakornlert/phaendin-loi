# Harbour and warships, shared by every tribe. Runs inside build_assets.py's namespace, like undead.py.
# Pure magenta tones are placeholders: the game paints them in the owner's colour (see tinted() in view.js).
# Bows point to -Y; the waterline is z = 0 and crews stand on the deck at the spot named in SEAT (view.js).
FLAG, FLAG_D = hexc("FF00FF"), hexc("C000C0")
OAK, OAK_D, OAK_L = hexc("A56A38"), hexc("6E4222"), hexc("D2A066")
SAIL, ROPE = hexc("FBF1DA"), hexc("CDB27A")
IRN, IRN_D, IRN_L = hexc("707B87"), hexc("454E59"), hexc("A9B5C0")
BRASS, BRASS_D = hexc("F2B93B"), hexc("B97E1D")


def hull(P, secs, low=None, band=None, rail=None, deck=None, wall=.05, depth=.1):
    """secs from bow to stern: (y, half width at rail, half width at waterline, rail height, keel depth)"""
    low, band, rail, deck = low or OAK_D, band or FLAG, rail or OAK_L, deck or OAK
    prof = [low, band, rail, shade(rail, .7), deck, shade(rail, .7), rail, band, low, low]; vs, fs, cs = [], [], []; n = 10
    for y, wt, wb, zt, zk in secs:
        w2 = max(.012, wt - wall); zm = zt - .13; wm = wt * .96
        vs += [(-wb, y, zk), (-wm, y, zm), (-wt, y, zt), (-w2, y, zt), (-w2, y, zt - depth), (w2, y, zt - depth), (w2, y, zt), (wt, y, zt), (wm, y, zm), (wb, y, zk)]
    for r in range(len(secs) - 1):
        for i in range(n): j = (i + 1) % n; fs.append([r * n + i, r * n + j, r * n + n + j, r * n + n + i]); cs.append(prof[i])
    fs.append(list(range(n))); cs.append(band); fs.append([(len(secs) - 1) * n + i for i in range(n)][::-1]); cs.append(band)
    P.add(vs, fs, cs)


def planks(P, y0, y1, w, z, step=.13):
    y = y0 + step
    while y < y1: box(P, (0, y, z), (w, .014, .012), OAK_D); y += step


def shield(P, x, y, z, s, r=.12, col=None):
    M = T(x, y, z, rz=90 * s); loft(P, [(0, r * 2, r * 2, 0, 0), (.03, r * 1.7, r * 1.7, 0, 0)], [BRASS], 8, M @ T(rx=90)); loft(P, [(.02, r * 1.5, r * 1.5, 0, 0), (.045, r * 1.3, r * 1.3, 0, 0)], col or FLAG, 8, M @ T(rx=90)); loft(P, [(.04, r * .55, r * .55, 0, 0), (.075, r * .3, r * .3, 0, 0)], BRASS, 6, M @ T(rx=90))


def sail(P, M, w, h, belly=.16, cols=(None, None), n=5, taper=.86):
    """a square sail full of wind, striped; the wind blows to -Y"""
    c1, c2 = cols[0] or SAIL, cols[1] or FLAG
    for i in range(n):
        a, b = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
        for r in range(3):
            q = [(0, .0), (.5, 1.0), (1, .62)]; z0, z1 = -h * r / 3, -h * (r + 1) / 3; f = lambda x, z: -belly * math.sin(math.pi * min(1, -z / h * .82 + .1)) * (1 - (2 * x / w) ** 2 * .45); k = lambda z: 1 + (taper - 1) * (1 + z / h)
            p = [(a * k(z0), z0), (b * k(z0), z0), (b * k(z1), z1), (a * k(z1), z1)]; vs = [(x, f(x, z), z) for x, z in p] + [(x, f(x, z) + .022, z) for x, z in p]
            P.add(vs, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], [c2 if i % 2 else c1] * 6, M)


def pennant_(P, x, y, z, L=.3, h=.12):
    plate(P, [(0, 0), (L * .5, -h * .1), (L, -h * .5), (L * .5, -h * .8), (0, -h)], -.01, .01, FLAG, T(x, y, z, rz=70), FLAG_D)


def cannon(P, M, L=.6, r=.13):
    loft(P, [(-L * .32, r * 1.1, r * 1.1, 0, 0), (-L * .26, r * 2.1, r * 2.1, 0, 0), (0, r * 1.95, r * 1.95, 0, 0), (L * .5, r * 1.5, r * 1.5, 0, 0), (L * .56, r * 1.95, r * 1.95, 0, 0), (L * .66, r * 1.95, r * 1.95, 0, 0)], [IRN_D, IRN_D, IRN, IRN_L, IRN_D], 8, M, (None, BLACK))
    for z in (-L * .12, L * .22): loft(P, [(z, r * 2.15, r * 2.15, 0, 0), (z + L * .06, r * 2.1, r * 2.1, 0, 0)], BRASS, 8, M)


def ships_env(new):
    # --- harbour: quay on the land side (+Y), a jetty along one edge, an open berth in front
    P = new("port")
    box(P, (0, .78, .0), (1.94, .52, .34), hexc("A9A59A")); box(P, (0, .78, .19), (2.0, .58, .06), hexc("CDC8B8"))
    R = rnd(4)
    for i in range(9): box(P, (-.86 + i * .215, .52, R.uniform(-.06, .08)), (.15, .02, .09), hexc("8E8A80"))
    for y in (.46, .12, -.22, -.56, -.88):
        for x in (-.95, -.6): loft(P, [(-.62, .11, .11, x, y), (.24, .1, .1, x, y), (.27, .13, .13, x, y)], [OAK_D, OAK_L], 6)
    for i in range(13): box(P, (-.775, .52 - i * .118, .155 + (i % 3) * .006), (.5, .1, .045), shade(OAK, (1.0, .9, 1.1)[i % 3]))
    for x in (-.97, -.58): box(P, (x, -.16, .115), (.05, 1.42, .05), OAK_D)
    # lighthouse with a banded tower
    X, Y = .68, .8; loft(P, [(.2, .5, .5, X, Y), (.3, .44, .44, X, Y)], hexc("8E8A80"), 8)
    for i in range(4): a, b = .3 + i * .19, .3 + (i + 1) * .19; w = lambda z: .36 - (z - .3) * .16; loft(P, [(a, w(a), w(a), X, Y), (b, w(b), w(b), X, Y)], FLAG if i % 2 else SAIL, 8)
    loft(P, [(1.06, .36, .36, X, Y), (1.1, .36, .36, X, Y)], OAK_D, 8); loft(P, [(1.1, .17, .17, X, Y), (1.28, .17, .17, X, Y)], hexc("FFE58A"), 8); loft(P, [(1.28, .32, .32, X, Y), (1.46, .02, .02, X, Y)], FLAG_D, 8); loft(P, [(1.44, .05, .05, X, Y), (1.54, .01, .01, X, Y)], BRASS, 6)
    for a in range(0, 360, 45): q = math.radians(a); box(P, (X + math.cos(q) * .16, Y + math.sin(q) * .16, 1.15), (.018, .018, .1), OAK_D)
    box(P, (X, Y - .19, .42), (.12, .03, .2), OAK_D)
    # warehouse
    M = T(-.52, .82, .21); box(P, (0, 0, .15), (.62, .4, .3), OAK_L, M); [box(P, (-.31 + i * .155, -.203, .15), (.016, .012, .3), OAK_D, M) for i in range(5)]; box(P, (0, -.21, .12), (.2, .02, .22), OAK_D, M); plate(P, [(-.27, 0), (.27, 0), (0, .27)], -.37, .37, FLAG, T(-.52, .82, .5, rz=90), FLAG_D)
    # crane, cargo, bollards
    loft(P, [(.21, .1, .1, .12, .74), (.86, .07, .07, .12, .74)], OAK_D, 6); chain(P, [(.12, .8, .84), (.12, .5, .92), (.12, .2, .84)], [.07, .06, .045], OAK, 5); seg(P, (.12, .74, .6), (.12, .46, .88), .04, .04, OAK_D, 4); seg(P, (.12, .22, .84), (.12, .22, .5), .014, .014, ROPE, 4); box(P, (.12, .22, .42), (.17, .17, .16), OAK_L); box(P, (.12, .22, .42), (.18, .05, .17), BRASS_D)
    for x, y, z, s in ((.3, .92, .3, .18), (.27, .68, .28, .14), (-.74, -.02, .26, .17), (-.84, -.16, .24, .13)): box(P, (x, y, z), (s, s, s), OAK_L); box(P, (x, y, z), (s * 1.04, s * .22, s * 1.04), OAK_D); box(P, (x, y, z), (s * .22, s * 1.04, s * 1.04), OAK_D)
    for x, y in ((-.72, -.62), (-.86, -.5)): loft(P, [(.18, .12, .12, x, y), (.26, .16, .16, x, y), (.34, .12, .12, x, y)], hexc("B5562E"), 7); loft(P, [(.245, .166, .166, x, y), (.27, .166, .166, x, y)], IRN_D, 7)
    loft(P, [(.18, .06, .06, -.62, -.86), (.62, .035, .035, -.62, -.86)], OAK_D, 5); pennant_(P, -.62, -.86, .62)
    # --- raft for everyone keeps its own mesh; the three warships:
    P = new("ship_scout")           # slim sailing cutter
    hull(P, [(-1.14, .02, .01, .4, .12), (-.82, .2, .1, .3, -.08), (-.35, .34, .22, .22, -.16), (.25, .36, .25, .21, -.17), (.72, .29, .19, .27, -.1), (.96, .2, .12, .36, .02)]); planks(P, -.75, .85, .5, .125)
    seg(P, (0, -1.1, .38), (0, -1.42, .58), .07, .02, OAK_D, 5); loft(P, [(.34, .1, .12, 0, -1.12), (.5, .13, .13, 0, -1.16), (.58, .03, .03, 0, -1.2)], BRASS, 6)
    seg(P, (0, -.3, .1), (0, -.24, 1.86), .085, .05, OAK_D, 6); box(P, (0, -.3, 1.66), (1.16, .045, .045), OAK_L); box(P, (0, -.36, .66), (1.02, .04, .04), OAK_L); sail(P, T(0, -.33, 1.65), 1.1, .98); pennant_(P, 0, -.24, 1.86, .4, .15)
    plate(P, [(0, 0), (.0, .86), (.66, -.12)], -.01, .01, SAIL, T(0, -.42, .62, rz=-90)); seg(P, (0, -.3, 1.6), (0, -1.38, .56), .014, .014, ROPE, 3)
    for s in (-1, 1): seg(P, (s * .33, .3, .2), (0, -.26, 1.5), .014, .014, ROPE, 3); shield(P, s * .335, .06, .12, s, .1); shield(P, s * .33, .44, .13, s, .1)
    seg(P, (.26, .82, .3), (.34, 1.04, -.12), .05, .1, OAK_D, 4)

    P = new("ship_rammer")          # armoured galley behind an iron beak
    hull(P, [(-.92, .1, .05, .42, -.02), (-.66, .33, .2, .34, -.12), (-.2, .44, .31, .28, -.18), (.4, .44, .32, .28, -.18), (.82, .34, .22, .38, -.08), (.98, .24, .14, .52, .04)], low=IRN_D, rail=IRN_L); planks(P, -.6, .9, .7, .185)
    loft(P, [(-.02, .36, .4, 0, .12), (.2, .26, .32, 0, .12), (.5, .13, .15, 0, .1), (.76, .012, .012, 0, .08)], [IRN_D, IRN, IRN_L], 6, T(0, -.72, .02) @ ALONG); loft(P, [(.02, .4, .44, 0, .12), (.09, .37, .41, 0, .12)], BRASS, 6, T(0, -.74, .02) @ ALONG)
    for s in (-1, 1):
        chain(P, [(s * .24, -.74, .3), (s * .3, -.98, .34), (s * .26, -1.18, .28)], [.13, .09, .008], IRN_L, 5); box(P, (s * .19, -.83, .3), (.05, .06, .07), BRASS)
        for i in range(4): y = -.36 + i * .3; shield(P, s * .435, y, .2, s, .115, FLAG if i % 2 == 0 else FLAG_D); seg(P, (s * .4, y + .14, .16), (s * .88, y + .24, -.16), .035, .035, OAK_L, 4); box(P, (s * .88, y + .24, -.17), (.05, .13, .03), OAK_L)
        for y in (-.5, -.1, .3): seg(P, (s * .4, y, .28), (s * .5, y - .04, .46), .07, .006, IRN_L, 4)
    chain(P, [(0, .94, .44), (0, 1.1, .72), (0, 1.0, .98), (0, .84, 1.0)], [.17, .13, .1, .02], OAK_D, 6); seg(P, (0, 1.04, .82), (0, 1.0, .96), .14, .12, BRASS, 6)
    seg(P, (0, -.34, .18), (0, -.32, .98), .07, .05, OAK_D, 6); box(P, (0, -.36, .94), (.6, .04, .04), OAK_L); sail(P, T(0, -.38, .93), .56, .42, .08, (FLAG, FLAG_D), 3)

    P = new("ship_bomber")          # broad gun ship, one great mortar and two broadside guns
    hull(P, [(-1.02, .16, .06, .5, .02), (-.74, .42, .27, .38, -.14), (-.2, .53, .38, .31, -.2), (.42, .53, .38, .31, -.2), (.84, .45, .29, .42, -.12), (1.02, .38, .22, .56, .0)]); planks(P, -.7, .6, .92, .215)
    loft(P, [(.2, .66, .66, 0, -.28), (.3, .58, .58, 0, -.28)], IRN_D, 10); [box(P, (s * .21, -.24, .4), (.07, .34, .26), OAK_D) for s in (-1, 1)]; cannon(P, T(0, -.24, .46, rx=62), .92, .165)
    for s in (-1, 1):
        box(P, (s * .37, .22, .27), (.2, .2, .1), OAK_D); cannon(P, T(s * .4, .18, .37, rz=s * -58, ry=0) @ T(rx=80) if s > 0 else T(s * .4, .18, .37, rz=58) @ T(rx=80), .42, .075)
        for y in (-.5, .34): box(P, (s * .53, y, .14), (.03, .15, .11), BLACK); box(P, (s * .545, y, .22), (.03, .17, .035), BRASS)
    box(P, (0, .82, .5), (.8, .4, .3), FLAG); box(P, (0, .82, .66), (.88, .48, .045), OAK_L)
    for x in (-.24, 0, .24): box(P, (x, 1.03, .5), (.12, .02, .13), hexc("FFE58A")); box(P, (x, .61, .5), (.1, .02, .13), hexc("FFE58A"))
    for x in (-.42, .42): [box(P, (x, y, .73), (.035, .035, .12), OAK_L) for y in (.62, .82, 1.02)]; box(P, (x, .82, .8), (.045, .46, .03), BRASS)
    for x, y, z in ((-.17, .42, .27), (-.05, .46, .27), (-.11, .44, .37), (.08, .44, .27)): loft(P, [(z - .055, .05, .05, x, y), (z, .13, .13, x, y), (z + .055, .05, .05, x, y)], IRN_D, 7)
    loft(P, [(.68, .09, .09, .3, .96), (.94, .06, .06, .3, .96), (.96, .1, .1, .3, .96), (1.06, .1, .1, .3, .96), (1.12, .02, .02, .3, .96)], [OAK_D, BRASS, hexc("FFE58A"), BRASS], 6)
    seg(P, (-.3, .98, .66), (-.3, 1.02, 1.36), .05, .03, OAK_D, 5); pennant_(P, -.3, 1.02, 1.36, .42, .18)

    P = new("ship_jug")             # a floating fortress for one giant
    hull(P, [(-1.12, .3, .16, .4, -.04), (-.86, .62, .42, .32, -.16), (-.2, .8, .6, .26, -.22), (.5, .8, .6, .26, -.22), (.94, .62, .42, .34, -.12), (1.1, .46, .28, .44, .0)], low=OAK_D, rail=IRN_L, wall=.09); planks(P, -.8, .95, 1.36, .165, .16)
    for s in (-1, 1):
        for i in range(5): y = -.62 + i * .32; seg(P, (s * .74, y, .1), (s * 1.06, y - .03, .2), .14, .008, IRN_L, 5); shield(P, s * .79, y + .16, .14, s, .12)
        chain(P, [(s * .3, -1.04, .34), (s * .4, -1.3, .5), (s * .3, -1.46, .74)], [.17, .12, .01], IRN_L, 6)
        loft(P, [(.2, .13, .13, s * .52, .92), (.86, .09, .09, s * .52, .92)], OAK_D, 6); loft(P, [(.86, .18, .18, s * .52, .92), (.94, .22, .22, s * .52, .92)], IRN_D, 6); flame(P, s * .52, .92, .92, .16, .32, hexc("FF8A2A"), LIT)
    loft(P, [(-.1, .56, .4, 0, .16), (.18, .4, .32, 0, .16), (.46, .02, .02, 0, .12)], [IRN_D, IRN], 6, T(0, -1.02, .02) @ ALONG); loft(P, [(0, .6, .44, 0, .16), (.07, .56, .42, 0, .16)], BRASS, 6, T(0, -1.0, .02) @ ALONG)
