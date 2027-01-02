# Short moving sketches of the beast hunters' skills. ARGS: root dir skill <name> <from> <to> [scale]; draws only every frame in [from, to)
NAME, F0, F1, KS = ARGS[3], int(ARGS[4]), int(ARGS[5]), float(ARGS[6]) if len(ARGS) > 6 else 1
FPS = 24; Q = 2.2; sc, cam = light("C6D8F0", .75, "FFF0D8", 3.0, "FFC27A", 1.6); sc.eevee.taa_render_samples = 12; BGN = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"); SUN_, RIM_ = bpy.data.objects["Sun"], bpy.data.objects["Rim"]
G1, G2 = hexc("93B65A"), hexc("89AC52"); SNOW = hexc("FFF7DC")


def e01(t, a, b): return max(0, min(1, (t - a) / (b - a)))
def sm(t, a, b): x = e01(t, a, b); return x * x * (3 - 2 * x)
def pop(t, a, b): x = e01(t, a, b); return 0 if x == 0 else 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2      # overshoots, then settles
def hop(t, a, b): x = e01(t, a, b); return 4 * x * (1 - x)
def mix(a, b, k): return tuple(p + (q - p) * k for p, q in zip(a, b))
def face(a, b): return math.atan2(b[0] - a[0], -(b[1] - a[1]))


def tile(i, j, c=None, deco=None):
    P = Part("tile"); g = c or (G1 if (i + j) % 2 else G2); loft(P, [(-.55, 2.06, 2.06, 0, 0), (-.16, 2.2, 2.2, 0, 0), (0, 2.2, 2.2, 0, 0)], [hexc("8A5A36"), shade(g, .8)], caps=(None, g)); R = rnd(i * 7 + j * 13 + 50)
    for k in range(5): x, y = R.uniform(-.9, .9), R.uniform(-.9, .9); plate(P, [(-.03, 0), (.03, 0), (.05, .13)], -.01, .01, MOSS_L, T(x, y, 0, rz=R.uniform(0, 180)))
    if deco == "tree": [pine(P, x, y, 0, s * 2.2) for x, y, s in ((-.5, .3, 1), (.3, .5, 1.25), (.1, -.3, .9), (.66, -.5, .8))]
    r = build("tile", lambda: [P]); r.location = (i * Q, j * Q, 0); return r


class Act:
    def __init__(s, name, at, look=(0, -1), k=.8, fn=None): s.r = make(name, fn); s.at = Vector((at[0] * Q, at[1] * Q, 0)); s.k = k; s.look = math.atan2(look[0], -look[1]); s.put()
    def put(s, dx=0, dy=0, dz=0, rx=0, ry=0, rz=0, k=1.0, sx=1, sz=1): s.r.location = s.at + Vector((dx, dy, dz)); s.r.rotation_euler = (math.radians(rx), math.radians(ry), s.look + math.radians(rz)); q = max(.0001, s.k * k); s.r.scale = (q * sx, q * sx, q * sz)
    def limb(s, n, rx=0, ry=0, rz=0):
        for o in s.r.children:
            if o.name.split(".")[0].endswith("_" + n): o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
    def walk(s, ph, a=26):
        for n, q in (("FootL", 0), ("FootR", 1), ("LegFL", 0), ("LegBR", 0), ("LegFR", 1), ("LegBL", 1)): s.limb(n, math.sin(ph + q * math.pi) * a)
    def idle(s, t, a=1.0): s.limb("Head", math.sin(t * 3 + s.at.x) * 2 * a); s.limb("MountHead", math.sin(t * 2.4 + s.at.x) * 3 * a)


def foe(at, look, tr="hemman", kind="warrior", k=.95): setpal(**TRIBES[tr]); f = dict(warrior=warrior, archer=archer, defender=defender)[kind]; a = Act("foe", at, look, k, f); setpal(**TRIBES["yantra"]); setpal(TEAM=MUS, TEAM_D=MUS_D); return a


LIVE = []
def fx(draw, glow=True): P = Part("fxq" if glow else "q"); draw(P); LIVE.append(make("fx", lambda: [P])) if P.v else None
def sweep():
    for r in LIVE:
        for o in list(r.children): m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
        bpy.data.objects.remove(r)
    LIVE.clear()


VIEW = lambda: cam.rotation_euler.to_matrix().to_4x4() @ T(rx=-90)         # turns XZ plates toward the lens
def star(P, c, r, n=10, col=None, inner=.35, spin=0): M = Matrix.Translation(c) @ VIEW() @ T(ry=spin); pts = [(math.sin(math.pi * i / n) * r * (1 if i % 2 == 0 else inner), math.cos(math.pi * i / n) * r * (1 if i % 2 == 0 else inner)) for i in range(2 * n)]; plate(P, pts, -.02, .02, col or SNOW, M)
def bang(t, t0, c, r=1.0, col=None):
    x = e01(t, t0, t0 + .32)
    if 0 < x < 1:
        fx(lambda P: (star(P, c, r * (.5 + x * .8) * (1 - x * .35), 9, col or SUNG, .42, x * 30), star(P, Vector(c) - (Vector(c) - cam.location).normalized() * .3, r * (.35 + x * .5) * (1 - x * .6), 9, SNOW, .5, x * 30)))
        fx(lambda P: [spike(P, Vector(c) + d * r * (.5 + x), Vector(c) + d * r * (.9 + x * 1.5), .12 * (1 - x), col or SUNG, 4) for d in [Vector((math.cos(a), math.sin(a), .5 + .3 * math.sin(a * 3))) for a in [i * .785 for i in range(8)]]])
