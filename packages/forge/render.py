"""Blender side: blender -b --factory-startup -P render.py -- <toy folder> <samples> [passes]
Reads scene.json + meshes, writes linear 16 bit pictures (paper = 0.5)."""
import bpy, sys, json, os, math, time, numpy as np
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
RES = int(os.environ.get('RES', 1024)); SPP = int(A[1]); WANT = A[2].split(',') if len(A) > 2 else ['body', 'parts', 'shadow', 'mask']
D = os.environ.get('DARK') == '1'

def env(kind):
    H, W = 512, 1024
    v, u = np.meshgrid((np.arange(H) + .5) / H, (np.arange(W) + .5) / W, indexing='ij')
    el = (v - .5) * np.pi; az = (.5 - u) * 2 * np.pi
    d = np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], -1)
    s = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    def soft(dx, dy, dz, w, h, edge=.06, roll=0):
        c = np.array([dx, dy, dz], float); c /= np.linalg.norm(c)
        r = np.cross([0, 0, 1.], c); r /= np.linalg.norm(r); t = np.cross(c, r)
        r, t = r * math.cos(roll) + t * math.sin(roll), t * math.cos(roll) - r * math.sin(roll)
        f = d @ c; x = (d @ r) / np.maximum(f, 1e-3); y = (d @ t) / np.maximum(f, 1e-3)
        return (f > 0) * s(-w - edge, -w, x) * (1 - s(w, w + edge, x)) * s(-h - edge, -h, y) * (1 - s(h, h + edge, y))
    z = d[..., 2]
    if kind == 'lamp':                            # what lights the table
        L = .10 + .16 * s(.3, .95, z) + 12 * soft(-.75, .8, 1.25, .30, .24)
    else:                                         # what the metal mirrors, and what light bends through the plastic
        L = (.05 + .16 * s(.6, .97, z)) if kind == 'metal' else (.05 + .75 * s(.80, .99, z))
        L += 26 * soft(-.62, .72, 1.25, .34, .16, roll=.0)
        L += 9 * soft(-1.5, .25, .62, .07, .9)
        L += 6 * soft(.15, 1.5, .55, .9, .06)
        L += 7 * soft(1.0, -.8, .85, .22, .07)
        L += .5 * soft(1.4, .3, .4, .5, .3)
        if D: L *= 3.6 if kind == 'metal' else 2.0
    L *= s(-.05, .05, z)
    tint = np.stack([L * 1.0, L * .995, L * 1.0], -1)
    im = bpy.data.images.new('env' + kind, W, H, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(np.concatenate([tint, np.ones((H, W, 1))], -1).astype(np.float32).ravel()); im.update(); im.pack()
    return im

def node(t, k, **v):
    n = t.nodes.new(k)
    for a, b in v.items():
        if a in n.inputs: n.inputs[a].default_value = b
        else: setattr(n, a, b)
    return n

def principled(name, rgb, **v):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    for k, x in v.items(): b.inputs[k].default_value = x
    return m, t, b

def material(spec):
    k = spec['kind']; rgb = spec.get('rgb', [.8, .8, .8])
    if k == 'clear':
        m = bpy.data.materials.new('clear'); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
        o = node(t, 'ShaderNodeOutputMaterial'); g = node(t, 'ShaderNodeBsdfGlass', IOR=spec.get('ior', 1.52), Roughness=spec.get('rough', .012))
        tr = node(t, 'ShaderNodeBsdfTransparent'); mx = node(t, 'ShaderNodeMixShader'); lp = node(t, 'ShaderNodeLightPath')
        # shadow rays pass straight through and pick up the colour of the plastic
        lw = node(t, 'ShaderNodeLayerWeight', Blend=.35); cr = node(t, 'ShaderNodeMix', data_type='RGBA')
        cr.inputs[6].default_value = (.93, .93, .93, 1); cr.inputs[7].default_value = (.16, .16, .16, 1)
        t.links.new(lw.outputs['Facing'], cr.inputs[0]); t.links.new(cr.outputs[2], tr.inputs['Color'])
        t.links.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); t.links.new(g.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2])
        # a second, brighter mirror layer: the crisp white streaks along the moulded edges
        gl = node(t, 'ShaderNodeBsdfGlossy', Roughness=.03); fr = node(t, 'ShaderNodeFresnel', IOR=1.85); m2 = node(t, 'ShaderNodeMixShader'); ge = node(t, 'ShaderNodeNewGeometry'); ml = node(t, 'ShaderNodeMath', operation='MULTIPLY'); iv = node(t, 'ShaderNodeMath', operation='SUBTRACT'); iv.inputs[0].default_value = 1
        t.links.new(ge.outputs['Backfacing'], iv.inputs[1]); t.links.new(iv.outputs[0], ml.inputs[0]); t.links.new(fr.outputs[0], ml.inputs[1])
        t.links.new(ml.outputs[0], m2.inputs[0]); t.links.new(g.outputs[0], m2.inputs[1]); t.links.new(gl.outputs[0], m2.inputs[2]); t.links.new(m2.outputs[0], mx.inputs[1])
        t.links.new(mx.outputs[0], o.inputs['Surface'])
        # tint is the colour the floor of a case shows. Light meets four faces on its way there and back, so each face takes a quarter of it: thick or thin, the hue stays put
        if 'tint' in spec:
            q=[max(1e-3,float(c))**.25 for c in spec['tint']]; g.inputs['Color'].default_value=(*q,1); k2=[c**1.0 for c in q]
            cr.inputs[6].default_value=(*[.95*c for c in k2],1); cr.inputs[7].default_value=(*[.22*c for c in k2],1)
        # rgb is what is left of white light after 34 px of plastic
        a = -np.log(np.clip(rgb, 1e-4, .9999)) / .34; den = float(a.max()); col = 1 - a / den
        v = node(t, 'ShaderNodeVolumeAbsorption', Density=den); v.inputs['Color'].default_value = (*[float(c) for c in col], 1)
        t.links.new(v.outputs[0], o.inputs['Volume']); return m
    if k == 'glow':
        m = bpy.data.materials.new('glow'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = node(t, 'ShaderNodeEmission', Strength=spec.get('power', 1.0) * .42); e.inputs[0].default_value = (*rgb, 1)
        o = node(t, 'ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], o.inputs[0]); return m
    if k == 'white': return principled('white', rgb if 'rgb' in spec else (.86, .85, .84), **{'Roughness': .34, 'Subsurface Weight': .25, 'Subsurface Scale': .05, 'Specular IOR Level': .5})[0]
    if k == 'gloss': return principled('gloss', rgb, Roughness=spec.get('rough', .22), **{'Coat Weight': .4, 'Coat Roughness': .08})[0]
    if k == 'rubber': return principled('rubber', rgb, Roughness=.55)[0]
    if k == 'chrome': return principled('chrome', (.8, .8, .81), Metallic=.86, Roughness=.07)[0]
    if k == 'gold': return principled('gold', (1., .62, .085), Metallic=.55, Roughness=.21)[0]
    if k == 'steel':
        m, t, b = principled('steel', spec.get('rgb', (.66, .645, .62)), Metallic=.92, Roughness=spec.get('rough', .25)); return m
    if k == 'spun':  # turned face: rings of fine grooves round a centre
        m, t, b = principled('spun', (.68, .665, .64), Metallic=.92, Roughness=.3); cx, cy = spec['at']
        c = node(t, 'ShaderNodeTexCoord'); s = node(t, 'ShaderNodeVectorMath', operation='SUBTRACT'); s.inputs[1].default_value = (cx / 100, -cy / 100, 0)
        sp = node(t, 'ShaderNodeSeparateXYZ'); cb = node(t, 'ShaderNodeCombineXYZ'); L = node(t, 'ShaderNodeVectorMath', operation='LENGTH')
        t.links.new(c.outputs['Object'], s.inputs[0]); t.links.new(s.outputs[0], sp.inputs[0]); t.links.new(sp.outputs[0], cb.inputs[0]); t.links.new(sp.outputs[1], cb.inputs[1])
        t.links.new(cb.outputs[0], L.inputs[0]); w = node(t, 'ShaderNodeTexNoise', noise_dimensions='1D', Scale=95, Detail=3)
        t.links.new(L.outputs['Value'], w.inputs['W']); bp = node(t, 'ShaderNodeBump', Strength=.16, Distance=.01); t.links.new(w.outputs['Fac'], bp.inputs['Height'])
        t.links.new(bp.outputs[0], b.inputs['Normal'])
        # tangent around the centre: the bright bow-tie of a lathe-turned disc
        x = node(t, 'ShaderNodeVectorMath', operation='CROSS_PRODUCT'); x.inputs[1].default_value = (0, 0, 1); t.links.new(cb.outputs[0], x.inputs[0])
        nz = node(t, 'ShaderNodeVectorMath', operation='NORMALIZE'); t.links.new(x.outputs[0], nz.inputs[0]); t.links.new(nz.outputs[0], b.inputs['Tangent'])
        b.inputs['Anisotropic'].default_value = .85; return m
    raise SystemExit('no material ' + k)

def build(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    if os.environ.get('CPU', '1') != '1':
        p = bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type = 'METAL'; p.get_devices()
        for d in p.devices: d.use = d.type == 'METAL'
        sc.cycles.device = 'CPU' if os.environ.get('CPU') else 'GPU'; print('device', [d.name for d in p.devices if d.use], flush=True)
    c = sc.cycles; c.max_bounces = 24; c.transmission_bounces = 24; c.transparent_max_bounces = 24; c.glossy_bounces = 6; c.diffuse_bounces = 4
    c.caustics_reflective = c.caustics_refractive = True; c.blur_glossy = 0; c.sample_clamp_indirect = 30; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.adaptive_threshold = .01; c.filter_width = 1.3; c.volume_bounces = 0
    r = sc.render; r.resolution_x = r.resolution_y = RES; r.film_transparent = False
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'
    sc.view_settings.view_transform = 'Raw'; r.use_persistent_data = True; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('T', 4))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree
    lp = node(t, 'ShaderNodeLightPath'); last = None
    for kind, sock in (('lamp', None), ('metal', 'Is Glossy Ray'), ('mirror', 'Is Transmission Ray')):
        e = node(t, 'ShaderNodeTexEnvironment'); e.image = env(kind)
        if sock is None: last = e.outputs[0]; continue
        mx = node(t, 'ShaderNodeMix', data_type='RGBA'); t.links.new(lp.outputs[sock], mx.inputs[0]); t.links.new(last, mx.inputs[6]); t.links.new(e.outputs[0], mx.inputs[7]); last = mx.outputs[2]
    t.links.new(last, t.nodes['Background'].inputs[0])
    w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 1024
    S = json.load(open(folder + '/scene.json')); mats = {}; objs = []
    for i, o in enumerate(S['objects']):
        z = np.load(folder + '/' + o['mesh']); V, N, T = z['v'].astype(np.float64) / 100, z['n'], z['t']
        V = V * [1, -1, 1]; N = N * [1, -1, 1]; a, b, cc = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        # outward faces, whatever the maker did
        if np.einsum('ij,ij->i', np.cross(b - a, cc - a), N[T[:, 0]]).sum() < 0: T = T[:, ::-1]
        me = bpy.data.meshes.new(o['mesh']); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
        me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.ravel().astype(np.int32)); me.polygons.add(len(T))
        me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype=np.int32)); me.update(calc_edges=True)
        me.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); me.normals_split_custom_set_from_vertices(N.astype(np.float32))
        k = json.dumps(o['mat'], sort_keys=True); mats[k] = mats.get(k) or material(o['mat']); me.materials.append(mats[k])
        ob = bpy.data.objects.new(o['layer'] + str(i), me); ob['layer'] = o['layer']; ob['clear'] = 'tint' in o['mat'] or 'case' in o['mat']; sc.collection.objects.link(ob); objs.append(ob)
        if o['mat']['kind'] == 'clear': ob.location.z = .015
    bpy.ops.mesh.primitive_plane_add(size=60); pl = bpy.context.object; pl.name = 'paper'
    m = principled('paper', (.035, .033, .04) if D else (.88, .88, .885), Roughness=1, **{'Specular IOR Level': 0})[0]; pl.data.materials.append(m)
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
    W, H = S['cell']; cd.type = 'ORTHO'; cd.sensor_fit = 'HORIZONTAL'; cd.ortho_scale = W / 100; cam.location = (W / 200, -H / 200, 12); r.resolution_x = round(W * RES / 512); r.resolution_y = round(H * RES / 512); cd.clip_end = 40
    return sc, objs, pl

