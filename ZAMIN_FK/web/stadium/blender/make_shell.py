"""ZAMIN FK stadium shell, modelled procedurally in Blender (bpy): facade, roof trusses, bowl/tiers, plaza.
Dimensions are the page's own (R = 24 rings): the page falls back to its procedural shell if R differs.
Run:  python3 make_shell.py <out_dir> [--fast]      (pip install bpy numpy pillow)
Output: shell_facade.glb, shell_roof.glb, shell_bowl.glb, shell_plaza.glb  (PBR + baked vertex AO in COLOR_0)
Page coords: x east, y up, z south; the model is built directly in page coords and rotated to Blender at the end."""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "."
FAST = "--fast" in sys.argv
os.makedirs(OUT, exist_ok=True)
TEX = os.path.join(OUT, "_tex"); os.makedirs(TEX, exist_ok=True)
random.seed(7); np.random.seed(7)

# ------------------------------------------------------------------ page constants (R = 24)
PW, PH, ROW_D, ROW_H, R = 105, 68, 0.95, 0.48, 24
a = PW / 2 + 9 + R * ROW_D; b = PH / 2 + 9 + R * ROW_D; r = 10 + R * ROW_D
def rr_len(a, b, r): return 4 * (a - r) + 4 * (b - r) + 2 * math.pi * r
LEN = rr_len(a, b, r)
SX, SZ, Q = 2 * (a - r), 2 * (b - r), math.pi * r / 2
SEGS = [SX / 2, Q, SZ, Q, SX, Q, SZ, Q, SX / 2]
def P(s):
    s = s % LEN
    for k, ln in enumerate(SEGS):
        if s <= ln or k == 8:
            p = s
            if k == 0: return (p, b, 0, 1)
            if k == 1: t = p / r; return (a - r + r * math.sin(t), b - r + r * math.cos(t), math.sin(t), math.cos(t))
            if k == 2: return (a, b - r - p, 1, 0)
            if k == 3: t = p / r; return (a - r + r * math.cos(t), -(b - r) - r * math.sin(t), math.cos(t), -math.sin(t))
            if k == 4: return (a - r - p, -b, 0, -1)
            if k == 5: t = p / r; return (-(a - r) - r * math.sin(t), -(b - r) - r * math.cos(t), -math.sin(t), -math.cos(t))
            if k == 6: return (-a, -(b - r) + p, -1, 0)
            if k == 7: t = p / r; return (-(a - r) - r * math.cos(t), (b - r) + r * math.sin(t), -math.cos(t), math.sin(t))
            return (-(a - r) + p, b, 0, 1)
        s -= ln
    return (0, b, 0, 1)

DEP = R * ROW_D; HW = R * ROW_H + 3; H1 = HW - 0.8; HM = H1 * 0.52
DB = 4.8; DF = -(DEP + 0.6); SPAN = DB - DF
UR, URH, UD0, UY0 = 8, 0.62, -3.6, HW + 0.9
UD1 = UD0 + UR * ROW_D + 0.05; UTOP = UY0 + (UR - 1) * URH
uUnder = lambda d: UY0 - 0.5 + (d - UD0) * URH / ROW_D
HB = UTOP + 3.4; RISE = SPAN * 0.14; COS = 1 / math.hypot(1, 0.14)
roofY = lambda d: HB + (DB - d) / SPAN * RISE
RAF0, RAF1 = DB - 0.25, DF + 0.3
rafBot = lambda d: roofY(d) - 0.25 - (1.05 - 0.75 * (RAF0 - d) / (RAF0 - RAF1)) / COS
GAP = 17; sA = LEN / 2 + GAP; sB = LEN * 1.5 - GAP
nb = round((sB - sA) / 6.4); bay = (sB - sA) / nb; ng = max(1, round(2 * GAP / bay))
roofS = [sA + i * bay for i in range(nb + 1)]
pierS = roofS + [sB + (i + 1) * 2 * GAP / ng for i in range(ng - 1)]
d0 = -(DEP + ROW_D / 2)
DM = DB - SPAN * 0.42
MT = HB + SPAN * 0.36

# ------------------------------------------------------------------ procedural textures (tileable)
def fnoise(n, beta, seed):
    rng = np.random.default_rng(seed); f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2; f[0, 0] = 1
    z = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) / f ** (beta / 2)).real
    return (z - z.min()) / (z.max() - z.min())
