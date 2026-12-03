# Holographic trading-card booster pack for slide 07, rendered over the HTML background.
# Run: blender -b -P pack.py -- <mode> <outdir> [first last]
#   look : a few stills     anim : PNG sequence (transparent, 1080x1350, frame n = slide time 2.0 + n/30)
import bpy, bmesh, math, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
MODE, OUT = argv[0], os.path.abspath(argv[1]); os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
PRINT = os.path.abspath(os.path.join(HERE, "..", "..", "build", "pack", "print.png"))   # the pack artwork: render build/pack/print.html to PNG first
HDRI = os.environ.get("BLENDER_HDRI") or bpy.utils.system_resource("DATAFILES", path="studiolights/world/studio.exr")

for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
scn = bpy.context.scene
def ss(a, b, x): t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def lerp(a, b, k): return a + (b - a) * k

# ---------- materials ----------
def foil_nodes(nt, out_socket_target):
    """Holographic foil: metallic, colour shifts with view angle + position, fine diagonal grating + glitter."""
    N = nt.nodes; L = nt.links
    bsdf = N.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.13
    for k, v in (("Thin Film Thickness", 380.0), ("Thin Film IOR", 1.5)):
        if k in bsdf.inputs: bsdf.inputs[k].default_value = v
    tc = N.new("ShaderNodeTexCoord"); lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.35
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 2.2; noise.inputs["Detail"].default_value = 3
    L.new(tc.outputs["Object"], noise.inputs["Vector"])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    # hue coordinate = view facing + diagonal position + noise  -> rainbow ramp
    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY_ADD"; m1.inputs[1].default_value = 0.9
    L.new(lw.outputs["Facing"], m1.inputs[0])
    d = N.new("ShaderNodeMath"); d.operation = "ADD"; L.new(sep.outputs[0], d.inputs[0]); L.new(sep.outputs[2], d.inputs[1])
    d2 = N.new("ShaderNodeMath"); d2.operation = "MULTIPLY"; d2.inputs[1].default_value = 0.16; L.new(d.outputs[0], d2.inputs[0])
    L.new(d2.outputs[0], m1.inputs[2])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY_ADD"; m2.inputs[1].default_value = 0.45
    L.new(noise.outputs["Fac"], m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[2])
    fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; L.new(m2.outputs[0], fr.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
    cols = [(0.0, (1.0, 0.28, 0.6)), (0.17, (1.0, 0.72, 0.18)), (0.34, (0.42, 1.0, 0.42)), (0.5, (0.18, 0.85, 1.0)),
            (0.67, (0.38, 0.4, 1.0)), (0.84, (0.8, 0.32, 1.0)), (1.0, (1.0, 0.28, 0.6))]
    el[0].position, el[0].color = cols[0][0], (*cols[0][1], 1); el[1].position, el[1].color = cols[-1][0], (*cols[-1][1], 1)
    for p, c in cols[1:-1]: e = el.new(p); e.color = (*c, 1)
    L.new(fr.outputs[0], ramp.inputs[0]); L.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    # diagonal diffraction grating + glitter flakes as bump
    wave = N.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "DIAGONAL"
    wave.inputs["Scale"].default_value = 60; wave.inputs["Distortion"].default_value = 1.5
    L.new(tc.outputs["UV"], wave.inputs["Vector"])
    vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 420; L.new(tc.outputs["UV"], vor.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.6
    L.new(vor.outputs["Distance"], mx.inputs[0]); L.new(wave.outputs["Fac"], mx.inputs[2])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.12; bump.inputs["Distance"].default_value = 0.002
    L.new(mx.outputs[0], bump.inputs["Height"]); L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    # flake roughness variation so some glints pop
    rr = N.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.14; rr.inputs[4].default_value = 0.32
    L.new(vor.outputs["Color"], rr.inputs[0]); L.new(rr.outputs[0], bsdf.inputs["Roughness"])
    return bsdf, tc

def pack_material(name, printed):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    N.remove(N["Principled BSDF"]); out = N["Material Output"]
    foil, tc = foil_nodes(nt, None)
    if not printed:
        L.new(foil.outputs[0], out.inputs[0]); return m
    img = N.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(PRINT); img.extension = "CLIP"
    L.new(tc.outputs["UV"], img.inputs["Vector"])
    ink = N.new("ShaderNodeBsdfPrincipled")
    ink.inputs["Base Color"].default_value = (0.0015, 0.001, 0.005, 1); ink.inputs["Roughness"].default_value = 0.85
    mix = N.new("ShaderNodeMixShader"); L.new(img.outputs["Alpha"], mix.inputs[0])
    L.new(foil.outputs[0], mix.inputs[1]); L.new(ink.outputs[0], mix.inputs[2])
    # clear glossy laminate over everything
    lam = N.new("ShaderNodeBsdfGlossy"); lam.inputs["Roughness"].default_value = 0.035
    fres = N.new("ShaderNodeFresnel"); fres.inputs["IOR"].default_value = 1.25
    add = N.new("ShaderNodeMixShader"); L.new(fres.outputs[0], add.inputs[0]); L.new(mix.outputs[0], add.inputs[1]); L.new(lam.outputs[0], add.inputs[2])
    L.new(add.outputs[0], out.inputs[0])
    return m

M_FRONT = pack_material("front", True)
M_BACK = pack_material("back", False)
M_INSIDE = bpy.data.materials.new("inside"); M_INSIDE.use_nodes = True
_b = M_INSIDE.node_tree.nodes["Principled BSDF"]; _b.inputs["Base Color"].default_value = (0.75, 0.75, 0.8, 1); _b.inputs["Metallic"].default_value = 1; _b.inputs["Roughness"].default_value = 0.3

# ---------- pack geometry ----------
W, H = 2.9, 4.2           # width (x) and height (z)
TEAR = 0.911              # v of the tear line (matches print.png)
NU, NV = 72, 110
def bulge(u, v):
    side = max(0.0, 1 - abs(2 * u - 1) ** 6) ** 0.5
    seal = ss(0.035, 0.11, v) * (1 - ss(0.875, 0.95, v))
    b = 0.16 * side * seal
    # creases radiating from the crimped seals
    near = (1 - ss(0.04, 0.2, v)) + ss(0.8, 0.95, v)
    b += 0.012 * near * seal * math.sin(u * 62 + 3 * v) * side
    return b
def ridge(u, v):
    crimp = (1 - ss(0.025, 0.04, v)) + ss(0.955, 0.97, v)
    return 0.012 * crimp * math.sin(u * 2 * math.pi * 46)

def make_part(name, v0, v1):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    nv = max(2, int(round((v1 - v0) * NV)))
    def grid(sign):
        g = []
        for j in range(nv + 1):
            v = v0 + (v1 - v0) * j / nv; row = []
            for i in range(NU + 1):
                u = i / NU
                row.append(bm.verts.new(((u - 0.5) * W, sign * bulge(u, v) + ridge(u, v), (v - 0.5) * H)))
            g.append(row)
        return g
    F, B = grid(-1), grid(1)
    for j in range(nv):
        for i in range(NU):
            v_a, v_b = v0 + (v1 - v0) * j / nv, v0 + (v1 - v0) * (j + 1) / nv
            f = bm.faces.new((F[j][i], F[j][i + 1], F[j + 1][i + 1], F[j + 1][i])); f.material_index = 0
            for lp, (uu, vv) in zip(f.loops, ((i / NU, v_a), ((i + 1) / NU, v_a), ((i + 1) / NU, v_b), (i / NU, v_b))): lp[uvl].uv = (uu, vv)
            f = bm.faces.new((B[j][i], B[j + 1][i], B[j + 1][i + 1], B[j][i + 1])); f.material_index = 1
            for lp, (uu, vv) in zip(f.loops, ((1 - i / NU, v_a), (1 - i / NU, v_b), (1 - (i + 1) / NU, v_b), (1 - (i + 1) / NU, v_a))): lp[uvl].uv = (uu, vv)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob)
    for m in (M_FRONT, M_BACK): ob.data.materials.append(m)
    for p in ob.data.polygons: p.use_smooth = True
    ob.modifiers.new("solid", "SOLIDIFY").thickness = 0.008
    return ob

pack = bpy.data.objects.new("pack", None); scn.collection.objects.link(pack)
body = make_part("body", 0.0, TEAR); body.parent = pack
strip_pivot = bpy.data.objects.new("strip_pivot", None); scn.collection.objects.link(strip_pivot)
strip_pivot.parent = pack; strip_pivot.location = (W / 2, 0, (TEAR - 0.5) * H)
strip = make_part("strip", TEAR, 1.0); strip.parent = strip_pivot; strip.location = (-W / 2, 0, -(TEAR - 0.5) * H)

# glow inside the opening (cards catching light), shows once the strip is gone
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, (TEAR - 0.5) * H - 0.02))
glowp = bpy.context.object; glowp.scale = (W * 0.86, 0.22, 1); glowp.parent = pack
gm = bpy.data.materials.new("glow"); gm.use_nodes = True; gn = gm.node_tree.nodes
gn.remove(gn["Principled BSDF"]); em = gn.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1, 0.97, 0.9, 1)
gm.node_tree.links.new(em.outputs[0], gn["Material Output"].inputs[0]); glowp.data.materials.append(gm)
spill = bpy.data.lights.new("spill", "AREA"); spill.size = W * 0.8; spill.color = (0.92, 0.88, 1.0)
spill_o = bpy.data.objects.new("spill", spill); scn.collection.objects.link(spill_o); spill_o.parent = pack
spill_o.location = (0, 0, (TEAR - 0.5) * H + 0.05); spill_o.rotation_euler = (math.pi, 0, 0)

