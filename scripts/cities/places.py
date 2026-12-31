"""The miniatures, built entirely from code. Every function returns the model and the radius of its
round piece of ground, in metres. +Y is the front, Z is up, and the paint lives on the vertices.

They are toys, not surveys: proportions follow the real buildings, small details are simplified.
"""

import math
import random
from pathlib import Path

from kit import *
from scenery import *

BOLD = str(Path(__file__).resolve().parent / "bricolage-700.ttf")


def new(z0=0, zw=-1):
    """An empty model. z0 is the height of the ground, zw the height of the water."""
    m = Model()
    m.z0 = z0
    m.zw = zw
    m.zs = lambda h: (m.M[-1] @ Vector((0, 0, h))).z
    return m


def delhi():
    """India Gate, with lawns, street lamps, ice cream carts and rickshaws."""
    m = new()
    R = 36
    S, S2, D, RED = "#D9C4A2", "#CBB28C", "#B0936C", "#A55A42"
    ground(m, R, c="#D3C3A2")
    for s in (-1, 1):
        patch(
            m,
            (
                [
                    (s * a, b)
                    for a, b in (
                        (17, -30),
                        (17, 31),
                        (6, 35),
                        (20, 29.5),
                        (29, 20.5),
                        (34.5, 8),
                        (34.5, -8),
                        (29, -20.5),
                        (20, -29.5),
                    )[1:]
                ]
                if False
                else [
                    (s * x, y)
                    for x, y in ((18.5, -29.5), (28, -20.5), (34.4, -7), (34.4, 7), (28, 20.5), (18.5, 29.5))
                ]
            ),
            0.05,
            "#6E9A4A",
        )
        patch(m, [(s * x, y) for x, y in ((9, 19), (16, 19), (16, 30.2), (9, 33))], 0.05, "#6E9A4A")
        patch(m, [(s * x, y) for x, y in ((9, -19), (16, -19), (16, -30.2), (9, -33))], 0.05, "#6E9A4A")
    m.slab(0, 0, 33, 19, 0, 0.7, RED)
    m.slab(0, 0, 30.5, 16.5, 0.7, 1.4, RED)
    m.slab(0, 0, 28.6, 14.8, 1.4, 2.2, S2)
    W, DP = 26, 12.6
    z = 2.2
    # body with the great arch
    m.prism(wall(-W / 2, z, W / 2, 29.5, [arch(9.4, 21.6, 0, z, n=22)]), -DP / 2, DP / 2, S, side=S2)
    for y in (-1, 1):
        yy = y * (DP / 2)
        for x in (-1, 1):
            m.box(
                min(x * 4.9, x * (W / 2 + 0.3)),
                min(yy - 0.35 * y, yy + 0.45 * y),
                17.3,
                max(x * 4.9, x * (W / 2 + 0.3)),
                max(yy - 0.35 * y, yy + 0.45 * y),
                18.4,
                S2,
            )
        # raised archivolt and carved panels
        a = arch(9.4, 21.6, 0, z, n=22)
        b = arch(11.2, 22.6, 0, z, n=22)
        with m.at(0, 0, 0, 0 if y > 0 else math.pi):
            m.prism([b[0]] + b[2:][::-1] + [b[1], a[1]] + a[2:] + [a[0]], DP / 2, DP / 2 + 0.3, S2)
            [
                m.prism(
                    rect(x - 2.4, 20, x + 2.4, 26.5), DP / 2, DP / 2 + 0.18, S2, [rect(x - 1.9, 20.5, x + 1.9, 26)]
                )
                for x in (-9.3, 9.3)
            ]
            m.slab(0, DP / 2 + 0.35, 1.5, 0.9, 22.2, 24.8, D)
    for s in (-1, 1):
        with m.at(0, 0, 0, s * math.pi / 2):
            m.prism(wall(-DP / 2, z, DP / 2, 29.5, [arch(4.6, 12.5, 0, z)]), W / 2, W / 2 + 0.35, S)
            m.prism(arch(4.6, 12.5, 0, z), W / 2 - 0.02, W / 2 + 0.03, "#8D6F4C")
            m.box(-DP / 2 - 0.1, W / 2 + 0.3, 17.3, DP / 2 + 0.1, W / 2 + 0.8, 18.4, S2)
    m.slab(0, 0, W + 1.6, DP + 1.6, 29.5, 30.1, S2)
    m.slab(0, 0, W + 3.4, DP + 3.4, 30.1, 31, S)
    m.slab(0, 0, W + 0.2, DP + 0.2, 31, 34.2, S)
    m.text("INDIA", 2.6, 0, DP / 2 + 0.22, 31.65, D, 0.3, BOLD)
    with m.at(0, 0, 0, math.pi):
        m.text("INDIA", 2.6, 0, DP / 2 + 0.22, 31.65, D, 0.3, BOLD)
    m.slab(0, 0, W + 2, DP + 2, 34.2, 34.9, S2)
    m.slab(0, 0, W - 2.5, DP - 1.6, 34.9, 37, S)
    m.slab(0, 0, W - 8, DP - 3.4, 37, 38.8, S)
    m.slab(0, 0, W - 13, DP - 4.4, 38.8, 40, S2)
    m.lathe([(4.4, 40), (4.7, 40.6), (4.2, 41.3), (2.6, 42), (0.1, 42.3)], S, 28)
    for x in (-23, 23):
        for y in (-17, -6, 6, 17):
            tree(m, x + m.rng.uniform(-1.5, 1.5), y + m.rng.uniform(-1.5, 1.5), m.rng.uniform(6.5, 8.5))
    for x, y in ((-29, 0), (29, 1), (-30, -10), (30, -11), (-29.5, 11), (29, 12)):
        tree(m, x, y, m.rng.uniform(5.5, 7.5))
    for x in (-8, 8):
        for y in (14, 22, 30, -14, -22, -30):
            lamp(m, x, y, 5.2)
    rickshaw(m, 3.4, 25.5, 2.5, 1.35)
    rickshaw(m, -4.6, 17.2, -0.55, 1.35)
    for i in range(20):
        a = m.rng.uniform(-7, 7)
        person(m, a, m.rng.choice((-1, 1, 1, 1)) * m.rng.uniform(11.5, 31))
    umbrella(m, -12.4, 16.4, "#E8772E")
    umbrella(m, 13, 15.6, "#D6455A")
    m.slab(-12.4, 16.4, 1.6, 1.1, 0, 1.1, "#3B6EA8")
    m.slab(13, 15.6, 1.6, 1.1, 0, 1.1, "#F1ECE2")
    return m, R


PLACES = dict(delhi=delhi)


def scatter(m, n, f, region):
    """n things at random places where region(x,y) allows"""
    k = 0
    t = 0
    while k < n and t < n * 60:
        t += 1
        a = m.rng.uniform(0, TAU)
        r = m.rng.random() ** 0.5 * m.R * 0.93
        x, y = r * math.cos(a), r * math.sin(a)
        if region(x, y):
            f(x, y)
            k += 1


def mumbai():
    """The Gateway of India on its quay, with the harbour in front."""
    m = new(0, -1.7)
    R = m.R = 34
    S, S2, D = "#C9AC78", "#B8986A", "#8F744C"
    water(m, R, -1.7, "#3C7C88")
    quay(m, R, 15.5, -3, 0, "#CDBFA3", "#8F8068")
    for i in range(5):
        m.box(-9 - i * 0.5, 15.5 + i * 0.8, -3, 9 + i * 0.5, 16.3 + i * 0.8, -0.35 * (i + 1) + 0.0, "#A89878")
    with m.at(0, -1, 0):
        m.slab(0, 0, 44, 19, 0, 0.5, S2)
        m.slab(0, 0, 42, 17, 0.5, 1, S2)
        z = 1
        for y0, y1, x0, x1, h, op in (
            (-7.2, 7.2, -9.6, 9.6, 20.5, arch(10.6, 16, 0, z, "pointed", 18, 6.2)),
            (-5.2, 5.2, 9.6, 19.6, 14.6, arch(5.6, 10.6, 14.6, z, "pointed", 14, 3.4)),
            (-5.2, 5.2, -19.6, -9.6, 14.6, arch(5.6, 10.6, -14.6, z, "pointed", 14, 3.4)),
        ):
            m.prism(wall(x0, z, x1, h, [op]), y0, y1, S, side=S2)
        for f in (0, math.pi):
            with m.at(0, 0, 0, f):
                a = arch(10.6, 16, 0, z, "pointed", 18, 6.2)
                b = arch(12.6, 17.3, 0, z, "pointed", 18, 6.8)
                m.prism([b[0]] + b[2:][::-1] + [b[1], a[1]] + a[2:] + [a[0]], 7.2, 7.55, S2)
                for s in (-1, 1):
                    m.box(s * 8 - 1, 7.2, 3, s * 8 + 1, 7.5, 8.5, S2)
                    m.box(s * 8 - 0.7, 7.4, 3.4, s * 8 + 0.7, 7.55, 8.1, D)
                    m.box(s * 8 - 1, 7.2, 9.5, s * 8 + 1, 7.5, 15, S2)
                    m.box(s * 8 - 0.7, 7.4, 9.9, s * 8 + 0.7, 7.55, 14.6, D)
                    m.prism(rect(s * 11.9 - 0.6, 3, s * 11.9 + 0.6, 11.5), 5.2, 5.45, S2)
                    m.prism(rect(s * 17.9 - 0.6, 3, s * 17.9 + 0.6, 11.5), 5.2, 5.45, S2)
        for w, d, x, h in ((20.6, 15.8, 0, 20.5), (11, 11.6, 14.8, 14.6), (11, 11.6, -14.8, 14.6)):
            m.slab(x, 0, w, d, h, h + 0.7, S2)
            m.slab(x, 0, w + 1, d + 1, h + 0.7, h + 1.3, S)
            for a, b in (
                ((x - w / 2, d / 2), (x + w / 2, d / 2)),
                ((x - w / 2, -d / 2), (x + w / 2, -d / 2)),
                ((x - w / 2, -d / 2), (x - w / 2, d / 2)),
                ((x + w / 2, -d / 2), (x + w / 2, d / 2)),
            ):
                merlons(m, (*a, 0), (*b, 0), h + 1.3, S2, 0.7, 0.9, 0.4, 0.35)
        m.slab(0, 0, 13, 9, 21.8, 24, S)
        m.dome(0, 0, 24, 4.2, S, 24, 0.62)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * 9.6, sy * 7.2
                m.lathe([(1.9, 1), (1.9, 2.2), (1.6, 2.5), (1.55, 20.4), (1.95, 20.9), (1.95, 21.4)], S, 8, x, y)
                [m.lathe([(1.75, h), (1.85, h + 0.25), (1.6, h + 0.5)], S2, 8, x, y) for h in (8, 14.5)]
                kiosk(m, x, y, 21.4, 3.2, 3.1, S, S2, 8, BRASS)
    # the old hotel across the road
    with m.at(0, -23.5, 0):
        m.box(-17, -4, 0, 17, 3, 10, "#C9B79A")
        windows(m, -16.5, 16.5, 0.8, 9.8, 15, 4, 3, "#54606A", "#EDE4D2", "round", 0.42)
        m.box(-17.4, -4.4, 10, 17.4, 3.4, 10.6, "#E9DEC9")
        m.cyl(0, -0.5, 10.6, 14, 3.6, "#C9B79A", 16)
        m.dome(0, -0.5, 14, 3.7, "#B4553F", 20, 1.1)
        m.finial(0, -0.5, 18, 3, BRASS)
        for x in (-16, -8.5, 8.5, 16):
            m.cyl(x, 1.6, 10, 12.6, 1.5, "#C9B79A", 12)
            m.dome(x, 1.6, 12.6, 1.6, "#B4553F", 14, 1.15)
            m.finial(x, 1.6, 14.4, 1.4, BRASS)
    for i in range(20):
        person(m, m.rng.uniform(-20, 20), m.rng.uniform(9.5, 14.5))
    for x in (-24, -19, 19, 24):
        lamp(m, x, 13.6, 5.4, arms=2)
    taxi(m, -11, -15.5, 0.05, "#20242A")
    taxi(m, 2, -13.8, 3.1, "#20242A")
    taxi(m, 12, -15.6, 0, "#20242A")
    [
        tree(m, x, y, m.rng.uniform(6, 8), "palm")
        for x, y in ((-26, 6), (26, 5), (-28, -3), (28, -4), (-25, -13), (25, -13))
    ]
    boat(m, -12, 25, 0.5, "#8C2F2A", 9, "#F1ECE2")
    boat(m, 9, 24, -0.35, "#2F5D77", 9, "#E9B44C")
    boat(m, 20, 20.5, 0.9, "#7B4A2C", 7)
    boat(m, -1.5, 29.5, 0.1, "#3B6EA8", 8, "#F1ECE2")
    return m, R


