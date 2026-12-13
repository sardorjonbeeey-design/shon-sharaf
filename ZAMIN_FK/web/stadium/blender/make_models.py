"""ZAMIN FK stadium props, modelled procedurally in Blender (bpy) and exported as GLB.
Run:  python3 make_models.py <out_dir>        (pip install bpy)
Conventions: metres, glTF +Y up, model front = +Z. Material names starting LAMP_ are emissive (page dims them by day)."""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)

_mats = {}
def mat(name, rgb, metal=0.0, rough=0.5, emit=None, alpha=None):
    if name in _mats and _mats[name].name in bpy.data.materials: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = 3.0
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha; m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    m.use_backface_culling = False
    _mats[name] = m; return m

def to_blender(p):  # glTF-style (x, y_up, z_front) -> Blender (x, -z, y)
    return Vector((p[0], -p[2], p[1]))

def add(obj, m):
    obj.data.materials.append(m); return obj

def box(c, s, m, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=to_blender(c))
    o = bpy.context.active_object; o.scale = (s[0], s[2], s[1])
    if rot: o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return add(o, m)

def cyl(p1, p2, r, m, verts=12):
    a, b = to_blender(p1), to_blender(p2); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.active_object
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return add(o, m)

def sphere(c, r, m, seg=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=to_blender(c))
    return add(bpy.context.active_object, m)

def disc(c, r, depth, m, axis="z", verts=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=to_blender(c))
    o = bpy.context.active_object
    if axis == "front": o.rotation_euler = (math.pi / 2, 0, 0)   # axis along Blender Y = glTF Z
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return add(o, m)