def ring(P, c, r, w, col, n=28, h=.05): [seg(P, (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r, c[2]), (c[0] + math.cos(a + 6.2832 / n) * r, c[1] + math.sin(a + 6.2832 / n) * r, c[2]), w, w, col, 4) for a in [6.2832 * i / n for i in range(n)]]
def puff(t, t0, c, r=.8, col=None, n=8, L=.6):
    x = e01(t, t0, t0 + L)
    if 0 < x < 1: fx(lambda P: [loft(P, [(-.2 * s, .5 * s, .5 * s, 0, 0), (0, .9 * s, .9 * s, 0, 0), (.3 * s, .4 * s, .4 * s, 0, 0)], col or hexc("D9CDB4"), 6, T(c[0] + math.cos(a) * r * x ** .5, c[1] + math.sin(a) * r * x ** .5, c[2] + .15 + .5 * x)) for a, s in [(i * 6.2832 / n + .3, .55 * (1 - x) * (1 + .3 * (i % 3))) for i in range(n)]], False)
def motes(t, c, r, n, col, sp=.6, H=1.8, size=.09): fx(lambda P: [loft(P, [(-s, .01, .01, 0, 0), (0, s * 1.3, s * 1.3, 0, 0), (s, .01, .01, 0, 0)], col, 4, T(c[0] + math.cos(i * 2.4) * r * (.4 + .6 * ((i * .37) % 1)), c[1] + math.sin(i * 2.4) * r * (.4 + .6 * ((i * .37) % 1)), c[2] + H * ((t * sp + i * .29) % 1))) for i, s in [(i, size * (1 - abs(2 * ((t * sp + i * .29) % 1) - 1)) + .004) for i in range(n)]])


BOARD = lambda w, h, trees=(): [tile(i, j, None, "tree" if (i, j) in trees else None) for i in range(-w, w + 1) for j in range(-h, h + 1)]
def shot(c, s, az=32, el=30, shake=0, t=0): aim(cam, Vector(c) + Vector((math.sin(t * 91) * shake, math.cos(t * 77) * shake, math.sin(t * 63) * shake)), az, el, s)


# ------------------------------------------------------------------ the seven sketches: setup returns a function of time
def k_catch():
    BOARD(2, 1, ((-2, 1), (2, 1), (1, 1))); h = Act("snare", (-1, 0), (.75, -1), .95); c = Act("crag_cub", (1, 0), (-1, -.8), .95); g = Act("crag", (1, 0), (-.6, -1), .92)
    def f(t):
        shot((0, 0, .8), 7.2 + .8 * sm(t, 2.0, 2.6), 28, 26, .05 * (1 - e01(t, 2.35, 2.9)) if t > 2.35 else 0, t); x = sm(t, .55, .95); tight = sm(t, .95, 1.5); h.put(0, 0, .1 * hop(t, .4, .8), 0, 0, 0); h.limb("HandR", -70 * hop(t, .35, 1.0)); h.idle(t)
        for o in h.r.children: o.hide_render = "_fxLasso" in o.name and t > .55
        w = math.sin(t * 40) * 7 * (1 if .95 < t < 1.9 else 0); c.put(w * .008, 0, .25 * hop(t, .2, .45) + .9 * sm(t, 1.5, 2.15), 0, w, 200 * sm(t, 1.5, 2.3) ** 2, (1 + .25 * sm(t, 1.5, 2.2)) * (1 if t < 2.3 else 0)); c.walk(t * 22 if .9 < t < 1.6 else 0)
        g.put(0, 0, .0, -14 * hop(t, 2.3, 2.75), 0, 0, pop(t, 2.3, 2.75), 1, 1); g.idle(t)
        if .55 < t < 2.3:
            p = mix((-.35 * Q - 1.0, 0, 2.0), (Q, 0, .75 + .9 * sm(t, 1.5, 2.15)), x); r = .6 + .5 * hop(t, .55, .95) - .0 * tight
            fx(lambda P: (ring(P, p, r, .06, SUNG_L), [ring(P, (p[0], p[1], p[2] + d * (.25 - .1 * tight)), r * .96, .045, SUNG_L) for d in (-1, 1) if tight > .1], chain(P, [(-Q + .3, -.1, 1.25), mix((-Q + .3, -.1, 1.25), p, .33)[:2] + (1.25 + .28 * math.sin(t * 19) * (1 - tight),), mix((-Q + .3, -.1, 1.25), p, .66)[:2] + (p[2] * .8 + .25 * math.cos(t * 17) * (1 - tight),), (p[0] - r, p[1], p[2])], [.05] * 4, SUNG_L, 5)))
        if 1.45 < t < 2.4: motes(t, (Q, 0, .1), 1.1, 16, SUNG_L, 1.4, 2.4, .1); fx(lambda P: [ring(P, (Q, 0, .04), 1.0 * ((t * 1.6 + q) % 1) + .1, .05 * (1 - (t * 1.6 + q) % 1), SUNG) for q in (0, .5)])
        bang(t, 2.25, (Q, 0, 1.3), 2.0); puff(t, 2.4, (Q, 0, 0), 1.7, None, 10)
    return f, 3.5


