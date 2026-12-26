"""Outlines, solids and small hardware for the see-through machines.
Everything is in photo pixels (one toy = one 512 x 512 cell), y down, z up out of the table."""
import re, math, numpy as np, shapely, shapely.affinity as aff
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union
from svgpathtools import parse_path, Line
from skimage.measure import marching_cubes

VOX = 0.7

# ---------- outlines ----------
def path_poly(d, tol=0.004, evenodd=True):
    """SVG path -> shapely polygon, curves flattened finely."""
    rings = []
    for sub in parse_path(d).continuous_subpaths():
        pts = []
        for s in sub:
            n = 1 if isinstance(s, Line) else max(4, int(math.ceil(s.length(error=1e-3) / (tol * 12))) )
            n = min(n, 90)
            for i in range(n): pts.append(s.point(i / n))
        pts.append(sub[-1].end)
        p = [(z.real, z.imag) for z in pts]
        if len(p) > 3: rings.append(Polygon(p).buffer(0))
    out = Polygon()
    if evenodd:
        for r in rings: out = out.symmetric_difference(r)
    else: out = unary_union(rings)
    return out.buffer(0)

def svg_paths(file):
    s = open(file).read()
    return re.findall(r'<path[^>]*?\sd="([^"]+)"', s)

def fit(poly, w=None, h=None, c=(256, 256), ref=None):
    """Scale to a width or height and centre on c. ref: polygon whose box is used."""
    x0, y0, x1, y1 = (ref or poly).bounds
    k = w / (x1 - x0) if w else h / (y1 - y0)
    m = [k, 0, 0, k, c[0] - k * (x0 + x1) / 2, c[1] - k * (y0 + y1) / 2]
    return aff.affine_transform(poly, m)

def soften(p, out=2.0, inn=2.0):
    """Round convex corners by `out`, concave ones by `inn`; the shape itself stays put."""
    p = p.buffer(-out, 48).buffer(out, 48) if out else p
    return p.buffer(inn, 48).buffer(-inn, 48) if inn else p

def inset(p, d, r=0): 
    q = p.buffer(-d - r, 48)
    return q.buffer(r, 48) if r else q

def disc(x, y, r): return Point(x, y).buffer(r, 96)
def bar(a, b, r): return LineString([a, b]).buffer(r, 48)
def ring(x, y, r1, r0): return disc(x, y, r1).difference(disc(x, y, r0))

def gear(x, y, r, teeth, depth, hole=0, phase=0, duty=.5):
    pts = []
    for i in range(teeth):
        a = 2 * math.pi * (i + phase) / teeth; s = 2 * math.pi / teeth
        for rr, t in ((r - depth, -.5), (r - depth, -duty * .62), (r, -duty * .38), (r, duty * .38), (r - depth, duty * .62)):
            pts.append((x + rr * math.cos(a + t * s), y + rr * math.sin(a + t * s)))
    g = soften(Polygon(pts), 1.2, 1.2)
    return g.difference(disc(x, y, hole)) if hole else g

def cog(r, teeth, m=None, c=(0, 0), phase=0):
    """A real moulded gear: teeth that lean in, round over at the tip and sit in a round valley. m is the size of a tooth; two gears with the same m mesh."""
    m = m or 2 * r / teeth; ra, rf = r + m * .78, r - m * .86; pts = []; s = 2 * math.pi / teeth
    for i in range(teeth):
        a = (i + phase) * s
        for rr, t in ((rf, -.35), (r, -.25), (ra, -.165), (ra, .165), (r, .25), (rf, .35)): pts.append((c[0] + rr * math.cos(a + t * s), c[1] + rr * math.sin(a + t * s)))
    return soften(Polygon(pts), m * .26, m * .30)