def shoot(sc, out, spp):
    sc.cycles.samples = spp; sc.render.filepath = out; t = time.time(); bpy.ops.render.render(write_still=True); print('SHOT', os.path.basename(out), round(time.time() - t, 1), 's', flush=True)

def border(sc, S, box):
    r = sc.render
    if not box: r.use_border = False; return
    x0, y0, x1, y1 = box; r.use_border = True; r.use_crop_to_border = False; W, H = S['cell']; r.border_min_x = max(0, x0 / W); r.border_max_x = min(1, x1 / W); r.border_min_y = max(0, 1 - y1 / H); r.border_max_y = min(1, 1 - y0 / H)

for folder in A[0].split(','):
    sc, objs, pl = build(folder); S = json.load(open(folder + '/scene.json')); bg = sc.world.node_tree.nodes['Background']
    bg.inputs[1].default_value = .13 if D else .5
    moving = lambda l: l.startswith('p:')
    names = [k for k in S['boxes']]; info = S; under = info.get('under', {}); solo = info.get('solo', []); quiet = info.get('quiet', []); rest = lambda l: not l.endswith('_')
    def show(f):
        for o in objs: o.hide_render = not (o['layer'] == 'glow' and D or o['layer'] != 'glow' and f(o['layer']))
    out = folder + '/' + ('d_' if D else 'l_')
    if 'all' in WANT: show(rest); shoot(sc, out + 'all.png', SPP)
    if 'body' in WANT: show(lambda l: not moving(l)); shoot(sc, out + 'body.png', SPP)
    if 'parts' in WANT:
        for n in names:
            show(lambda l: l == 'p:' + n or l in ('shell', 'fix') or l in under.get(n, [])); border(sc, S, S['boxes'][n]); shoot(sc, out + 'p_' + n + '.png', SPP)
        border(sc, S, None)
    if 'shadow' in WANT:
        W, H = S['cell']; cam = sc.camera; keep = (sc.render.resolution_x, sc.render.resolution_y)
        def room(x0, y0, x1, y1):   # the shadow falls outside the cell too: 64 units of room all round
            cam.data.ortho_scale = (x1 - x0) / 100; cam.location.x = (x0 + x1) / 200; cam.location.y = -(y0 + y1) / 200; sc.render.resolution_x = round((x1 - x0) / 2); sc.render.resolution_y = round((y1 - y0) / 2)
        for o in objs: o.visible_camera = False
        room(-64, -64, W + 64, H + 64); show(lambda l: rest(l) and l[2:] not in solo and l[2:] not in quiet); shoot(sc, out + 'shadow.png', max(64, SPP // 2))
        for n in solo: room(*S['cast'][n]); show(lambda l: l == 'p:' + n); shoot(sc, out + 'shadow_' + n + '.png', max(64, SPP // 2))
        for o in objs: o.visible_camera = True
        cam.data.ortho_scale = W / 100; cam.location.x = W / 200; cam.location.y = -H / 200; sc.render.resolution_x, sc.render.resolution_y = keep
    if 'mask' in WANT and not D:
        em = bpy.data.materials.new('em'); em.use_nodes = True; em.cycles.emission_sampling = 'NONE'; sc.cycles.use_light_tree = False; # or every triangle becomes a lamp and eats all the memory
        t = em.node_tree; t.nodes.clear(); a = node(t, 'ShaderNodeEmission'); b = node(t, 'ShaderNodeOutputMaterial'); t.links.new(a.outputs[0], b.inputs[0])
        sc.view_layers[0].material_override = em; pl.hide_render = True; sc.render.film_transparent = True; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
        show(lambda l: not moving(l)); shoot(sc, folder + '/m_body.png', 24)
        if any(o['layer'] == 'cap' for o in objs): show(lambda l: l == 'cap'); shoot(sc, folder + '/m_cap.png', 24)
        for L_, nm in [(None, 'body')] + [('p:' + n, 'p_' + n) for n in names]:   # what is solid, so the dressing of the plastic leaves it alone
            if not any((c['layer'] == L_) if L_ else not moving(c['layer']) for c in S.get('cases', [])): continue
            for o in objs: o.hide_render = o['clear'] or not (o['layer'] == L_ if L_ else not moving(o['layer']))
            shoot(sc, folder + '/s_' + nm + '.png', 16)
        for n in names: show(lambda l: l == 'p:' + n); border(sc, S, S['boxes'][n]); shoot(sc, folder + '/m_p_' + n + '.png', 24)
        border(sc, S, None)