def k_crag():
    BOARD(3, 1, ((-3, 1), (-2, 1), (3, 1))); g = Act("crag", (-2, 0), (1, 0), .9); es = [foe((i, 0), (-1, 0), "hemman", ("defender", "warrior", "archer")[i]) for i in range(3)]; R = rnd(4)
    sh = [[(R.uniform(-.75, .75), R.uniform(-.75, .75), R.uniform(.5, .8), R.uniform(-16, 16), R.uniform(-16, 16)) for _ in range(7)] for i in range(3)]
    def f(t):
        hit = 1.05; shot((.05 * Q, 0, .9), 11.4, 24, 30, .12 * (1 - e01(t, hit, 1.9)) if t > hit else 0, t); up = sm(t, .25, .75) * (1 - e01(t, .92, hit)); g.put(-.1 * up, 0, .18 * up, -30 * up, 0, 0); [g.limb(n, 46 * up) for n in ("LegFL", "LegFR")]; g.idle(t); puff(t, hit, (-2 * Q + .9, 0, 0), 1.3)
        if .3 < t < hit: motes(t, (-2 * Q, 0, .1), 1.3, 14, ABR, 1.2, 2.2, .1)
        for i, a in enumerate(es):
            t0 = hit + .12 + i * .2; rise = pop(t, t0, t0 + .25) * (1 - .12 * sm(t, 2.5, 3.0)); u = hop(t, t0, t0 + .75); a.put(.35 * sm(t, t0, t0 + .7), 0, 2.1 * u + .0, 0, 0, 300 * sm(t, t0, t0 + .75), 1); a.put(.25 * sm(t, t0, t0 + .7), -1.55 * sm(t, t0, t0 + .7), 2.3 * u, 200 * 0, 70 * sm(t, t0, t0 + .3) * (1 - sm(t, 2.6, 2.9)) if t > t0 else 0, 260 * u); a.idle(t)
            if rise > 0: fx(lambda P: [(loft(P, [(-.3, w * 1.3, w * 1.2, 0, 0), (.9 * h * rise, w * .72, w * .66, 0, 0), (1.5 * h * rise, .02, .02, .05, 0)], [ROCK_D, ROCK], 6, T(i * Q + x, y, 0, rx=rx, ry=ry))) for x, y, w, rx, ry in sh[i] for h in [1.5 - 1.1 * max(abs(x), abs(y))]], False); fx(lambda P: [crystal(P, i * Q + x * 1.1, y * 1.1, 0, .17, .75 * rise, ABR if k % 2 else ABR_L, rx * 1.6, ry * 1.6) for k, (x, y, w, rx, ry) in enumerate(sh[i][:4])])
            bang(t, t0 + .02, (i * Q, 0, 1.0), 1.3, ABR); puff(t, t0 + .05, (i * Q, 0, 0), 1.1, None, 8, .5)
        if t > hit: fx(lambda P: chain(P, [(-2 * Q + 1 + k * .62, .22 * (-1) ** k, .03) for k in range(int(1 + 10 * e01(t, hit, hit + .5)))], [.13] * 12, ABR, 4) if e01(t, hit, hit + .5) > .05 and t < 2.4 else None)
    return f, 3.5


def k_whale():
    BOARD(3, 1, ((-3, 1), (-1, 1), (3, 1))); w = Act("whale", (-2, 0), (1, 0), .92); a = foe((0, 0), (-1, 0), "saharin", "defender"); b = foe((2, 0), (-1, 0), "saharin", "warrior"); J = lambda t: None
    def f(t):
        shot((.0, 0, 1.3), 11.2, 22, 24, .1 * (1 - e01(t, 2.55, 3.0)) if t > 2.55 else 0, t); x = sm(t, .5, 1.2); y = sm(t, 1.3, 2.05); fat = sm(t, 1.1, 1.25) * (1 - sm(t, 2.3, 2.45)); dive = hop(t, .55, 1.45); px = (-2 + 1.45 * x + 1.15 * y) * Q; w.put(px + 2 * Q, 0, .55 + .12 * math.sin(t * 3) - .75 * dive + 1.0 * y + .25 * hop(t, 2.2, 2.6), 22 * hop(t, .5, 1.1) - 20 * hop(t, 1.15, 1.7) + 24 * hop(t, 2.15, 2.75), 0, 0, 1, 1 + .16 * fat, 1 + .1 * fat)
        s = e01(t, .95, 1.2); gone = 1.2 < t < 2.4
        if t < 1.2: a.put(-.6 * s, 0, .9 * s + .03 * abs(math.sin(t * 30)) * (t > .6), 0, -40 * s, 0, 1 - .55 * s)
        elif t < 2.38: a.put(0, 0, -9)
        else: z = e01(t, 2.38, 2.62); q = e01(t, 2.62, 3.05); a.put(.9 * Q + 1.1 * Q * z - 1.1 * q, -1.1 * q, 2.3 * (1 - z) + .9 * hop(t, 2.62, 3.05), 0, 360 * z + 80 * q, 0)
        k = e01(t, 2.62, 3.1); b.put(.5 * k, 1.2 * k, .8 * hop(t, 2.62, 3.1), 0, 80 * sm(t, 2.62, 2.9), 0)
        if .6 < t < 1.25: fx(lambda P: [chain(P, [(px + 1.1 + .25 * j, math.cos(t * 14 + k * 2.1 + j) * (.12 + .11 * j), .95 + math.sin(t * 14 + k * 2.1 + j) * (.12 + .11 * j)) for j in range(6)], [.02, .04, .05, .05, .04, .01], hexc("BFE6FF"), 4) for k in range(3)])
        puff(t, 1.15, (0, 0, .2), .9, hexc("E4ECFA")); bang(t, 2.58, (2 * Q, 0, .9), 1.7, hexc("7FC8F5")); puff(t, 2.6, (2 * Q, 0, 0), 1.5, hexc("E4ECFA"), 10)
        if t > 2.35 and t < 2.62: fx(lambda P: [seg(P, (.95 * Q, d * .2, 2.1 + d * .15), (1.75 * Q, d * .25, 1.3), .02, .07, hexc("BFE6FF"), 4) for d in (-1, 0, 1)])
    return f, 3.5