# ---------- signed distance ----------
class Grid:
    def __init__(s, bounds, zmax, vox=VOX, pad=3, zmin=-2):
        x0, y0, x1, y1 = bounds
        s.v = vox
        s.x = np.arange(x0 - pad, x1 + pad + vox, vox, dtype=np.float32)
        s.y = np.arange(y0 - pad, y1 + pad + vox, vox, dtype=np.float32)
        s.z = np.arange(zmin, zmax + pad, vox, dtype=np.float32)
        s.Z = s.z[:, None, None]
        s.X, s.Y = np.meshgrid(s.x, s.y)
        s.pts = shapely.points(s.X.ravel(), s.Y.ravel())
    def d2(s, poly):
        """exact distance to the outline, negative inside"""
        if poly.is_empty: return np.full(s.X.shape, 1e3, np.float32)
        shapely.prepare(poly); b = poly.boundary; shapely.prepare(b)
        d = shapely.distance(b, s.pts)
        ins = shapely.contains_xy(poly, s.X.ravel(), s.Y.ravel())
        return np.where(ins, -d, d).reshape(s.X.shape).astype(np.float32)

def smax(a, b, k):
    h = np.clip(k - np.abs(a - b), 0, None) / k
    return np.maximum(a, b) + h * h * k * .25
def smin(a, b, k): return -smax(-a, -b, k)

def slab(g, d, z0, z1, top=3.0, bottom=1.0):
    """Upright walls, rounded over at the top edge by `top` without shrinking the outline."""
    t = -d[None]
    u = np.maximum(top - t, 0); w = np.maximum(g.Z - (z1 - top), 0)
    f = np.maximum(np.sqrt(u * u + w * w) - top, np.maximum(d[None], g.Z - z1))
    if bottom:
        u = np.maximum(bottom - t, 0); w = np.maximum((z0 + bottom) - g.Z, 0)
        f = np.maximum(f, np.sqrt(u * u + w * w) - bottom)
    return np.maximum(f, z0 - g.Z)

