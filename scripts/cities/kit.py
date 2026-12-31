"""Small building blocks for the city miniatures. Every part carries its paint as a vertex colour."""

import math
import random

import bpy  # first: it brings bmesh and mathutils with it
import bmesh  # noqa: I001
from mathutils import Matrix, Vector

TAU = math.tau


def lin(h):
    if not isinstance(h, str):
        return tuple(h) + (1,) if len(h) == 3 else h
    c = [int(h[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


class Model:
    """collects geometry in metres; +Y is the front, Z is up"""

    def __init__(s):
        s.bm = bmesh.new()
        s.col = s.bm.loops.layers.float_color.new("paint")
        s.M = [Matrix.Identity(4)]
        s.rng = random.Random(5)

    # ---- placing
    def at(s, x=0, y=0, z=0, rz=0, k=1, flipx=False):
        m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Scale(k, 4)
        if flipx:
            m = m @ Matrix.Scale(-1, 4, (1, 0, 0))
        s.M.append(s.M[-1] @ m)
        return s

    def __enter__(s):
        return s

    def __exit__(s, *a):
        s.M.pop()

    def add(s, V, F, c, smooth=False, jit=0):
        m = s.M[-1]
        vs = [s.bm.verts.new(m @ Vector(v)) for v in V]
        c = lin(c) if not callable(c) else c
        flip = m.determinant() < 0
        for f in F:
            try:
                q = s.bm.faces.new([vs[i] for i in (reversed(f) if flip else f)])
            except ValueError:
                continue
            q.smooth = smooth
            cc = c(q) if callable(c) else c
            if jit:
                k = 1 + s.rng.uniform(-jit, jit)
                cc = (cc[0] * k, cc[1] * k, cc[2] * k, 1)
            for l in q.loops:
                l[s.col] = cc
        return vs

    # ---- solids
    def box(s, x0, y0, z0, x1, y1, z1, c, top=None, bev=0, jit=0):
        """top: shrink the upper face by this much on every side"""
        t = top or 0
        a = [
            (x0, y0, z0),
            (x1, y0, z0),
            (x1, y1, z0),
            (x0, y1, z0),
            (x0 + t, y0 + t, z1),
            (x1 - t, y0 + t, z1),
            (x1 - t, y1 - t, z1),
            (x0 + t, y1 - t, z1),
        ]
        s.add(a, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c, jit=jit)

    def slab(s, cx, cy, w, d, z0, z1, c, top=0, jit=0):
        s.box(cx - w / 2, cy - d / 2, z0, cx + w / 2, cy + d / 2, z1, c, top, jit=jit)

    def lathe(s, pts, c, n=24, x=0, y=0, z=0, a0=0, a1=TAU, rot=0, smooth=True, sx=1, sy=1, cap=True):
        """pts: (radius, height) from bottom to top"""
        full = abs(a1 - a0 - TAU) < 1e-6
        k = n if full else n + 1
        V = []
        F = []
        for r, h in pts:
            for i in range(k):
                a = rot + a0 + (a1 - a0) * i / n
                V.append((x + r * math.cos(a) * sx, y + r * math.sin(a) * sy, z + h))
        for j in range(len(pts) - 1):
            for i in range(n):
                b = (i + 1) % k
                F.append((j * k + i, j * k + b, (j + 1) * k + b, (j + 1) * k + i))
        if cap and full:
            F.append(tuple(range(k))[::-1])
            F.append(tuple((len(pts) - 1) * k + i for i in range(k)))
        s.add(V, F, c, smooth)

    def cyl(s, x, y, z0, z1, r, c, n=16, r1=None, smooth=True):
        s.lathe([(r, z0), (r if r1 is None else r1, z1)], c, n, x, y, smooth=smooth)

    def dome(s, x, y, z, r, c, n=24, h=1.0, onion=0, k=10, ribs=0):
        P = []
        for i in range(k + 1):
            a = i / k * math.pi / 2
            rr = math.cos(a)
            zz = math.sin(a)
            if onion:
                rr *= 1 + onion * math.sin(min(1, zz * 1.9) * math.pi) * 0.9
                zz = zz ** (0.92) + onion * 0.55 * zz**5
            P.append((max(rr * r, 0.001 * r), zz * r * h))
        s.lathe(P, c, n, x, y, z)

    def finial(s, x, y, z, k, c="#C9A24B"):
        s.lathe(
            [
                (0.16 * k, 0),
                (0.05 * k, 0.12 * k),
                (0.13 * k, 0.24 * k),
                (0.17 * k, 0.36 * k),
                (0.05 * k, 0.52 * k),
                (0.09 * k, 0.62 * k),
                (0.03 * k, 0.76 * k),
                (0.012 * k, 1.15 * k),
            ],
            c,
            8,
            x,
            y,
            z,
        )

    def prism(s, P, y0, y1, c, holes=(), side=None, smooth=False):
        """an outline in x-z, given a thickness in y; holes are outlines too (all same winding)"""
        from mathutils.geometry import tessellate_polygon

        loops = [P] + list(holes)
        flat = [p for l in loops for p in l]
        tri = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in l] for l in loops])
        n = len(flat)
        V = [(p[0], y1, p[1]) for p in flat] + [(p[0], y0, p[1]) for p in flat]
        F = []

        def up(t):
            a, b, d = [flat[i] for i in t]
            return (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])

        for t in tri:
            t = t if up(t) < 0 else t[::-1]
            F.append(tuple(t))
            F.append(tuple(i + n for i in t[::-1]))
        s.add(V, F, c)
        o = 0
        V2 = V
        for li, l in enumerate(loops):
            m = len(l)
            ar = sum(l[i][0] * l[(i + 1) % m][1] - l[(i + 1) % m][0] * l[i][1] for i in range(m))
            G = []
            for i in range(m):
                a, b = o + i, o + (i + 1) % m
                q = (a, b, b + n, a + n)
                ccw = ar > 0
                G.append(q if (ccw != (li > 0)) else q[::-1])
            s.add(V2, G, side or c, smooth)
            o += m

    def tube(s, pts, r, c, n=6):
        """a rod or cable through points"""
        P = [Vector(p) for p in pts]
        V = []
        F = []
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = t.cross(Vector((0, 0, 1)))
            u = u.normalized() if u.length > 1e-3 else Vector((1, 0, 0))
            w = t.cross(u)
            for k in range(n):
                a = TAU * k / n
                V.append(p + (u * math.cos(a) + w * math.sin(a)) * r)
        for i in range(len(P) - 1):
            for k in range(n):
                F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
        F += [tuple(range(n))[::-1], tuple((len(P) - 1) * n + k for k in range(n))]
        s.add(V, F, c, n > 5)

    def bar(s, a, b, w, c):
        s.tube([a, b], w, c, 4)

    def text(s, body, size, x, y, z, c, depth=0.2, font=None, align="CENTER"):
        cu = bpy.data.curves.new("t", "FONT")
        cu.body = body
        cu.size = size
        cu.extrude = depth / 2
        cu.align_x = align
        cu.resolution_u = 3
        if font:
            cu.font = bpy.data.fonts.load(font, check_existing=True)
        o = bpy.data.objects.new("t", cu)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        R = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, "X")
        R = R @ Matrix.Rotation(math.pi, 4, "Y") if False else R
        # letters face +Y (the front)
        s.add(
            [(x - v.co.x, y + v.co.z, z + v.co.y) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], c
        )


