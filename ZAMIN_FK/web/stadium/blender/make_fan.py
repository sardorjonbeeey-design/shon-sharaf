"""Higher-detail stand fans for the stadium page: replaces the toy primitives with sculpted parts that keep the
same pivots, so the page's per-fan colours, poses and seat logic are untouched. Vertex colours add detail
(collar, hem, socks, soles, eyes) and are multiplied by the page's per-instance colour.
Run: python3 make_fan.py <out_dir>        -> fan_parts.glb (meshes: body shorts leg arm hand shoe head hair afro)"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix
OUT = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(OUT, exist_ok=True)
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
RX = Matrix.Rotation(math.radians(-90), 4, "X")      # bmesh cone axis Z -> Y

def new():
    bm = bmesh.new(); bm.loops.layers.color.new("Col"); return bm
def paint(bm, verts, c):
    L = bm.loops.layers.color["Col"]
    for v in verts:
        for l in v.link_loops: l[L] = (*c, 1.0)
def sphere(bm, r, at=(0, 0, 0), sc=(1, 1, 1), seg=14, ring=9, col=(1, 1, 1)):
    res = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(at) @ Matrix.Diagonal((*sc, 1)), verts=res["verts"]); paint(bm, res["verts"], col); return res["verts"]
def frustum(bm, r1, r2, y0, y1, sc=(1, 1, 1), at=(0, 0), seg=12, col=(1, 1, 1), caps=False):
    """Frustum along Y from y0 (radius r1) down/up to y1 (radius r2)."""
    h = abs(y1 - y0)
    res = bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r2 if y1 < y0 else r1, radius2=r1 if y1 < y0 else r2, depth=h)
    # create_cone: radius1 at -Z (bottom), radius2 at +Z (top)
    bot_r, top_r = (r2, r1) if y1 < y0 else (r1, r2)
    for v in res["verts"]:
        v.co.z, v.co.x, v.co.y = v.co.z, v.co.x, v.co.y
    M = Matrix.Translation((at[0], (y0 + y1) / 2, at[1])) @ RX @ Matrix.Diagonal((sc[0], sc[2], sc[1], 1))
    bmesh.ops.transform(bm, matrix=M, verts=res["verts"]); paint(bm, res["verts"], col); return res["verts"]
def box(bm, size, at, col=(1, 1, 1), bevel=0.0):
    before = set(bm.verts)
    res = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(at) @ Matrix.Diagonal((*size, 1)), verts=res["verts"])
    if bevel > 0: bmesh.ops.bevel(bm, geom=list({e for v in res["verts"] for e in v.link_edges}), offset=bevel, segments=2, affect="EDGES")
    new = [v for v in bm.verts if v not in before]; paint(bm, new, col); return new
def noise(bm, amp, seed=1):
    rnd = random.Random(seed)
    for v in bm.verts: v.co += v.co.normalized() * rnd.uniform(-amp, amp)
def shade(bm, fn):
    L = bm.loops.layers.color["Col"]
    for f in bm.faces:
        for l in f.loops:
            v = fn(l.vert.co); c = l[L]; l[L] = (c[0] * v, c[1] * v, c[2] * v, 1.0)

parts = {}
# ---- torso (centre of the old 0.5 m cylinder): shoulders, short sleeve stubs, collar, hem
bm = new()
frustum(bm, 0.205, 0.175, 0.25, -0.25, sc=(1.0, 1, 0.66), seg=16)
sphere(bm, 0.082, (0.2, 0.185, 0), (1, 0.9, 1), 10, 7); sphere(bm, 0.082, (-0.2, 0.185, 0), (1, 0.9, 1), 10, 7)
frustum(bm, 0.072, 0.068, 0.275, 0.235, sc=(1, 1, 1), seg=12, col=(0.55, 0.55, 0.55))              # collar band
frustum(bm, 0.178, 0.176, -0.21, -0.25, sc=(1.0, 1, 0.66), seg=16, col=(0.78, 0.78, 0.78))          # hem
shade(bm, lambda p: 0.86 + 0.14 * (p.y + 0.25) / 0.5)
parts["body"] = bm
# ---- shorts
bm = new(); frustum(bm, 0.19, 0.205, 0.1, -0.1, sc=(1, 1, 0.8), seg=16); frustum(bm, 0.192, 0.192, 0.1, 0.07, sc=(1, 1, 0.8), seg=16, col=(0.62, 0.62, 0.62))
frustum(bm, 0.206, 0.206, -0.1, -0.085, sc=(1, 1, 0.8), seg=16, col=(0.8, 0.8, 0.8)); parts["shorts"] = bm
# ---- leg (pivot hip, hangs to -0.5): thigh, calf, sock
bm = new()
frustum(bm, 0.078, 0.068, 0, -0.2, seg=10); frustum(bm, 0.068, 0.056, -0.2, -0.33, sc=(1, 1, 1.12), seg=10)
frustum(bm, 0.056, 0.046, -0.33, -0.5, seg=10, col=(0.95, 0.95, 0.95)); frustum(bm, 0.0465, 0.0465, -0.4, -0.5, seg=10, col=(0.97, 0.97, 0.97))
sphere(bm, 0.07, (0, 0, 0), seg=8, ring=6); parts["leg"] = bm
# ---- arm (pivot shoulder, hangs to -0.42): sleeve cuff, forearm
bm = new()
frustum(bm, 0.064, 0.056, 0, -0.2, seg=10); frustum(bm, 0.056, 0.047, -0.2, -0.42, seg=10)
frustum(bm, 0.067, 0.067, -0.01, -0.1, seg=10, col=(0.97, 0.97, 0.97)); sphere(bm, 0.064, (0, 0, 0), seg=8, ring=6)
sphere(bm, 0.052, (0, -0.2, 0), seg=8, ring=6, col=(0.94, 0.94, 0.94)); parts["arm"] = bm
# ---- hand: mitten + thumb
bm = new(); sphere(bm, 0.062, seg=10, ring=7, sc=(0.9, 1.1, 0.8)); sphere(bm, 0.026, (0.045, 0.012, 0.03), seg=8, ring=5); parts["hand"] = bm
# ---- shoe (centre of the old 0.12 x 0.08 x 0.22 box): upper, sole, toe cap
bm = new(); box(bm, (0.12, 0.056, 0.22), (0, 0.012, 0), (1, 1, 1), 0.02); box(bm, (0.124, 0.026, 0.226), (0, -0.027, 0), (0.42, 0.42, 0.45), 0.008)
sphere(bm, 0.052, (0, 0.012, 0.075), (1.05, 0.55, 0.9), 10, 6, col=(0.92, 0.92, 0.92)); parts["shoe"] = bm
# ---- head: skull, nose, ears, eyes, brows, mouth, neck
bm = new(); sphere(bm, 0.15, sc=(0.93, 1.04, 0.98), seg=16, ring=11)
frustum(bm, 0.052, 0.058, -0.12, -0.24, seg=10, col=(0.9, 0.9, 0.9))
res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=8, radius1=0.026, radius2=0.004, depth=0.05)
bmesh.ops.transform(bm, matrix=Matrix.Translation((0, -0.012, 0.15)) @ Matrix.Rotation(math.radians(-8), 4, "X"), verts=res["verts"]); paint(bm, res["verts"], (0.95, 0.9, 0.88))
for sx in (-1, 1):
    sphere(bm, 0.03, (sx * 0.146, -0.005, -0.005), (0.55, 1.0, 0.8), 8, 6, col=(0.93, 0.9, 0.9))
    sphere(bm, 0.0165, (sx * 0.054, 0.025, 0.136), (1, 1.15, 0.6), 8, 6, col=(0.08, 0.08, 0.09))
    box(bm, (0.05, 0.008, 0.01), (sx * 0.056, 0.058, 0.138), (0.35, 0.3, 0.3))
sphere(bm, 0.022, (0, -0.062, 0.138), (1.5, 0.36, 0.4), 8, 6, col=(0.62, 0.42, 0.42)); parts["head"] = bm
# ---- hair cap (pivot as the old hemisphere; page tilts it back) + quiff
bm = new(); sphere(bm, 0.162, seg=16, ring=11, col=(1, 1, 1))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.02], context="VERTS")
sphere(bm, 0.07, (0, 0.1, 0.1), (1.2, 0.7, 0.9), 8, 6); noise(bm, 0.006, 5); shade(bm, lambda p: 0.82 + 0.18 * min(1, max(0, (p.y + 0.02) / 0.18)))
parts["hair"] = bm
# ---- afro: curly cloud
bm = new(); sphere(bm, 0.205, seg=16, ring=11); noise(bm, 0.02, 9); shade(bm, lambda p: 0.8 + 0.2 * min(1, max(0, (p.y + 0.2) / 0.4))); parts["afro"] = bm

rot = Matrix.Rotation(math.radians(90), 4, "X")          # page coords -> Blender
objs = []
m = bpy.data.materials.new("fan"); m.use_nodes = True
for name, bm in parts.items():
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); objs.append(o)
    print(name, len(me.vertices), "verts", sum(len(p.vertices) - 2 for p in me.polygons), "tris")
bpy.ops.object.select_all(action="SELECT")
path = os.path.join(OUT, "fan_parts.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_vertex_color="ACTIVE", export_cameras=False, export_lights=False)
print("fan_parts", round(os.path.getsize(path) / 1024), "KB")