def hyderabad():
    """Charminar in the middle of its bazaar."""
    m = new()
    R = m.R = 36
    S, S2, D = "#E2D3B4", "#CDBB98", "#A48F6E"
    ground(m, R, c="#B9AE9B")
    patch(m, disc_patch(R - 0.4, -7, 7, -R, R), 0.04, "#8D8A86")
    patch(m, disc_patch(R - 0.4, -R, R, -7, 7), 0.05, "#8D8A86")
    m.lathe([(17, 0), (17, 0.35), (16.7, 0.4)], "#D8CDB6", 48)
    a, z = 10, 0.4
    for i in range(4):
        with m.at(0, 0, 0, i * math.pi / 2):
            o = arch(11, 19, 0, z, "pointed", 20, 7)
            m.prism(wall(-a, z, a, 22, [o]), a - 2.2, a, S, side=S2)
            b = arch(12.6, 20.2, 0, z, "pointed", 20, 7.6)
            m.prism([b[0]] + b[2:][::-1] + [b[1], o[1]] + o[2:] + [o[0]], a, a + 0.35, S2)
            m.box(-a - 0.9, a - 0.2, 21.6, a + 0.9, a + 1.3, 22.3, S2)
            [m.box(x - 0.25, a - 0.0, 20.7, x + 0.25, a + 1.0, 21.6, D) for x in [q * 1.45 - 8.7 for q in range(13)]]
            [
                m.box(x - 0.09, a + 0.95, 22.3, x + 0.09, a + 1.13, 23.5, S2)
                for x in [q * 0.95 - 9.5 for q in range(21)]
            ]
            m.box(-a - 0.4, a + 0.9, 23.5, a + 0.4, a + 1.2, 23.8, S)
            m.prism(
                wall(
                    -a + 0.9,
                    22.3,
                    a - 0.9,
                    30.5,
                    [arch(2.0, 5.2, -6.4 + q * 2.56, 22.3, "pointed", 8, 1.5) for q in range(6)],
                ),
                a - 1.7,
                a - 0.9,
                S,
                side=S2,
            )
            m.box(-a + 0.3, a - 2, 30.5, a - 0.3, a - 0.1, 31.2, S2)
            (
                [m.box(-7.6 + q * 2.53, a - 0.95, 28.4, -6.1 + q * 2.53, a - 0.82, 30, D) for q in range(7)]
                if 0
                else None
            )
            m.prism(
                wall(
                    -a + 1.4,
                    31.2,
                    a - 1.4,
                    34.6,
                    [
                        (
                            arch(1.1, 2.1, -7.2 + q * 1.6, 31.6, "round", 6)
                            if 0
                            else arch(1.1, 2.3, -7.2 + q * 1.6, 31.2, "round", 6)
                        )
                        for q in range(10)
                    ],
                ),
                a - 1.6,
                a - 1.2,
                S,
                side=S2,
            )
            m.box(-a + 1.2, a - 1.8, 34.6, a - 1.2, a - 1, 35, S2)
            m.lathe([(1.7, 18.0), (1.7, 18.2)], D, 20, 0, 0) if 0 else None
    m.slab(0, 0, 18, 18, 30.4, 31.2, S2)
    m.box(-8, -8, 22, 8, -0.5 if 0 else 8, 22.35, S2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * a, sy * a
            P = [
                (2.6, 0.4),
                (2.6, 2),
                (2.3, 2.4),
                (2.2, 21.6),
                (3.1, 22.2),
                (3.1, 22.7),
                (2.05, 22.9),
                (1.95, 30.8),
                (2.8, 31.4),
                (2.8, 31.9),
                (1.8, 32.1),
                (1.68, 37.4),
                (2.45, 38),
                (2.45, 38.4),
                (1.55, 38.6),
                (1.45, 42.6),
            ]
            m.lathe(P, S, 14, x, y)
            for h, r in ((23, 2.95), (32.2, 2.65), (38.7, 2.3)):
                [
                    m.cyl(
                        x + r * math.cos(TAU * i / 14), y + r * math.sin(TAU * i / 14), h - 0.3, h + 0.8, 0.07, S2, 4
                    )
                    for i in range(14)
                ]
                m.lathe(
                    [(r - 0.08, h + 0.8), (r + 0.12, h + 0.8), (r + 0.12, h + 0.98), (r - 0.08, h + 0.98)],
                    S,
                    14,
                    x,
                    y,
                )
            m.lathe([(1.5, 42.6), (2.0, 42.9), (1.95, 43.2), (1.4, 43.4)], S2, 14, x, y)
            m.dome(x, y, 43.4, 1.42, S, 14, 1.18, 0.2)
            m.finial(x, y, 45.3, 2.2, BRASS)
    # bazaar stalls
    for i, (x, y) in enumerate(
        [
            (s * t, u * v)
            for s in (-1, 1)
            for u in (-1, 1)
            for t, v in ((13, 20), (17.5, 22), (22, 20.5), (20.5, 14), (25, 15.5), (27.5, 11), (12.5, 26))
        ]
    ):
        c = ("#D6455A", "#E8A33B", "#2F8F78", "#3B6EA8", "#C44B8A", "#F2D25A", "#7A3E8E")[i % 7]
        r = math.atan2(-y, -x) - math.pi / 2
        with m.at(x, y, 0, r):
            m.box(-1.7, -1.4, 0, 1.7, 1.2, 1.0, "#7B5A3C")
            [m.cyl(q, w, 0, 2.7, 0.06, "#5A4634", 5) for q in (-1.7, 1.7) for w in (-1.4, 1.3)]
            m.prism([(-1.9, 2.6), (1.9, 2.6), (1.9, 2.72), (-1.9, 2.72)], -1.5, 0.1, c)
            m.add(
                [(-1.9, 0.1, 2.72), (1.9, 0.1, 2.72), (1.9, 1.9, 2.25), (-1.9, 1.9, 2.25)],
                [(0, 1, 2, 3), (3, 2, 1, 0)],
                c,
            )
            [
                m.box(
                    -1.4 + q * 0.7,
                    -0.9 + w * 0.7,
                    1,
                    -0.95 + q * 0.7,
                    -0.45 + w * 0.7,
                    1.35,
                    ("#F0B83E", "#E2705A", "#5FA65A", "#E79AAE", "#3FA7A0")[(q + w + i) % 5],
                )
                for q in range(5)
                for w in range(3)
                if q < 4 or 1
            ]
    for x, y, r in (
        (3.4, 18.5, 1.6),
        (-3.6, 23, -1.5),
        (18.5, 3, 0.05),
        (-20, -3.2, 3.2),
        (3.2, -20, 1.55),
        (25.5, -2.6, 3.1),
        (-3.2, 30, -1.6),
    ):
        rickshaw(m, x, y, r, 1.35)
    scatter(m, 34, lambda x, y: person(m, x, y), lambda x, y: max(abs(x), abs(y)) > 13 and min(abs(x), abs(y)) < 9)
    return m, R


def patna():
    """Golghar, the granary with a staircase around it."""
    m = new()
    R = m.R = 30
    S, S2 = "#E8DDC6", "#CDBFA2"
    ground(m, R, c="#86A35E")
    m.lathe([(24, 0), (24, 0.4), (23.8, 0.45)], "#CDBFA2", 56)
    m.lathe([(21.4, 0.45), (21.4, 1.2)], S2, 56)
    H = 30
    rad = lambda t: 19.6 * (1 - t**2.15) ** 0.62
    m.lathe([(rad(i / 26), 1.2 + H * i / 26) for i in range(26)] + [(2.0, 1.2 + H * 0.988), (1.9, 1.2 + H)], S, 56)
    for k in range(2):
        n = 74
        for i in range(n):
            t = (i + 0.5) / n * 0.965
            a = math.pi * k + math.pi * 0.5 - t * math.pi * 1.12
            r0 = rad(t) - 0.6
            r1 = rad(t) + 1.75
            z = 1.2 + H * t
            da = 1.05 / max(4, rad(t))
            V = []
            for zz in (max(0.45, z - 2.4), z + 0.12):
                for rr, aa in ((r0, a - da / 2), (r1, a - da / 2), (r1, a + da / 2), (r0, a + da / 2)):
                    V.append((rr * math.cos(aa), rr * math.sin(aa), zz))
            m.add(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], S2)
            rr = r1 - 0.12
            m.add(
                [
                    (q * math.cos(b), q * math.sin(b), zz)
                    for zz in (z + 0.1, z + 1.15)
                    for q, b in (
                        (rr - 0.1, a - da / 2),
                        (rr + 0.1, a - da / 2),
                        (rr + 0.1, a + da / 2),
                        (rr - 0.1, a + da / 2),
                    )
                ],
                [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
                S,
            )
    m.lathe([(2.3, H + 0.6), (3.0, H + 0.9), (3.0, H + 1.35), (2.2, H + 1.4)], S2, 24)
    [
        m.cyl(2.75 * math.cos(TAU * i / 16), 2.75 * math.sin(TAU * i / 16), H + 1.3, H + 2.3, 0.06, "#6B6257", 4)
        for i in range(16)
    ]
    m.lathe([(2.7, H + 2.25), (2.82, H + 2.3), (2.7, H + 2.38)], "#6B6257", 24)
    m.lathe([(1.1, H + 1.3), (1.0, H + 1.8), (0.2, H + 2.1)], S2, 14)
    with m.at(0, 0, 0, 0.0):
        m.prism(arch(3.0, 5.0, 0, 1.2, "round", 12), 18.0, 20.2, S2)
        m.prism(arch(2.1, 4.2, 0, 1.2, "round", 12), 19, 20.3, "#4A3527")
    [m.box(-2.2 + q * 0.0, 20 + q * 0.8, 0, 2.2, 20.8 + q * 0.8, 1.2 - q * 0.3, S2) for q in range(4)]
    patch(m, [(-1.8, 22), (1.8, 22), (2.6, 29.6), (-2.6, 29.6)], 0.06, "#D8CDB6")
    for a in range(18):
        t = TAU * a / 18 + 0.17
        if abs(math.sin(t) - 1) > 0.05:
            tree(m, 26.4 * math.cos(t), 26.4 * math.sin(t), m.rng.uniform(4.5, 6.8))
    [lamp(m, s * 3.6, y, 4.6) for s in (-1, 1) for y in (23.6, 28)]
    scatter(m, 16, lambda x, y: person(m, x, y), lambda x, y: 22 < math.hypot(x, y) < 25 or (abs(x) < 2.2 and y > 22))
    [
        person(
            m,
            (rad(t) + 0.7) * math.cos(math.pi * 0.5 - t * math.pi * 1.12),
            (rad(t) + 0.7) * math.sin(math.pi * 0.5 - t * math.pi * 1.12),
        )
        for t in ()
    ]
    return m, R


PLACES.update(mumbai=mumbai, hyderabad=hyderabad, patna=patna)


def jaipur():
    """Hawa Mahal, the palace of 953 small windows."""
    m = new()
    R = m.R = 23
    P, P2, W, K = "#D9826B", "#C46C57", "#F5E6D8", "#5A2F2A"
    ground(m, R, c="#C9B79B")
    patch(m, disc_patch(R - 0.3, -R, R, 8.5, 16), 0.04, "#83807D")
    [
        patch(m, [(x - 0.9, 12.1), (x + 0.9, 12.1), (x + 0.9, 12.4), (x - 0.9, 12.4)], 0.06, "#E9E3D6")
        for x in range(-18, 19, 4)
    ]

    def bay(x, y, z, w, h, cap=True):
        r = w * 0.52
        V = [(x - r, y), (x - r * 0.62, y + r * 0.72), (x + r * 0.62, y + r * 0.72), (x + r, y)]
        F = []
        pts = [(a, b, zz) for zz in (z, z + h) for a, b in V]
        m.add(pts, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (4, 7, 6, 5), (0, 1, 2, 3)], P)
        for i in range(3):
            a, b = Vector((*V[i], 0)), Vector((*V[i + 1], 0))
            d = b - a
            L = d.length
            c = (a + b) / 2
            rz = math.atan2(d.y, d.x) + math.pi
            with m.at(c.x, c.y, z, rz):
                m.prism(arch(L * 0.80, h * 0.80, 0, h * 0.10, "pointed", 6, L * 0.35), 0, 0.05, W)
                [
                    m.prism(arch(L * 0.23, h * 0.30, q * L * 0.25, h * (0.18 + 0.36 * j), "round", 4), 0.0, 0.09, K)
                    for q in (-1, 0, 1)
                    for j in range(2)
                    if j == 0 or q == 0 or 1
                ]
        m.add(
            [(a + (a - x) * 0.14, b + 0.1 + (b - y) * 0.14, zz) for zz in (z - 0.10, z + 0.06) for a, b in V],
            [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (4, 7, 6, 5), (0, 1, 2, 3)],
            W,
        )
        if cap:
            m.lathe(
                [(r * 1.22, 0), (r * 1.12, 0.10), (r * 0.95, r * 0.42), (r * 0.62, r * 0.78), (r * 0.12, r * 0.98)],
                P2,
                12,
                x,
                y + r * 0.05,
                z + h,
            )
            m.lathe([(r * 1.26, -0.02), (r * 1.24, 0.09)], W, 12, x, y + r * 0.05, z + h)
            m.finial(x, y + r * 0.05, z + h + r * 0.9, r * 0.75, GOLD)

    y = 0
    m.box(-17, -5, 0, 17, y, 8.4, P)
    m.box(-17.3, -5.3, 0, 17.3, y + 0.35, 0.7, P2)
    for i in range(9):
        x = -14.8 + i * 3.7
        m.prism(arch(2.3, 3.1, x, 0.7, "pointed", 10, 1.1), y, y + 0.10, W)
        m.prism(arch(1.8, 2.7, x, 0.7, "pointed", 10, 0.9), y, y + 0.16, K if i not in (2, 6) else "#4A3527")
    m.box(-17.3, y - 0.2, 4.15, 17.3, y + 0.55, 4.45, W)
    m.box(-17.3, y - 0.2, 8.3, 17.3, y + 0.4, 8.6, W)
    n1 = 15
    [bay(-15.4 + i * 2.2, y, 4.6, 2.0, 2.7) for i in range(n1)]
    tiers = (
        (13, -13.2, 8.6, 11.7, -4),
        (11, -11, 11.7, 14.8, -3.6),
        (7, -6.6, 14.8, 17.7, -3),
        (3, -2.2, 17.7, 20.3, -2.4),
    )
    for n, x0, z0, z1, yb in tiers:
        hw = -x0 + 1.25
        m.box(-hw, yb, z0, hw, y, z1, P)
        m.box(-hw - 0.15, yb - 0.1, z1 - 0.12, hw + 0.15, y + 0.25, z1 + 0.08, W)
        [bay(x0 + i * 2.2, y, z0 + 0.15, 2.0, (z1 - z0) * 0.72, True) for i in range(n)]
    for s in (-1, 1):
        for x, z in ((16.2, 8.6), (12.6, 11.8), (8.2, 14.9), (3.7, 17.8)):
            kiosk(m, s * x, -1.4, z, 1.7, 1.5, P2, P2, 6)
    m.lathe([(1.5, 20.3), (1.3, 20.8), (0.8, 21.6), (0.15, 22.0)], P2, 12, 0, -0.4)
    m.finial(0, -0.4, 21.9, 1.5, GOLD)
    m.box(-16, -14, 0, -8, -5, 7, P2)
    m.box(8, -13, 0, 16, -5, 6.4, P2)
    m.box(-7, -15, 0, 7, -5, 5.5, P)
    kiosk(m, -12, -9.5, 7, 3, 2.4, P, P2, 8)
    kiosk(m, 12, -9, 6.4, 3, 2.4, P, P2, 8)
    for x, yy, r in ((-9, 10.4, 0), (3, 10.2, 0.05), (13, 14.2, 3.1), (-3.5, 14.3, 3.2)):
        rickshaw(m, x, yy, r, 1.0)
    for x, c in ((-13, "#E8A33B"), (-5.6, "#3B6EA8"), (1.8, "#D6455A"), (9.2, "#2F8F78")):
        umbrella(m, x, 5.2, c, 1.4, 2.2)
        m.slab(x, 5.2, 1.5, 0.9, 0, 0.9, "#8A6B4A")
        [
            m.slab(x - 0.5 + q * 0.5, 5.2, 0.34, 0.34, 0.9, 1.15, ("#F0B83E", "#E2705A", "#5FA65A")[q])
            for q in range(3)
        ]
    scatter(m, 26, lambda x, y: person(m, x, y), lambda x, y: 3 < y < 8 or 16.4 < y < 20)
    [
        tree(m, x, y, m.rng.uniform(3.6, 5))
        for x, y in ((-19.5, -4), (19.4, -5), (-18.8, 3.4), (18.9, 3.2), (-15, 17), (15, 17.2), (-4, -18.5), (5, -19))
    ]
    return m, R