def net(p00, p10, p01, p11, nu, nv, m, thick=0.010):
    """Net strands between four corner points (glTF coords), as real geometry via the Wireframe modifier."""
    me = bpy.data.meshes.new("net"); bm = bmesh.new()
    vs = [[bm.verts.new(to_blender(Vector(p00).lerp(Vector(p10), i / nu).lerp(Vector(p01).lerp(Vector(p11), i / nu), j / nv))) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("net", me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    w = o.modifiers.new("w", "WIREFRAME"); w.thickness = thick; w.use_even_offset = False; w.use_replace = True
    bpy.ops.object.modifier_apply(modifier="w")
    return add(o, m)

def finish(name):
    """Join per material, smooth, export GLB."""
    bpy.ops.object.select_all(action="DESELECT")
    groups = {}
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.data.materials: groups.setdefault(o.data.materials[0].name, []).append(o)
    for k, objs in groups.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1: bpy.ops.object.join()
        j = bpy.context.active_object; j.name = k
        for p in j.data.polygons: p.use_smooth = True
    bpy.ops.object.select_all(action="DESELECT")
    path = os.path.join(OUT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True, export_yup=True, export_materials="EXPORT", export_cameras=False, export_lights=False)
    print(name, round(os.path.getsize(path) / 1024), "KB")

# ---------------------------------------------------------------- GOAL (opening faces +Z)
def goal():
    reset()
    white = mat("goal_white", (0.93, 0.94, 0.95), 0.1, 0.35); netm = mat("goal_net", (0.92, 0.94, 0.96), 0.0, 0.9)
    steel = mat("goal_steel", (0.55, 0.58, 0.62), 0.8, 0.4)
    W, H, r = 7.32, 2.44, 0.06
    # posts + crossbar
    cyl((-W / 2, 0, 0), (-W / 2, H, 0), r, white); cyl((W / 2, 0, 0), (W / 2, H, 0), r, white)
    cyl((-W / 2 - r, H, 0), (W / 2 + r, H, 0), r, white)
    # back frame: depth at top / bottom (negative z = behind the line)
    dt, db = 1.0, 2.1
    for sx in (-1, 1):
        x = sx * W / 2
        cyl((x, H, 0), (x, H - 0.02, -dt), 0.035, steel)                      # top side bar
        cyl((x, H - 0.02, -dt), (x, 0, -db), 0.035, steel)                    # back strut
        cyl((x, 0.03, 0), (x, 0.03, -db), 0.03, steel)                        # ground bar
    cyl((-W / 2, H - 0.02, -dt), (W / 2, H - 0.02, -dt), 0.03, steel)         # top back bar
    cyl((-W / 2, 0.03, -db), (W / 2, 0.03, -db), 0.03, steel)                 # bottom back bar
    # nets (cells ~0.15 m)
    nu = int(W / 0.15)
    net((-W / 2, H, 0), (W / 2, H, 0), (-W / 2, H - 0.02, -dt), (W / 2, H - 0.02, -dt), nu, 7, netm)              # roof
    net((-W / 2, H - 0.02, -dt), (W / 2, H - 0.02, -dt), (-W / 2, 0.03, -db), (W / 2, 0.03, -db), nu, 16, netm)    # back
    for sx in (-1, 1):
        x = sx * W / 2
        net((x, H, 0), (x, H - 0.02, -dt), (x, 0.03, 0), (x, 0.03, -db), 7, 16, netm)                              # sides (quad: top edge, bottom edge)
    finish("goal")

# ---------------------------------------------------------------- FLOODLIGHT TOWER (40 m, front = +Z)
def tower():
    reset()
    steel = mat("tower_steel", (0.62, 0.65, 0.70), 0.85, 0.42); dark = mat("lamp_housing", (0.06, 0.07, 0.09), 0.6, 0.45)
    lens = mat("LAMP_glow", (1, 0.96, 0.82), 0.0, 0.2, emit=(1, 0.95, 0.78)); blue = mat("tower_blue", (0.12, 0.31, 0.72), 0.5, 0.4)
    H, b0, b1 = 40.0, 2.0, 0.9               # height, half base width, half top width
    legs = [(sx, sz) for sx in (-1, 1) for sz in (-1, 1)]
    lv = lambda sx, sz, t: (sx * (b0 + (b1 - b0) * t), H * t, sz * (b0 + (b1 - b0) * t))
    for sx, sz in legs: cyl(lv(sx, sz, 0), lv(sx, sz, 1), 0.16, steel, 10)
    n = 8
    for k in range(n):                       # horizontal rings + X braces
        t0, t1 = k / n, (k + 1) / n
        for (a, b) in [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]:
            cyl(lv(*a, t1), lv(*b, t1), 0.06, steel, 6)
            cyl(lv(*a, t0), lv(*b, t1), 0.045, steel, 6); cyl(lv(*b, t0), lv(*a, t1), 0.045, steel, 6)
    # base plinth and blue band
    box((0, 0.5, 0), (2 * b0 + 1.0, 1.0, 2 * b0 + 1.0), mat("tower_concrete", (0.55, 0.57, 0.6), 0.0, 0.9))
    box((0, 3.0, 0), (2 * b0 - 0.2, 0.5, 2 * b0 - 0.2), blue)
    # head: platform + lamp gantry facing +Z
    box((0, H + 0.15, 0), (2 * b1 + 1.6, 0.3, 2 * b1 + 1.6), steel)
    rows, cols = 4, 7; sp, hh = 1.05, 0.95
    for rr in range(rows):
        y = H + 1.2 + rr * 1.15
        box((0, y - 0.55, 0.45), (cols * sp + 0.5, 0.08, 0.2), steel)                     # shelf bar
        for cc in range(cols):
            x = (cc - (cols - 1) / 2) * sp
            box((x, y, 0.45), (0.92, hh, 0.38), dark)                                      # housing
            disc((x, y, 0.66), 0.38, 0.06, lens, "front")                                  # lens
            box((x, y + hh / 2 + 0.06, 0.45), (0.98, 0.05, 0.5), steel)                    # visor
    for sx in (-1, 1): cyl((sx * (cols * sp / 2 + 0.2), H + 0.3, 0.45), (sx * (cols * sp / 2 + 0.2), H + 1.2 + (rows - 1) * 1.15 + 0.8, 0.45), 0.07, steel, 8)
    cyl((0, H + 0.3, 0), (0, H + 5.6, 0), 0.05, steel, 6)                                   # lightning rod
    finish("floodlight")

# ---------------------------------------------------------------- CORNER FLAG
def flag():
    reset()
    pole = mat("flag_pole", (0.96, 0.96, 0.96), 0.2, 0.4); cloth = mat("flag_cloth", (0.12, 0.31, 0.72), 0.0, 0.8); base = mat("flag_base", (0.1, 0.1, 0.1), 0.2, 0.6)
    cyl((0, 0, 0), (0, 1.55, 0), 0.016, pole, 8); disc((0, 0.01, 0), 0.07, 0.02, base)
    me = bpy.data.meshes.new("cloth"); bm = bmesh.new()
    pts = [(0.016, 1.55, 0), (0.016, 1.25, 0), (0.36, 1.40, 0.04)]; vs = [bm.verts.new(to_blender(p)) for p in pts]
    bm.faces.new(vs); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("cloth", me); bpy.context.collection.objects.link(o); add(o, cloth)
    finish("corner_flag")

# ---------------------------------------------------------------- DUGOUT (front = +Z, 7 m wide)
def dugout():
    reset()
    frame = mat("dug_frame", (0.12, 0.31, 0.72), 0.6, 0.35); glass = mat("dug_glass", (0.55, 0.75, 0.9), 0.0, 0.08, alpha=0.28)
    seat = mat("dug_seat", (0.10, 0.12, 0.2), 0.0, 0.6); white = mat("dug_white", (0.93, 0.94, 0.96), 0.2, 0.5); floor = mat("dug_floor", (0.22, 0.24, 0.28), 0.0, 0.9)
    W, D, H = 7.0, 2.0, 2.3
    box((0, 0.03, -D / 2), (W + 0.2, 0.06, D + 0.2), floor)
    for x in (-W / 2, -W / 6, W / 6, W / 2): cyl((x, 0, 0), (x, H, 0), 0.05, frame, 8); cyl((x, 0, -D), (x, H, -D), 0.05, frame, 8)
    # curved roof: arcs of boxes
    segs = 10
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        z0, z1 = -D * 1.0 * t0 + 0.5 * (1 - t0), -D * t1 + 0.5 * (1 - t1)
        y0, y1 = H + 0.35 * math.sin(math.pi * t0 * 0.6), H + 0.35 * math.sin(math.pi * t1 * 0.6)
        box((0, (y0 + y1) / 2, (z0 + z1) / 2), (W + 0.4, 0.05, abs(z1 - z0) + 0.02), glass,
            rot=(math.atan2(y1 - y0, -(z1 - z0)) * -1, 0, 0))
    box((0, H + 0.06, 0.45), (W + 0.5, 0.1, 0.12), frame)
    # back wall (glass) and side wings
    box((0, H / 2, -D), (W, H, 0.04), glass)
    for sx in (-1, 1): box((sx * W / 2, H / 2, -D / 2), (0.04, H, D), glass)
    # bench with 8 bucket seats
    box((0, 0.42, -D + 0.45), (W - 0.4, 0.08, 0.1), white)
    for i in range(8):
        x = (i - 3.5) * 0.82
        box((x, 0.47, -D + 0.75), (0.62, 0.1, 0.55), seat)                                  # seat
        box((x, 0.80, -D + 0.50), (0.62, 0.7, 0.08), seat)                                  # backrest
        cyl((x - 0.25, 0, -D + 0.75), (x - 0.25, 0.45, -D + 0.75), 0.02, white, 6); cyl((x + 0.25, 0, -D + 0.75), (x + 0.25, 0.45, -D + 0.75), 0.02, white, 6)
    finish("dugout")

for f in (goal, tower, flag, dugout): f()
