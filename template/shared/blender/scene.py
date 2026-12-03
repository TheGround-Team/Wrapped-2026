# Iridescent shoebox + running shoes for the CTA slide (Wrapped "sound status" style).
# Run: blender -b -P scene.py -- <mode> <outdir>
#   mode = look  : a few stills for a look check
#   mode = anim  : full PNG sequence (transparent) for the slide
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["look", "."]
MODE, OUT = argv[0], os.path.abspath(argv[1])
os.makedirs(OUT, exist_ok=True)

# ---------- reset ----------
# clear the default scene by hand (a factory reset makes Blender unload the user's extension wheels)
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
scn = bpy.context.scene

def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, k): return a + (b - a) * k

# ---------- materials ----------
def chrome(name, base, film=420.0, rough=0.16, film_ior=1.45, coat=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    for k, v in (("Thin Film Thickness", film), ("Thin Film IOR", film_ior), ("Coat Weight", coat), ("Coat Roughness", 0.08)):
        if k in b.inputs: b.inputs[k].default_value = v
    return m

M_UPPER = chrome("upper", (1.0, 0.30, 0.50), film=420, rough=0.12)
M_SOLE = chrome("sole", (0.30, 1.0, 0.60), film=560, rough=0.14)
M_HEEL = chrome("heel", (1.0, 0.55, 0.18), film=300, rough=0.12)
M_TOE = chrome("toe", (0.70, 0.62, 1.0), film=480, rough=0.12)
M_MID = chrome("mid", (1.0, 0.62, 0.30), film=300)
M_LACE = chrome("lace", (0.78, 0.72, 1.0), film=460, rough=0.25)
M_BOX = chrome("box", (1.0, 0.40, 0.22), film=330, rough=0.18)
M_LID = chrome("lid", (0.30, 0.85, 0.62), film=560, rough=0.16)

# ---------- sneaker ----------
NU, NV = 34, 22
def plan_w(u):   # half width along the length, u: 0 heel -> 1 toe
    w = 0.40 + 0.16 * math.sin(math.pi * min(1, u / 0.78) * 0.5) ** 1.5
    if u > 0.78: w *= math.sqrt(max(0.0, 1 - ((u - 0.78) / 0.22) ** 2.2))
    if u < 0.08: w *= math.sqrt(max(0.0, 1 - ((0.08 - u) / 0.08) ** 2.2)) * 0.6 + 0.4 * (u / 0.08)
    return max(w, 0.0)
def upper_h(u):
    if u < 0.30: return 0.98 - 0.08 * smooth(u / 0.3)
    if u < 0.70: return lerp(0.90, 0.46, smooth((u - 0.30) / 0.40))
    return lerp(0.46, 0.18, smooth((u - 0.70) / 0.30))
L = 2.8
def spring(u): return 0.22 * smooth((u - 0.78) / 0.22) ** 2 + 0.05 * smooth((0.06 - u) / 0.06)
def X(u): return -L / 2 + u * L

def make_upper():
    bm = bmesh.new(); grid = []
    for i in range(NU + 1):
        u = i / NU; w = plan_w(u) * 0.94; h = upper_h(u); row = []
        for j in range(NV + 1):
            a = math.pi * j / NV                    # 0 -> pi across the arch
            c, s = math.cos(a), math.sin(a)
            y = w * (abs(c) ** 0.7) * (1 if c >= 0 else -1)
            z = 0.02 + h * (s ** 0.55) + spring(u)
            row.append(bm.verts.new((X(u), y, z)))
        grid.append(row)
    for i in range(NU):
        for j in range(NV):
            u = (i + 0.5) / NU; a = (j + 0.5) / NV
            if u < 0.34 and abs(a - 0.5) < 0.30: continue     # ankle opening
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            f.material_index = 1 if u < 0.26 else (2 if u > 0.84 else 0)
    me = bpy.data.meshes.new("upper"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("upper", me)
    ob.data.materials.append(M_UPPER); ob.data.materials.append(M_HEEL); ob.data.materials.append(M_TOE)
    ob.modifiers.new("solid", "SOLIDIFY").thickness = 0.06
    ob.modifiers.new("sub", "SUBSURF").levels = 2
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def make_sole(z0, z1, grow, mat, name):
    bm = bmesh.new(); ring = []
    N = 64
    for k in range(N):
        t = k / N; u = 0.5 - 0.5 * math.cos(2 * math.pi * t)          # heel -> toe -> heel
        side = 1 if t < 0.5 else -1
        ring.append((X(u) + (0.04 if u > 0.98 else 0), side * (plan_w(u) + grow)))
    us = [0.5 - 0.5 * math.cos(2 * math.pi * k / N) for k in range(N)]
    bot = [bm.verts.new((x, y, z0 + spring(u))) for (x, y), u in zip(ring, us)]; top = [bm.verts.new((x, y, z1 + spring(u))) for (x, y), u in zip(ring, us)]
    for k in range(N):
        bm.faces.new((bot[k], bot[(k + 1) % N], top[(k + 1) % N], top[k]))
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bv = ob.modifiers.new("bev", "BEVEL"); bv.width = 0.06; bv.segments = 4
    ob.modifiers.new("sub", "SUBSURF").levels = 1
    ob.data.materials.append(mat)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def surf(u, a, lift=0.0):
    w = plan_w(u) * 0.94; h = upper_h(u); c, s_ = math.cos(a), math.sin(a)
    y = w * (abs(c) ** 0.7) * (1 if c >= 0 else -1)
    return (X(u), y * (1 + lift * 0.6), 0.02 + h * (s_ ** 0.55) + spring(u) + lift)

def tube(name, pts, r, mat, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = cyclic
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    ob = bpy.data.objects.new(name, cu); ob.data.materials.append(mat); scn.collection.objects.link(ob)
    sub = ob.modifiers.new("sub", "SUBSURF"); sub.levels = 1
    return ob

def make_laces(parent_objs):
    obs = []
    for k in range(6):                       # lace loops arching over the throat
        u = 0.37 + k * 0.058
        obs.append(tube(f"lace{k}", [surf(u, math.pi * (0.30 + 0.4 * i / 8), 0.07) for i in range(9)], 0.04, M_LACE))
    # padded collar around the ankle opening
    ring = [surf(u, math.pi * 0.20, 0.02) for u in [0.02 + 0.32 * i / 10 for i in range(11)]]
    ring += [surf(0.34, math.pi * (0.20 + 0.6 * i / 6), 0.03) for i in range(1, 6)]
    ring += [surf(u, math.pi * 0.80, 0.02) for u in [0.34 - 0.32 * i / 10 for i in range(11)]]
    obs.append(tube("collar", ring, 0.075, M_TOE))
    # tongue standing up out of the throat, and a heel pull tab
    obs.append(tube("tongue", [(X(0.36) - 0.05 * i, 0, upper_h(0.36) + 0.05 + 0.09 * i) for i in range(4)], 0.15, M_UPPER))
    obs.append(tube("tab", [(X(0.0) - 0.02, 0, 0.75), (X(0.0) - 0.08, 0, 1.0), (X(0.0) - 0.04, 0, 1.12)], 0.06, M_HEEL))
    return obs

def make_shoe(name):
    root = bpy.data.objects.new(name, None); scn.collection.objects.link(root)
    parts = [make_upper(), make_sole(-0.34, -0.16, 0.09, M_SOLE, "outsole"), make_sole(-0.18, 0.10, 0.07, M_MID, "midsole")]
    for p in parts: scn.collection.objects.link(p)
    parts += make_laces(parts)
    for p in parts: p.parent = root
    return root

# ---------- shoebox ----------
M_INNER = chrome("inner", (0.95, 0.80, 1.0), film=500, rough=0.22)
BW, BD, BH = 3.6, 2.2, 1.3          # shoebox width, depth, height

def open_box(name, w, d, h, z0, drop_face, mats, thick):
    """Cube with one face removed, given wall thickness inward: a real hollow tray."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, z0 + h / 2), verts=bm.verts)
    bm.faces.ensure_lookup_table()
    f = max(bm.faces, key=lambda f: f.calc_center_median().z) if drop_face == "top" else min(bm.faces, key=lambda f: f.calc_center_median().z)
    bmesh.ops.delete(bm, geom=[f], context="FACES")
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob)
    for m in mats: ob.data.materials.append(m)
    sol = ob.modifiers.new("solid", "SOLIDIFY"); sol.thickness = thick; sol.offset = 1.0; sol.use_rim = True; sol.material_offset = 1
    bv = ob.modifiers.new("bev", "BEVEL"); bv.width = 0.05; bv.segments = 6; bv.limit_method = "ANGLE"; bv.harden_normals = True
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def make_box():
    root = bpy.data.objects.new("box", None); scn.collection.objects.link(root)
    body = open_box("boxbody", BW, BD, BH, 0.0, "top", (M_BOX, M_INNER), -0.09); body.parent = root
    hinge = bpy.data.objects.new("hinge", None); scn.collection.objects.link(hinge)
    hinge.location = (0, BD / 2 + 0.06, BH + 0.07); hinge.parent = root
    lid = open_box("lid", BW + 0.16, BD + 0.16, 0.4, -0.4, "bottom", (M_LID, M_INNER), -0.08)
    lid.location = (0, -(BD + 0.16) / 2, 0); lid.parent = hinge
    return root, hinge

# ---------- lights, camera, world ----------
def area(name, loc, color, power, size=4):
    l = bpy.data.lights.new(name, "AREA"); l.color = color; l.energy = power; l.size = size
    o = bpy.data.objects.new(name, l); o.location = loc; scn.collection.objects.link(o)
    d = Vector((0, 0, 0.6)) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
area("key_pink", (-4, -5, 4), (1.0, 0.35, 0.6), 900)
area("fill_cyan", (5, -4, 2.5), (0.3, 0.9, 1.0), 800)
area("rim_green", (0, 5, 3), (0.5, 1.0, 0.4), 900)
area("top_violet", (0, 0, 7), (0.55, 0.45, 1.0), 500, 6)
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True
nt = w.node_tree; bgn = nt.nodes["Background"]; bgn.inputs[1].default_value = 0.95
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
ramp = nt.nodes.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
el[0].position = 0.0; el[0].color = (1.0, 0.35, 0.05, 1); el[1].position = 1.0; el[1].color = (0.35, 0.2, 1.0, 1)
for pos, col in ((0.30, (1.0, 0.15, 0.45, 1)), (0.48, (0.1, 0.9, 0.8, 1)), (0.56, (0.55, 1.0, 0.2, 1)), (0.72, (0.6, 0.35, 1.0, 1))):
    e = el.new(pos); e.color = col
nt.links.new(tc.outputs["Generated"] if False else tc.outputs["Normal"], sep.inputs[0]); nt.links.new(sep.outputs[2], mr.inputs[0])
nt.links.new(mr.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bgn.inputs[0])
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 70
cam = bpy.data.objects.new("cam", cam_d); scn.collection.objects.link(cam); scn.camera = cam
cam.location = (0, -10.5, 4.2); cam.rotation_euler = (math.radians(70), 0, 0)

# ---------- render settings ----------
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: scn.render.engine = eng; break
    except Exception: pass
scn.render.film_transparent = True
scn.render.resolution_x = scn.render.resolution_y = 900
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_mode = "RGBA"
try: scn.eevee.taa_render_samples = 48
except Exception: pass
scn.view_settings.view_transform = "Standard"; scn.view_settings.exposure = -0.15

shoeL = make_shoe("shoeL"); shoeR = make_shoe("shoeR")
box, hinge = make_box()

# ---------- intro props ----------
def make_props():
    props = {}
    # rolled yoga mat: a fat roll with a spiral on each end, a strap, and a short loose flap
    mat_root = bpy.data.objects.new("yogamat", None); scn.collection.objects.link(mat_root)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.56, depth=2.3, vertices=64, location=(0, 0, 0.6), rotation=(0, math.pi / 2, 0))
    roll = bpy.context.object; rb = roll.modifiers.new("bev", "BEVEL"); rb.width = 0.05; rb.segments = 4; roll.data.materials.append(M_UPPER)
    parts = [roll]
    for sx in (-1, 1):
        pts = [(sx * 1.16, 0.1 * th / (2 * math.pi) * 0 + (0.08 + 0.48 * th / (6 * math.pi)) * math.cos(th), 0.6 + (0.08 + 0.48 * th / (6 * math.pi)) * math.sin(th)) for th in [6 * math.pi * i / 90 for i in range(91)]]
        parts.append(tube(f"spiral{sx}", pts, 0.028, M_TOE))
    parts.append(tube("strap", [(0.55, 0.58 * math.cos(a_), 0.6 + 0.58 * math.sin(a_)) for a_ in [2 * math.pi * i / 40 for i in range(40)]], 0.05, M_HEEL, cyclic=True))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.62, 0.1)); flap = bpy.context.object
    flap.scale = (2.3, 0.05, 0.9); flap.rotation_euler = (math.radians(12), 0, 0)
    fb = flap.modifiers.new("bev", "BEVEL"); fb.width = 0.02; fb.segments = 3; flap.data.materials.append(M_UPPER); parts.append(flap)
    for o in parts:
        o.parent = mat_root
        if o.type == "MESH": [setattr(p_, "use_smooth", True) for p_ in o.data.polygons]
    props["mat"] = mat_root
    bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=2.0, vertices=48, location=(0, 0, 0.6))
    bo = bpy.context.object; bv = bo.modifiers.new("bev", "BEVEL"); bv.width = 0.12; bv.segments = 5; bo.data.materials.append(M_TOE)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.34, depth=0.42, vertices=48, location=(0, 0, 1.78))
    cap = bpy.context.object; cb = cap.modifiers.new("bev", "BEVEL"); cb.width = 0.06; cb.segments = 4; cap.data.materials.append(M_HEEL)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.53, depth=0.5, vertices=48, location=(0, 0, 0.6))
    band = bpy.context.object; band.data.materials.append(M_UPPER)
    bottle = bpy.data.objects.new("bottle", None); scn.collection.objects.link(bottle)
    for o in (bo, cap, band): o.parent = bottle; [setattr(p, "use_smooth", True) for p in o.data.polygons]
    props["bottle"] = bottle
    # tennis racket: oval frame, string bed, throat and wrapped grip
    rk = bpy.data.objects.new("racket", None); scn.collection.objects.link(rk)
    HX, HZ, CZ = 0.62, 0.8, 1.35
    rim = [(HX * math.cos(a_), 0, CZ + HZ * math.sin(a_)) for a_ in [2 * math.pi * i / 64 for i in range(64)]]
    parts = [tube("rframe", rim, 0.075, M_HEEL, cyclic=True)]
    for i in range(-5, 6):
        x = i * HX / 6; hz = HZ * math.sqrt(max(0, 1 - (x / HX) ** 2)) * 0.98
        parts.append(tube(f"sv{i}", [(x, 0, CZ - hz), (x, 0, CZ + hz)], 0.012, M_LACE))
    for j in range(-7, 8):
        z = j * HZ / 8; hx = HX * math.sqrt(max(0, 1 - (z / HZ) ** 2)) * 0.98
        parts.append(tube(f"sh{j}", [(-hx, 0, CZ + z), (hx, 0, CZ + z)], 0.012, M_LACE))
    parts.append(tube("throatL", [(-0.42, 0, CZ - 0.58), (-0.12, 0, 0.32), (-0.07, 0, 0.18)], 0.06, M_HEEL))
    parts.append(tube("throatR", [(0.42, 0, CZ - 0.58), (0.12, 0, 0.32), (0.07, 0, 0.18)], 0.06, M_HEEL))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=1.25, vertices=8, location=(0, 0, -0.42))
    grip = bpy.context.object; gb = grip.modifiers.new("bev", "BEVEL"); gb.width = 0.025; gb.segments = 3; grip.data.materials.append(M_TOE); parts.append(grip)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.125, depth=0.1, vertices=8, location=(0, 0, -1.07))
    cap = bpy.context.object; cap.data.materials.append(M_HEEL); parts.append(cap)
    for o in parts: o.parent = rk
    props["racket"] = rk

    return props
PROPS = make_props()

def show(objs):
    keep = set()
    for o in objs:
        keep.add(o); keep.update(o.children_recursive)
    for o in scn.objects:
        if o.type in ("MESH", "CURVE"): o.hide_render = o not in keep

from mathutils import Matrix, Euler
def final_pose(k, t):
    side = -1 if k == 0 else 1
    loc = Vector((side * 0.78, side * -0.35, 0.55 + 0.07 * math.sin(t * 1.5 + k * 1.3)))
    rot = Euler((math.radians(16 + 3 * math.sin(t * 1.1 + k)), math.radians(-4 * side), math.radians(-128 + side * 7 + 5 * math.sin(t * 0.8 + k))))
    return loc, rot.to_quaternion(), 0.92

def place_shoes(rise, t, B=None):
    for k, s in enumerate((shoeL, shoeR)):
        side = -1 if k == 0 else 1
        l1, q1, s1 = final_pose(k, t)
        if B is None or rise >= 1:
            s.location, s.rotation_mode = l1, "QUATERNION"; s.rotation_quaternion = q1; s.scale = [s1] * 3; continue
        # resting in the box: head to toe, side by side, soles on the floor
        L0 = Matrix.LocRotScale(Vector((side * 0.12, side * 0.5, 0.09 + 0.34 * 0.55)), Euler((0, 0, 0 if k == 0 else math.pi)), Vector([0.55] * 3))
        l0, q0, sc0 = (B @ L0).decompose()
        e = rise
        loc = l0.lerp(l1, e) + Vector((0, 0, 1.3 * math.sin(math.pi * min(1, e * 1.1)) * (1 - e * 0.4)))
        s.rotation_mode = "QUATERNION"; s.location = loc; s.rotation_quaternion = q0.slerp(q1, e); s.scale = [lerp(sc0.x, s1, e)] * 3

def pose(f, fps=30):
    """Box appears and sways, lid opens at 1.9s showing the shoes inside, they pop out, box drops away."""
    t = f / fps
    pop = smooth(t / 0.5)
    box.scale = [lerp(0.75, 1.0, pop)] * 3
    box.location = (0, 0, -1.15 - 4.5 * smooth((t - 2.75) / 0.7) ** 2)
    sway = 1 - smooth((t - 1.8) / 0.5)
    box.rotation_euler = (math.radians(16 + 6 * math.sin(t * 2.0) * sway), 0, math.radians(-20 + 16 * math.sin(t * 1.4) * sway))
    hinge.rotation_euler = (math.radians(-108 * smooth((t - 1.9) / 0.45)), 0, 0)
    B = Matrix.LocRotScale(Vector(box.location), box.rotation_euler, Vector(box.scale))
    rise = smooth((t - 2.35) / 0.9)
    place_shoes(rise, t, B)
    show([box] + ([shoeL, shoeR] if t > 1.95 else []))
    if t > 3.5: show([shoeL, shoeR])

def still(name):
    scn.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)

for o in PROPS.values(): o.location = (0, 0, 0)
if MODE == "look":
    for name, f in (("closed", 20), ("open", 66), ("rising", 80), ("shoes", 170)):
        pose(f); still("look-" + name)
elif MODE == "props":
    # intro cluster objects, one transparent PNG each
    hinge.rotation_euler = (0, 0, 0); box.scale = [0.62] * 3; box.location = (0, 0, -0.2); box.rotation_euler = (math.radians(18), 0, math.radians(-30))
    show([box]); still("p-box")
    place_shoes(1.0, 0.4, None); show([shoeL, shoeR]); still("p-shoes")
    PROPS["mat"].rotation_euler = (math.radians(10), math.radians(-18), math.radians(-28)); PROPS["mat"].location = (0, 0, -0.1); show([PROPS["mat"]]); still("p-mat")
    PROPS["bottle"].rotation_euler = (0, math.radians(-24), 0.3); PROPS["bottle"].location = (0, 0, -0.4); show([PROPS["bottle"]]); still("p-bottle")
    PROPS["racket"].rotation_euler = (math.radians(10), math.radians(32), math.radians(-30)); PROPS["racket"].location = (0, 0, -0.5); show([PROPS["racket"]]); still("p-racket")
else:
    first, last = int(argv[2]), int(argv[3])
    for f in range(first, last + 1):
        pose(f); still(f"f{f:04d}")