def agra():
    """The Taj Mahal, its four minarets and the long pool."""
    m = new(0, -0.35)
    R = m.R = 58
    W, W2, G = "#F1ECE2", "#DCD3C4", "#B9AE9D"
    ground(m, R, c="#7FA057")
    patch(m, disc_patch(R - 0.6, -6.5, 6.5, -R, R), 0.05, "#D8C7A8")
    m.box(-34, -46, 0, 34, 22, 1.0, "#B7694F")
    z = 1.0
    m.box(-31, -43, z, 31, 19, z + 4.2, W2)
    m.box(-31.4, -43.4, z + 4.2, 31.4, 19.4, z + 4.9, W)
    z = 5.9
    cy = -12
    for i in range(16):
        m.box(-30 + i * 3.8, 19.0, 1.6, -27.6 + i * 3.8, 19.25, 4.6, G)
    with m.at(0, cy, z):
        a, c = 17.5, 5.2
        O = [(-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c), (-a, -a + c)]
        n = 8
        m.add(
            [(x, y, h) for h in (0, 16) for x, y in O],
            [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [tuple(range(n, 2 * n))],
            W,
        )
        for i in range(4):
            with m.at(0, 0, 0, i * math.pi / 2):
                m.box(-6.2, a - 0.2, 0, 6.2, a + 1.1, 20.2, W)
                m.box(-6.2, a + 0.9, 19.6, 6.2, a + 1.4, 20.6, W2)
                o = arch(8.4, 16.5, 0, 0, "pointed", 16, 5.6)
                m.prism(o, a + 1.05, a + 1.14, G)
                m.prism(arch(7.2, 15.2, 0, 0, "pointed", 16, 5), a + 1.1, a + 1.2, "#A59B8B")
                m.prism(arch(3.0, 6.6, 0, 0, "pointed", 10, 2.2), a + 1.16, a + 1.28, "#6F675C")
                for s in (-1, 1):
                    m.lathe([(0.55, 0), (0.5, 21.2), (0.8, 21.5), (0.2, 23.4)], W2, 8, s * 6.2, a + 1.0)
                    [
                        (
                            m.prism(
                                arch(3.4, 6.4, s * 9.4, 0.6 + q * 7.8, "pointed", 10, 2.3), a - 0.02, a + 0.12, G
                            ),
                            m.prism(
                                arch(2.5, 5.4, s * 9.4, 0.7 + q * 7.8, "pointed", 10, 1.9),
                                a + 0.06,
                                a + 0.2,
                                "#A59B8B",
                            ),
                        )
                        for q in (0, 1)
                    ]
                m.box(-a + c, a - 0.3, 15.6, a - c, a + 0.35, 16.3, W2)
            with m.at(0, 0, 0, i * math.pi / 2 + math.pi / 4):
                d = (a - c / 2) * math.sqrt(2) - 0.02
                d = (2 * a - c) / math.sqrt(2)
                [
                    (
                        m.prism(arch(3.2, 6.4, 0, 0.6 + q * 7.8, "pointed", 10, 2.3), d - 0.05, d + 0.10, G),
                        m.prism(arch(2.4, 5.4, 0, 0.7 + q * 7.8, "pointed", 10, 1.9), d, d + 0.18, "#A59B8B"),
                    )
                    for q in (0, 1)
                ]
        m.lathe([(9.3, 16), (9.3, 22.6), (9.7, 23), (9.7, 23.5), (9.2, 23.8)], W, 40)
        D = []
        for i in range(17):
            t = i / 16
            D.append(
                (
                    9.2 * (math.cos(t * math.pi / 2) ** 0.72) * (1 + 0.20 * math.sin(min(1, t * 1.75) * math.pi)),
                    23.8 + 17.2 * (t**0.95),
                )
            )
        D[-1] = (0.5, 41.2)
        m.lathe(D, W, 44)
        m.lathe([(2.2, 39.6), (1.5, 40.8), (0.5, 41.6)], W2, 16)
        m.finial(0, 0, 41.2, 6.2, GOLD)
        for sx in (-1, 1):
            for sy in (-1, 1):
                kiosk(m, sx * 10.6, sy * 10.6, 16, 7.0, 5.2, W, W, 8)
    for sx in (-1, 1):
        for sy in (18.0, -42):
            x, y = sx * 30, sy - 0.0
            m.lathe(
                [
                    (3.1, z),
                    (2.6, z + 1),
                    (2.3, z + 11.6),
                    (3.2, z + 12.2),
                    (3.2, z + 12.9),
                    (2.2, z + 13.1),
                    (2.0, z + 23),
                    (2.9, z + 23.6),
                    (2.9, z + 24.3),
                    (1.9, z + 24.5),
                    (1.75, z + 32),
                    (2.7, z + 32.7),
                    (2.7, z + 33.3),
                ],
                W,
                16,
                x,
                y,
            )
            kiosk(m, x, y, z + 33.3, 3.6, 3.2, W, W, 8)
    with m.at(0, 0, 0):
        m.box(-3.6, 24, 0, 3.6, 57, 0.5, W2)
        m.box(-3.0, 24.6, 0.5, 3.0, 56.4, 0.56, "#3E8C96")
    for s in (-1, 1):
        [tree(m, s * 8.6, 26 + i * 4.4, m.rng.uniform(5.6, 6.4), "cypress", "#2F5B34") for i in range(7)]
        [tree(m, s * (15 + m.rng.uniform(0, 20)), 30 + m.rng.uniform(0, 12), m.rng.uniform(7, 10)) for i in range(7)]
        [tree(m, s * (43 + m.rng.uniform(0, 6)), m.rng.uniform(-26, 14), m.rng.uniform(8, 11)) for i in range(5)]
    scatter(m, 26, lambda x, y: person(m, x, y), lambda x, y: 4.4 < abs(x) < 7.2 and y > 24)
    return m, R


def kolkata():
    """Howrah Bridge over the Hooghly."""
    m = new(0, -1.6)
    R = m.R = 40
    S, S2 = "#8E979F", "#767F88"
    water(m, R, -1.6, "#6F8577")
    zd = 8.0
    for s in (-1, 1):
        quay_pts = [(s * x, y) for x, y in ((31, -26), (31, 26))]
        n = 26
        a0 = math.acos(31 / R)
        P = [(s * R * math.cos(-a0 + 2 * a0 * i / n), R * math.sin(-a0 + 2 * a0 * i / n)) for i in range(n + 1)]
        P = P if s > 0 else P[::-1]
        k = len(P)
        m.add(
            [(x, y, h) for h in (-3, 0.2) for x, y in P],
            [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)] + [tuple(range(k, 2 * k))],
            "#B9AB8E",
        )
        for q in range(5):
            m.box(
                min(s * 31, s * (31 - 0.8 * (q + 1))),
                -12 + 0,
                -3,
                max(s * 31, s * (31 - 0.8 * (q + 1))),
                24,
                0.2 - 0.36 * (q + 1),
                "#A3937A",
            )
        [tree(m, s * (34.5 + m.rng.uniform(-1.5, 2)), y, m.rng.uniform(4.5, 6.5)) for y in (-15, -11, 11, 15.5)]
        m.box(
            min(s * 32, s * 37),
            17.5 if s > 0 else -21,
            0.2,
            max(s * 32, s * 37),
            20.5 if s > 0 else -16.5,
            4.4,
            "#B4553F",
        )
        m.box(
            min(s * 31.6, s * 37.4),
            17.1 if s > 0 else -21.4,
            4.4,
            max(s * 31.6, s * 37.4),
            20.9 if s > 0 else -16.1,
            4.8,
            "#E9DEC9",
        )
    m.box(-39.2, -5.2, zd - 0.5, 39.2, 5.2, zd, "#5F6468")
    m.box(-39.4, -5.4, zd - 1.6, 39.4, -4.6, zd - 0.4, S2)
    m.box(-39.4, 4.6, zd - 1.6, 39.4, 5.4, zd - 0.4, S2)
    [m.box(x - 0.2, -5.2, zd - 1.3, x + 0.2, 5.2, zd - 0.5, S2) for x in range(-38, 39, 4)]
    patch(m, [(-39, -0.12), (39, -0.12), (39, 0.12), (-39, 0.12)], zd + 0.02, "#E9E3D6")
    T = 17.0
    TH = 37.0

    def top(x):
        x = abs(x)
        if x >= T:
            u = (39 - x) / (39 - T)
            return zd + 1.6 + (TH - zd - 1.6) * u**1.55
        u = x / T
        return 19.5 + (TH - 19.5) * u**2.1

    X = [-39 + i * 78 / 32 for i in range(33)]
    pass
    for y in (-6, 6):
        for i, x in enumerate(X):
            m.bar((x, y, zd - 0.6), (x, y, top(x)), 0.20 if abs(abs(x) - T) > 1.3 else 0.5, S)
            if i < len(X) - 1:
                x2 = X[i + 1]
                m.bar((x, y, top(x)), (x2, y, top(x2)), 0.36, S)
                m.bar((x, y, zd - 0.4), (x2, y, zd - 0.4), 0.34, S)
                lo = x if (x < -T or 0 <= x < T) else x2
                hi = x2 if lo == x else x
                m.bar((lo, y, zd - 0.4), (hi, y, top(hi)), 0.17, S)
    for i, x in enumerate(X):
        if top(x) > zd + 6:
            m.bar((x, -6, top(x)), (x, 6, top(x)), 0.2, S)
        if i < len(X) - 1 and min(top(x), top(X[i + 1])) > zd + 6:
            m.bar((x, -6, top(x)), (X[i + 1], 6, top(X[i + 1])), 0.12, S)
            m.bar((x, 6, top(x)), (X[i + 1], -6, top(X[i + 1])), 0.12, S)
    for s in (-1, 1):
        x = min(X, key=lambda v: abs(v - s * T))
        for y in (-6, 6):
            m.box(x - 1.7, y - 1.7, -3, x + 1.7, y + 1.7, 2.2, "#B9AB8E")
            m.box(x - 0.7, y - 0.6, 2.2, x + 0.7, y + 0.6, TH + 0.6, S)
            m.box(x - 1.1, y - 0.9, TH + 0.6, x + 1.1, y + 0.9, TH + 1.2, S2)
        for h in (14, 20, 26, 32, TH):
            m.bar((x, -6, h), (x, 6, h), 0.34, S)
        for h0, h1 in ((14, 20), (20, 26), (26, 32), (32, TH)):
            m.bar((x, -6, h0), (x, 6, h1), 0.2, S)
            m.bar((x, 6, h0), (x, -6, h1), 0.2, S)
    m.z0 = zd
    [
        taxi(m, x, y, 0 if y > 0 else math.pi)
        for x, y in ((-26, 2.6), (-9, 1.6), (6, 2.8), (22, 1.8), (-18, -2.2), (-2, -2.8), (13, -1.8), (29, -2.6))
    ]
    for x, y, c in ((-33, -2.3, "#3B6EA8"), (15, 3, "#D6455A")):
        m.box(x - 3.2, y - 1.1, zd + 0.4, x + 3.2, y + 1.1, zd + 3.1, c)
        m.box(x - 3.0, y - 1.14, zd + 1.6, x + 3.0, y + 1.14, zd + 2.5, "#2C353B")
    m.z0 = 0.2
    boat(m, -9, 22, 0.35, "#7B4A2C", 9, "#C49A63")
    boat(m, 11, 27, -0.2, "#5A3A2A", 9, "#8A6B4A")
    boat(m, 3, 15.5, 0.1, "#8C2F2A", 8)
    boat(m, -19, 30, -0.5, "#7B4A2C", 7)
    boat(m, 6, -20, 0.7, "#2F5D77", 10, "#F1ECE2")
    boat(m, 24, 17, 1.2, "#7B4A2C", 7)
    scatter(m, 12, lambda x, y: person(m, x, y), lambda x, y: abs(x) > 32 and abs(y) < 16)
    return m, R


def gopuram(m, w, d, base, tiers, hs, pal, stone, trim, vault, door=True, seed=1):
    """a south-Indian temple gateway: stone base, painted tiers, a barrel vault on top"""
    import random as rnd

    g = rnd.Random(seed)
    z = m.z0
    m.slab(0, 0, w + 2.4, d + 2.4, z, z + 0.9, stone)
    for f in (0, math.pi):
        with m.at(0, 0, 0, f):
            m.prism(
                wall(
                    -w / 2,
                    z + 0.9,
                    w / 2,
                    z + base,
                    [
                        rect(-w * 0.13, z + 0.9, w * 0.13, z + base * 0.80)
                        and [
                            (-w * 0.13, z + 0.9),
                            (w * 0.13, z + 0.9),
                            (w * 0.13, z + base * 0.8),
                            (-w * 0.13, z + base * 0.8),
                        ]
                    ],
                ),
                0,
                d / 2,
                stone,
            )
            [
                m.box(x - 0.32, d / 2, z + 0.9, x + 0.32, d / 2 + 0.35, z + base - 0.6, trim)
                for x in [-w * 0.44 + i * w * 0.098 for i in range(10)]
                if abs(x) > w * 0.16
            ]
    [
        m.box(s * w / 2 - 0.18, y - 0.3, z + 0.9, s * w / 2 + 0.18, y + 0.3, z + base - 0.6, trim)
        for s in (-1, 1)
        for y in [-d * 0.38 + i * d * 0.19 for i in range(5)]
    ]
    m.slab(0, 0, w + 1.2, d + 1.2, z + base - 0.6, z + base, trim)
    h = z + base
    for t in range(tiers):
        u = t / (tiers)
        ww = w * (1 - 0.46 * u) * 0.97
        dd = d * (1 - 0.44 * u) * 0.95
        H = hs * (1 - 0.24 * u)
        m.slab(0, 0, ww, dd, h, h + H, stone if 0 else pal[0], top=0.25)
        m.slab(0, 0, ww + 0.7, dd + 0.7, h + H * 0.80, h + H * 0.90, trim)
        m.slab(0, 0, ww + 0.3, dd + 0.3, h + H * 0.90, h + H, pal[(t + 1) % 3 + 1])
        n = max(5, int(ww / 1.55))
        n += 1 - n % 2
        for f in (0, math.pi):
            with m.at(0, 0, 0, f):
                for i in range(n):
                    x = (i - (n - 1) / 2) * (ww - 1.1) / (n - 1)
                    mid = i == n // 2
                    if mid:
                        m.box(-1.1, dd / 2 - 0.1, h, 1.1, dd / 2 + 0.5, h + H * 0.8, pal[2])
                        m.box(-0.55, dd / 2 + 0.4, h + 0.1, 0.55, dd / 2 + 0.56, h + H * 0.62, "#3A2A28")
                        m.prism(arch(2.4, 1.5, 0, h + H * 0.74, "round", 10), dd / 2 + 0.1, dd / 2 + 0.62, pal[3])
                    else:
                        c = pal[1 + g.randrange(len(pal) - 1)]
                        m.lathe(
                            [(0.30, 0), (0.26, H * 0.2), (0.30, H * 0.36), (0.12, H * 0.46)],
                            c,
                            6,
                            x,
                            dd / 2 + 0.22,
                            h,
                        )
                        m.lathe(
                            [
                                (0.03, H * 0.45),
                                (0.15, H * 0.50),
                                (0.16, H * 0.58),
                                (0.13, H * 0.64),
                                (0.02, H * 0.76),
                            ],
                            pal[1 + g.randrange(len(pal) - 1)] if i % 2 else "#E9C9A0",
                            6,
                            x,
                            dd / 2 + 0.22,
                            h,
                        )
                        if i % 2 == 0:
                            m.prism(
                                arch(1.05, 0.95, x, h + H * 0.80, "round", 6),
                                dd / 2 - 0.05,
                                dd / 2 + 0.45,
                                pal[1 + (i + t) % (len(pal) - 1)],
                            )
        k = max(3, int(dd / 1.7))
        for s in (-1, 1):
            for j in range(k):
                y = (j - (k - 1) / 2) * (dd - 1) / (max(1, k - 1))
                m.lathe(
                    [
                        (0.30, 0),
                        (0.26, H * 0.2),
                        (0.30, H * 0.36),
                        (0.12, H * 0.46),
                        (0.16, H * 0.55),
                        (0.02, H * 0.74),
                    ],
                    pal[1 + g.randrange(len(pal) - 1)],
                    6,
                    s * (ww / 2 + 0.18),
                    y,
                    h,
                )
        h += H
    ww = w * 0.53
    dd = d * 0.52
    r = dd * 0.56
    m.slab(0, 0, ww, dd, h, h + 1.0, pal[1])
    h += 1.0
    n = 14
    V = []
    F = []
    for x in (-ww / 2 - 0.2, ww / 2 + 0.2):
        for i in range(n + 1):
            a = math.pi * i / n
            q = 1 + 0.10 * math.sin(a * 2) * 0
            V.append((x, r * 1.06 * math.cos(a) * (1 + 0.12 * math.sin(a)), h + r * 1.28 * math.sin(a)))
    F = [(i, i + 1, n + 1 + i + 1, n + 1 + i) for i in range(n)] + [
        tuple(range(n + 1))[::-1],
        tuple(range(n + 1, 2 * n + 2)),
    ]
    m.add(V, F, vault, True)
    for s in (-1, 1):
        with m.at(s * (ww / 2 + 0.2), 0, h, -s * math.pi / 2):
            m.prism(arch(r * 2.3, r * 1.52, 0, -0.2, "pointed", 14, r * 1.1), 0, 0.35, pal[2])
            m.prism(arch(r * 1.5, r * 1.05, 0, -0.1, "round", 12), 0.3, 0.5, pal[3])
            m.lathe(
                [(0.05, 0), (0.42, 0.25), (0.34, 0.7), (0.05, 0.95)],
                pal[4 if len(pal) > 4 else 1],
                8,
                0,
                0.5,
                r * 0.4,
            )
    k = max(5, int(ww / 1.35))
    k += 1 - k % 2
    [m.finial(x, 0, h + r * 1.24, 1.9, GOLD) for x in [(i - (k - 1) / 2) * ww / (k) * 1.02 for i in range(k)]]
    return h


