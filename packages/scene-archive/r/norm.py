"""Normal passes for the ad heads, a real-time moon (albedo + normals) and a butterfly wing."""
import sys, time, math, os
sys.path.insert(0, '../r')
from fl import *
import numpy as np, OpenEXR
from PIL import Image

def exr_normals(out, size, W):
    """render the scene once with a normal pass; returns (nx, ny, alpha) in view space"""
    s = bpy.context.scene; s.cycles.samples = 12; s.cycles.use_denoising = False; s.render.resolution_x = s.render.resolution_y = size
    s.view_layers[0].use_pass_normal = True
    f = s.render.image_settings
    try: f.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    f.file_format = 'OPEN_EXR_MULTILAYER'; s.render.filepath = out; bpy.ops.render.render(write_still=True)
    p = out if os.path.exists(out) else out + '.exr'
    ch = {n: c for q in OpenEXR.File(p, separate_channels=True).parts for n, c in q.channels.items()}
    g = lambda k: next(c.pixels for n, c in ch.items() if n.endswith(k)).astype(np.float32)
    x, y, z, a = g('Normal.X'), g('Normal.Y'), g('Normal.Z'), g('Combined.A')
    l = np.sqrt(x * x + y * y + z * z) + 1e-6
    return x / l, z / l, a
u8 = lambda v: (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)

def heads(names, size=416):
    src = open(S + 'heads.py').read(); ns = {}; exec(src[src.index('H={'):src.index('SZ=')], ns); H = ns['H']
    for k in names:
        ad, a, b, y, p, r = H[k]; reset(size, size, 12); cam((0, -20, 0), (0, 0, 0), ortho=3.9); sd = list(H).index(k) + 2; n = 12 + sd % 4
        adhead(frame((0, 0, 0), y, p, r), S + f'ads/{ad}.png', (a, b), seed=sd, n=n, L=1.12, W=.50 * 13 / n, hw=.70, hh=.68)
        nx, ny, al = exr_normals(S + f'out/n_{k}.exr', size, 0)
        m = np.asarray(Image.open(S + f'out/m_{k}.png').convert('RGBA').getchannel('A').resize((size, size), 1)) / 255
        nx = np.where(al > .02, nx, 0); ny = np.where(al > .02, ny, 0)
        Image.fromarray(np.dstack([u8(nx * .5 + .5), u8(ny * .5 + .5), u8(m)])).save(S + f'out/n_{k}.png'); print('T', k, flush=True)

def moon2(size=640):
    src = open(S + 'kit.py').read(); body = src[src.index('def moon():'):src.index('def chai():')]
    body = body.replace("render(S+'out/moon.png')", 'pass').replace("reset(900,900,64", f"reset({size},{size},24").replace('ortho=2.08', 'ortho=2.0')
    ns = dict(globals()); g = src[src.index('def light()'):src.index('def daisies()')]; exec(g + body, ns); ns['moon']()
    nx, ny, al = exr_normals(S + 'out/moon_n.exr', size, 0)
    m = bpy.data.materials['moon']; N = m.node_tree.nodes; L = m.node_tree.links; p = N['Principled BSDF']; e = N.new('ShaderNodeEmission'); L.new(p.inputs['Base Color'].links[0].from_socket, e.inputs[0]); L.new(e.outputs[0], N['Material Output'].inputs[0])
    s = bpy.context.scene; f = s.render.image_settings
    try: f.media_type = 'IMAGE'
    except Exception: pass
    f.file_format = 'PNG'; f.color_mode = 'RGBA'; s.view_settings.view_transform = 'Standard'; render(S + 'out/moon_a.png')
    Image.fromarray(np.dstack([u8(nx * .5 + .5), u8(ny * .5 + .5), u8(al)])).save(S + 'out/moon_n.png'); print('T moon', flush=True)

def wing():
    """one pair of right-hand wings of a blue morpho; the page mirrors and flaps them"""
    reset(420, 420, 64); sun((38, -30, 0), 3.2); sun((-50, 30, 0), 1.6, '#cfe0ff', 8); cam((0, -20, 0), (0, 0, 0), ortho=2.2)
    fore = [(0, .05), (.18, .42), (.5, .80), (.92, 1.0), (1.02, .92), (.98, .66), (.86, .36), (.62, .10), (.3, -.02)]
    hind = [(0, .02), (.34, .02), (.66, .0), (.82, -.22), (.80, -.52), (.62, -.78), (.42, -.86), (.24, -.66), (.1, -.3)]
    m = bpy.data.materials.new('wing'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = N['Principled BSDF']; p.inputs['Metallic'].default_value = .55; p.inputs['Roughness'].default_value = .32; p.inputs['Coat Weight'].default_value = .4
    at = N.new('ShaderNodeVertexColor'); at.layer_name = 'c'; L.new(at.outputs[0], p.inputs['Base Color'])
    def cr(P, n=9):
        o = []; k = len(P)
        for i in range(k):
            a, b, c, d = [P[(i + q) % k] for q in (-1, 0, 1, 2)]
            for j in range(n):
                t = j / n; o.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
        return o
    for idx, P in enumerate((hind, fore)):
        E = cr(P); c0 = (.02, 0); v = []; f = []; col = []; R = 26; n = len(E)
        for r in range(R + 1):
            t = r / R
            for i, (x, y) in enumerate(E):
                X, Y = c0[0] + (x - c0[0]) * t, c0[1] + (y - c0[1]) * t; vein = abs(math.sin(i / n * 6.283 * 4.5)) ** 14 * min(1, t * 3); z = .05 * math.sin(t * 3) + .012 * math.sin(i / n * 60) * t - idx * .02
                v.append((X - .52 + .0, -z - idx * .03, Y - .06)); e = max(0, (t - .80) / .2) ** 1.4; k = 1 - .7 * vein
                blue = (.02 + .10 * (1 - t), .20 + .32 * (1 - abs(t - .5)), .98); c = [q * k * (1 - e) + .012 * e for q in blue]
                if .88 < t < .95 and i % 9 < 3: c = [.75, .82, 1]
                col.append(c)
        for r in range(R):
            for i in range(n): a = r * n + i; b = r * n + (i + 1) % n; f.append((a, b, b + n, a + n))
        me = mesh(f'w{idx}', v, f); ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT')
        for i, c in enumerate(col): ca.data[i].color = (*c, 1)
        obj(f'w{idx}', me, m, Matrix())
    render(S + 'out/wing.png'); print('T wing', flush=True)

for a in sys.argv[1:]: eval(a)