# ---------- light rays radiating up out of the opening ----------
# Light rays off by default (they looked busy). Only the soft glow inside the opening + spill light remain.
RAYS_ON = False
def ray_material(name, color, soft):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    try: m.surface_render_method = "BLENDED"
    except Exception: m.blend_method = "BLEND"
    N.remove(N["Principled BSDF"]); out = N["Material Output"]
    uv = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs["UV"], sep.inputs[0])
    # along the ray: bright at the base, fading out to the tip; across: soft edges
    pa = N.new("ShaderNodeMath"); pa.operation = "SUBTRACT"; pa.inputs[0].default_value = 1.0; L.new(sep.outputs[1], pa.inputs[1])
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.2; L.new(pa.outputs[0], pw.inputs[0])
    sx = N.new("ShaderNodeMath"); sx.operation = "MULTIPLY"; sx.inputs[1].default_value = math.pi; L.new(sep.outputs[0], sx.inputs[0])
    sn = N.new("ShaderNodeMath"); sn.operation = "SINE"; L.new(sx.outputs[0], sn.inputs[0])
    sp = N.new("ShaderNodeMath"); sp.operation = "POWER"; sp.inputs[1].default_value = soft; L.new(sn.outputs[0], sp.inputs[0])
    a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"; L.new(pw.outputs[0], a.inputs[0]); L.new(sp.outputs[0], a.inputs[1])
    k = N.new("ShaderNodeValue"); k.name = "k"; k.outputs[0].default_value = 0.0
    a2 = N.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; L.new(a.outputs[0], a2.inputs[0]); L.new(k.outputs[0], a2.inputs[1])
    cl = N.new("ShaderNodeClamp"); L.new(a2.outputs[0], cl.inputs[0])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 6.0
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(cl.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])
    return m, k