def chennai():
    """Kapaleeshwarar Temple's gopuram."""
    m = new()
    R = m.R = 27
    ground(m, R, c="#CDB894")
    pal = ["#D9B98A", "#3FA39B", "#E06C57", "#F0BC45", "#3E77B3", "#69A95C", "#E8A0B2", "#F4EBDC"]
    patch(m, disc_patch(R - 0.3, -4.5, 4.5, 0.1, R), 0.04, "#B9A27C")
    gopuram(m, 20, 13, 7, 6, 3.5, pal, "#C9AF86", "#B0936A", "#3E9A8F")
    for s in (-1, 1):
        m.box(min(s * 10.4, s * 25), -1.2, 0, max(s * 10.4, s * 25), 1.2, 4.6, "#E9DFCB")
        [
            m.box(x, 1.2, 0, x + 1.1, 1.32, 4.6, "#B5503F")
            for x in [s * 11.4 + s * i * 2.2 - (1.1 if s < 0 else 0) for i in range(6)]
        ]
        m.box(min(s * 10.4, s * 25.1), -1.5, 4.6, max(s * 10.4, s * 25.1), 1.5, 5.0, "#C9AF86")
    with m.at(0, -15, 0):
        m.slab(0, 0, 15, 12, 0, 4, "#C9AF86")
        spire(m, 0, -1, 4, 3.2, 7.5, pal[1], 16, 0, 6)
        m.slab(0, 7, 13, 3, 0, 3.4, "#D9CDB3")
    for x, c in ((-7.5, "#F0BC45"), (-10.5, "#E06C57"), (7.6, "#3E77B3"), (10.8, "#69A95C")):
        umbrella(m, x, 11.5, c, 1.6, 2.5)
        m.slab(x, 11.5, 1.8, 1.1, 0, 0.9, "#8A6B4A")
        [
            blob(m, x - 0.55 + q * 0.36, 11.5, 1.05, 0.2, ("#F4A52A", "#F6F0E6", "#E0435A", "#F2D25A")[q])
            for q in range(4)
        ]
    for x, y in (
        (-14, 7),
        (14.5, 8),
        (-18, 13),
        (18, 12.5),
        (-20, 4.5),
        (20.5, 4),
        (-9, 20),
        (10, 21),
        (-15, -8),
        (16, -9),
        (-11, -20),
        (12, -19.5),
    ):
        tree(m, x, y, m.rng.uniform(7, 9.5), "palm")
    rickshaw(m, -3.4, 20.5, 1.3, 1.15)
    rickshaw(m, 6.5, 16.6, 0.3, 1.15)
    scatter(m, 26, lambda x, y: person(m, x, y, saree=m.rng.random() < 0.5), lambda x, y: 9 < y < 22 and abs(x) < 13)
    return m, R