def mesh(g, f):
    v, t, _, _ = marching_cubes(f, 0.0, spacing=(g.v,) * 3)
    # smooth normals straight from the field
    gz, gy, gx = np.gradient(f, g.v)
    from scipy.ndimage import map_coordinates
    c = (v / g.v).T
    n = np.stack([map_coordinates(a, c, order=1) for a in (gx, gy, gz)], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    P = np.stack([v[:, 2] + g.x[0], v[:, 1] + g.y[0], v[:, 0] + g.z[0]], 1)
    return P.astype(np.float32), n.astype(np.float32), t.astype(np.int32)

# ---------- the shell ----------
def shell(outline, wall=17, H=36, floor=7, ledge=5, ledge_h=17, ribs=(), bosses=(), cuts=(), pr=4, round_=None, solid=(), raise_=(), lip=3.5, lip_h=13):
    """A tray of clear plastic: rounded wall, a step inside it, a thin floor with moulded ribs.
    solid: extra polygons kept full height; cuts: holes right through; raise_: [(poly, z)] pads on the floor"""
    g = Grid(outline.bounds, H)
    d = g.d2(outline)
    f = slab(g, d + lip, 0, H, top=round_ or wall * .36, bottom=0)
    if lip: f = smin(f, slab(g, d, 0, lip_h, top=2.6, bottom=2), 2.5)
    p1 = inset(outline, wall, pr)
    p2 = inset(outline, wall + ledge, max(1, pr - 1))
    for s in solid: p1 = p1.difference(s.buffer(ledge)); p2 = p2.difference(s.buffer(ledge * 1.6))
    p1, p2 = p1.buffer(-.01), p2.buffer(-.01)
    if not p1.is_empty: f = smax(f, -np.maximum(g.d2(p1)[None], ledge_h - g.Z), 6)
    if not p2.is_empty: f = smax(f, -np.maximum(g.d2(p2)[None], floor - g.Z), 4)
    inner = inset(outline, wall * .6)
    for a, b, r, h in ribs: f = smin(f, np.maximum(slab(g, g.d2(bar(a, b, r)), 1, h, top=r * .8, bottom=0), g.d2(inner)[None]), 3)
    for x, y, r, h in bosses: f = smin(f, slab(g, g.d2(disc(x, y, r)), 1, h, top=2.2, bottom=0), 4)
    for q, h in raise_: f = smin(f, slab(g, g.d2(q), 1, h, top=1.6, bottom=0), 3)
    for c in cuts: f = smax(f, -g.d2(c)[None], 3)
    return mesh(g, f)

def tray(outline, k=1.0, H=44, floor=7, ribs=(), bosses=(), vox=None):
    """The case of the original cursors: a fat round ridge, a softer one inside it, a thin floor that is never quite flat. k scales the wall, 21 units wide at 1.
    ribs: bars across the floor, (a, b, half width, height). bosses: a collar round every screw. Its look comes from dress.py; this makes its shadow and everything seen through it"""
    from scipy.ndimage import gaussian_filter
    g = Grid(outline.bounds, H, vox=vox or .7); d = g.d2(outline); X, Y = g.X, g.Y
    band = lambda c, w, z, r: slab(g, np.abs(d + c * k) - w * k, 0, z, top=r * k, bottom=0)
    wavy = 1.1 * (np.sin(X / 47 + 1.3 * np.sin(Y / 61)) + np.sin(Y / 39 + 1.7 * np.sin(X / 53)))   # what cooling does to a moulded floor
    f = np.maximum(np.maximum(d[None], g.Z - (floor + wavy)[None]), -g.Z); inner = d + 12 * k
    for a, b, r, h in ribs: f = smin(f, np.maximum(slab(g, g.d2(bar(a, b, r)), 1, h, top=r * .9, bottom=0), inner[None]), 3)
    for x, y, r, h in bosses: f = smin(f, slab(g, g.d2(disc(x, y, r)), 1, h, top=2.4, bottom=0), 2.5)
    f = smin(f, band(7.6, 7.6, H, 7.2), 2); f = smin(f, band(17.0, 4.6, H * .55, 4.4), 4)
    return mesh(g, gaussian_filter(np.maximum(f, d[None]), .55 / g.v, mode='nearest'))

def plate(poly, z0, z1, top=3.0, dish=(), vox=.5):
    """A solid part. dish: [(polygon, depth, rounding)] pressed into its top."""
    g = Grid(poly.bounds, z1, vox=vox, zmin=z0 - 2)
    f = slab(g, g.d2(poly), z0, z1, top=top, bottom=.8)
    for q, dep, k in dish: f = smax(f, -np.maximum(g.d2(q)[None], (z1 - dep) - g.Z), k)
    return mesh(g, f)

# ---------- hardware ----------
def screw(x, y, z, r=9.5, turn=.4):
    g = Grid((-r, -r, r, r), 7, vox=.22, pad=1.5, zmin=-1.5)
    R = np.hypot(g.X, g.Y)
    k = r * 2.5
    dome = np.sqrt(R[None] ** 2 + (g.Z - (4.6 - k)) ** 2) - k
    f = smax(smax(dome, (R - r)[None], 1.6), -g.Z, .8)
    c, s = math.cos(turn), math.sin(turn); u, w = g.X * c + g.Y * s, -g.X * s + g.Y * c
    a, b = r * .56, r * .165
    q = lambda p, o: np.maximum(np.abs(p) - a, np.abs(o) - b)
    cross = smin(q(u, w), q(w, u), 1.6)
    f = smax(f, -cross[None], .7)
    v, n, t = mesh(g, f)
    return v + np.float32([x, y, z]), n, t

def tube(pts, r, sides=16, cap=True):
    """A round wire along points."""
    p = np.asarray(pts, float); n = len(p)
    tan = np.gradient(p, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    up = np.array([0, 0, 1.]) if abs(tan[0][2]) < .9 else np.array([1., 0, 0])
    N = np.zeros_like(p); a = np.cross(tan[0], up); a /= np.linalg.norm(a); N[0] = a
    for i in range(1, n):
        a = N[i - 1] - tan[i] * np.dot(N[i - 1], tan[i]); N[i] = a / np.linalg.norm(a)
    B = np.cross(tan, N); th = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rr = np.broadcast_to(np.asarray(r, float), (n,))
    nor = (N[:, None] * np.cos(th)[None, :, None] + B[:, None] * np.sin(th)[None, :, None])
    V = (p[:, None] + nor * rr[:, None, None]).reshape(-1, 3); nor = nor.reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(sides), indexing='ij'); k = (j + 1) % sides
    a, b, c, d = i * sides + j, i * sides + k, (i + 1) * sides + k, (i + 1) * sides + j
    T = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
    if cap:
        for e, sg in ((0, -1), (n - 1, 1)):
            m = len(V); V = np.vstack([V, V[e * sides:(e + 1) * sides], p[e]]); nn = np.tile(tan[e] * sg, (sides + 1, 1)); nor = np.vstack([nor, nn])
            q = np.arange(sides); T = np.vstack([T, np.stack([np.full(sides, m + sides), m + (q if sg > 0 else (q + 1) % sides), m + ((q + 1) % sides if sg > 0 else q)], -1)])
    return V.astype(np.float32), nor.astype(np.float32), T.astype(np.int32)

def lathe(a, b, prof, z, sides=64):
    """Turned part along a->b at height z. prof: [(t 0..1, radius)], crisp steps welcome."""
    a, b = np.array([*a, z], float), np.array([*b, z], float)
    pts = []; rr = []
    for i, (t, r) in enumerate(prof):
        pts.append(a + (b - a) * t); rr.append(r)
    P = np.array(pts); L = np.linalg.norm(b - a); d = (b - a) / L
    u = np.cross(d, [0, 0, 1.]); w = np.cross(d, u); th = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ringv = u[None] * np.cos(th)[:, None] + w[None] * np.sin(th)[:, None]
    V, N, T = [], [], []
    def band(p0, r0, p1, r1):
        m = sum(len(x) for x in V); s = np.dot(p1 - p0, d); k = r0 - r1; l = math.hypot(s, k) or 1
        nn = ringv * (s / l) + d * (k / l)
        V.append(p0 + ringv * r0); V.append(p1 + ringv * r1); N.append(nn); N.append(nn)
        q = np.arange(sides); q2 = (q + 1) % sides
        T.append(np.stack([m + q, m + q2, m + sides + q2], -1)); T.append(np.stack([m + q, m + sides + q2, m + sides + q], -1))
    band(P[0], 0, P[0], rr[0])
    for i in range(len(P) - 1): band(P[i], rr[i], P[i + 1], rr[i + 1])
    band(P[-1], rr[-1], P[-1], 0)
    return np.vstack(V).astype(np.float32), np.vstack(N).astype(np.float32), np.vstack(T).astype(np.int32)

def rod(a, b, r, z, bev=.8):
    L = math.dist(a, b); e = min(.45, bev / L)
    return lathe(a, b, [(0, r - bev), (e, r), (1 - e, r), (1, r - bev)], z)

def spring(a, b, R, wire, turns, z, tail=0.0):
    """Coil from a to b with ground ends; tail: straight wire at both ends (px)."""
    a, b = np.array([*a, z], float), np.array([*b, z], float); L = np.linalg.norm(b - a); d = (b - a) / L
    u = np.cross(d, [0, 0, 1.]); w = np.cross(d, u); n = int(turns * 40)
    t = np.linspace(0, 1, n); e = .75 / turns
    prog = np.where(t < e, t * .35, np.where(t > 1 - e, 1 - (1 - t) * .35, 0)); mid = (t >= e) & (t <= 1 - e)
    prog = np.where(mid, e * .35 + (t - e) / (1 - 2 * e) * (1 - .7 * e), prog)
    s = tail + wire + prog * (L - 2 * tail - 2 * wire); ph = t * turns * 2 * np.pi
    P = a + d * s[:, None] + (u * np.cos(ph)[:, None] + w * np.sin(ph)[:, None]) * R
    if tail:
        def lead(p, q): 
            k = np.linspace(0, 1, 10)[:, None]; return p + (q - p) * k
        P = np.vstack([lead(a, P[0])[:-1], P, lead(P[-1], b)[1:]])
    return tube(P, wire)

def ball(x, y, z, r, n=48):
    th = np.linspace(0, np.pi, n); ph = np.linspace(0, 2 * np.pi, n * 2, endpoint=False)
    N = np.stack([np.outer(np.sin(th), np.cos(ph)), np.outer(np.sin(th), np.sin(ph)), np.outer(np.cos(th), np.ones_like(ph))], -1)
    V = N.reshape(-1, 3) * r + [x, y, z]; m = n * 2
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij'); k = (j + 1) % m
    a, b, c, d = i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j
    return V.astype(np.float32), N.reshape(-1, 3).astype(np.float32), np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]).astype(np.int32)