def k_cat():
    BOARD(2, 2, ((-2, 2), (2, 2), (-2, -2), (1, 2))); cs = [Act("cat", (-1, 0), (1, 0), .85) for _ in range(3)]; a = foe((1, 0), (-1, 0), "kacha", "warrior"); to = [(1, .0), (0, 1.35), (0, -1.35)]; to = [(.15, 0), (.95, 1.5), (.95, -1.5)]
    def f(t):
        shot((.1 * Q, 0, .9), 8.6, 24, 32, .1 * (1 - e01(t, 2.4, 2.8)) if t > 2.4 else 0, t); x = sm(t, .55, 1.15); los = [(0, 0), (.0, 0)]
        for i, c in enumerate(cs):
            d = Vector((to[i][0] - 0, to[i][1], 0)) * Q * x; c.look = face((-1 * Q + d.x, d.y), (Q, 0)) if x > .5 else math.atan2(1, 0); ph = math.sin(t * 50) * .05 * (.35 < t < .55); dead = (i == 0 and t > 1.75) or (i == 1 and t > 2.75); k = 1
            if i == 2: l = sm(t, 2.15, 2.42); d = d + Vector((.75 * Q * l, .62 * Q * l, 0)); c.put(d.x, d.y + ph, 1.1 * hop(t, 2.15, 2.45) + .25 * hop(t, .55, 1.15), -18 * hop(t, 2.15, 2.45))
            else: c.put(d.x, d.y + ph, .25 * hop(t, .55, 1.15), 0, 0, 0, 0 if dead else 1)
            c.walk(t * 24 if .5 < t < 1.2 or i == 2 and 2.1 < t < 2.45 else 0); c.idle(t)
        puff(t, .5, (-Q, 0, .2), 1.1, SHD_L, 9); puff(t, 1.72, (-Q + .15 * Q, 0, .2), 1.3, SHD_L, 12, .8); bang(t, 1.68, (-.75 * Q, 0, 1), .8, VIO); puff(t, 2.72, (-.05 * Q, 1.5 * Q, .2), 1.3, SHD_L, 12, .7)
        s = hop(t, 1.3, 1.95); dn = sm(t, 2.42, 2.75); a.put(-.95 * Q * s + .5 * dn, .9 * dn, .5 * s + .7 * hop(t, 2.42, 2.8), 0, 80 * dn, 0); a.limb("HandR", -60 * s)
        if 2.34 < t < 2.66: q = e01(t, 2.34, 2.66); fx(lambda P: [plate(P, [(-1.5 + 3 * q * .3, -.05), (-.3, .1), (1.5, .0), (-.2, -.09)], -.03, .03, VIO_L if k % 2 else VIO, Matrix.Translation((Q, 0, 1.0)) @ VIEW() @ T(ry=-40 + k * 22, z=-.34 + k * .34)) for k in range(3)])
        bang(t, 2.4, (Q, 0, 1.0), 1.5, VIO)
        if t < .6: motes(t, (-Q, 0, .1), 1.1, 14, VIO, 1.3, 2.2, .1)
    return f, 3.4


def k_forge():
    BOARD(3, 1, ((-3, 1), (3, 1), (0, 1))); g = Act("forge", (-2, 0), (1, 0), .95); es = [foe((i, 0), (-1, 0), "hemman", ("warrior", "warrior", "archer")[i]) for i in range(3)]; R = rnd(6); bl = [(R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(.5, 1.1)) for _ in range(40)]
    def f(t):
        shot((.05 * Q, 0, .8), 11.4, 22, 28, .05 if 1.0 < t < 2.3 else 0, t); ch = sm(t, .2, .9); b = e01(t, 1.0, 1.35) * (1 - sm(t, 2.2, 2.45)); g.put(-.25 * ch * (1 - e01(t, .95, 1.05)) + .1 * b, 0, 0, -12 * ch * (1 - e01(t, .95, 1.05)) + math.sin(t * 50) * b, 0, 0, 1, 1 + .07 * ch * (1 - e01(t, .95, 1.1)), 1 + .07 * ch * (1 - e01(t, .95, 1.1)))
        if t < 1.0: motes(t, (-2 * Q, 0, .5), 1.0, 20, LAV_L, 1.5, 2.6, .1)
        reach = 3.9 * Q * e01(t, 1.0, 1.4); x0 = -2 * Q + 1.55
        if b > .02:
            fx(lambda P: [loft(P, [(-.5 * s, .01, .01, 0, 0), (0, s, s, 0, 0), (.75 * s, .01, .01, 0, 0)], (LAV, LAV_L, hexc("FF8E2B"))[k % 3], 5, T(x0 + reach * u, y * .34 * (.25 + u), .62 + z * .3 * (.3 + u) + .15 * u + .42 * (1 - u), ry=90 + y * 20, rx=t * 400)) for k, (y, z, w) in enumerate(bl) for u in [((t * 2.1 + k / 40) % 1)] for s in [(.2 + .62 * u ** .6) * w * b * (1 - .55 * u ** 4)]])
            fx(lambda P: chain(P, [(x0 + reach * i / 5, 0, .62 + .42 * (1 - i / 5) + .03 * math.sin(t * 40 + i)) for i in range(6)], [.16 * b, .26 * b, .3 * b, .3 * b, .24 * b, .05], SUNG_L, 7))
        for i, a in enumerate(es):
            t0 = 1.12 + i * .1; k = sm(t, t0, t0 + .25); a.put(.28 * k + .04 * math.sin(t * 60) * b * k, .0, .0, 0, 14 * k * b, 0, 1 - .999 * sm(t, 2.2 + i * .06, 2.4 + i * .06) if i < 2 else 1); puff(t, 2.24 + i * .06, (i * Q, 0, .2), .8, CRU_L) if i < 2 else None
            m = sm(t, t0 + .1, t0 + .5)
            if m > 0: fx(lambda P: [loft(P, [(.005, 1.9 * m, 1.9 * m, 0, 0), (.05, 1.75 * m, 1.75 * m, 0, 0)], LAV, 9, T(i * Q, 0, 0, rz=i * 17))] + [flame(P, i * Q + math.cos(q * 1.3) * .62 * m, math.sin(q * 1.3) * .62 * m, .03, .26 * m, (.45 + .2 * math.sin(t * 11 + q * 2 + i)) * m, LAV, LAV_L) for q in range(5)]); fx(lambda P: [loft(P, [(.05, w * .5, w * .42, x * .6, y * .6), (.09, w * .36, w * .3, x * .6, y * .6)], CRU_D, 6, T(i * Q, 0, 0)) for x, y, w in bl[i * 7:i * 7 + 5]], False) if m > .9 else None
    return f, 3.4