def arch(w, h, cx=0, z0=0, kind="round", n=14, rise=None):
    """outline of an arched opening, w wide and h tall at the crown"""
    r = w / 2
    P = [(cx - r, z0), (cx + r, z0)]
    if kind == "round":
        rz = rise or r
        sp = h - rz
        P += [(cx + r * math.cos(math.pi * i / n), z0 + sp + rz * math.sin(math.pi * i / n)) for i in range(n + 1)]
    else:  # pointed: two arcs meeting at the crown
        rz = rise or w * 0.62
        sp = h - rz
        k = n // 2
        for i in range(k + 1):
            a = i / k
            P.append((cx + r * (1 - a**1.75 * 1.0), z0 + sp + rz * (1 - (1 - a) ** 1.75) ** 0.98))
        for i in range(1, k + 1):
            a = 1 - i / k
            P.append((cx - r * (1 - a**1.75 * 1.0), z0 + sp + rz * (1 - (1 - a) ** 1.75) ** 0.98))
    Q = []
    [Q.append(p) for p in P if not Q or (abs(p[0] - Q[-1][0]) + abs(p[1] - Q[-1][1])) > 1e-4]
    return Q


rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def wall(x0, z0, x1, z1, openings=(), top=None):
    """outline of a wall whose arches reach the floor; openings are arch() outlines, left to right"""
    P = [(x0, z0)]
    for a in openings:
        P += [a[0]] + a[2:][::-1] + [a[1]]
    P += [(x1, z0), (x1, z1)] + (top or []) + [(x0, z1)]
    Q = []
    for p in P:
        if not Q or abs(p[0] - Q[-1][0]) + abs(p[1] - Q[-1][1]) > 1e-4:
            Q.append(p)
    return Q


GOLD = lin("#E8AE3C")[:3] + (0,)
BRASS = lin("#C9963A")[:3] + (0,)
STEEL = lin("#9AA3AB")[:3] + (0.35,)