def ray_mesh(name, base_w, tip_w, length):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    v = [bm.verts.new(p) for p in ((-base_w / 2, 0, 0), (base_w / 2, 0, 0), (tip_w / 2, 0, length), (-tip_w / 2, 0, length))]
    f = bm.faces.new(v)
    for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob); return ob

ray_root = bpy.data.objects.new("rays", None); scn.collection.objects.link(ray_root)
ray_root.parent = pack; ray_root.location = (0, -0.02, (TEAR - 0.5) * H + 0.02)
RAYS = []
_h = lambda n: (math.sin(n * 127.1 + 311.7) * 43758.5453) % 1.0
ANG = [-62 + 124 * i / 14 + 4 * (_h(i + 40) - 0.5) for i in range(15)]
for i, ang in enumerate(ANG):
    col = [(1.0, 0.96, 0.86), (0.86, 0.82, 1.0), (0.80, 1.0, 0.95)][i % 3]
    m, k = ray_material(f"ray{i}", col, 2.2)
    L_ = 4.0 + 2.5 * _h(i + 3)
    ob = ray_mesh(f"ray{i}", 0.06 + 0.08 * _h(i), 0.35 + (0.9 if i % 2 else 0.25) * _h(i + 9), L_)
    ob.data.materials.append(m); ob.parent = ray_root
    ob.location = ((ang / 62) * W * 0.4, -0.01 * i, 0); ob.rotation_euler = (0, math.radians(ang), 0)
    RAYS.append((ob, k, ang, _h(i + 21) * 6.28, 0.7 + 0.6 * _h(i + 5)))
# a broad soft bloom right at the mouth
bm_, bk = ray_material("bloom", (1.0, 0.97, 0.92), 1.0)
bloom = ray_mesh("bloom", W * 0.95, W * 2.2, 1.3); bloom.data.materials.append(bm_); bloom.parent = ray_root; bloom.location = (0, -0.05, -0.05)

# ---------- lighting: studio HDRI for real reflections + softboxes matching the purple/teal background ----------
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(HDRI)
mapn = nt.nodes.new("ShaderNodeMapping"); tco = nt.nodes.new("ShaderNodeTexCoord")
nt.links.new(tco.outputs["Generated"], mapn.inputs[0]); nt.links.new(mapn.outputs[0], env.inputs[0])
nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = 2.2
def area(name, loc, color, power, size):
    l = bpy.data.lights.new(name, "AREA"); l.color = color; l.energy = power; l.size = size
    o = bpy.data.objects.new(name, l); o.location = loc; scn.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, 0.4)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return l