def k_grove():
    BOARD(2, 2, ((-2, 2), (2, 2), (-2, -2))); g = Act("grove", (0, 0), (0, -1), .85); ps = [(-1, -1), (1, -1), (1, 1)]; es = [foe(p, (-p[0], -p[1]), "phidip" if 0 else "hemman", k) for p, k in zip(ps, ("warrior", "defender", "archer"))]; h = Act("snare", (-1, 0), (.2, -1), .9); R = rnd(3)
    def f(t):
        hit = .85; shot((0, 0, .9), 9.0, 30, 36, .07 * (1 - e01(t, hit, 1.3)) if t > hit else 0, t); up = sm(t, .2, .55) * (1 - e01(t, .72, hit)); g.put(0, 0, .15 * up, -20 * up); [g.limb(n, 40 * up) for n in ("LegFL", "LegFR")]; g.idle(t)
        r = 3.9 * sm(t, hit, 1.6)
        if 0 < r < 3.85: fx(lambda P: (ring(P, (0, 0, .06), r, .12, MOSS_L, 36), ring(P, (0, 0, .05), r * .82, .07, SUNG_L, 36)))
        for i, a in enumerate(es):
            t0 = 1.2 + i * .12; b = sm(t, t0, t0 + .5); w = math.sin(t * 26) * 4 * (b > .2) * (1 - sm(t, 2.4, 2.8)); a.put(0, 0, .12 * b, 0, w, 0); x, y = ps[i][0] * Q, ps[i][1] * Q
            if b > 0:
                fx(lambda P: [chain(P, [(x + math.cos(q + .9 * j * .5) * (.85 - .1 * j), y + math.sin(q + .9 * j * .5) * (.85 - .1 * j), -.1 + .24 * j) for j in range(1 + int(6 * b))], [.2, .17, .14, .12, .09, .06, .01], hexc("7B5F49"), 5) for q in (0, 1.57, 3.14, 4.71) if int(6 * b) > 0], False)
                k = pop(t, t0 + .4, t0 + .8); fx(lambda P: [maple(P, x + math.cos(q) * .46, y + math.sin(q) * .46, 1.28 + .1 * (q % 2), .24 * k, int(q * 3), 9) for q in (0.9, 2.47, 4.0, 5.6)], False) if k > .05 else None
            bang(t, t0, (x, y, .5), .9, MOSS_L)
        R2 = rnd(8)
        for i in range(16):
            x, y = R2.uniform(-4.4, 4.4), R2.uniform(-4.4, 4.4); d = math.hypot(x, y); k = pop(t, hit + d * .17, hit + d * .17 + .4)
            if k > .05 and 1.2 < d and min(math.hypot(x - p[0] * Q, y - p[1] * Q) for p in ps + [(-1, 0)]) > 1.0: fx(lambda P: (seg(P, (x, y, 0), (x, y, .75 * k), .11 * k, .07 * k, hexc("7B5F49"), 5), maple(P, x, y, .95 * k, .42 * k, i, 14)), False)
        h.put(0, 0, .25 * hop(t, 1.9, 2.3)); h.idle(t); motes(t, (-Q, 0, .1), .9, 14, MOSS_L, 1.1, 2.2, .11) if t > 1.3 else None; motes(t, (0, 0, .1), 1.2, 14, SUNG_L, .8, 2.8, .09) if t < 1.2 else None
    return f, 3.3


