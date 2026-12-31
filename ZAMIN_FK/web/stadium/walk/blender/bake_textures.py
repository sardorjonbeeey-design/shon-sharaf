import bpy, sys
out = sys.argv[-1]
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
    bpy.ops.mesh.primitive_plane_add(size=2); return bpy.context.active_object
def bake(name, size, build):
    ob = setup()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    o = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); L.new(em.outputs[0], o.inputs[0])
    tc = N.new('ShaderNodeTexCoord')
    build(N, L, tc.outputs['UV'], em.inputs['Color'])
    img = bpy.data.images.new(name, size, size); it = N.new('ShaderNodeTexImage'); it.image = img; N.active = it; it.select = True
    ob.data.materials.append(m)
    bpy.ops.object.bake(type='EMIT')
    img.filepath_raw = f"{out}/{name}.png"; img.file_format = 'PNG'; img.save()
def noise(N, uv, scale, detail=8, rough=0.6):
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    return n, uv
def ramp(N, L, src, stops):
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp
    e.elements[0].position, e.elements[0].color = stops[0]; e.elements[1].position, e.elements[1].color = stops[-1]
    for p, c in stops[1:-1]: el = e.elements.new(p); el.color = c
    L.new(src, r.inputs[0]); return r.outputs[0]
def mix(N, L, a, b, fac, mode='MULTIPLY'):
    m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = mode; m.inputs[0].default_value = fac
    L.new(a, m.inputs[6]); L.new(b, m.inputs[7]); return m.outputs[2]
def hx(h, a=1): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4)) + (a,)

def grass(N, L, uv, dst):
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 9; n1.inputs['Detail'].default_value = 10; L.new(uv, n1.inputs['Vector'])
    c1 = ramp(N, L, n1.outputs['Fac'], [(0.3, hx('#2f6b2a')), (0.55, hx('#3f8636')), (0.75, hx('#56a044'))])
    w = N.new('ShaderNodeTexVoronoi'); w.inputs['Scale'].default_value = 260; w.feature = 'F1'; L.new(uv, w.inputs['Vector'])
    c2 = ramp(N, L, w.outputs['Distance'], [(0.0, hx('#ffffff')), (0.55, hx('#cfd8c8')), (1.0, hx('#9aa894'))])
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 120; n2.inputs['Detail'].default_value = 4; L.new(uv, n2.inputs['Vector'])
    c3 = ramp(N, L, n2.outputs['Fac'], [(0.35, hx('#b8c4b0')), (0.65, hx('#ffffff'))])
    L.new(mix(N, L, mix(N, L, c1, c2, 1.0), c3, 1.0), dst)
def concrete(N, L, uv, dst):
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 5; n1.inputs['Detail'].default_value = 12; n1.inputs['Roughness'].default_value = 0.65; L.new(uv, n1.inputs['Vector'])
    c1 = ramp(N, L, n1.outputs['Fac'], [(0.3, hx('#d6d6d4')), (0.5, hx('#ecebe7')), (0.72, hx('#fbfaf6'))])
    v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 180; L.new(uv, v.inputs['Vector'])
    c2 = ramp(N, L, v.outputs['Distance'], [(0.0, hx('#9a9a98')), (0.08, hx('#ffffff')), (1.0, hx('#ffffff'))])
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.6; n2.inputs['Detail'].default_value = 3; L.new(uv, n2.inputs['Vector'])
    c3 = ramp(N, L, n2.outputs['Fac'], [(0.4, hx('#d9d6cf')), (0.6, hx('#ffffff'))])
    L.new(mix(N, L, mix(N, L, c1, c2, 1.0), c3, 1.0), dst)
def track(N, L, uv, dst):
    v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 420; v.feature = 'F1'; L.new(uv, v.inputs['Vector'])
    c1 = ramp(N, L, v.outputs['Color'], [(0.2, hx('#7a2e22')), (0.5, hx('#a2402c')), (0.8, hx('#b9533a'))])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 6; n.inputs['Detail'].default_value = 6; L.new(uv, n.inputs['Vector'])
    c2 = ramp(N, L, n.outputs['Fac'], [(0.35, hx('#c9c2bd')), (0.65, hx('#ffffff'))])
    L.new(mix(N, L, c1, c2, 1.0), dst)
for name, fn in [("grass", grass), ("concrete", concrete), ("track", track)]:
    bake(name, 1024, fn); print("baked", name)
