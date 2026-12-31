"""Trees, lamps, people and traffic that sit around every monument."""

import math

from kit import *

LEAF = ("#4E7A3A", "#5C8A42", "#3F6B35", "#6B9148")


def tree(m, x, y, h=6, kind="round", c=None):
    r = m.rng
    c = c or r.choice(LEAF)
    z = m.z0
    with m.at(x, y, z, r.uniform(0, TAU)):
        if kind == "palm":
            b = r.uniform(-0.5, 0.5)
            pts = [(b * (t / 6) ** 2 * h * 0.18, 0, h * t / 6) for t in range(7)]
            m.tube(pts, 0.17, "#8A6B4A", 6)
            tx = pts[-1][0]
            for i in range(9):
                a = TAU * i / 9 + r.uniform(-0.2, 0.2)
                d = (math.cos(a), math.sin(a))
                L = h * 0.36
                V = []
                F = []
                for k in range(6):
                    t = k / 5
                    w = 0.42 * math.sin(math.pi * min(1, t * 0.85 + 0.12))
                    q = (tx + d[0] * L * t, d[1] * L * t, h + L * (0.32 * t - 0.72 * t * t))
                    V += [
                        (q[0] - d[1] * w, q[1] + d[0] * w, q[2] - 0.12),
                        (q[0], q[1], q[2] + 0.1),
                        (q[0] + d[1] * w, q[1] - d[0] * w, q[2] - 0.12),
                    ]
                for k in range(5):
                    a0 = k * 3
                    F += [(a0, a0 + 3, a0 + 4, a0 + 1), (a0 + 1, a0 + 4, a0 + 5, a0 + 2)]
                m.add(V, F + [f[::-1] for f in F], c, True)
        elif kind == "cypress":
            m.cyl(0, 0, 0, h * 0.12, 0.14, "#6B5138", 6)
            m.lathe(
                [
                    (0.1 * h * 0.6, h * 0.08),
                    (0.16 * h, h * 0.22),
                    (0.15 * h, h * 0.5),
                    (0.09 * h, h * 0.78),
                    (0.005 * h, h),
                ],
                c,
                10,
            )
        else:
            m.cyl(0, 0, 0, h * 0.45, h * 0.035 + 0.05, "#6B5138", 6)
            for i in range(5):
                a = TAU * i / 5 + r.uniform(-0.4, 0.4)
                q = h * (0.17 if i else 0)
                rr = h * r.uniform(0.2, 0.27)
                cz = h * r.uniform(0.55, 0.7) if i else h * 0.78
                blob(m, math.cos(a) * q, math.sin(a) * q, cz, rr, c)


def blob(m, x, y, z, r, c, n=8, k=6):
    V = []
    F = []
    g = m.rng
    for j in range(k + 1):
        t = math.pi * j / k
        for i in range(n):
            a = TAU * i / n
            q = r * (1 + g.uniform(-0.12, 0.12))
            V.append(
                (x + q * math.sin(t) * math.cos(a), y + q * math.sin(t) * math.sin(a), z - q * 0.86 * math.cos(t))
            )
    for j in range(k):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    m.add(V, F, c, True)


def lamp(m, x, y, h=5.5, c="#2E3236", arms=1):
    with m.at(x, y, m.z0):
        m.lathe([(0.34, 0), (0.34, 0.25), (0.12, 0.5), (0.08, h * 0.96), (0.05, h)], c, 8)
        if arms == 1:
            m.lathe([(0.14, h), (0.32, h + 0.15), (0.36, h + 0.6), (0.1, h + 0.85)], "#FFE9B8", 8)
            m.lathe([(0.4, h + 0.84), (0.05, h + 1.1)], c, 8)
        else:
            for s in (-1, 1):
                m.bar((0, 0, h * 0.9), (s * 0.9, 0, h), 0.05, c)
                m.lathe([(0.1, h - 0.05), (0.27, h + 0.1), (0.27, h + 0.42), (0.05, h + 0.6)], "#FFE9B8", 8, s * 0.9)


SKIN = ("#7A5236", "#8E6242", "#6A4630")
CLOTH = ("#C8443B", "#E8A33B", "#3B6EA8", "#F1ECE2", "#7A3E8E", "#2F8F78", "#E86A8C", "#F2D25A", "#4B4F57")


def person(m, x, y, rz=None, saree=False):
    g = m.rng
    c = g.choice(CLOTH)
    d = g.choice(CLOTH)
    with m.at(x, y, m.z0, g.uniform(0, TAU) if rz is None else rz, 1.12):
        if saree or g.random() < 0.45:
            m.lathe([(0.30, 0), (0.24, 0.5), (0.17, 0.95), (0.2, 1.25), (0.1, 1.42)], c, 7)
        else:
            m.lathe(
                [(0.13, 0), (0.16, 0.75), (0.2, 0.85), (0.21, 1.3), (0.09, 1.42)],
                lambda f, c=lin(c), d=lin(d): c if f.calc_center_median().z > m.zs(0.8) else d,
                7,
            )
        m.lathe([(0.02, 1.4), (0.11, 1.47), (0.13, 1.6), (0.09, 1.72), (0.01, 1.76)], g.choice(SKIN), 6)