def k_eclipse():
    """Swallow the Land: the island loses a bite three tiles wide. Whoever stood there burns in the beast's stomach, a night with a black sun in it, and is dropped back"""
    HOLE = {(i, j) for i in (0, 1, 2) for j in (-1, 0, 1)}; TR = {(-4, 2), (-3, 2), (-1, 2), (3, 2), (-4, -2), (1, 1)}; CH = Vector((Q, 0, 0)); land, bite = {}, {}
    for i in range(-4, 4):
        for j in range(-2, 3): (bite if (i, j) in HOLE else land)[i, j] = tile(i, j, None, "tree" if (i, j) in TR else None)
    def under(P, land, f=1):
        R = rnd(5)
        for (i, j) in land: h = (2.6 - .5 * abs(i + .5) + R.uniform(-.4, .6)) * f; loft(P, [(-.5 - max(.6, h) * 1.1, .3, .3, i * Q + R.uniform(-.3, .3), j * Q), (-.5 - max(.6, h) * .45, 1.5, 1.5, i * Q, j * Q), (-.5, 2.1, 2.1, i * Q, j * Q)], [hexc("5E3D28"), hexc("7A4E30")], 6)
    make("under", lambda: [(lambda P: (under(P, land), P)[1])(Part("rock"))]); belly_rock = make("under2", lambda: [(lambda P: (under(P, [(i - 1, j) for i, j in bite], .8), P)[1])(Part("rock"))])
    g = Act("eclipse", (-3, 0), (.9, -.75), .95); m = Act("maw", (0, 0), (0, -1), 1); ps = [(0, 0), (1, 1), (1, -1), (2, 0), (2, -1)]; es = [foe(p, (-1, -.35), "saharin", k) for p, k in zip(ps, ("defender", "warrior", "archer", "warrior", "warrior"))]; R = rnd(11); crumbs = [(R.uniform(-4, 4), R.uniform(-3.4, 3.4), R.uniform(.15, .5), R.uniform(2, 7), R.uniform(0, 360)) for _ in range(38)]
    IN = Vector((0, 120, 0)); ribs = make("ribs", lambda: [(lambda P: ([chain(P, [(s * 1.0, y, -4.6 - y * .2), (s * 4.6, y + .3, -4.0 - y * .2), (s * 7.0 - s * k * .5, y + .5, -.6 - y * .2), (s * 6.5 - s * k * .5, y + .3, 2.9 - y * .2), (s * 3.9, y - .2, 5.0 - y * .2), (s * 1.5, y - .6, 5.5 - y * .2)], [.6, .8, .85, .72, .5, .06], (IVO, IVO_D, hexc("7F6C58"))[k], 7) for s in (-1, 1) for k, y in enumerate((2.5, 7, 11.5))], P)[1])(Part("rib"))]); ribs.location = IN
    def carry(c, rot, k, scale=1):
        """moves the bitten piece with everyone on it; rot is a z turn"""
        q = Matrix.Rotation(rot, 4, "Z")
        for (i, j), r in bite.items(): r.location = Vector(c) + q @ (Vector(((i - 1) * Q, j * Q, 0)) * scale); r.rotation_euler = (0, 0, rot); r.scale = [max(.0001, k * scale)] * 3
        belly_rock.location, belly_rock.rotation_euler, belly_rock.scale = Vector(c), (0, 0, rot), [max(.0001, k * scale)] * 3
    def men(f):
        for i, a in enumerate(es): a.r.location, a.r.rotation_euler, z = f(i, a); a.r.scale = [max(.0001, z * a.k)] * 3
    def spot(c, i, rot, scale=1): return Vector(c) + Matrix.Rotation(rot, 4, "Z") @ (Vector(((ps[i][0] - 1) * Q, ps[i][1] * Q, 0)) * scale)
    def stomach(t, u):
        """a night inside the ribs"""
        C = IN + Vector((0, 17, -1.0)); R_ = 2.75 * (1 + .05 * math.sin(u * 5)) * pop(u, 0, .5)
        fx(lambda P: loft(P, [(-.02, 1.72 * R_, 1.72 * R_, 0, 0), (.02, 1.72 * R_, 1.72 * R_, 0, 0)], hexc("050409"), 40, Matrix.Translation(C - (C - cam.location).normalized()) @ VIEW() @ T(rx=90)), False)
        fx(lambda P: (loft(P, [(-.02, 1.86 * R_, 1.86 * R_, 0, 0), (.02, 1.86 * R_, 1.86 * R_, 0, 0)], SUNG_L, 40, Matrix.Translation(C) @ VIEW() @ T(rx=90)), [plate(P, [(-.1 * R_, .88 * R_), (.1 * R_, .88 * R_), (.05 * R_, 1.12 * R_), (-.02 * R_, R_ * (1.3 + .3 * (i % 2) + .1 * math.sin(u * 7 + i * 2)))], .05 + (i % 2) * .05, .1 + (i % 2) * .05, SUNG if i % 2 else LAV, Matrix.Translation(C) @ VIEW() @ T(ry=i * 12 + u * 16)) for i in range(30)]))
        fx(lambda P: [gem(P, IN + Vector((math.cos(q + u * .8 / (.4 + d / 9)) * d, 3 + math.sin(q + u * .8 / (.4 + d / 9)) * d * .9, -3.4 + .5 * math.sin(k * 1.7) - .1 * d)), .05 + .07 * ((k * .37) % 1), (SUNG_L, SUNG, LAV)[k % 3]) for k in range(190) for q, d in [(k * .137 + (k % 3) * 2.094, 1.5 + k * .062)]])      # a whirlpool of embers
        fx(lambda P: [gem(P, IN + Vector((-11 + (k * 7.31) % 22, 15 + (k % 5), -8 + (k * 4.77) % 19)), .05 + .05 * (k % 3), hexc("E9E4FF")) for k in range(90)])
    def f(t):
        inside = 4.05 <= t < 7.35; dk = sm(t, .5, 1.5) * (1 - sm(t, 8.1, 8.9)); SUN_.data.energy = 3.0 - 1.9 * dk; RIM_.data.energy = 1.6 + 2.4 * dk; RIM_.data.color = mix(hexc("FFC27A")[:3], hexc("FFA638")[:3], dk); BGN.inputs[1].default_value = .75 - .36 * dk
        # where the lens is
        if t < 1.5: q = sm(t, 0, 1.5); aim(cam, Vector((-3 * Q + .5 * q, 0, 1.9)), 30 + 14 * q, 9, 6.8 - 1.1 * q)
        elif not inside: q = sm(t, 1.5, 2.1) * 1.0; sh = .32 * (1 - e01(t, 3.5, 4.0)) if 3.5 < t < 4.05 else .4 * (1 - e01(t, 7.85, 8.6)) if t > 7.85 else .07 if 2.0 < t < 3.5 else 0; aim(cam, Vector((1.0 + math.sin(t * 91) * sh, 0, (-3.4 if t < 5 else 1.0) + math.cos(t * 77) * sh)), 20 - 5 * e01(t, 1.5, 4), 14, 31 - 3 * sm(t, 2.6, 3.5) if t < 5 else 21)
        else: u = t - 4.05; aim(cam, IN + Vector((math.sin(t * 91) * .12 * (u % .8 < .2) * (u > 1.1), 2, .9)), -7 + 4.5 * u, 13, 17 - 1.1 * u)
        roar = sm(t, .45, .8) * (1 - sm(t, 1.9, 2.4)); g.put(0, 0, .0, -9 * roar, 0, 0); g.limb("Head", -6 * roar + math.sin(t * 55) * 1.6 * roar); g.limb("Tail", 0, 0, math.sin(t * 3) * 7); [g.limb(n, 9 * roar) for n in ("LegFL", "LegFR")]
        if .5 < t < 2.2: e = (-3 * Q, 0); fx(lambda P: [ring(P, (e[0], e[1], .06 + .0 * k), .6 + 5 * x, .16 * (1 - x), SUNG if k % 2 else SUNG_L, 32) for k in range(3) for x in [((t * 1.1 + k / 3) % 1)]]); motes(t, (-3 * Q, 0, .1), 2.0, 20, SUNG_L, 1.0, 4.4, .05)
        # the head under the world
        if 1.7 < t < 4.05:
            up = sm(t, 1.75, 2.75); gape = 62 * sm(t, 2.1, 2.85) * (1 - sm(t, 3.28, 3.5)) + 2; sink = sm(t, 3.62, 4.05) ** 1.5; m.k = 9.2; m.put(CH.x + .6, -.2, -16 + 9.6 * up + 1.4 * sm(t, 3.2, 3.5) - 13 * sink, -90, 0, -74, 1)
            for n in ("Upper", "fxEye"): m.limb(n, -gape * .5)
            m.limb("Lower", gape * .62); J = m.r
        else: m.put(k=0)
        bitten = 3.5 <= t < 7.35; lift = sm(t, 2.9, 3.4)
        for (i, j), r in land.items():                # neighbours of the bite buckle as the teeth come through
            near = i in (-1, 3); w = hop(t, 2.55, 3.2) * (1 if near else .2) + hop(t, 3.46, 3.85) * .5 * (1 if near else .4); d = abs(i - 1) + abs(j); w2 = hop(t, 7.85 + d * .06, 8.2 + d * .06) * .5; r.location = (i * Q, j * Q, .5 * w + w2); r.rotation_euler = (0, math.radians((9 if i < 1 else -9) * w), 0)
        fear = lambda i: .16 * abs(math.sin(t * 11 + i)) * (1.9 < t < 3.4)
        if t < 3.5: carry(CH + Vector((0, 0, -.3 * lift + .12 * math.sin(t * 50) * (2.4 < t < 3.5))), 0, 1); men(lambda i, a: (spot(CH, i, 0) + Vector((0, 0, fear(i) - .3 * lift)), (0, 0, a.look + .9 * math.sin(t * 3 + i) * sm(t, 1.9, 2.3)), 1))
        elif t < 4.05: carry(CH, 0, 0); men(lambda i, a: (CH, (0, 0, 0), 0))
        elif inside:
            u = t - 4.05; c = IN + Vector((0, 0, -.5 + .25 * math.sin(u * 2))); rot = -.25 + .16 * u; k = .86; carry(c, rot, 1, k); hit = [1.15, 1.75, 2.35]
            def man(i, a): j = max([hop(u, h + .08 * (i % 3), h + .42 + .08 * (i % 3)) for h in hit]); dn = sm(u, 2.35, 2.6) if i in (1, 4) else 0; return spot(c, i, rot, k) + Vector((-.0, -.35 * j, .75 * j + .05)), (math.radians(-26 * j), math.radians(80 * dn), a.look + rot + .5 * math.sin(u * 5 + i)), k
            men(man); stomach(t, u)
            for h in hit:                             # three pulses of the black sun
                x = e01(u, h - .12, h + .45)
                if 0 < x < 1: fx(lambda P: [ring(P, tuple(c + Vector((0, 0, .25 + .2 * z))), 7.5 * x, .2 * (1 - x) + .02, (SUNG_L, SUNG, LAV)[z], 40) for z in range(3)]); fx(lambda P: [spike(P, spot(c, i, rot, k) + Vector((0, 0, 9)), spot(c, i, rot, k) + Vector((0, 0, .2)), .42 * (1 - x), SUNG_L, 6) for i in range(5)])
                [bang(u, h + .08 * (i % 3), tuple(spot(c, i, rot, k) + Vector((0, -.3, .8))), 1.0, SUNG) for i in range(5)]
        else:
            q = e01(t, 7.4, 7.85) ** 2; c = CH + Vector((0, 0, 17 * (1 - q))); carry(c, 1.2 * (1 - q), 1)
            def man(i, a): h = hop(t, 7.85, 8.35 + .05 * i); return spot(c, i, 1.2 * (1 - q)) + Vector((0, 0, (2.2 + .4 * (i % 3)) * h + .35 * (1 - q))), (0, math.radians(82 * sm(t, 7.9, 8.3)), a.look + 2.5 * h), 1
            men(man); [bang(t, 7.85 + .03 * k, (CH.x + x, y, .6), 2.2, SUNG) for k, (x, y) in enumerate(((0, 0), (-2, -1.6), (2.2, 1)))]; [puff(t, 7.85, (CH.x, 0, 0), r, hexc("C9AE86"), n, .8) for r, n in ((4.6, 18), (3.0, 12))]
            if 7.85 < t < 8.7: x = e01(t, 7.85, 8.7); fx(lambda P: [ring(P, (CH.x, 0, .12 + z * .1), (9 - z) * x ** .6, .3 * (1 - x), (SUNG_L, SUNG)[z], 44) for z in (0, 1)])
            if t < 7.85: fx(lambda P: [spike(P, c + Vector((math.cos(k) * 2.6, math.sin(k) * 2.6, 9)), c + Vector((math.cos(k) * 2.6, math.sin(k) * 2.6, .5)), .22, SUNG if k % 2 else SUNG_L, 5) for k in range(7)])
        if 2.5 < t < 4.05: x = t - 2.5; fx(lambda P: [loft(P, [(-w, w, w, 0, 0), (w * .2, w * 1.9, w * 1.7, 0, 0), (w, w, w * .8, 0, 0)], hexc("7A4E30") if k % 3 else G1, 5, T(CH.x + a * (1 + .25 * x), b * (1 + .2 * x), v * y - 5.2 * y * y, rx=r + t * 200, ry=r)) for k, (a, b, w, v, r) in enumerate(crumbs) for y in [max(0, x - k * .024)] if y > 0], False)
        if 3.44 < t < 3.72: x = e01(t, 3.44, 3.72); fx(lambda P: (star(P, CH + Vector((0, -6, 3)), 9 * (.5 + x) * (1 - .5 * x), 12, SUNG, .3, 20 * x), star(P, CH + Vector((0, -6.6, 3)), 5.6 * (.5 + x) * (1 - .8 * x), 12, SNOW, .4, 20 * x)))
    return f, 9.3