def bengaluru():
    """Vidhana Soudha, with jacaranda in flower."""
    m = new()
    R = m.R = 45
    S, S2, D = "#D3C6AF", "#BBAC92", "#7F7462"
    ground(m, R, c="#7AA04F")
    patch(m, disc_patch(R - 0.5, -R, R, 24, 32), 0.05, "#85827F")
    patch(m, [(-9, 12), (9, 12), (11, 24.2), (-11, 24.2)], 0.05, "#D2C5AB")
    with m.at(0, -6, 0):
        m.box(-36, -11, 0, 36, 8, 2.4, S2)
        m.box(-35, -10, 2.4, 35, 7, 15.5, S)
        windows(m, -34.5, -11, 3, 15, 10, 3, 7, "#5C564B", "#E4DAC7", "round", 0.46)
        windows(m, 11, 34.5, 3, 15, 10, 3, 7, "#5C564B", "#E4DAC7", "round", 0.46)
        m.box(-35.8, -10.8, 15.5, 35.8, 7.8, 16.4, S2)
        [m.box(x - 0.12, 7.4, 16.4, x + 0.12, 7.65, 17.6, S) for x in [-35.4 + i * 1.18 for i in range(61)]]
        m.box(-35.6, 7.35, 17.6, 35.6, 7.7, 17.9, S2)
        m.box(-11.5, -9, 2.4, 11.5, 9, 20, S)
        m.box(-12.4, 8, 17.2, 12.4, 14.4, 19.2, S2)
        m.box(-13.2, 7.6, 19.2, 13.2, 15.2, 20.2, S)
        [
            m.lathe([(0.95, 2.2), (0.95, 2.8), (0.68, 3.1), (0.62, 15.4), (1.05, 16.6), (1.05, 17.3)], S, 12, x, y)
            for x in [-11.2 + i * 2.036 for i in range(12)]
            for y in (13.4,)
        ]
        [m.lathe([(0.95, 2.2), (0.68, 3.1), (0.62, 15.4), (1.05, 17.3)], S, 10, s * 11.2, 10.6) for s in (-1, 1)]
        m.box(-9.5, 8.9, 2.4, 9.5, 9.12, 16.8, S2)
        [m.prism(arch(2.3, 7.6, x, 2.4, "round", 10), 9.1, 9.2, "#5C4A38") for x in (-6.4, -2.2, 2.2, 6.4)]
        for i in range(9):
            m.box(-13.5 - i * 0.35, 14.4 + i * 0.95, 0, 13.5 + i * 0.35, 15.35 + i * 0.95, 2.4 - i * 0.27, S2)
        m.box(-9, -7, 20, 9, 7, 24.5, S)
        windows(m, -8.6, 8.6, 20.6, 24.2, 7, 1, 7, "#5C564B", "#E4DAC7", "round", 0.5)
        m.box(-9.8, -7.8, 24.5, 9.8, 7.8, 25.3, S2)
        m.lathe([(6.6, 25.3), (6.6, 29.6), (7.3, 30), (7.3, 30.6)], S, 24)
        [m.prism(arch(1.3, 3.2, 0, 0, "round", 6), 6.55, 6.72, "#5C564B") if 0 else None for i in range(1)]
        m.dome(0, 0, 30.6, 6.5, S, 28, 1.12, 0.08, 12)
        m.lathe([(1.7, 0), (1.3, 0.8), (1.0, 1.4)], S2, 14, 0, 0, 37.6)
        m.lathe([(1.0, 0), (1.3, 0.5), (0.8, 1.0), (1.1, 1.7), (1.0, 2.6), (0.3, 3.2)], GOLD, 10, 0, 0, 39)
        for sx in (-1, 1):
            for x, yy in ((32.5, 4), (32.5, -7.5), (14.2, 3.8)):
                m.slab(sx * x, yy, 5.4, 5.4, 16.4, 17.6, S2)
                kiosk(m, sx * x, yy, 17.6, 4.8, 3.4, S, S, 8)
    for x in range(-40, 41, 8):
        if abs(x) > 13:
            tree(
                m,
                x * 0.98,
                17.5 + m.rng.uniform(-1, 1),
                m.rng.uniform(5.5, 7.5),
                c=("#5C8A42", "#8A6BB0", "#8A6BB0")[(x // 8) % 3],
            )
    [
        tree(m, x, y, m.rng.uniform(7, 10))
        for x, y in (
            (-41, 2),
            (41, 1),
            (-40, -10),
            (40, -11),
            (-30, -27),
            (-16, -34),
            (0, -38),
            (16, -34),
            (31, -26),
            (-24, -36),
            (24, -36),
        )
    ]
    [lamp(m, s * x, 22.6, 6, arms=2) for s in (-1, 1) for x in (12.5, 21, 30)]
    for x, y, r in ((-20, 26, 0), (4, 30, 3.14), (24, 29.6, 3.1)):
        rickshaw(m, x, y, r, 1.7)
    for x, y, c in ((-6, 26.2, "#D6455A"), (15, 26.3, "#F1ECE2"), (-30, 29.8, "#3B6EA8")):
        with m.at(x, y, 0, 0, 1.5):
            taxi(m, 0, 0, 0, c)
    m.box(-15, 28.4, 0.7, -6.4, 30.8, 4.6, "#2F6FB0")
    m.box(-14.7, 28.3, 2.4, -6.7, 30.9, 3.9, "#2C353B")
    scatter(m, 20, lambda x, y: person(m, x, y), lambda x, y: abs(x) < 10 and 17 < y < 24)
    return m, R


def pune():
    """Shaniwar Wada's Delhi Gate and its spiked doors."""
    m = new()
    R = m.R = 26
    B, B2, T, WD = "#6F635A", "#5D534B", "#A9614A", "#5A3B26"
    ground(m, R, c="#C2B08F")
    patch(m, disc_patch(R - 0.3, -R, R, -R, -3.5), 0.06, "#7AA04F")

    def ring(r, x, y, h0, h1, c, n=26):
        m.lathe([(r * 1.05, h0), (r, h0 + (h1 - h0) * 0.1), (r * 0.96, h1)], c, n, x, y)

    for s in (-1, 1):
        n = 7
        P = [(s * (9.2 + i * 2.35), -0.1 - i**1.75 * 0.42) for i in range(n)]
        for i in range(n - 1):
            a, b = Vector((*P[i], 0)), Vector((*P[i + 1], 0))
            d = b - a
            c = (a + b) / 2
            with m.at(c.x, c.y, 0, math.atan2(d.y, d.x)):
                L = d.length * 1.04
                m.box(-L / 2, -1.1, 0, L / 2, 1.1, 4.6, B)
                m.box(-L / 2, -1.0, 4.6, L / 2, 1.0, 8.0, T)
                m.box(-L / 2, -1.15, 7.9, L / 2, 1.15, 8.25, B2)
            merlons(m, (a.x, a.y, 0), (b.x, b.y, 0), 8.25, T, 0.95, 1.25, 0.55, 0.35)
        x = s * 7.0
        ring(4.0, x, 1.6, 0, 6.4, B)
        ring(3.86, x, 1.6, 6.4, 10.2, T)
        m.lathe([(3.72, 10.2), (4.15, 10.5), (4.15, 10.9), (3.7, 11)], B2, 26, x, 1.6)
        for i in range(12):
            a = TAU * i / 12
            q = 3.7
        for i in range(14):
            a = TAU * i / 14
            with m.at(x + 3.72 * math.cos(a), 1.6 + 3.72 * math.sin(a), 11, a + math.pi / 2):
                m.prism([(-0.5, 0), (0.5, 0), (0.5, 0.8), (0, 1.3), (-0.5, 0.8)], -0.28, 0.28, T)
        kiosk(m, x, 1.6, 11, 3.6, 2.4, WD, "#8A4B34", 8, GOLD)
    m.prism(wall(-4.2, 0, 4.2, 9.4, [arch(4.6, 7.4, 0, 0, "pointed", 16, 2.9)]), -1.4, 2.2, B, side=B2)
    m.box(-4.4, -1.6, 9.4, 4.4, 2.7, 9.9, B2)
    m.prism(arch(4.5, 7.3, 0, 0, "pointed", 16, 2.9), 0.55, 0.85, WD)
    [m.lathe([(0.10, 0), (0.02, 0.5)], "#9A8F80", 5) if 0 else None for i in range(1)]
    for s in (-1, 1):
        for i in range(4):
            for j in range(6):
                x = s * (0.42 + i * 0.46)
                z = 0.7 + j * 0.95
                if z < 7.0 - (abs(x) / 2.3) ** 2 * 2.6:
                    V = [
                        (x - 0.1, 0.85, z - 0.1),
                        (x + 0.1, 0.85, z - 0.1),
                        (x + 0.1, 0.85, z + 0.1),
                        (x - 0.1, 0.85, z + 0.1),
                        (x, 1.35, z),
                    ]
                    m.add(V, [(1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)], "#B7A27A")
    m.box(-0.05, 0.8, 0, 0.05, 0.95, 7.1, "#33211A")
    # the wooden balcony over the gate
    m.box(-4.0, -1.2, 9.9, 4.0, 2.4, 10.3, WD)
    [
        m.box(x - 0.14, y - 0.14, 10.3, x + 0.14, y + 0.14, 13.2, WD)
        for x in [-3.7 + i * 1.057 for i in range(8)]
        for y in (-1.0, 2.2)
    ]
    [
        m.prism(
            arch(0.86, 2.5, -3.17 + i * 1.057, 10.5, "round", 8)[:0]
            or rect(-3.6 + i * 1.057, 12.7, -2.75 + i * 1.057, 13.1),
            2.1,
            2.3,
            "#7A4B30",
        )
        for i in range(7)
    ]
    m.box(-4.1, 2.1, 10.3, 4.1, 2.32, 11.1, "#7A4B30")
    m.box(-4.3, -1.5, 13.2, 4.3, 2.7, 13.5, WD)
    m.prism([(-4.8, 13.5), (4.8, 13.5), (3.2, 15.3), (-3.2, 15.3)], -1.7, 2.9, "#9A4F38")
    m.finial(0, 0.6, 15.2, 1.8, GOLD)
    m.cyl(0, -6.5, 0, 21.0, 0.16, "#D9D2C4", 8)
    m.add(
        [(0, -6.5, 20.8), (4.6, -6.1, 20.2), (3.2, -6.3, 19.4), (4.8, -6.0, 18.5), (0, -6.5, 18.2)],
        [(0, 1, 2), (0, 2, 4), (2, 3, 4), (2, 1, 0), (4, 2, 0), (4, 3, 2)],
        "#F08A24",
    )
    m.slab(0, -6.5, 3, 3, 0, 0.8, B)
    for i in range(3):
        m.box(-3.4 - i * 0.5, 2.6 + i * 0.7, 0, 3.4 + i * 0.5, 3.3 + i * 0.7, 0.6 - i * 0.2, B2)
    patch(m, [(-3.2, 4.6), (3.2, 4.6), (5.4, 24.8), (-5.4, 24.8)], 0.05, "#A79880")
    [
        tree(m, x, y, m.rng.uniform(5, 7.4))
        for x, y in (
            (-15, 5.5),
            (15.4, 5),
            (-19.4, 10),
            (19.6, 9.4),
            (-9.5, -12),
            (9, -12.6),
            (-3, -17.5),
            (5, -18.5),
            (-15, -11),
            (16, -11.4),
            (-10, -19),
            (12, -19),
        )
    ]
    for x, c in ((-9.4, "#E8A33B"), (9.6, "#2F8F78")):
        umbrella(m, x, 10.6, c, 1.6, 2.5)
        m.slab(x, 10.6, 1.9, 1.1, 0, 1, "#8A6B4A")
    rickshaw(m, -6.8, 16.8, 0.5, 1.2)
    rickshaw(m, 8.2, 17.5, 2.7, 1.2)
    [lamp(m, s * 6.2, y, 4.4, arms=2) for s in (-1, 1) for y in (13.4, 21)]
    scatter(m, 26, lambda x, y: person(m, x, y), lambda x, y: 7 < y < 23 and abs(x) < 11)
    return m, R


def amritsar():
    """The Golden Temple in its pool."""
    m = new(0, -0.7)
    R = m.R = 40
    W, W2, G2 = "#F3EEE4", "#DDD5C6", (0.83, 0.55, 0.14, 0.12)
    water(m, R, -0.7, "#2F7F92")
    n = 60
    r0 = R - 5.4
    V = []
    F = []
    for r, z in ((R - 0.1, -2.4), (R - 0.1, 0), (r0, 0), (r0, -1.4)):
        for i in range(n + 1):
            a = math.radians(-218) + math.radians(256) * i / n
            V.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(3):
        for i in range(n):
            F.append((j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i))
    m.add(V, F + [f[::-1] for f in F], W)
    for i in range(34):
        a = math.radians(-214) + math.radians(248) * i / 33
        r = R - 2.0
        with m.at(r * math.cos(a), r * math.sin(a), 0, a + math.pi / 2):
            m.box(-3.2, -1.2, 0, 3.2, 1.0, 6.2, W) if 0 else None
            m.prism(
                wall(-3.35, 0, 3.35, 5.6, [arch(2.2, 4.0, -1.6, 0, "round", 8), arch(2.2, 4.0, 1.6, 0, "round", 8)]),
                0.8,
                1.3,
                W,
                side=W2,
            )
            m.box(-3.4, -1.3, 5.6, 3.4, 1.6, 6.1 + 0.03 * (i % 2), W2)
            m.box(-3.4, -1.2 + 0.02 * (i % 2), 0, 3.4, -0.9 + 0.02 * (i % 2), 5.6, "#CFC6B6")
        if i % 8 == 4:
            for q in (0,):
                m.lathe([(2.0, 6.1), (2.0, 8.0)], W, 12, r * math.cos(a), r * math.sin(a))
                m.dome(r * math.cos(a), r * math.sin(a), 8.0, 2.0, W, 14, 1.1, 0.14)
                m.finial(r * math.cos(a), r * math.sin(a), 10.4, 1.8, GOLD)
    m.box(-11.5, -15.5, -2.4, 11.5, 7.5, 0, W)
    m.box(-11.9, -15.9, -0.1, 11.9, 7.9, 0.15, W2)
    cy = -4
    with m.at(0, cy, 0):
        m.box(-7.4, -7.4, 0.15, 7.4, 7.4, 6.4, W)
        [
            (
                (
                    lambda f: [
                        m.prism(arch(2.1, 4.3, x, 0.3, "pointed", 10, 1.5), 7.38, 7.5, W2)
                        or m.prism(
                            arch(1.5, 3.6, x, 0.3, "pointed", 10, 1.2),
                            7.45,
                            7.58,
                            (0.72, 0.46, 0.12, 0.15) if x else "#5A3A22",
                        )
                        for x in (-4.9, 0, 4.9)
                    ]
                )(0)
                if False
                else None
            )
        ]
        for i in range(4):
            with m.at(0, 0, 0, i * math.pi / 2):
                for x in (-4.9, 0, 4.9):
                    m.prism(arch(2.3, 4.4, x, 0.3, "pointed", 10, 1.5), 7.38, 7.5, W2)
                    m.prism(arch(1.6, 3.7, x, 0.3, "pointed", 10, 1.2), 7.45, 7.6, G2 if x else "#5A3A22")
                m.box(-7.8, 7.2, 6.2, 7.8, 8.0, 6.6, GOLD)
                for x in (-5.6, -2.8, 0, 2.8, 5.6):
                    m.prism(arch(1.7, 3.2, x, 7.0, "pointed", 8, 1.0), 7.0, 7.2, G2)
                    m.prism(arch(1.1, 2.6, x, 7.0, "pointed", 8, 0.8), 7.1, 7.3, "#5A3A22")
                m.box(-7.6, 7.0, 10.6, 7.6, 7.7, 11.1, GOLD)
                [kiosk(m, x, 6.6, 11.1, 1.1, 1.0, GOLD, GOLD, 6) for x in (-4.4, -2.2, 0, 2.2, 4.4)]
        m.box(-7.1, -7.1, 6.4, 7.1, 7.1, 10.8, G2)
        m.box(-4.0, -4.0, 11, 4.0, 4.0, 13.8, G2)
        m.box(-4.5, -4.5, 13.6, 4.5, 4.5, 14.1, GOLD)
        V = []
        F = []
        k = 64
        for j in range(13):
            t = j / 12
            rr = 4.0 * (math.cos(t * math.pi / 2) ** 0.75) * (1 + 0.12 * math.sin(min(1, t * 1.7) * math.pi))
            for i in range(k):
                a = TAU * i / k
                q = max(rr, 0.1) * (1 + 0.028 * math.cos(a * 16))
                V.append((q * math.cos(a), q * math.sin(a), 14.1 + 5.0 * t))
        for j in range(12):
            for i in range(k):
                F.append((j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i))
        m.add(V, F, GOLD, True)
        m.finial(0, 0, 18.9, 3.4, GOLD)
        [kiosk(m, sx * 6.3, sy * 6.3, 10.9, 2.5, 2.0, GOLD, GOLD, 8) for sx in (-1, 1) for sy in (-1, 1)]
    m.box(-2.6, 7.5, -2.4, 2.6, R - 1.4, 0, W)
    m.box(-3.6, R - 4.2, -2.4, 3.6, R - 1.0, 0.06, W)
    [m.box(s * 2.45 - 0.08, 7.9, 0.0, s * 2.45 + 0.08, R - 4.4, 0.95, W2) for s in (-1, 1)]
    for s in (-1, 1):
        for y in (10, 14.4, 18.8, 23.2, 27.6, 32):
            m.cyl(s * 2.45, y, 0, 3.0, 0.1, GOLD, 6)
            m.lathe([(0.12, 3), (0.34, 3.2), (0.34, 3.8), (0.05, 4.2)], "#FFE9B8", 8, s * 2.45, y)
    [person(m, m.rng.uniform(-1.8, 1.8), m.rng.uniform(9, 35)) for i in range(16)]
    for i in range(24):
        a = math.radians(m.rng.uniform(-205, 25))
        r = m.rng.uniform(r0 + 0.4, R - 4.0)
        person(m, r * math.cos(a), r * math.sin(a))
    return m, R


def varanasi():
    """The ghats: temples and houses above steps that run into the Ganga."""
    m = new(0, -1.4)
    R = m.R = 30
    S, S2 = "#C9A97E", "#B08F66"
    water(m, R, -1.4, "#5E7F78")
    N = 13
    yf = 9.0

    def clip(y, z0, z1, c, c2=None):
        P = [p for p in disc_patch(R - 0.15, -R, R, -R, R, 90) if p[1] <= y]
        ys = math.sqrt(max(0, (R - 0.15) ** 2 - y * y))
        P = [p for p in P if p[1] < y - 0.01]
        P = (
            [(ys, y)]
            + [(-ys, y)]
            + sorted([p for p in P], key=lambda p: (math.atan2(p[1], p[0]) - math.atan2(y, -ys)) % TAU)
        )
        k = len(P)
        m.add(
            [(a, b, h) for h in (z0, z1) for a, b in P],
            [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)] + [tuple(range(k, 2 * k))],
            c,
        )

    for i in range(N):
        clip(
            yf - i * 1.12,
            -3 if i == 0 else -1.6 + (i - 1) * 0.62,
            -1.0 + i * 0.62,
            (S, "#D8BD94", S2)[(i // 2) % 3] if i % 4 else "#B4654B",
        )
    top = -1.0 + (N - 1) * 0.62
    yt = yf - (N - 1) * 1.12
    m.z0 = top

    def house(x, y, w, d, h, c, rows=3, cols=4, dome=False, tr="#EDE1CB"):
        m.box(x - w / 2, y - d / 2, top - 1, x + w / 2, y + d / 2, top + h, c)
        with m.at(x, y, 0):
            windows(
                m,
                -w / 2 + 0.3,
                w / 2 - 0.3,
                top + 0.6,
                top + h - 0.5,
                cols,
                rows,
                d / 2,
                "#4A3A32",
                tr,
                "round",
                0.44,
            )
            m.box(-w / 2 - 0.25, -d / 2 - 0.25, top + h, w / 2 + 0.25, d / 2 + 0.25, top + h + 0.35, tr)
        if dome:
            kiosk(m, x - w / 2 + 1.1, y + d / 2 - 1.1, top + h + 0.35, 2.0, 1.7, tr, c, 8)
            kiosk(m, x + w / 2 - 1.1, y + d / 2 - 1.1, top + h + 0.35, 2.0, 1.7, tr, c, 8)

    house(-15.5, yt - 6, 8.5, 6, 9.5, "#C9785A", 3, 4, True)
    house(16.2, yt - 5.6, 8, 6, 8.2, "#D8A65C", 3, 4, True)
    house(-6.6, yt - 10.5, 7, 6, 11, "#B98C74", 4, 3)
    house(6.8, yt - 11, 7.5, 6, 12.2, "#A9614A", 4, 3, True)
    house(-21.5, yt - 1.4, 5, 4.6, 6.2, "#7FA0A8", 2, 2)
    house(22, yt - 1.2, 5, 4.4, 6.8, "#C98A9A", 2, 2)
    with m.at(0, yt - 4.2, 0):
        m.slab(0, 0, 7, 7, top - 1, top + 1.2, "#B4654B")
        m.slab(0, 0, 4.6, 4.6, top + 1.2, top + 4.6, "#C2583F")
        m.prism(arch(1.7, 2.6, 0, top + 1.3, "round", 10), 2.3, 2.45, "#3A2A28")
        spire(m, 0, 0, top + 4.6, 2.35, 8.4, "#C2583F", 20, 8, 8)
        [spire(m, sx * 2.4, sy * 2.4, top + 1.2, 0.9, 4.2, "#D8A65C", 10, 0, 5) for sx in (-1, 1) for sy in (-1, 1)]
    with m.at(-9.4, yt - 2.0, 0):
        m.slab(0, 0, 3.6, 3.6, top - 1, top + 2.6, "#EFE4CF")
        spire(m, 0, 0, top + 2.6, 1.7, 5.6, "#EFE4CF", 16, 6, 6)
    with m.at(9.8, yt - 1.8, 0):
        m.slab(0, 0, 3.4, 3.4, top - 1, top + 2.3, "#D8A65C")
        spire(m, 0, 0, top + 2.3, 1.55, 5.0, "#D8A65C", 16, 6, 6)
    m.cyl(3.9, yt - 1.2, top, top + 7.5, 0.08, "#8A6B4A", 6)
    m.add(
        [(3.9, yt - 1.2, top + 7.4), (6.2, yt - 1.0, top + 6.5), (3.9, yt - 1.2, top + 5.7)],
        [(0, 1, 2), (2, 1, 0)],
        "#F08A24",
    )
    hs = lambda y: -1.0 + 0.62 * max(0, min(N - 1, int((yf - y) / 1.12)))
    for x, i, c in (
        (-13, 2, "#E8772E"),
        (-7, 4, "#F2D25A"),
        (-2.4, 1, "#D6455A"),
        (5.4, 3, "#E8772E"),
        (11.5, 1, "#F1ECE2"),
        (16.8, 4, "#E8A33B"),
        (-18.5, 5, "#D6455A"),
    ):
        y = yf - i * 1.12 - 0.56
        m.z0 = hs(y - 0.1)
        umbrella(m, x, y, c, 1.6, 2.2)
        m.slab(x, y, 1.8, 0.9, m.z0, m.z0 + 0.35, "#8A6B4A")
    for i in range(40):
        x = m.rng.uniform(-20, 20)
        y = yf - m.rng.randrange(0, 11) * 1.12 - 0.5
        m.z0 = hs(y - 0.05)
        (person(m, x, y) if x * x + y * y < 27**2 else 0)
    boat(m, -14, 15, 0.15, "#7B4A2C", 8)
    boat(m, -4.5, 13, 0.1, "#3B6EA8", 8, "#E9B44C")
    boat(m, 7, 14.5, -0.12, "#8C2F2A", 8)
    boat(m, 16, 14, 0.3, "#2F8F78", 7)
    boat(m, -8, 21, 0.4, "#5A3A2A", 8, "#F1ECE2")
    boat(m, 5, 22.5, -0.3, "#7B4A2C", 7)
    boat(m, 14, 20, -0.6, "#E8A33B", 7)
    for i in range(16):
        x = m.rng.uniform(-18, 18)
        y = m.rng.uniform(10.5, 25)
        (
            (
                m.lathe([(0.05, 0), (0.34, 0.05), (0.36, 0.18), (0.2, 0.2)], "#C9785A", 8, x, y, m.zw)
                or m.lathe([(0.12, 0.15), (0.13, 0.3), (0.02, 0.6)], "#FFC14A", 6, x, y, m.zw)
            )
            if x * x + y * y < 27**2
            else 0
        )
    return m, R


PLACES.update(
    jaipur=jaipur,
    agra=agra,
    kolkata=kolkata,
    chennai=chennai,
    bengaluru=bengaluru,
    pune=pune,
    amritsar=amritsar,
    varanasi=varanasi,
)


def block(m, x, y, w, d, h, c, tr="#E9E2D4", floors=None, kind=0, glass="#4E5A62"):
    """an ordinary city building: balconies, water tanks, a dish"""
    g = m.rng
    z = m.z0
    m.box(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h, c)
    n = floors or max(2, int(h / 3.1))
    k = max(2, int(w / 2.6))
    kd = max(2, int(d / 2.6))
    for f in range(4):
        W, D, K = (w, d, k) if f % 2 == 0 else (d, w, kd)
        with m.at(x, y, 0, f * math.pi / 2):
            if kind == 1:
                for j in range(n):
                    zz = z + (j + 0.5) * h / n
                    m.box(
                        -W / 2 + 0.25, D / 2, zz - h / n * 0.30, W / 2 - 0.25, D / 2 + 0.06, zz + h / n * 0.30, glass
                    )
            else:
                for j in range(n):
                    zz = z + j * h / n
                    for i in range(K):
                        cx = -W / 2 + (i + 0.5) * W / K
                        if (i + j * 0) % 3 == 1 and f == 0 and kind == 0:
                            m.box(cx - W / K * 0.42, D / 2, zz + 0.1, cx + W / K * 0.42, D / 2 + 0.9, zz + 0.25, tr)
                            m.box(
                                cx - W / K * 0.42,
                                D / 2 + 0.8,
                                zz + 0.25,
                                cx + W / K * 0.42,
                                D / 2 + 0.9,
                                zz + 1.1,
                                tr,
                            )
                            m.box(cx - 0.5, D / 2, zz + 0.25, cx + 0.5, D / 2 + 0.06, zz + 2.3, glass)
                        else:
                            m.box(cx - 0.52, D / 2, zz + 0.95, cx + 0.52, D / 2 + 0.07, zz + 2.35, glass)
                            m.box(cx - 0.65, D / 2, zz + 2.35, cx + 0.65, D / 2 + 0.28, zz + 2.5, tr)
    m.box(x - w / 2 - 0.15, y - d / 2 - 0.15, z + h, x + w / 2 + 0.15, y + d / 2 + 0.15, z + h + 0.7, c)
    m.box(
        x - w / 2 + 0.25, y - d / 2 + 0.25, z + h + 0.45, x + w / 2 - 0.25, y + d / 2 - 0.25, z + h + 0.72, "#B9B2A6"
    )
    q = z + h + 0.7
    if kind != 1:
        for i in range(g.randint(1, 2)):
            a, b = x + g.uniform(-w * 0.3, w * 0.3), y + g.uniform(-d * 0.3, d * 0.3)
            [m.cyl(a + u, b + v, q, q + 1.0, 0.05, "#6B6257", 4) for u in (-0.5, 0.5) for v in (-0.5, 0.5)]
            m.lathe(
                [(0.75, 1.0), (0.78, 2.2), (0.6, 2.5), (0.2, 2.6)],
                g.choice(("#1F2226", "#1F2226", "#E9E2D4", "#3B6EA8")),
                10,
                a,
                b,
                q,
            )
        m.box(x - w * 0.12, y - d * 0.34, q, x + w * 0.14, y - d * 0.08, q + 2.5, c)
    else:
        m.box(x - w * 0.25, y - d * 0.25, q, x + w * 0.25, y + d * 0.25, q + 1.8, "#8E979F")


def skyline(seed=1, style=0):
    """A city of ordinary buildings with a metro line, for places without a landmark here."""
    def f():
        m = new()
        m.rng = random.Random(seed)
        R = m.R = 34
        g = m.rng
        ground(m, R, c="#A8A79C")
        C = ("#E3CFAE", "#D9A98C", "#C9D0C4", "#E9DEC9", "#B9C6CE", "#D8B7A0", "#EAD9A8", "#C4A7A0")
        patch(m, disc_patch(R - 0.3, -R, R, 8.6, 14.6), 0.05, "#5F6266")
        [
            patch(m, [(x - 1.1, 11.5), (x + 1.1, 11.5), (x + 1.1, 11.75), (x - 1.1, 11.75)], 0.08, "#E9E3D6")
            for x in range(-30, 31, 5)
        ]
        patch(m, disc_patch(R - 0.3, -R, R, 20.5, R), 0.05, "#79A04F")
        if style == 1:
            for x, y, w, d, h, k in (
                (-13, -3, 9, 8, 30, 1),
                (-2, -8, 8, 8, 37, 1),
                (9.5, -3, 9, 7.5, 27, 1),
                (20, -8, 8, 8, 20, 0),
                (-23, -7, 8, 8, 17, 0),
                (3, 3, 6.5, 5.5, 13, 1),
                (-10, -17, 9, 7, 24, 0),
                (10, -17, 9, 7, 27, 1),
                (0, -25, 9, 7, 19, 0),
                (-19, -19, 7, 7, 15, 0),
                (20, -19, 7, 7, 16, 0),
            ):
                block(
                    m,
                    x,
                    y,
                    w,
                    d,
                    h,
                    C[g.randrange(8)] if k == 0 else ("#6E8796", "#7F97A3", "#5F7684")[g.randrange(3)],
                    kind=k,
                    glass="#9FC1CF" if k else "#4E5A62",
                )
        else:
            for x, y, w, d, h in (
                (-20, 1, 8, 8, 13),
                (-10.5, 0, 7.5, 8, 18),
                (-1.4, 1.5, 7, 6, 11.5),
                (7.5, 0, 8, 8, 20.5),
                (17.6, 1, 8, 8, 14.5),
                (-26.5, -7, 6, 7, 9),
                (-15, -10, 9, 7, 22),
                (-4, -9, 8, 7, 25),
                (6.5, -11, 9, 8, 17),
                (17, -10, 8, 8, 23),
                (26, -7, 6, 7, 10),
                (-9, -20, 9, 7, 15),
                (2.5, -21, 9, 7, 20),
                (14, -20, 8, 7, 13.5),
                (-20, -19, 7, 6, 12),
            ):
                block(m, x, y, w, d, h, C[g.randrange(8)])
        # metro line on pillars, with a train
        m.box(-28.2, 15.6, 7.4, 28.2, 19.0, 8.2, "#C9C4B8")
        m.box(-28.2, 15.5, 8.2, 28.2, 15.8, 9.0, "#DCD7CC")
        m.box(-28.2, 18.8, 8.2, 28.2, 19.1, 9.0, "#DCD7CC")
        [m.lathe([(1.5, 0), (0.85, 0.8), (0.8, 6.0), (1.5, 7.4)], "#C9C4B8", 10, x, 17.3) for x in range(-24, 25, 8)]
        x0 = -15 + seed % 9
        for i in range(4):
            a = x0 + i * 7.6
            m.box(a, 16.1, 8.6, a + 7.3, 18.5, 11.6, "#E9EBEC")
            m.box(a + 0.1, 16.04, 9.7, a + 7.2, 18.56, 10.9, "#2C353B")
            m.box(a, 16.03, 8.9, a + 7.3, 18.57, 9.25, ("#D6455A", "#2F6FB0", "#2F8F78", "#E8A33B")[seed % 4])
        m.prism([(x0 - 1.3, 8.6), (x0, 8.6), (x0, 11.6), (x0 - 0.5, 11.5)], 16.2, 18.4, "#E9EBEC")
        for i in range(9):
            x = -27 + i * 6.6
            (
                rickshaw(m, x, 13.2, 0, 1.25)
                if i % 2
                else taxi(m, x, 9.9, math.pi, ("#F1ECE2", "#3B6EA8", "#D6455A", "#4B4F57")[i % 4])
            )
        m.box(9, 9.0, 0.6, 17.6, 11.3, 4.2, "#2F8F78")
        m.box(9.2, 8.9, 2.1, 17.4, 11.4, 3.6, "#2C353B")
        [
            tree(m, x, y, g.uniform(4.6, 7))
            for x, y in (
                (-24, 22.6),
                (-16, 24.5),
                (-8, 23),
                (-1, 26),
                (6, 23.4),
                (13, 25.4),
                (21, 22.8),
                (-11, 29.4),
                (10, 30),
                (-29.5, 3),
                (29.6, 3),
                (0, 31.5),
            )
        ]
        [lamp(m, x, 7.8, 6, arms=2) for x in range(-24, 25, 12)]
        m.bar((25, -15, 0), (25, -15, 30), 0.16, "#C8443B")
        [
            m.bar(
                (25 + u * 2.2 * (1 - h / 30), -15 + v * 2.2 * (1 - h / 30), h),
                (25 + u * 2.2 * (1 - (h + 3) / 30), -15 + v * 2.2 * (1 - (h + 3) / 30), h + 3),
                0.09,
                "#C8443B" if (h // 6) % 2 else "#F1ECE2",
            )
            for h in range(0, 30, 3)
            for u in (-1, 1)
            for v in (-1, 1)
        ]
        scatter(m, 24, lambda x, y: person(m, x, y), lambda x, y: 4.8 < y < 8.2 or 20.8 < y < 29)
        return m, R

    return f


def lucknow():
    """Rumi Darwaza."""
    m = new()
    R = m.R = 30
    S, S2, D = "#E1CFAB", "#CDB88F", "#B0986E"
    ground(m, R, c="#BBAE96")
    patch(m, disc_patch(R - 0.3, -6, 6, -R, R), 0.05, "#83807D")
    for q in (-1, 1):
        f = 0 if q > 0 else math.pi
        with m.at(0, 0, 0, f):
            if q > 0:
                # the great half dome: rings of petals leaning out
                n = 30
                for k, (r0, r1, y0, y1, c) in enumerate(
                    ((9.0, 10.6, 3.2, 4.6, S), (10.4, 12.0, 4.6, 5.8, S2), (11.8, 13.6, 5.8, 6.8, S))
                ):
                    V = []
                    F = []
                    for i in range(n + 1):
                        a = math.pi * i / n
                        ca, sa = math.cos(a), math.sin(a)
                        zs = 6.0
                        for rr, yy in (
                            (r0, y0),
                            (r1, y0 + 0.2),
                            (r1 + 0.35 * (i % 2), y1 + 0.4 * (i % 2)),
                            (r0 + 0.6, y1),
                        ):
                            V.append((rr * ca, yy, zs + rr * sa * 1.12))
                    for i in range(n):
                        for j in range(4):
                            b = (j + 1) % 4
                            F.append((i * 4 + j, i * 4 + b, (i + 1) * 4 + b, (i + 1) * 4 + j))
                    m.add(V, F, c)
                    [m.box(min(s * r0, s * r1), y0, 0, max(s * r0, s * r1), y1, 6.0, c) for s in (-1, 1)]
                m.prism(wall(-9.6, 0, 9.6, 17.4, [arch(6.2, 9.4, 0, 0, "pointed", 16, 3.6)]), -0.6, 1.0, S, side=S2)
                [m.prism(arch(1.6, 2.8, -6.8 + i * 2.7, 10.6, "pointed", 8, 1.0), 1.0, 1.12, D) for i in range(6)]
                [
                    m.prism(arch(1.7, 3.0, s * 5.6, 1 + q_ * 4.4, "pointed", 8, 1.1), 1.0, 1.12, D)
                    for s in (-1, 1)
                    for q_ in (0, 1)
                ]
                for i in range(15):
                    a = math.pi * (i + 0.5) / 15
                    m.lathe(
                        [(0.05, 0), (0.36, 0.3), (0.30, 0.8), (0.05, 1.2)],
                        D,
                        8,
                        13.9 * math.cos(a),
                        6.6,
                        6 + 13.9 * 1.12 * math.sin(a) - 0.4,
                    )
            else:
                m.prism(wall(-10.5, 0, 10.5, 18.6, [arch(6.2, 9.4, 0, 0, "pointed", 16, 3.6)]), 0.6, 5.0, S, side=S2)
                [
                    m.prism(arch(2.2, 4.2, s * 7, 1.2 + q_ * 7, "pointed", 10, 1.5), 5.0, 5.15, D)
                    for s in (-1, 1)
                    for q_ in (0, 1)
                ]
    m.box(-10.8, -5.2, 18.6, 10.8, 3.0, 19.4, S2)
    m.box(-6, -4.2, 19.4, 6, 2.2, 20.8, S)
    kiosk(m, 0, -1, 20.8, 5.6, 4.8, S, S2, 8)
    [kiosk(m, s * 7.6, -1, 19.4, 2.6, 2.6, S, S2, 8) for s in (-1, 1)]
    for s in (-1, 1):
        x = s * 17.2
        for r, z0, z1 in ((4.6, 0, 6.6), (3.9, 6.6, 12.4), (3.2, 12.4, 17.4)):
            m.lathe(
                [(r, z0), (r, z1 - 0.5), (r + 0.5, z1 - 0.35), (r + 0.5, z1)],
                S,
                8,
                x,
                1.0,
                rot=math.pi / 8,
                smooth=False,
            )
            for i in range(8):
                a = TAU * i / 8
                with m.at(x + r * 0.924 * math.cos(a), 1 + r * 0.924 * math.sin(a), 0, a - math.pi / 2):
                    m.prism(arch(r * 0.42, (z1 - z0) * 0.62, 0, z0 + 0.5, "pointed", 8, r * 0.26), -0.05, 0.08, D)
        kiosk(m, x, 1, 17.4, 5.0, 3.2, S, S2, 8)
        m.box(min(s * 10, s * 13.2), -3.2, 0, max(s * 10, s * 13.2), 2.6, 9, S)
        m.box(min(s * 21, s * 28.4), -1, 0, max(s * 21, s * 28.4), 1, 4.4, S2)
        merlons(m, (s * 21.4, 0, 0), (s * 28, 0, 0), 4.4, S, 1, 1.1, 0.5, 0.4)
    [
        tree(m, x, y, m.rng.uniform(5.5, 8))
        for x, y in (
            (-22, 10),
            (23, 9),
            (-25, 4.4),
            (25.6, 4.4),
            (-19, 17),
            (19, 17.6),
            (-18, -12),
            (18, -12),
            (-11, -22),
            (12, -22),
            (-24, -9),
            (24, -10),
        )
    ]
    [lamp(m, s * 7.6, y, 5.2, arms=2) for s in (-1, 1) for y in (13, 21)]
    for x, y, r in ((-3, 12, 1.5), (3, 18.6, -1.6), (-3.2, 24, 1.6), (2.6, -14, -1.5)):
        rickshaw(m, x, y, r, 1.2)
    with m.at(9.6, 17, 0, 0.5, 1.2):
        m.box(-1.2, -0.7, 0.8, 0.9, 0.7, 1.0, "#7B4A2C")
        [m.bar((q * 0.9 - 0.1, w, 1), (q * 0.9 - 0.1, w, 2.5), 0.05, "#5A4634") for q in (-1, 1) for w in (-0.6, 0.6)]
        m.prism([(-1.2, 2.45), (1.0, 2.45), (0.8, 2.8), (-1.0, 2.8)], -0.75, 0.75, "#C8443B")
        m.lathe([(0.2, 0), (0.42, 0.5), (0.38, 1.2), (0.1, 1.5)], "#6E4A33", 8, 2.3, 0, 0.7, sx=1.7)
        m.lathe([(0.12, 0), (0.18, 0.6), (0.12, 0.8)], "#6E4A33", 7, 3.1, 0, 1.7)
        [m.cyl(2.3 + q * 0.45, w, 0, 0.9, 0.07, "#5A3A2A", 5) for q in (-1, 1) for w in (-0.2, 0.2)]
    scatter(m, 24, lambda x, y: person(m, x, y), lambda x, y: 9 < y < 26 and abs(x) < 13)
    return m, R


def ahmedabad():
    """Teen Darwaza, with a market below and kites above."""
    m = new()
    R = m.R = 21
    S, S2, D = "#C99A5F", "#B4854C", "#7A5630"
    ground(m, R, c="#C2AE8C")
    patch(m, disc_patch(R - 0.3, -R, R, -9, -4.6), 0.05, "#83807D")
    m.box(-11.6, -3.2, 0, 11.6, 4.0, 0.5, S2)
    z = 0.5
    m.prism(
        wall(
            -10.6,
            z,
            10.6,
            10.2,
            [
                arch(4.0, 6.8, -6.5, z, "pointed", 14, 2.7),
                arch(5.0, 8.0, 0, z, "pointed", 16, 3.2),
                arch(4.0, 6.8, 6.5, z, "pointed", 14, 2.7),
            ],
        ),
        -2.2,
        2.6,
        S,
        side=S2,
    )
    for f in (0, math.pi):
        with m.at(0, 0.2 if f == 0 else 0.2, 0, f):
            for x, w, h in ((-6.5, 4, 6.8), (0, 5, 8), (6.5, 4, 6.8)):
                a = arch(w, h, x, z, "pointed", 14, w * 0.66)
                b = arch(w + 0.8, h + 0.5, x, z, "pointed", 14, w * 0.7)
                m.prism([b[0]] + b[2:][::-1] + [b[1], a[1]] + a[2:] + [a[0]], 2.35, 2.62, S2)
            for x in (-3.5, 3.5, -9.6, 9.6):
                m.lathe(
                    [
                        (1.0, z),
                        (1.0, z + 1.2),
                        (0.72, z + 1.6),
                        (0.72, z + 3.2),
                        (0.95, z + 3.5),
                        (0.7, z + 3.8),
                        (0.7, z + 6.4),
                        (0.95, z + 6.7),
                        (0.66, z + 7.0),
                        (0.62, z + 9.4),
                        (0.95, z + 9.8),
                    ],
                    S2,
                    12,
                    x,
                    2.4,
                )
                m.prism(arch(0.62, 1.5, x, z + 4.4, "round", 6), 2.95, 3.16, D)
            m.box(-10.8, 2.2, 8.9, 10.8, 2.72, 9.2, S2)
    m.box(-11, -2.5, 10.2, 11, 2.9, 10.7, S2)
    merlons(m, (-10.8, 2.7, 0), (10.8, 2.7, 0), 10.7, S, 0.9, 1.1, 0.4, 0.35)
    merlons(m, (-10.8, -2.3, 0), (10.8, -2.3, 0), 10.7, S, 0.9, 1.1, 0.4, 0.35)
    [kiosk(m, x, 0.2, 10.7, 2.6, 2.2, S, S2, 8) for x in (-8.6, 8.6)]
    kiosk(m, 0, 0.2, 10.7, 3.6, 2.9, S, S2, 8)
    for i, (x, y) in enumerate(
        ((-13, 7), (-9.4, 9.4), (-14.6, 11), (9.6, 9), (13.2, 7), (14.4, 11.2), (-6, 13.4), (6.4, 13.6))
    ):
        c = ("#D6455A", "#E8A33B", "#2F8F78", "#3B6EA8", "#C44B8A", "#F2D25A", "#7A3E8E", "#E86A8C")[i]
        with m.at(x, y, 0, math.atan2(-y, -x) - math.pi / 2 + 0.2):
            m.box(-1.3, -0.8, 0, 1.3, 0.8, 0.9, "#7B5A3C")
            [m.cyl(q, w, 0, 2.4, 0.05, "#5A4634", 5) for q in (-1.4, 1.4) for w in (-1, 1)]
            m.add(
                [(-1.6, -1.2, 2.5), (1.6, -1.2, 2.5), (1.6, 1.4, 2.1), (-1.6, 1.4, 2.1)],
                [(0, 1, 2, 3), (3, 2, 1, 0)],
                c,
            )
            [
                m.box(
                    -1.1 + q * 0.58,
                    -0.6 + w * 0.6,
                    0.9,
                    -0.7 + q * 0.58,
                    -0.15 + w * 0.6,
                    1.2,
                    ("#F0B83E", "#E2705A", "#5FA65A", "#E79AAE")[(q + w + i) % 4],
                )
                for q in range(4)
                for w in range(2)
            ]
    [
        tree(m, x, y, m.rng.uniform(4.6, 6.4))
        for x, y in ((-16.5, 1), (16.8, 0.6), (-15.4, -11), (15.6, -11.4), (-8, -14.6), (8, -15), (0, -17.4))
    ]
    rickshaw(m, -2.6, 8.4, 1.4, 1.0)
    rickshaw(m, 3.0, 16, -1.4, 1.0)
    rickshaw(m, -8, -6.8, 0, 1.0)
    rickshaw(m, 5, -6.6, 3.1, 1.0)
    # kites, because it is Ahmedabad
    for x, y, h, c in (
        (-9, 3, 17.6, "#D6455A"),
        (5, -4, 18.6, "#3B6EA8"),
        (11.6, 2, 16.4, "#2F8F78"),
        (-3, 5, 19.6, "#F2B51D"),
    ):
        m.add(
            [(x, y, h + 1.1), (x + 0.9, y + 0.1, h), (x, y, h - 1.1), (x - 0.9, y - 0.1, h)],
            [(0, 1, 2, 3), (3, 2, 1, 0)],
            c,
        )
        m.add([(x, y, h - 1.0), (x + 0.35, y, h - 1.7), (x - 0.35, y, h - 1.7)], [(0, 1, 2), (2, 1, 0)], "#F1ECE2")
    scatter(m, 24, lambda x, y: person(m, x, y), lambda x, y: 4.6 < y < 18 and abs(x) < 8)
    return m, R


def srinagar():
    """Dal Lake: a houseboat, shikaras and lotus, under the mountains."""
    m = new(0, 0)
    m.zw = 0
    R = m.R = 22
    water(m, R, 0, "#3F8C8E")
    g = m.rng
    n = 38
    # mountains along the back
    for row, (r0, hh, c, snow) in enumerate(((R - 0.6, 13.5, "#7E93A6", 8.4), (R - 4.4, 7.2, "#5F7F63", 99))):
        V = []
        F = []
        k = 7
        for i in range(n + 1):
            a = math.radians(186 + 168 * i / n)
            H = (
                hh
                * (0.55 + 0.28 * math.sin(i * 0.9 + row * 2) + 0.17 * math.sin(i * 2.3 + 1) + g.uniform(-0.05, 0.05))
                * math.sin(math.pi * min(1, max(0, (i + 0.6) / (n + 1.2)))) ** 0.45
            )
            for j in range(k):
                t = j / (k - 1)
                rr = r0 - (3.6 if row == 0 else 3.2) * t
                V.append(
                    (
                        rr * math.cos(a),
                        rr * math.sin(a),
                        max(
                            -0.4,
                            H * (1 - t) ** 1.25 + (g.uniform(-0.4, 0.4) if 0 < j < k - 1 else 0) - 0.4 * (t == 1),
                        ),
                    )
                )
        for i in range(n):
            for j in range(k - 1):
                F.append((i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1))
        F += [f[::-1] for f in F]
        m.add(
            V,
            F,
            (lambda s, c: (lambda f: lin("#F4F6F8") if f.calc_center_median().z > s else lin(c)))(snow, c),
            jit=0.06,
        )
    # houseboat
    with m.at(-3.4, -1.4, 0, -0.06):
        WD = "#8A5A34"
        W2 = "#A9713F"
        m.prism([(-9.6, 0.9), (-8.6, -0.3), (8.6, -0.3), (9.6, 0.9)], -2.5, 2.5, "#5A3A22")
        m.box(-7.4, -2.2, 0.9, 7.0, 2.2, 3.7, WD)
        windows(m, -7, 6.6, 1.3, 3.5, 9, 1, 2.2, "#3A2A20", "#E7C98E", "round", 0.5)
        m.box(-8.4, -2.7, 3.7, 8.0, 2.7, 3.95, W2)
        [m.cyl(x, y, 0.9, 3.7, 0.09, W2, 6) for x in (7.7, 9.0) for y in (-2.2, 0, 2.2)]
        m.prism([(-7.8, 3.95), (7.4, 3.95), (6.6, 4.9), (-7.0, 4.9)], -2.2, 2.2, "#6E4A2C")
        m.box(7.0, -2.4, 0.7, 9.3, 2.4, 0.9, W2)
        [m.box(-8 + i * 0.62, 2.62, 3.45, -7.7 + i * 0.62, 2.74, 3.7, "#E7C98E") for i in range(26)]

    def shikara(x, y, rz, c):
        with m.at(x, y, 0, rz):
            V = []
            F = []
            q = 11
        with m.at(x, y, 0, rz):
            for i in range(q):
                t = i / (q - 1) * 2 - 1
                w = 0.72 * (1 - abs(t) ** 2.2) + 0.015
                z = 0.34 + 1.0 * abs(t) ** 4
                V += [(t * 4.2, -w, z), (t * 3.9, -w * 0.6, -0.1), (t * 3.9, w * 0.6, -0.1), (t * 4.2, w, z)]
            for i in range(q - 1):
                a = i * 4
                F += [(a, a + 1, a + 5, a + 4), (a + 1, a + 2, a + 6, a + 5), (a + 2, a + 3, a + 7, a + 6)]
            m.add(V, F + [f[::-1] for f in F], "#C99A5F")
            [m.cyl(u, v, 0.3, 1.75, 0.045, "#E7C98E", 5) for u in (-1.2, 1.2) for v in (-0.55, 0.55)]
            m.box(-1.45, -0.7, 1.72, 1.45, 0.7, 1.86, c)
            m.box(-1.45, 0.62, 1.42, 1.45, 0.7, 1.74, "#F2D25A")
            m.box(-1.45, -0.7, 1.42, 1.45, -0.62, 1.74, "#F2D25A")
            m.box(-0.9, -0.5, 0.2, 0.7, 0.5, 0.55, "#D6455A")
            m.z0 = 0.35
            person(m, -2.6, 0, 1.4)
            m.z0 = 0

    shikara(4.5, 7.2, 0.35, "#D6455A")
    shikara(-6.4, 9.6, -0.25, "#E8A33B")
    shikara(9.8, 2.6, 0.9, "#2F8F78")
    shikara(1.2, 13.8, 0.05, "#3B6EA8")
    for i in range(46):
        a = g.uniform(0, TAU)
        r = g.uniform(8, R - 1.6)
        x, y = r * math.cos(a), r * math.sin(a)
        if (
            y > 4
            and min(math.hypot(x - u, y - v) for u, v in ((4.5, 7.2), (-6.4, 9.6), (9.8, 2.6), (1.2, 13.8))) > 3.6
        ):
            m.lathe([(0.05, 0.02), (g.uniform(0.3, 0.55), 0.05)], "#5C8A42", 9, x, y, cap=True)
            (
                m.lathe([(0.05, 0.05), (0.2, 0.18), (0.12, 0.34), (0.02, 0.36)], "#E98BB0", 7, x, y)
                if i % 3 == 0
                else 0
            )
    [
        m.lathe([(2.6 - 0.3 * i, -0.4), (2.4 - 0.3 * i, 0.35)], "#6E8F4F", 14, x, y) or tree(m, x, y, h, c=c)
        for i, (x, y, h, c) in enumerate(
            ((12.6, -6.4, 6.6, "#C8642E"), (-15.6, -5.2, 6.2, "#D98A2E"), (15.8, 4.4, 4.6, "#B9502C"))
        )
    ]
    m.zw = 0
    return m, R


def visakhapatnam():
    """INS Kursura, the submarine that became a museum on the beach."""
    m = new(0, -0.9)
    R = m.R = 31
    H, H2, RD = "#4B5560", "#39424B", "#8C2F2A"
    water(m, R, -0.9, "#2F86A0")
    quay(m, R, 12.5, -2.6, 0, "#E1CE9F", "#CBB581")
    patch(m, disc_patch(R - 0.5, -R, R, -R, -9), 0.05, "#79A04F")
    patch(m, disc_patch(R - 0.4, -R, R, -13.4, -9.4), 0.08, "#6F7276")
    V = []
    F = []
    n = 20
    L = 44
    k = 25
    for i in range(k):
        t = i / (k - 1)
        x = -L / 2 + L * t
        r = 3.5 * min(
            1,
            (1 - (1 - min(1, t / 0.16)) ** 2.2) ** 0.5 + 0.03,
            (1 - (1 - min(1, (1 - t) / 0.30)) ** 2.2) ** 0.62 + 0.03,
        )
        for j in range(n):
            a = TAU * j / n
            V.append((x, r * math.cos(a), 5.0 + r * 1.05 * math.sin(a)))
    F = [
        (i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n)
        for i in range(k - 1)
        for j in range(n)
    ]
    with m.at(0, 2, 0, -0.10):
        m.add(
            V,
            F + [tuple(range(n)), tuple((k - 1) * n + j for j in range(n))[::-1]],
            lambda f: lin(H) if f.calc_center_median().z > 4.2 else lin(RD),
            True,
        )
        m.box(-14, -1.0, 8.3, 13, 1.0, 8.75, H2)
        m.prism([(-5.2, 8.6), (5.6, 8.6), (4.6, 13.2), (-4.0, 13.2)], -1.05, 1.05, H)
        m.box(-4.4, -1.25, 13.2, 4.9, 1.25, 13.6, H2)
        [m.cyl(x, 0, 13.4, h, 0.14, "#9AA3AB", 6) for x, h in ((-1.8, 17.2), (-0.4, 18.8), (1.2, 16.4))]
        m.text("S20", 1.9, 0, 1.2, 10.2, "#F1ECE2", 0.12, BOLD)
        m.box(-22.5, -0.18, 2.2, -19.4, 0.18, 8.4, H2)
        m.box(-22, -3.2, 4.8, -19.6, 3.2, 5.1, H2)
        [
            (
                m.prism([(-1.1, 0), (1.1, 0), (1.9, 2.6), (-1.9, 2.6)], -2.9, 2.9, "#C9C4B8")
                if 0
                else m.box(x - 0.7, -2.8, 0, x + 0.7, 2.8, 2.5, "#C9C4B8")
            )
            for x in (-13, -4.5, 4.5, 13)
        ]
        [m.bar((x, 0.9, 8.7), (x, 0.9, 9.8), 0.05, "#D9D2C4") for x in range(-13, 14, 2)]
        m.bar((-13, 0.9, 9.8), (13, 0.9, 9.8), 0.05, "#D9D2C4")
        for q in range(9):
            m.box(15.2 + q * 0.7, 3.0, 0, 15.9 + q * 0.7, 4.6, 4.6 - q * 0.5, "#D9D2C4")
    [
        tree(m, x, y, m.rng.uniform(6.5, 9), "palm")
        for x, y in ((-25, 6), (-20, 9.6), (24.5, 7), (20, 10), (-27, -3), (27, -2), (-13, 10.8), (12.6, 11))
    ]
    [
        tree(m, x, y, m.rng.uniform(5, 7))
        for x, y in ((-18, -19), (-6, -22), (7, -21), (18, -18), (-11, -26), (12, -26))
    ]
    rickshaw(m, -9, -11.6, 0, 1.3)
    taxi(m, 6, -10.6, 3.1, "#F1ECE2")
    boat(m, -10, 20, 0.3, "#3B6EA8", 7)
    boat(m, 6, 23, -0.2, "#E8772E", 7)
    boat(m, 16, 18.4, 0.6, "#2F8F78", 7)
    for x, c in ((-8, "#E8772E"), (3.4, "#D6455A"), (9.4, "#F2D25A")):
        umbrella(m, x, 9.4, c, 1.6, 2.4)
    scatter(m, 24, lambda x, y: person(m, x, y), lambda x, y: 7 < y < 12)
    return m, R


def guwahati():
    """Kamakhya Temple on its hill."""
    m = new()
    R = m.R = 24
    S, S2, RD = "#C98A5E", "#A9674A", "#8F3F33"
    ground(m, R, c="#7AA04F")
    m.lathe([(17.4, 0), (16.6, 1.5), (16.2, 1.6)], "#A89878", 48)
    m.z0 = 1.6

    def shikhara(x, y, r, h, c, n=7):
        m.lathe([(r * 1.08, 1.6), (r * 1.08, 2.4), (r, 2.6), (r, 1.6 + h * 0.30)], S2, n * 2, x, y, smooth=False)
        P = []
        V = []
        F = []
        k = n * 6
        for j in range(15):
            t = j / 14
            rr = r * 1.03 * (1 - t**2.0) ** 0.60
            for i in range(k):
                a = TAU * i / k
                q = max(rr, 0.12) * (1 + 0.055 * abs(math.cos(a * n / 2)))
                V.append((x + q * math.cos(a), y + q * math.sin(a), 1.6 + h * 0.30 + h * 0.66 * t))
        for j in range(14):
            for i in range(k):
                F.append((j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i))
        m.add(V, F, c, True)
        [
            m.lathe(
                [
                    (r * (1.03 * (1 - t * t) ** 0.6) * 1.06, 0),
                    (r * (1.03 * (1 - t * t) ** 0.6) * 1.09, 0.16),
                    (r * (1.03 * (1 - t * t) ** 0.6) * 1.04, 0.32),
                ],
                S2,
                k // 2,
                x,
                y,
                1.6 + h * 0.30 + h * 0.66 * t,
            )
            for t in (0.16, 0.33, 0.5, 0.66, 0.8)
        ]
        m.lathe([(0.7, 0), (0.95, 0.25), (0.5, 0.6)], S, 12, x, y, 1.6 + h * 0.95)
        m.finial(x, y, 1.6 + h * 0.985, 3.0, GOLD)
        for i in range(n):
            a = TAU * (i + 0.5) / n
            m.lathe(
                [(0.42, 0), (0.46, 1.4), (0.30, 2.3), (0.06, 2.9)],
                S,
                8,
                x + r * 1.10 * math.cos(a),
                y + r * 1.10 * math.sin(a),
                1.6 + h * 0.22,
            )

    shikhara(0, -6, 6.2, 19.5, RD)
    with m.at(0, 2.6, 0):
        m.box(-4.4, -3.2, 1.6, 4.4, 3.6, 6.4, S)
        V = []
        F = []
        n = 12
        [
            V.append(
                (
                    q * 4.9,
                    -3.6 if 0 else (y_ := 3.9 * math.cos(math.pi * i / n)),
                    6.2 + 2.8 * math.sin(math.pi * i / n),
                )
            )
            for q in (-1, 1)
            for i in range(n + 1)
        ]
        F = [(i, i + 1, n + 1 + i + 1, n + 1 + i) for i in range(n)] + [
            tuple(range(n + 1))[::-1],
            tuple(range(n + 1, 2 * n + 2)),
        ]
        m.add(V, F, RD, True)
        [shp for shp in ()]
        [m.finial(x, 0, 8.9, 1.6, GOLD) for x in (-3, 0, 3)]
    with m.at(0, 9.4, 0):
        m.box(-3.6, -3.6, 1.6, 3.6, 3.4, 5.4, S)
        m.prism(arch(2.2, 3.0, 0, 1.7, "round", 10), 3.4, 3.55, "#3A2A28")
        [m.prism(arch(1.2, 2.2, s * 2.4, 2.2, "round", 8), 3.4, 3.55, "#5A3A2A") for s in (-1, 1)]
        V = []
        F = []
        n = 12
        [
            V.append((q * 4.0, 3.9 * math.cos(math.pi * i / n), 5.2 + 2.3 * math.sin(math.pi * i / n)))
            for q in (-1, 1)
            for i in range(n + 1)
        ]
        F = [(i, i + 1, n + 1 + i + 1, n + 1 + i) for i in range(n)] + [
            tuple(range(n + 1))[::-1],
            tuple(range(n + 1, 2 * n + 2)),
        ]
        m.add(V, F, "#A9503F", True)
    for i in range(5):
        m.box(-2.6 - i * 0.3, 13 + i * 0.7, 0, 2.6 + i * 0.3, 13.7 + i * 0.7, 1.6 - i * 0.32, "#B9A98C")
    [shikhara(x, y, 1.9, 6.4, "#B4654B", 7) for x, y in ((-10.4, -2.4), (10.6, -3.0))]
    m.cyl(5.8, 8, 1.6, 11, 0.09, "#D9D2C4", 6)
    m.add([(5.8, 8, 10.8), (8.4, 8.2, 9.9), (5.8, 8, 9.0)], [(0, 1, 2), (2, 1, 0)], "#C8443B")
    m.z0 = 0
    [
        tree(
            m,
            (20.3 if i % 2 else 18.8) * math.cos(TAU * i / 22 + 0.1),
            (20.3 if i % 2 else 18.8) * math.sin(TAU * i / 22 + 0.1),
            m.rng.uniform(4.5, 8),
            "palm" if i % 5 == 0 else "round",
        )
        for i in range(22)
        if abs(math.sin(TAU * i / 22 + 0.1) - 1) > 0.06
    ]
    m.z0 = 1.6
    scatter(
        m,
        14,
        lambda x, y: person(m, x, y),
        lambda x, y: 12.9 > math.hypot(x, y) > 8 and y > -2 and abs(x) > 5 or (abs(x) < 2 and 13 < y < 13.2),
    )
    m.z0 = 0
    scatter(m, 10, lambda x, y: person(m, x, y), lambda x, y: abs(x) < 3.4 and y > 17.4)
    return m, R


def nagpur():
    """Deekshabhoomi."""
    m = new()
    R = m.R = 34
    W, W2, D = "#F3EEE4", "#DCD3C4", "#B9AE9D"
    ground(m, R, c="#7FA057")
    m.lathe([(25, 0), (25, 0.8), (24.6, 0.9)], "#D8CDB6", 60)
    m.lathe([(21.6, 0.9), (21.6, 1.8), (21.2, 1.9)], W2, 60)
    [
        m.lathe(
            [(0.34, 1.9), (0.26, 2.3), (0.26, 6.0), (0.42, 6.3)],
            W,
            8,
            20.2 * math.cos(TAU * i / 40),
            20.2 * math.sin(TAU * i / 40),
        )
        for i in range(40)
    ]
    m.lathe([(18.6, 1.9), (18.6, 6.3)], W2, 60)
    m.lathe([(18, 6.3), (21.4, 6.3), (21.7, 6.6), (21.4, 7.3), (18.8, 7.5)], W, 60)
    [m.cyl(20.9 * math.cos(TAU * i / 72), 20.9 * math.sin(TAU * i / 72), 7.2, 8.4, 0.09, W2, 4) for i in range(72)]
    m.lathe([(20.8, 8.3), (21.0, 8.35), (20.8, 8.5)], W, 60)
    m.lathe([(17.6, 7.4), (17.8, 8.6), (17.4, 8.9)], W2, 60)
    m.dome(0, 0, 8.8, 17.3, W, 60, 0.98, 0, 16)
    m.box(-2.6, -2.6, 25.2, 2.6, 2.6, 27.8, W2)
    m.box(-3.0, -3.0, 27.6, 3.0, 3.0, 28.2, W)
    [
        m.lathe([(r, 0), (r * 0.9, 0.4)], GOLD, 20, 0, 0, 28.4 + i * 0.85)
        for i, r in enumerate((2.3, 1.9, 1.5, 1.1, 0.7))
    ]
    m.cyl(0, 0, 28, 34.4, 0.16, GOLD, 8)
    m.finial(0, 0, 32.6, 2.0, GOLD)
    for i in range(4):
        with m.at(0, 0, 0, i * math.pi / 2):
            m.box(-4.4, 18, 0.9, 4.4, 24.4, 7.0, W)
            m.prism(arch(4.4, 5.2, 0, 1, "round", 12), 24.4, 24.55, W2)
            m.prism(arch(3.4, 4.6, 0, 1, "round", 12), 24.5, 24.65, "#6B5138")
            m.box(-4.9, 17.8, 7.0, 4.9, 24.9, 7.6, W2)
            [
                m.box(-3.6 - q * 0.25, 24.6 + q * 0.8, 0, 3.6 + q * 0.25, 25.4 + q * 0.8, 0.9 - q * 0.3, W2)
                for q in range(3)
            ]
            [m.box(s * 3.3 - 0.35, 27.4, 0, s * 3.3 + 0.35, 28.1, 9.0, W) for s in (-1, 1)]
            for h, w in ((7.4, 5.4), (8.6, 5.0), (9.8, 4.4)):
                m.prism(
                    [
                        (-w, h),
                        (-w * 0.5, h + 0.34),
                        (w * 0.5, h + 0.34),
                        (w, h),
                        (w, h + 0.42),
                        (w * 0.5, h + 0.76),
                        (-w * 0.5, h + 0.76),
                        (-w, h + 0.42),
                    ],
                    27.5,
                    28.0,
                    W,
                )
            m.finial(0, 27.75, 10.4, 1.8, GOLD)
            patch(m, [(-3, 26.4), (3, 26.4), (3.4, 33.4), (-3.4, 33.4)], 0.06, "#D8CDB6")
    [
        tree(m, r * math.cos(a), r * math.sin(a), m.rng.uniform(5, 8))
        for i in range(20)
        for a in (TAU * i / 20 + 0.157,)
        for r in (29.5 + (i % 2) * 1.6,)
    ]
    scatter(m, 26, lambda x, y: person(m, x, y), lambda x, y: abs(x) < 3 and 26.6 < y < 33)
    return m, R


def chandigarh():
    """The Palace of Assembly: a porch like a great scoop, a round tower and a pyramid on the roof."""
    m = new()
    R = m.R = 34
    C, C2, D, G = "#CFC7B6", "#B9B09F", "#9A9182", "#4A5358"
    ground(m, R, c="#7FA85A")
    patch(m, disc_patch(R - 0.3, -25, 25, 3, 26), 0.05, "#CFC6B4")

    # the pool that doubles the porch
    m.box(-22, 14.4, 0, 22, 22.6, 0.45, C)
    patch(m, [(-21.4, 15), (21.4, 15), (21.4, 22), (-21.4, 22)], 0.5, "#3E8C96")

    # the block, wrapped in deep concrete sunshades
    m.box(-20.4, -21.4, 0, 20.4, 1.6, 11.4, G)
    for z in (0, 3.7, 7.4, 11.1):
        m.box(-21.2, -22.2, z, 21.2, 2.4, z + 0.5, C)
    for i in range(22):
        x = -21 + i * 2
        m.box(x - 0.12, -22.2, 0, x + 0.12, -21.2, 11.4, C2)
        m.box(x - 0.12, 1.5, 0, x + 0.12, 2.3, 11.4, C2)
    for i in range(12):
        y = -21 + i * 2.06
        for s in (-1, 1):
            m.box(min(s * 20.3, s * 21.2), y - 0.12, 0, max(s * 20.3, s * 21.2), y + 0.12, 11.4, C2)
    m.box(-21.2, -22.2, 11.4, 21.2, 2.4, 12.4, C)
    m.box(-1.9, 2.2, 0.2, 1.9, 2.6, 6.2, "#3F8F6B")

    # the porch: eight walls carry a roof that swings up like horns
    for i in range(8):
        x = -20.3 + i * 5.8
        with m.at(x, 0, 0, math.pi / 2):
            m.prism([(3.8, 0), (9.8, 0), (9.8, 13.6), (3.8, 13.0)], -0.32, 0.32, C2)
    under = [(3.2 + 11.4 * t, 14.4 - 7.2 * t + 13.4 * t * t) for t in [k / 14 for k in range(15)]]
    over = [(y - 0.15, z + 1.0) for y, z in reversed(under)]
    with m.at(0, 0, 0, math.pi / 2):
        m.prism(under + over, -21.6, 21.6, C, side=C)

    # the tower: a cooling tower's curve with a slanted top
    n, rows, verts, faces = 40, 16, [], []
    for j in range(rows + 1):
        t = j / rows
        for i in range(n):
            a = TAU * i / n
            top = 30.5 - 2.4 * math.sin(a)
            r = 4.7 + 3.0 * (1 - t / 0.68) ** 2 if t < 0.68 else 4.7 + 1.1 * ((t - 0.68) / 0.32) ** 2
            verts.append((5.5 + r * math.cos(a), -11 + r * math.sin(a), 12.2 + (top - 12.2) * t))
    for j in range(rows):
        faces += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    m.add(verts, faces + [tuple(rows * n + i for i in range(n))], C, True)
    for i in range(3):
        m.bar((3.2 + i * 2.3, -11, 30.2), (3.2 + i * 2.3, -11, 33.4), 0.12, D)
    m.bar((2.6, -11, 33.2), (8.4, -11, 33.2), 0.14, D)

    # the pyramid that lights the other chamber, and the lift tower between them
    m.add([(-15.5, -15, 12.3), (-7.5, -16.2, 12.3), (-6.3, -8.2, 12.3), (-14.3, -7, 12.3), (-9.9, -12.6, 21.5)],
          [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], C2)
    m.box(-3.6, -16.4, 12.2, -0.8, -13.6, 27, C)
    for k in range(4):
        m.box(-0.82, -15.6, 14.4 + k * 3, -0.7, -14.4, 15.8 + k * 3, G)
    m.box(-0.9, -15.3, 24.2, 2.4, -14.3, 24.8, D)

    for x, y in ((-27, 8), (27, 7), (-28.5, 0), (28.6, -1), (-26, -12), (26.4, -12), (-20, -26), (20, -26), (-9, -29), (9, -29), (0, -30.5), (-26, 15), (26, 15)):
        tree(m, x, y, m.rng.uniform(5.5, 8.5))
    for s in (-1, 1):
        for x in (8, 17):
            lamp(m, s * x, 25.6, 5.4)
    taxi(m, -8, 28.4, 0.1, "#F1ECE2")
    rickshaw(m, 6.4, 28, 3.1, 1.2)
    scatter(m, 26, lambda x, y: person(m, x, y), lambda x, y: 10.6 < y < 13.6 and abs(x) < 22 or 23.4 < y < 26 and abs(x) < 15)
    return m, R


def thiruvananthapuram():
    """Padmanabhaswamy Temple beside its tank."""
    m = new(0, -0.8)
    R = m.R = 30
    pal = ["#EFE4CB", "#E1CFA6", "#D9BE86", "#F4EDDD", "#CFAE6A", "#E9DAB6"]
    water(m, R, -0.8, "#3F8C82")
    quay(m, R, 14.5, -2.6, 0, "#D3C1A0", "#B9A27C")
    gopuram(m, 25, 13, 6.4, 6, 3.0, pal, "#D8C7A2", "#BFA877", "#D9A441", seed=3)
    for i in range(5):
        m.box(-16, 14.5 + i * 0.8, -3, 16, 15.3 + i * 0.8, -0.0 - 0.22 * (i + 1), "#B9A27C")
    for s in (-1, 1):
        m.box(min(s * 13, s * 27.4), -2, 0, max(s * 13, s * 27.4), 2.6, 3.6, "#F1E8D6")
        m.prism(
            [
                (min(s * 12.6, s * 27.8), 3.6),
                (max(s * 12.6, s * 27.8), 3.6),
                (max(s * 13.4, s * 27), 5.6),
                (min(s * 13.4, s * 27), 5.6),
            ],
            -2.6,
            3.2,
            "#B4654B",
        )
        [m.cyl(s * (14.4 + i * 2.1), 2.9, 0, 3.6, 0.14, "#8A5A34", 6) for i in range(6)]
    with m.at(0, 8.6, 0):
        m.slab(0, 0, 8, 4.6, 0, 0.7, "#D8C7A2")
        [m.cyl(x, y, 0.7, 4.0, 0.24, "#C9AF86", 8) for x in (-3.4, -1.2, 1.2, 3.4) for y in (-1.8, 1.8)]
        m.prism([(-4.6, 4.0), (4.6, 4.0), (3.2, 5.8), (-3.2, 5.8)], -2.9, 2.9, "#B4654B")
    [
        tree(m, x, y, m.rng.uniform(8, 11), "palm")
        for x, y in (
            (-17, 9),
            (17.4, 8.6),
            (-22, 6.4),
            (22.6, 6),
            (-12, 11.8),
            (12.4, 12),
            (-20, -8),
            (21, -8),
            (-13, -15),
            (14, -16),
            (-4, -20),
            (6, -21),
            (-24, -3),
            (24.4, -4),
        )
    ]
    boat(m, -8, 23, 0.2, "#7B4A2C", 7)
    boat(m, 9, 22, -0.3, "#7B4A2C", 7)
    scatter(m, 24, lambda x, y: person(m, x, y, saree=True), lambda x, y: 7 < y < 14 and abs(x) < 14 and abs(x) > 4.4)
    return m, R


PLACES.update(
    lucknow=lucknow,
    ahmedabad=ahmedabad,
    srinagar=srinagar,
    visakhapatnam=visakhapatnam,
    guwahati=guwahati,
    nagpur=nagpur,
    chandigarh=chandigarh,
    thiruvananthapuram=thiruvananthapuram,
    city1=skyline(3, 0),
    city2=skyline(8, 1),
    city3=skyline(14, 0),
)
