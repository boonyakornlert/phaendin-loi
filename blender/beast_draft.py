# Draft pictures of the beast hunters.  blender -b --factory-startup -P beast_draft.py -- <root> <out dir> hero <name,name> [res]
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[sys.argv.index("--") + 1:]
src = open(os.path.join(HERE, "build_assets.py"), encoding="utf8").read(); src = src[:src.rindex("\nmain()")]; __file__ = os.path.join(HERE, "build_assets.py")
exec(compile(src, "build_assets.py", "exec"), globals())
setpal(**dict(TRIBES["yantra"], TEAM=MUS, TEAM_D=MUS_D, HAIR=hexc("2B2228"), SKIN=HTAN))
clear(); DIR = ARGS[1]; os.makedirs(DIR, exist_ok=True)

GLOW_M = MAT.copy(); GLOW_M.name = "Glow"; _n = GLOW_M.node_tree; _p = next(n for n in _n.nodes if n.type == "BSDF_PRINCIPLED"); _c = next(n for n in _n.nodes if n.type in ("VERTEX_COLOR",))
_n.links.new(_c.outputs["Color"], _p.inputs["Emission Color"]); _p.inputs["Emission Strength"].default_value = 1.0; [_n.links.remove(l) for l in list(_n.links) if l.to_socket == _p.inputs["Base Color"]]; _p.inputs["Base Color"].default_value = (0, 0, 0, 1)
MODELS = dict(GROWN, eclipse=eclipse, **FOLK, **{k + "_cub": v for k, v in CUBS.items()})


def make(name, fn=None):
    r = build(name, fn or MODELS[name])
    for o in r.children:
        if o.name.split("_")[-1].startswith("fx") or "_fx" in o.name: o.data.materials[0] = GLOW_M
    return r


def light(sky="BFD3EE", k=.7, sunc="FFF0D8", sune=3.0, rim="FFB65C", rime=2.2):
    sc, cam = studio(); sc.eevee.taa_render_samples = 24; sc.render.film_transparent = True
    bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = hexc(sky); bg.inputs[1].default_value = k
    S = bpy.data.objects["Sun"]; S.data.energy = sune; S.data.color = hexc(sunc)[:3]
    b = bpy.data.objects.new("Rim", bpy.data.lights.new("Rim", "SUN")); b.data.energy = rime; b.data.color = hexc(rim)[:3]; b.rotation_euler = Vector((-.7, -.9, -.45)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(b); return sc, cam


def aim(cam, c, az, el, scale):
    a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); cam.location = Vector(c) + d * 40; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cam.data.ortho_scale = scale


SIZE = dict(eclipse=(5.3, 1.9), lord=(4.0, 1.75), grove=(4.9, 2.05), whale=(5.0, 1.75), crag=(4.5, 1.5), forge=(4.7, 1.3), cat=(4.4, 1.5), snare=(2.6, 1.0), piper=(2.5, .8))
if ARGS[2] == "hero":
    sc, cam = light(); res = int(ARGS[4]) if len(ARGS) > 4 else 700
    for n in ARGS[3].split(","):
        r = make(n); s, z = SIZE.get(n, (1.9, .6)); aim(cam, (0, 0, z), float(os.environ.get("AZ", 32)), float(os.environ.get("EL", 16)), s)
        sc.render.resolution_x = sc.render.resolution_y = res; sc.render.filepath = os.path.join(DIR, n + ".png"); bpy.ops.render.render(write_still=True)
        for o in list(r.children) + [r]: bpy.data.objects.remove(o)
    print("DONE hero")
elif ARGS[2] == "skill": exec(compile(open(os.path.join(HERE, "beast_skills.py"), encoding="utf8").read(), "beast_skills.py", "exec"), globals())