def rickshaw(m, x, y, rz=0, k=1.0):
    """a green and yellow auto"""
    Y, G, K = "#F4B91F", "#1F7A4B", "#1C1E22"
    with m.at(x, y, m.z0, rz, k):
        m.prism([(-1.35, 0.32), (0.95, 0.32), (1.35, 0.55), (1.38, 0.95), (1.02, 1.05), (-1.35, 1.0)], -0.68, 0.68, G)
        m.prism(
            [
                (-1.3, 1.0),
                (-1.32, 1.72),
                (-1.05, 1.95),
                (0.62, 1.98),
                (0.86, 1.86),
                (0.52, 1.84),
                (-0.98, 1.8),
                (-1.12, 1.65),
                (-1.1, 1.0),
            ],
            -0.7,
            0.7,
            Y,
        )
        m.prism([(0.62, 1.9), (0.86, 1.86), (1.12, 1.04), (0.98, 1.04)], -0.64, 0.64, "#9FC4CF")
        m.box(-1.05, -0.6, 1.0, -0.35, 0.6, 1.28, "#5A3A2A")
        for wx, wy in ((1.02, 0), (-0.9, 0.62), (-0.9, -0.62)):
            with m.at(wx, wy, 0.3):
                V = []
                F = []
                n = 12
                [
                    V.append((0.3 * math.cos(TAU * i / n), s * 0.09, 0.3 * math.sin(TAU * i / n)))
                    for s in (-1, 1)
                    for i in range(n)
                ]
                [F.append((i, (i + 1) % n, (i + 1) % n + n, i + n)) for i in range(n)]
                F += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
                m.add(V, F, K)
        m.lathe([(0.02, 0), (0.13, 0.02), (0.13, 0.1), (0.02, 0.12)], "#FFF3C4", 8, 1.3, 0, 0.86)


def taxi(m, x, y, rz=0, c="#F2B51D"):
    with m.at(x, y, m.z0, rz):
        m.prism(
            [
                (-2.1, 0.35),
                (2.1, 0.35),
                (2.15, 0.75),
                (1.95, 0.95),
                (1.0, 1.02),
                (0.62, 1.5),
                (0.3, 1.6),
                (-1.0, 1.6),
                (-1.42, 1.45),
                (-1.7, 1.0),
                (-2.1, 0.95),
            ],
            -0.82,
            0.82,
            c,
        )
        m.prism(
            [(0.9, 1.02), (0.58, 1.45), (0.28, 1.52), (-0.95, 1.52), (-1.32, 1.4), (-1.55, 1.03)],
            -0.835,
            0.835,
            "#39454C",
        )
        for wx in (1.3, -1.3):
            for wy in (0.74, -0.74):
                with m.at(wx, wy, 0.34):
                    V = []
                    F = []
                    n = 10
                    [
                        V.append((0.34 * math.cos(TAU * i / n), s * 0.1, 0.34 * math.sin(TAU * i / n)))
                        for s in (-1, 1)
                        for i in range(n)
                    ]
                    [F.append((i, (i + 1) % n, (i + 1) % n + n, i + n)) for i in range(n)]
                    F += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
                    m.add(V, F, "#1C1E22")


def boat(m, x, y, rz=0, c="#7B4A2C", L=6, shade=None):
    with m.at(x, y, m.zw, rz):
        V = []
        F = []
        n = 9
        for i in range(n):
            t = i / (n - 1) * 2 - 1
            w = 1.05 * (1 - abs(t) ** 2.4) + 0.02
            z = 0.75 + 0.7 * abs(t) ** 3
            V += [
                (t * L / 2, -w, z),
                (t * L / 2 * 0.86, -w * 0.55, -0.15),
                (t * L / 2 * 0.86, w * 0.55, -0.15),
                (t * L / 2, w, z),
            ]
        for i in range(n - 1):
            a = i * 4
            F += [(a, a + 1, a + 5, a + 4), (a + 1, a + 2, a + 6, a + 5), (a + 2, a + 3, a + 7, a + 6)]
        m.add(V, [f[::-1] for f in F] + F, c)
        [m.box(q * L - 0.14, -0.8, 0.42, q * L + 0.14, 0.8, 0.52, "#C49A63") for q in (-0.2, 0, 0.2)]
        if shade:
            [
                m.bar((q * L * 0.24, w, 0.5), (q * L * 0.24, w, 2.1), 0.05, "#5A4634")
                for q in (-1, 1)
                for w in (-0.7, 0.7)
            ]
            m.prism(
                [(-L * 0.3, 2.05), (L * 0.3, 2.05), (L * 0.27, 2.25), (0, 2.45), (-L * 0.27, 2.25)],
                -0.95,
                0.95,
                shade,
            )


def umbrella(m, x, y, c="#E8772E", r=1.5, h=2.4):
    with m.at(x, y, m.z0):
        m.cyl(0, 0, 0, h, 0.05, "#6B5138", 6)
        m.lathe([(r, h - 0.28), (r * 0.62, h + 0.12), (0.05, h + 0.38)], c, 10, smooth=False)


def ground(m, R, z=0, c="#CDBE9F", t=2.2, edge="#8E7A5C"):
    m.lathe([(R * 0.97, z - t), (R, z - t * 0.5), (R, z - 0.12), (R - 0.2, z)], edge, 72, cap=False)
    m.lathe([(R - 0.2, z), (0.01, z + 0.001)], c, 72, cap=False)


def patch(m, P, z, c):
    m.add(
        [(x, y, z) for x, y in P],
        (
            [tuple(range(len(P)))]
            if sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) > 0
            else [tuple(range(len(P)))[::-1]]
        ),
        c,
    )


def disc_patch(R, x0, x1, y0, y1, n=72):
    """a rectangle clipped to the round ground"""
    P = [(R * math.cos(TAU * i / n), R * math.sin(TAU * i / n)) for i in range(n)]
    for ax, lim, sg in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        Q = []
        ins = lambda p: (p[ax] - lim) * sg >= 0
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            if ins(a):
                Q.append(a)
            if ins(a) != ins(b):
                t = (lim - a[ax]) / (b[ax] - a[ax])
                Q.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        P = Q
    return P