def save_gray(arr, name): Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(os.path.join(TEX, name))
def normal_from_height(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.stack([-dx, dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)
def make_textures():
    N = 384
    h = 0.55 * fnoise(N, 2.2, 1) + 0.3 * fnoise(N, 1.2, 2) + 0.15 * fnoise(N, 0.6, 3)
    pits = (fnoise(N, 0.2, 4) > 0.985).astype(float) * 0.25
    alb = 0.78 + 0.16 * (h - 0.5) - pits
    Image.fromarray((np.clip(np.stack([alb] * 3, -1), 0, 1) * 255).astype(np.uint8)).save(os.path.join(TEX, "concrete_a.jpg"), quality=86)
    Image.fromarray(normal_from_height(h - pits * 2, 6)).save(os.path.join(TEX, "concrete_n.jpg"), quality=86)
    # brushed metal: horizontal streaks
    st = np.tile(np.random.default_rng(5).random((N, 1)), (1, N)); st = 0.6 * st + 0.4 * fnoise(N, 1.0, 6)
    Image.fromarray(normal_from_height(st, 2.2)).save(os.path.join(TEX, "metal_n.jpg"), quality=86)
    # paving: slabs with grout
    t = 64; hh = np.zeros((N, N)); tile = 0.7 + 0.3 * fnoise(N, 1.5, 7)
    for i in range(0, N, t):
        for j in range(0, N, t): tile[i:i + t, j:j + t] *= 0.92 + 0.12 * random.random()
    g = np.ones((N, N)); g[::t, :] = 0.35; g[:, ::t] = 0.35; g[1::t, :] = 0.55; g[:, 1::t] = 0.55
    Image.fromarray((np.clip(np.stack([tile * g * 0.62] * 3, -1), 0, 1) * 255).astype(np.uint8)).save(os.path.join(TEX, "paving_a.jpg"), quality=86)
    Image.fromarray(normal_from_height(g * 0.6 + 0.2 * fnoise(N, 1.5, 8), 5)).save(os.path.join(TEX, "paving_n.jpg"), quality=86)
    # crest
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "03_Approved_Assets", "ZFK_CREST_MASTER_V01_P_2048.png")
    if os.path.exists(src): Image.open(src).convert("RGBA").resize((256, 256), Image.LANCZOS).save(os.path.join(TEX, "crest.png"))
make_textures()

# ------------------------------------------------------------------ materials
bpy.ops.wm.read_factory_settings(use_empty=True)
_m = {}
def _img(name, nc=False):
    p = os.path.join(TEX, name); im = bpy.data.images.load(p); im.pack()
    if nc: im.colorspace_settings.name = "Non-Color"
    return im
def mat(name, base, metal=0.0, rough=0.6, emit=None, alpha=None, alb=None, nrm=None, nstr=1.0, tile=1.0):
    if name in _m: return _m[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Metallic"].default_value = metal; bsdf.inputs["Roughness"].default_value = rough
    uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"
    if alb:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = _img(alb); nt.links.new(uv.outputs[0], t.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
        mx.inputs[7].default_value = (*base, 1)
        nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    else: bsdf.inputs["Base Color"].default_value = (*base, 1)
    if nrm:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = _img(nrm, True); nt.links.new(uv.outputs[0], t.inputs[0])
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = nstr; nt.links.new(t.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1); bsdf.inputs["Emission Strength"].default_value = 1.0
    if alpha is not None:
        bsdf.inputs["Alpha"].default_value = alpha
        for att, val in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
            if hasattr(m, att): setattr(m, att, val)
    m.use_backface_culling = False
    m["tile"] = tile
    _m[name] = m; return m
BLUE = (0.12, 0.31, 0.72); NAVY = (0.05, 0.15, 0.34)
MATS = {
    "concrete": lambda: mat("concrete", (0.80, 0.81, 0.83), 0.0, 0.88, alb="concrete_a.jpg", nrm="concrete_n.jpg", nstr=0.8),
    "concrete_dk": lambda: mat("concrete_dk", (0.42, 0.44, 0.48), 0.0, 0.9, alb="concrete_a.jpg", nrm="concrete_n.jpg", nstr=0.8),
    "panel_white": lambda: mat("panel_white", (0.93, 0.95, 0.97), 0.15, 0.38, nrm="metal_n.jpg", nstr=0.25),
    "panel_blue": lambda: mat("panel_blue", BLUE, 0.35, 0.34, nrm="metal_n.jpg", nstr=0.3),
    "panel_navy": lambda: mat("panel_navy", NAVY, 0.4, 0.38, nrm="metal_n.jpg", nstr=0.3),
    "steel": lambda: mat("steel", (0.78, 0.81, 0.86), 0.92, 0.33, nrm="metal_n.jpg", nstr=0.5),
    "steel_dk": lambda: mat("steel_dk", (0.22, 0.25, 0.30), 0.85, 0.42),
    "zinc": lambda: mat("zinc", (0.42, 0.45, 0.5), 0.35, 0.55, nrm="metal_n.jpg", nstr=0.35),
    "glass": lambda: mat("glass", (0.07, 0.15, 0.24), 0.7, 0.07),
    "sheet": lambda: mat("sheet", (0.86, 0.93, 1.0), 0.0, 0.2, alpha=0.34),
    "paving": lambda: mat("paving", (0.82, 0.83, 0.86), 0.0, 0.8, alb="paving_a.jpg", nrm="paving_n.jpg", nstr=0.9),
    "LAMP_led": lambda: mat("LAMP_led", (0.4, 0.7, 1.0), 0.0, 0.3, emit=(0.35, 0.65, 1.0)),
    "LAMP_window": lambda: mat("LAMP_window", (1, 0.85, 0.55), 0.0, 0.4, emit=(1.0, 0.78, 0.42)),
    "LAMP_roof": lambda: mat("LAMP_roof", (1, 0.97, 0.88), 0.0, 0.3, emit=(1.0, 0.96, 0.85)),
    "foliage": lambda: mat("foliage", (0.17, 0.42, 0.16), 0.0, 0.9),
    "bark": lambda: mat("bark", (0.28, 0.2, 0.14), 0.0, 0.9),
    "crest": lambda: mat("crest", (1, 1, 1), 0.0, 0.5, alb="crest.png", alpha=1.0),
}
def MAT(n): return MATS[n]()

# ------------------------------------------------------------------ builders: one bmesh per (group, material)
G = {}
def BM(group, mname):
    k = (group, mname)
    if k not in G: G[k] = bmesh.new(); G[k].loops.layers.uv.new("UVMap")
    return G[k]

def quad(bm, vs, uvs=None, expect=None):
    try: f = bm.faces.new(vs)
    except ValueError: return None
    if expect is not None:
        f.normal_update()
        if f.normal.dot(Vector(expect)) < 0: f.normal_flip()
    if uvs:
        uvl = bm.loops.layers.uv.active
        for lp, uv in zip(f.loops, uvs): lp[uvl].uv = uv
    return f

def path_samples(s0, s1, step=3.0):
    pts = [s0]; base = 0.0; lap = int(math.floor(s0 / LEN)); out = set([s0, s1])
    cum = [0.0]
    for ln in SEGS: cum.append(cum[-1] + ln)
    for lp in range(lap - 1, int(math.floor(s1 / LEN)) + 2):
        for k, ln in enumerate(SEGS):
            c0 = lp * LEN + cum[k]; n = max(1, math.ceil(ln / (step if k in (0, 2, 4, 6, 8) else min(step, 2.2))))
            for i in range(n + 1):
                s = c0 + ln * i / n
                if s0 <= s <= s1: out.add(round(s, 6))
    return sorted(out)

def sweep(group, mname, prof, s0=0.0, s1=None, closed=False, step=3.0, vstep=1.5, uvk=0.25, spans=None):
    """Sweep a (d, y) profile (metres outward from the wall line, height) along the bowl path."""
    s1 = LEN if s1 is None else s1
    bm = BM(group, mname); ss = path_samples(s0, s1, step)
    n = len(prof); segs = n if closed else n - 1; vcum = 0.0
    for k in range(segs):
        p0, p1 = prof[k], prof[(k + 1) % n]; ed, ey = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(ed, ey) or 1e-6
        nd, ny = ey / L, -ed / L; m = max(1, math.ceil(L / vstep))
        for t in range(m):
            q0 = (p0[0] + ed * t / m, p0[1] + ey * t / m); q1 = (p0[0] + ed * (t + 1) / m, p0[1] + ey * (t + 1) / m)
            v0, v1 = (vcum + L * t / m) * uvk, (vcum + L * (t + 1) / m) * uvk
            prev = None
            for s in ss:
                x, z, nx, nz = P(s)
                A = bm.verts.new((x + nx * q0[0], q0[1], z + nz * q0[0])); B = bm.verts.new((x + nx * q1[0], q1[1], z + nz * q1[0]))
                if prev is not None:
                    pa, pb, sp = prev
                    quad(bm, [pa, pb, B, A], [(sp * uvk, v0), (sp * uvk, v1), (s * uvk, v1), (s * uvk, v0)], (nd * nx, ny, nd * nz))
                prev = (A, B, s)
        vcum += L
    return bm

def basis_box(group, mname, A_, B_, th, w, ref_s, uvk=0.5):
    """Box from A to B (page coords) with thickness th in the radial plane and width w along the path."""
    bm = BM(group, mname); A_ = Vector(A_); B_ = Vector(B_); X = B_ - A_; L = X.length
    if L < 1e-5: return
    X /= L; x, z, nx, nz = P(ref_s); Zv = Vector((nz, 0, -nx)); Y = Zv.cross(X)
    if Y.length < 1e-6: Y = Vector((0, 1, 0))
    Y.normalize()
    M = Matrix(((X.x * L, Y.x * th, Zv.x * w, (A_.x + B_.x) / 2), (X.y * L, Y.y * th, Zv.y * w, (A_.y + B_.y) / 2), (X.z * L, Y.z * th, Zv.z * w, (A_.z + B_.z) / 2), (0, 0, 0, 1)))
    res = bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    bmesh.ops.transform(bm, matrix=M, verts=res["verts"])
def mem(group, mname, s, dA, yA, dB, yB, th, w):
    x, z, nx, nz = P(s)
    basis_box(group, mname, (x + nx * dA, yA, z + nz * dA), (x + nx * dB, yB, z + nz * dB), th, w, s)
def pbox(group, mname, c, size, rot_y=0.0):
    bm = BM(group, mname); res = bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    M = Matrix.Translation(c) @ Matrix.Rotation(rot_y, 4, "Y") @ Matrix.Diagonal((size[0], size[1], size[2], 1))
    bmesh.ops.transform(bm, matrix=M, verts=res["verts"])
def rod(group, mname, p1, p2, rad, seg=6):
    bm = BM(group, mname); p1 = Vector(p1); p2 = Vector(p2); d = p2 - p1
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=rad, radius2=rad, depth=d.length, calc_uvs=True)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()) if d.length > 1e-6 else None
    M = Matrix.Translation((p1 + p2) / 2) @ (q.to_matrix().to_4x4() if q else Matrix.Identity(4))
    # cone axis is +Z in bmesh.ops; map to d
    bmesh.ops.transform(bm, matrix=M, verts=res["verts"])
def at(s, d, y): x, z, nx, nz = P(s); return (x + nx * d, y, z + nz * d)

# ================================================================== FACADE
NM = int(LEN / 1.6)
def facade():
    g = "facade"
    sweep(g, "concrete_dk", [(3.55, 0), (4.65, 0), (4.65, 0.55), (4.45, 0.75), (3.55, 0.75)], closed=True)          # plinth
    sweep(g, "panel_white", [(4.0, 0.75), (4.0, HM - 0.3)], vstep=1.2)                                           # ground-floor skin
    for yy in (2.4, 4.0, 5.6):                                                                                    # reveal joints
        sweep(g, "steel_dk", [(3.97, yy - 0.025), (4.01, yy - 0.025), (4.01, yy + 0.025), (3.97, yy + 0.025)], closed=True, step=6)
    # mezzanine slab + blue accent + LED line
    sweep(g, "concrete", [(3.9, HM - 0.3), (4.55, HM - 0.3), (4.55, HM + 0.2), (3.9, HM + 0.2)], closed=True)
    sweep(g, "panel_blue", [(4.56, HM - 0.14), (4.62, HM - 0.14), (4.62, HM + 0.12), (4.56, HM + 0.12)], closed=True)
    sweep(g, "LAMP_led", [(4.63, HM - 0.03), (4.66, HM - 0.03), (4.66, HM + 0.03), (4.63, HM + 0.03)], closed=True)
    # concourse curtain wall + warm interior band + transom
    sweep(g, "glass", [(4.12, HM + 0.2), (4.12, H1 - 0.7)], vstep=1.2)
    sweep(g, "LAMP_window", [(3.9, HM + 1.05), (3.9, HM + 1.45)], vstep=1.0)
    ym = (HM + 0.2 + H1 - 0.7) / 2
    sweep(g, "steel", [(4.08, ym - 0.05), (4.3, ym - 0.05), (4.3, ym + 0.05), (4.08, ym + 0.05)], closed=True, step=6)
    # deck fascia: concrete soffit, blue front, white cap, LED line
    sweep(g, "concrete", [(0.4, H1), (3.9, H1 - 0.7)])
    sweep(g, "panel_blue", [(3.9, H1 - 0.7), (4.75, H1 - 0.7), (4.75, H1 + 0.5), (3.9, H1 + 0.5)], closed=True)
    sweep(g, "panel_white", [(4.5, H1 + 0.5), (4.82, H1 + 0.5), (4.82, H1 + 0.62), (4.5, H1 + 0.62)], closed=True)
    sweep(g, "LAMP_led", [(4.76, H1 - 0.05), (4.79, H1 - 0.05), (4.79, H1 + 0.08), (4.76, H1 + 0.08)], closed=True)
    # upper back wall + glazed ribbon + parapet
    sweep(g, "concrete", [(UD1, H1 + 0.5), (4.55, H1 + 0.5), (4.55, UTOP + 1.2), (UD1, UTOP + 1.2)], closed=True, s0=sA, s1=sB)
    sweep(g, "glass", [(4.58, (H1 + UTOP) / 2 + 0.2), (4.58, (H1 + UTOP) / 2 + 1.7)], s0=sA, s1=sB, vstep=0.8)
    sweep(g, "panel_navy", [(UD1 - 0.05, UTOP + 1.2), (4.62, UTOP + 1.2), (4.62, UTOP + 1.36), (UD1 - 0.05, UTOP + 1.36)], closed=True, s0=sA, s1=sB)
    # piers, gates, panels
    for k, s in enumerate(pierS):
        mem(g, "concrete", s, 4.3, 0, 4.3, H1 - 0.7, 0.9, 0.8)
        mem(g, "concrete_dk", s, 4.3, H1 - 1.3, 4.3, H1 - 0.7, 1.05, 0.95)                                        # capital
        if k == len(pierS) - 1: continue
        w = (bay if k < nb else 2 * GAP / ng); sm = s + w / 2; ww = w - 0.8
        if k % 3 == 1:                                                                                             # entrance portal
            mem(g, "glass", sm, 4.06, 0.75, 4.06, 3.6, 0.12, ww - 1.4)
            for off in (-ww / 2 + 0.7, 0, ww / 2 - 0.7): mem(g, "steel_dk", sm + off, 4.0, 0.75, 4.0, 3.6, 0.2, 0.09)
            mem(g, "steel_dk", sm, 4.0, 3.6, 4.0, 3.72, 0.2, ww - 1.3)
            mem(g, "panel_white", sm, 4.1, 3.72, 4.1, HM - 0.3, 0.3, ww)                                          # header
            mem(g, "panel_blue", sm, 3.9, 3.74, 6.4, 3.62, 0.16, ww - 0.3)                                        # canopy
            mem(g, "panel_white", sm, 6.4, 3.58, 6.4, 3.84, 0.1, ww - 0.3)                                        # canopy edge
            mem(g, "LAMP_roof", sm, 5.2, 3.56, 5.2, 3.6, 0.3, ww - 1.6)                                           # canopy downlight strip
            mem(g, "concrete", sm, 4.2, 0, 6.4, 0.15, 1.0, ww - 0.6)                                              # steps
            mem(g, "concrete_dk", sm, 4.2, 0.15, 5.6, 0.32, 0.9, ww - 0.9)
        else:
            mem(g, "steel_dk", sm, 4.22, 2.6, 4.22, 3.6, 0.1, ww - 2.0)                                            # ribbon window
            mem(g, "LAMP_window", sm, 4.215, 2.9, 4.215, 3.3, 0.1, ww - 2.3)
    # vertical fins on the ground floor and curtain-wall mullions
    for i in range(NM):
        s = (i + 0.5) * LEN / NM
        if any(abs(((s - (pierS[k] + (bay if k < nb else 2 * GAP / ng) / 2)) + LEN / 2) % LEN - LEN / 2) < 2.6 for k in range(1, len(pierS) - 1, 3)): pass
        else:
            mem(g, "panel_blue" if i % 4 == 0 else "panel_white", s, 4.0, 0.9, 4.32, HM - 0.6, 0.32, 0.08)
        mem(g, "steel" if i % 4 else "steel_dk", s, 4.1, HM + 0.2, 4.28, H1 - 0.7, 0.18, 0.07 if i % 4 else 0.14)
    # main gate signage (south, s = 0): crest + lettering blocks
    s = 0.0; x, z, nx, nz = P(s)
    bmx = BM("facade", "crest")
    c = Vector(at(s, 5.0, H1 + 2.0)); rad = 2.2
    vs = [bmx.verts.new(c + Vector((dx * rad, dy * rad, 0))) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    # crest faces +Z (south)
    quad(bmx, [vs[0], vs[1], vs[2], vs[3]], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, 1))
    pbox("facade", "panel_navy", c + Vector((0, 0, -0.1)), (6.0, 3.0, 0.12))
    for i in range(-6, 7):
        if i % 3 == 0: pbox("facade", "LAMP_led", c + Vector((i * 0.4, -1.65, 0.05)), (0.22, 0.1, 0.05))

# ================================================================== ROOF
def truss(s):
    n = 9; ds = [RAF0 + (RAF1 - RAF0) * i / n for i in range(n + 1)]
    top = lambda d: roofY(d) - 0.25 - 0.02
    bot = lambda d: rafBot(d)
    for i in range(n):
        mem("roof", "steel", s, ds[i], top(ds[i]), ds[i + 1], top(ds[i + 1]), 0.12, 0.26)                         # top chord
        mem("roof", "steel", s, ds[i], bot(ds[i]), ds[i + 1], bot(ds[i + 1]), 0.12, 0.26)                         # bottom chord
        if i % 2 == 0: mem("roof", "steel_dk", s, ds[i], bot(ds[i]), ds[i + 1], top(ds[i + 1]), 0.07, 0.16)       # diagonal /
        else: mem("roof", "steel_dk", s, ds[i], top(ds[i]), ds[i + 1], bot(ds[i + 1]), 0.07, 0.16)                # diagonal \
        mem("roof", "steel_dk", s, ds[i], bot(ds[i]), ds[i], top(ds[i]), 0.07, 0.16)                              # vertical
def roof():
    g = "roof"
    sweep(g, "zinc", [(DM, roofY(DM) - 0.2), (DB, HB - 0.2), (DB, HB), (DM, roofY(DM))], closed=True, s0=sA, s1=sB)
    sweep(g, "sheet", [(DM, roofY(DM)), (DF, roofY(DF))], s0=sA, s1=sB, vstep=3.0)
    sweep(g, "panel_navy", [(DB, HB - 0.75), (DB + 0.35, HB - 0.75), (DB + 0.35, HB + 0.15), (DB, HB + 0.15)], closed=True, s0=sA, s1=sB)
    sweep(g, "panel_white", [(DF - 0.3, roofY(DF) - 0.6), (DF + 0.15, roofY(DF) - 0.6), (DF + 0.15, roofY(DF) + 0.12), (DF - 0.3, roofY(DF) + 0.12)], closed=True, s0=sA, s1=sB)
    sweep(g, "panel_blue", [(DF + 0.15, roofY(DF) - 0.72), (DF + 0.3, roofY(DF) - 0.72), (DF + 0.3, roofY(DF) - 0.6), (DF + 0.15, roofY(DF) - 0.6)], closed=True, s0=sA, s1=sB)
    sweep(g, "LAMP_led", [(DF - 0.32, roofY(DF) - 0.35), (DF - 0.3, roofY(DF) - 0.35), (DF - 0.3, roofY(DF) - 0.05), (DF - 0.32, roofY(DF) - 0.05)], closed=True, s0=sA, s1=sB)
    for i in range(1, 8):
        d = DB - SPAN * i / 8
        sweep(g, "steel", [(d - 0.08, roofY(d) - 0.25), (d + 0.08, roofY(d) - 0.25), (d + 0.08, roofY(d) - 0.03), (d - 0.08, roofY(d) - 0.03)], closed=True, s0=sA, s1=sB, step=6)
    sweep(g, "steel", [(4.05, rafBot(4.3) - 0.5), (4.55, rafBot(4.3) - 0.5), (4.55, rafBot(4.3) + 0.05), (4.05, rafBot(4.3) + 0.05)], closed=True, s0=sA, s1=sB, step=6)
    for i in range(int((sB - sA) / 1.6)):                                                                         # standing seams on the zinc deck
        mem(g, "steel", sA + (i + 0.5) * 1.6, DM, roofY(DM) + 0.03, DB, HB + 0.03, 0.05, 0.06)
    # under-roof catwalk + lamps
    dl = DF + 3.4
    sweep(g, "steel_dk", [(dl - 0.5, roofY(dl) - 1.35), (dl + 0.5, roofY(dl) - 1.35), (dl + 0.5, roofY(dl) - 1.28), (dl - 0.5, roofY(dl) - 1.28)], closed=True, s0=sA, s1=sB, step=6)
    for k, s in enumerate(roofS):
        truss(s)
        mem(g, "steel", s, 4.3, H1 - 0.7, 4.3, MT, 0.46, 0.46)                                                    # roof mast
        mem(g, "concrete", s, 0.75, H1 - 0.2, 0.75, uUnder(0.75) - 0.55, 0.5, 0.5)                                # column under the upper tier
        mem(g, "concrete", s, UD0 + 0.2, uUnder(UD0 + 0.2) - 0.3, UD1, uUnder(UD1) - 0.3, 0.6, 0.45)              # raker beam
        for f in (0.45, 0.88):
            d = DB - SPAN * f; x1, y1, z1 = at(s, 4.3, MT - 0.2); x2, y2, z2 = at(s, d, roofY(d) + 0.05)
            rod(g, "steel", (x1, y1, z1), (x2, y2, z2), 0.045, 6)                                                    # tension rods
        for off in (-bay * 0.25, bay * 0.25) if k < nb else ():
            mem(g, "steel_dk", s + off, dl - 0.18, roofY(dl) - 1.28, dl + 0.18, roofY(dl) - 1.28, 0.34, 0.5)        # lamp housings
            mem(g, "LAMP_roof", s + off, dl - 0.16, roofY(dl) - 1.31, dl + 0.16, roofY(dl) - 1.31, 0.1, 0.42)
        if k < nb:
            sm = s + bay / 2
            for j in range(4):                                                                                       # panel ribs
                ss = s + bay * (j + 0.5) / 4
                mem(g, "steel", ss, DM, roofY(DM) + 0.03, DF, roofY(DF) + 0.03, 0.04, 0.05)
        if k in (0, nb): mem(g, "panel_navy", s, UD0, (uUnder(UD0) + UY0 + 0.85) / 2, UD1, (uUnder(UD1) + UTOP + 1.2) / 2, 1.9, 0.3)   # flank wall beside the screen

# ================================================================== BOWL / TIERS
def bowl():
    g = "bowl"
    sweep(g, "concrete", [(-0.4, 0.12 + R * ROW_H), (d0, 0.12)], vstep=2.0)                                       # raked slab (closes the aisles)
    sweep(g, "concrete_dk", [(d0 - 0.4, 0), (d0, 0), (d0, 1.3), (d0 - 0.4, 1.3)], closed=True, vstep=0.65)         # pitch-side parapet
    sweep(g, "panel_white", [(d0 - 0.46, 1.3), (d0 + 0.04, 1.3), (d0 + 0.04, 1.4), (d0 - 0.46, 1.4)], closed=True, step=6)
    sweep(g, "LAMP_led", [(d0 + 0.045, 1.0), (d0 + 0.06, 1.0), (d0 + 0.06, 1.07), (d0 + 0.045, 1.07)], closed=True, step=6)
    # upper tier terrace, soffit, balcony front, balustrade, handrail
    st = [(UD1, UTOP)]
    for k in range(UR - 1, -1, -1):
        f = UD0 + k * ROW_D; st.append((f, UY0 + k * URH))
        if k: st.append((f, UY0 + (k - 1) * URH))
    sweep(g, "concrete", st, s0=sA, s1=sB, vstep=0.7)
    sweep(g, "concrete_dk", [(UD0, uUnder(UD0)), (UD1, uUnder(UD1))], s0=sA, s1=sB, vstep=2.0)
    sweep(g, "concrete", [(UD0 - 0.3, uUnder(UD0) - 0.15), (UD0, uUnder(UD0) - 0.15), (UD0, UY0 + 0.85), (UD0 - 0.3, UY0 + 0.85)], closed=True, s0=sA, s1=sB, vstep=0.7)
    sweep(g, "panel_blue", [(UD0 - 0.32, UY0 + 0.3), (UD0 - 0.3, UY0 + 0.3), (UD0 - 0.3, UY0 + 0.7), (UD0 - 0.32, UY0 + 0.7)], closed=True, s0=sA, s1=sB, step=6)
    sweep(g, "glass", [(UD0 - 0.15, UY0 + 0.85), (UD0 - 0.15, UY0 + 1.75)], s0=sA, s1=sB, vstep=0.9)
    sweep(g, "steel", [(UD0 - 0.2, UY0 + 1.75), (UD0 - 0.1, UY0 + 1.75), (UD0 - 0.1, UY0 + 1.82), (UD0 - 0.2, UY0 + 1.82)], closed=True, s0=sA, s1=sB, step=6)
    for i in range(int((sB - sA) / 2.4)):                                                                          # balustrade posts
        mem(g, "steel", sA + i * 2.4 + 1.2, UD0 - 0.15, UY0 + 0.85, UD0 - 0.15, UY0 + 1.78, 0.07, 0.07)
    # LED-screen flank seating blocks are left to the page

# ================================================================== PLAZA
def plaza():
    g = "plaza"
    sweep(g, "paving", [(4.7, 0.03), (8.0, 0.03)], step=3.0, vstep=2.5, uvk=0.5)
    sweep(g, "concrete_dk", [(8.0, 0.03), (8.25, 0.03), (8.25, 0.2), (8.0, 0.2)], closed=True, step=6)         # kerb
    # planters with trees, bollards, lamp posts, flag masts
    NT = 44
    for i in range(NT):
        s = (i + 0.5) * LEN / NT; x, y, z = at(s, 7.3, 0)
        if any(abs(((s - (pierS[k] + (bay if k < nb else 2 * GAP / ng) / 2)) + LEN / 2) % LEN - LEN / 2) < 4.2 for k in range(1, len(pierS) - 1, 3)): continue
        pbox(g, "concrete", (x, 0.35, z), (1.4, 0.5, 1.4), math.atan2(*P(s)[2:4][::-1]) if False else 0.0)
        rod(g, "bark", (x, 0.5, z), (x, 2.2, z), 0.1, 6)
        for j, (dy, rr_) in enumerate(((2.3, 1.1), (3.1, 0.85), (3.8, 0.5))):
            bm = BM(g, "foliage"); res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr_, calc_uvs=True)
            bmesh.ops.translate(bm, vec=(x, dy, z), verts=res["verts"])
    for i in range(NM // 2):
        s = (i + 0.25) * 2 * LEN / NM; x, y, z = at(s, 5.7, 0)
        if any(abs(((s - (pierS[k] + (bay if k < nb else 2 * GAP / ng) / 2)) + LEN / 2) % LEN - LEN / 2) < 3.4 for k in range(1, len(pierS) - 1, 3)): continue
        rod(g, "steel_dk", (x, 0.03, z), (x, 0.8, z), 0.09, 8); rod(g, "LAMP_window", (x, 0.55, z), (x, 0.6, z), 0.1, 8)
    NL = 36
    for i in range(NL):
        s = (i + 0.0) * LEN / NL; x, y, z = at(s, 7.75, 0)
        rod(g, "steel_dk", (x, 0.03, z), (x, 6.2, z), 0.07, 6); pbox(g, "steel_dk", (x, 6.25, z), (0.7, 0.12, 0.35)); pbox(g, "LAMP_roof", (x, 6.17, z), (0.55, 0.05, 0.25))
    for i in range(8):
        s = (i + 0.5) * LEN / 8 + 5.0; x, y, z = at(s, 6.6, 0)
        rod(g, "steel", (x, 0.03, z), (x, 11.0, z), 0.07, 8)
        nx_, nz_ = P(s)[2], P(s)[3]
        pbox(g, "panel_blue", (x + nx_ * 0.0, 10.2, z), (0.04, 1.2, 0.04))
        bm = BM(g, "panel_blue"); vs = [bm.verts.new(v) for v in ((x + 0.04, 10.9, z), (x + 0.04, 10.0, z), (x + 1.5, 10.45, z))]
        bm.faces.new(vs)

# ------------------------------------------------------------------ assemble, bake AO, export
facade(); roof(); bowl(); plaza()
print("built groups:", sorted({k[0] for k in G}), "meshes:", len(G))
rot = Matrix.Rotation(math.radians(90), 4, "X")
objs = {}
for (grp, mn), bm in G.items():
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]) if mn in ("foliage",) else None
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts[:])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4) if False else None
    me = bpy.data.meshes.new(f"{grp}_{mn}"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = mn in ("foliage",)
    me.materials.append(MAT(mn))
    me.color_attributes.new("AO", "BYTE_COLOR", "POINT")
    o = bpy.data.objects.new(f"{grp}_{mn}", me); bpy.context.collection.objects.link(o); objs[(grp, mn)] = o
    print(f"{grp:7s} {mn:12s} verts {len(me.vertices):6d} tris {sum(len(p.vertices) - 2 for p in me.polygons):6d}")

# helper ground (occluder only, not exported)
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -0.02)); ground = bpy.context.active_object; ground.name = "_ground"
scn = bpy.context.scene; scn.render.engine = "CYCLES"; scn.cycles.device = "CPU"; scn.cycles.samples = 6 if FAST else 24
scn.world = bpy.data.worlds.new("w"); scn.world.light_settings.distance = 6.0
bake_objs = [o for (g_, mn), o in objs.items() if not mn.startswith("LAMP") and mn not in ("sheet", "crest")]
for (g_, mn), o in objs.items():
    if mn == "sheet": o.hide_render = True
bpy.ops.object.select_all(action="DESELECT")
for o in bake_objs: o.select_set(True)
bpy.context.view_layer.objects.active = bake_objs[0]
import time; t = time.time()
bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
print("AO bake", round(time.time() - t), "s")
for (g_, mn), o in objs.items():
    ca = o.data.color_attributes["AO"]
    if (g_, mn) in [(k, m) for (k, m), oo in objs.items() if oo in bake_objs]:
        for c in ca.data:
            v = 0.36 + 0.64 * c.color[0] ** 0.85; c.color = (v, v, v, 1)
    else:
        for c in ca.data: c.color = (1, 1, 1, 1)
for o in objs.values(): o.hide_render = False
bpy.data.objects.remove(ground, do_unlink=True)

for grp in sorted({k[0] for k in objs}):
    bpy.ops.object.select_all(action="DESELECT")
    for (g_, mn), o in objs.items():
        if g_ == grp: o.select_set(True)
    path = os.path.join(OUT, f"shell_{grp}.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_materials="EXPORT", export_vertex_color="ACTIVE",
                              export_cameras=False, export_lights=False, export_apply=False, export_image_format="AUTO")
    print(grp, round(os.path.getsize(path) / 1024), "KB")