def spire(m, x, y, z, r, h, c, n=16, ribs=0, bands=7, amalaka=True, gold=GOLD):
    """a curved north-Indian temple tower"""
    P = []
    for i in range(15):
        t = i / 14
        P.append((r * (1 - t**2.3 * 0.72), h * t))
    if ribs:
        V = []
        F = []
        k = ribs * 4
        for rr, hh in P:
            for i in range(k):
                a = TAU * i / k
                q = rr * (1 + (0.10 if i % 4 in (0, 1) else 0))
                V.append((x + q * math.cos(a), y + q * math.sin(a), z + hh))
        for j in range(len(P) - 1):
            for i in range(k):
                F.append((j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i))
        m.add(V, F, c)
    else:
        m.lathe(P, c, n, x, y, z)
    for i in range(1, bands):
        t = i / bands
        rr = r * (1 - t**2.3 * 0.72)
        m.lathe(
            [(rr * 1.01, h * t), (rr * 1.05, h * t + 0.02 * h), (rr * 0.99, h * t + 0.04 * h)],
            c,
            n if not ribs else ribs * 2,
            x,
            y,
            z,
        )
    if amalaka:
        rt = r * 0.30
        m.lathe(
            [(rt * 0.9, h), (rt * 1.45, h + 0.03 * h), (rt * 1.5, h + 0.055 * h), (rt * 0.8, h + 0.085 * h)],
            c,
            18,
            x,
            y,
            z,
        )
        m.finial(x, y, z + h * 1.08, r * 0.62, gold)


def kiosk(m, x, y, z, w, h, c, dome=None, n=8, fin=GOLD, post=None, dh=1.05):
    """a chhatri: a little domed pavilion on posts"""
    r = w / 2
    [
        m.cyl(
            x + r * 0.86 * math.cos(TAU * (i + 0.5) / n),
            y + r * 0.86 * math.sin(TAU * (i + 0.5) / n),
            z,
            z + h,
            w * 0.05,
            post or c,
            6,
        )
        for i in range(n)
    ]
    m.lathe([(r * 0.96, 0), (r * 0.96, h * 0.10)], c, n * 2, x, y, z)
    m.lathe([(r * 0.9, h * 0.9), (r * 1.28, h * 0.96), (r * 1.3, h * 1.02), (r * 0.9, h * 1.1)], c, n * 2, x, y, z)
    m.dome(x, y, z + h * 1.08, r * 0.86, dome or c, 16, dh, 0.12, 7)
    m.finial(x, y, z + h * 1.08 + r * 0.86 * dh * 1.12, w * 0.5, fin)


def merlons(m, a, b, z, c, w=0.8, h=1.0, t=0.6, gap=0.55):
    """battlements between two points"""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    n = max(1, int(L / (w + gap)))
    u = (b - a) / L
    rz = math.atan2(u.y, u.x)
    for i in range(n):
        p = a + u * ((i + 0.5) * L / n)
        with m.at(p.x, p.y, z, rz):
            m.prism([(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.62), (0, h), (-w / 2, h * 0.62)], -t / 2, t / 2, c)


def windows(m, x0, x1, z0, z1, nx, nz, y, c, frame=None, kind="rect", fill=0.55, depth=0.12):
    """rows of windows set on a wall that faces +Y at depth y"""
    dx = (x1 - x0) / nx
    dz = (z1 - z0) / nz
    w = dx * fill
    h = dz * (fill + 0.12)
    for i in range(nx):
        for j in range(nz):
            cx = x0 + (i + 0.5) * dx
            cz = z0 + (j + 0.5) * dz
            if frame:
                m.box(cx - w * 0.62, y, cz - h * 0.60, cx + w * 0.62, y + depth, cz + h * 0.64, frame)
            if kind == "rect":
                m.box(cx - w / 2, y, cz - h / 2, cx + w / 2, y + depth + (0.03 if frame else 0.02), cz + h / 2, c)
            else:
                m.prism(arch(w, h, cx, cz - h / 2, kind, 8), y, y + depth + 0.03, c)


def water(m, R, z, c="#3E7F86"):
    m.lathe([(R * 0.985, z - 1.2), (R - 0.1, z - 0.06), (R - 0.35, z)], c, 72, cap=False)
    m.lathe([(R - 0.35, z), (0.01, z + 0.001)], c, 72, cap=False)


def quay(m, R, yc, z0, z1, c, edge, side=1):
    """ground that stops at a straight waterfront: keeps y<yc (side=1)"""
    n = 64
    P = [(R * math.cos(TAU * i / n), R * math.sin(TAU * i / n)) for i in range(n)]
    Q = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        ia, ib = (a[1] * side < yc), (b[1] * side < yc)
        if ia:
            Q.append(a)
        if ia != ib:
            t = (yc * side - a[1]) / (b[1] - a[1])
            Q.append((a[0] + (b[0] - a[0]) * t, yc * side))
    k = len(Q)
    V = [(x, y, z0) for x, y in Q] + [(x, y, z1) for x, y in Q]
    m.add(V, [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], edge)
    m.add([(x, y, z1) for x, y in Q], [tuple(range(k))], c)