def k_lord():
    """Hands of Night: two claws the size of houses take two enemies and clap them together"""
    BOARD(3, 1, ((-3, 1), (3, 1), (0, 1))); h = Act("lord", (-2, 0), (.75, -.8), .95); a, b = foe((0, 0), (-1, -.2), "hemman", "warrior"), foe((2, 0), (-1, -.2), "hemman", "defender"); c1, c2 = Act("claw", (0, 0), (0, -1), 2.5), Act("claw", (0, 0), (0, -1), 2.5)
    def f(t):
        sl = 2.15; shot((.0, 0, 2.5), 12.8 - .8 * sm(t, 1.5, sl), 20, 20, .16 * (1 - e01(t, sl, sl + .6)) if t > sl else 0, t); r = sm(t, .2, .55); h.put(0, 0, .12 + .08 * math.sin(t * 3), 0, 0, 0); clap = sm(t, sl - .28, sl); h.limb("HandL", -55 * r + 30 * clap); h.limb("HandR", -75 * r + 25 * clap, 0, 20 * r); h.limb("Head", -5 * r + 8 * clap)
        for o in h.r.children: o.hide_render = ("_Claw" in o.name or "_fxClaw" in o.name) and .5 < t < 3.1
        dn = sm(t, .85, 1.15); up = sm(t, 1.35, 1.75); out = sm(t, sl + .35, sl + .7); gx = (0, 2 * Q); mid = Q
        for s, c, x0, e in ((-1, c1, 0.0, a), (1, c2, 2 * Q, b)):
            x = x0 + (mid + s * .75 - x0) * clap + s * 1.6 * out; away = s * .5 * hop(t, 1.6, sl - .05); z = 7.0 - 4.9 * dn + 1.5 * up - .5 * clap + 4.5 * out; c.put(x + away, 0, z, 0, s * (14 * up - 30 * clap), -38 if s < 0 else 38, pop(t, .72, .95) * (1 - sm(t, sl + .5, sl + .75)))
            held = sm(t, 1.3, 1.35); fl = e01(t, sl + .02, sl + .6); e.put((x + away - x0) * held + s * 1.1 * fl, -.5 * fl, (1.5 * up - .5 * clap + .3 * held) * (1 - fl ** 2) + .7 * hop(t, sl, sl + .6), 0, s * 84 * sm(t, sl + .1, sl + .6) + 7 * math.sin(t * 40) * held * (1 - clap), 0)
            o = e01(t, .55, .8) * (1 - sm(t, 1.1, 1.35))
            if o > .02: C = Vector((x0, .6, 5.5)); fx(lambda P: plate(P, [(-1.75 * o, 0), (-.5, .42 * o), (.4, .5 * o), (1.75 * o, 0), (.5, -.42 * o), (-.4, -.5 * o)], -.03, .0, SUNG_L, Matrix.Translation(C) @ VIEW())); fx(lambda P: plate(P, [(-1.5 * o, 0), (-.5, .3 * o), (.4, .36 * o), (1.5 * o, 0), (.5, -.3 * o), (-.4, -.36 * o)], -.08, -.05, hexc("0C0A18"), Matrix.Translation(C) @ VIEW()), False)
            puff(t, 1.12, (x0, 0, 0), 1.2, None, 9)
        if .2 < t < 1.2: motes(t, (-2 * Q, 0, .1), 1.3, 18, SUNG_L, 1.2, 3.2, .09)
        bang(t, sl, (mid, -.4, 2.6), 2.7, SUNG); bang(t, sl + .08, (mid, -.9, 2.6), 1.5, NTL)
        if sl < t < sl + .5: x = e01(t, sl, sl + .5); fx(lambda P: [ring(P, (mid, 0, 2.6 - z * 2.5), 5.5 * x, .2 * (1 - x), (SUNG_L, SUNG)[z], 36) for z in (0, 1)])
    return f, 3.5


SK = dict(catch=k_catch, crag=k_crag, whale=k_whale, cat=k_cat, forge=k_forge, grove=k_grove, eclipse=k_eclipse, lord=k_lord)
draw, LEN = SK[NAME](); sc.render.resolution_x, sc.render.resolution_y = int(960 * KS), int(600 * KS); import contextlib, io
step = int(os.environ.get("STEP", 1))
for fr in range(F0, min(F1, int(LEN * FPS)), step):
    with contextlib.redirect_stdout(io.StringIO()): sweep(); draw(fr / FPS)
    sc.render.filepath = os.path.join(DIR, "%s_%03d.png" % (NAME, fr)); bpy.ops.render.render(write_still=True)
print("DONE skill", NAME, LEN)