KEY = area("key", (-5, -7, 6), (1.0, 0.97, 0.94), 2600, 5)
area("rim_violet", (6, 3, 2), (0.55, 0.42, 1.0), 2200, 4)
area("rim_teal", (-6, 3, -2), (0.3, 0.95, 0.85), 1400, 4)
area("fill", (4, -8, -3), (0.75, 0.7, 1.0), 500, 6)
area("front_box", (0.5, -14, 2.0), (1.0, 0.98, 1.0), 1700, 10)
area("low_box", (-1, -12, -5), (0.85, 0.8, 1.0), 900, 7)

cam_d = bpy.data.cameras.new("cam"); cam_d.sensor_fit = "VERTICAL"; cam_d.sensor_height = 24; cam_d.lens = 41
cam = bpy.data.objects.new("cam", cam_d); scn.collection.objects.link(cam); scn.camera = cam
cam.location = (0, -12, 0); cam.rotation_euler = (math.radians(90), 0, 0)

for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: scn.render.engine = eng; break
    except Exception: pass
ee = scn.eevee
for k, v in (("use_raytracing", True), ("taa_render_samples", 64), ("use_shadows", True), ("use_gtao", True)):
    try: setattr(ee, k, v)
    except Exception: pass
try: ee.ray_tracing_options.resolution_scale = "1"
except Exception: pass
scn.render.film_transparent = True
scn.render.resolution_x, scn.render.resolution_y = 1080, 1350
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_mode = "RGBA"
scn.view_settings.view_transform = "AgX"; scn.view_settings.exposure = -0.5
try: scn.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass

# ---------- animation (slide time T) ----------
PACK_Z = 0.42
def pose(T):
    # rise in 2.05 -> 2.85 with a settling tilt
    k = 1 - (1 - ss(2.05, 2.85, T)) ** 3
    wob = ss(2.75, 3.1, T)
    pack.location = (0, 0, lerp(-7.5, PACK_Z, k) + 0.05 * math.sin(T * 1.6) * wob)
    rip = ss(4.6, 4.78, T) - ss(4.78, 5.0, T)                   # small dip when it rips
    pack.location.z -= 0.18 * rip
    pack.rotation_euler = (math.radians(lerp(-28, 0, k) + 5 * math.sin(T * 1.3) * wob),
                           math.radians(lerp(10, 0, k) + 9 * math.sin(T * 1.05 + 0.4) * wob),
                           math.radians(lerp(-14, 0, k) + 13 * math.sin(T * 0.9) * wob))
    # strip tears from the left, hinges at the right end, then flies up and away
    tr = ss(4.62, 4.8, T); fly = ss(4.75, 5.35, T)
    strip_pivot.rotation_euler = (math.radians(-25 * fly), math.radians(-38 * tr - 40 * fly), 0)
    strip_pivot.location = (W / 2 + 2.4 * fly, -1.0 * fly, (TEAR - 0.5) * H + 3.2 * fly ** 1.4)
    strip.hide_render = fly > 0.97
    on = ss(4.7, 5.0, T)
    em.inputs["Strength"].default_value = 6.0 * on
    spill.energy = 900 * on
    glowp.hide_render = on < 0.01
    grow = 1 - (1 - ss(4.68, 5.15, T)) ** 3
    for ob, k, ang, ph, w in RAYS:
        ob.hide_render = grow < 0.01 or not RAYS_ON
        ob.scale = (1.0, 1.0, max(0.01, grow))
        ob.rotation_euler = (0, math.radians(ang + 3 * math.sin(T * 0.9 + ph)), 0)
        k.outputs[0].default_value = on * w * (0.7 + 0.3 * math.sin(T * 2.3 + ph))
    bloom.hide_render = on < 0.01 or not RAYS_ON; bk.outputs[0].default_value = 0.9 * on * (1 + 0.6 * math.exp(-max(0, T - 4.75) * 3))
    # turn the environment slowly so reflections slide across the foil
    mapn.inputs["Rotation"].default_value = (0, 0, T * 0.35)

if MODE == "look":
    for T in (4.8, 5.0, 5.4, 6.2):
        pose(T); scn.render.filepath = os.path.join(OUT, f"look-{T:.1f}.png"); bpy.ops.render.render(write_still=True)
else:
    first, last = int(argv[2]), int(argv[3])
    for n in range(first, last + 1):
        pose(2.0 + n / 30); scn.render.filepath = os.path.join(OUT, f"f{n:04d}.png"); bpy.ops.render.render(write_still=True)
