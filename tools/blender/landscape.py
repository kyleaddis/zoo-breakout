"""Plants, trees, banks, hills, clouds and the things that blow in the wind."""
from kit import *
from props import foliage, bark, canopy, bricks


def two(v, t, n):
    """Give a thin sheet its own back faces. n is the front normal per triangle; backs of cloth face the other way."""
    v, t, n = np.array(v, float), np.array(t), np.array(n, float); return np.concatenate([v, v]), np.concatenate([t, t[:, ::-1] + len(v)]), np.concatenate([n, n if n[0, 0, 1] > .5 else n * V(1, 1, -1)])


def ground_cut(): return F(lambda p: -p[:, 1], (-99,) * 3, (99,) * 3)


def ribbon(pts, w, side, nrm):
    """A blade or strip of cloth: points down the middle, a width at each point, and one soft normal."""
    vs, ts, ns = [], [], []; pts = np.array(pts, float); side = np.array(side, float); n = np.array(nrm, float); n /= np.linalg.norm(n)
    for p, k in zip(pts, w): vs += [p - side * k, p + side * k]
    for i in range(len(pts) - 1):
        a = i * 2
        for t in ((a, a + 1, a + 3), (a, a + 3, a + 2)):
            if w[i + 1] == 0 and t[2] == a + 2: continue
            ts.append(t); ns.append([n] * 3)
    return two(vs, ts, ns)


def ramp(lo, hi, y0, y1, tip=None):
    a, b = rgb(lo), rgb(hi)
    def fn(p):
        t = np.clip((p[:, 1:2] - y0) / (y1 - y0), 0, 1); c = a * (1 - t) + b * t
        return c if tip is None else c * (1 - np.clip((t - .8) * 5, 0, 1)) + rgb(tip) * np.clip((t - .8) * 5, 0, 1)
    return fn


def blade(A, o, a, h, lean, w, col, segs=3, node='root'):
    d = V(math.cos(a), 0, math.sin(a)); s = V(-d[2], 0, d[0]); o = V(*o)
    pts = [o + V(0, h * (t - .12 * lean * t * t), 0) + d * h * lean * t ** 2 for t in np.linspace(0, 1, segs + 1)]
    A.add(node, ribbon(pts, [w, w * .92, w * .6, 0][-(segs + 1):] if segs == 3 else [w, w * .8, 0], s, d * .28 + V(0, 1, 0)), col)


def grass1():
    A = Asset('grass1', 128, ao=0, grade=0, ground=False); rng = np.random.default_rng(3)
    for i in range(12):
        a = i * 2.4 + rng.uniform(-.3, .3); r = .27 * math.sqrt((i + .5) / 12); h = rng.uniform(.2, .42)
        blade(A, (r * math.cos(a), -.01, r * math.sin(a)), a + rng.normal(0, .8), h, rng.uniform(.25, .6), rng.uniform(.026, .038), ramp('#6FA548', ['#A9DB6A', '#9BD160', '#BCE57C'][i % 3], 0, .36), 2)
    return A


def grass2():
    A = Asset('grass2', 128, ao=0, grade=0, ground=False); rng = np.random.default_rng(5)
    for i in range(13): a = i * 2.4; r = rng.uniform(.02, .16); blade(A, (r * math.cos(a), -.01, r * math.sin(a)), a, rng.uniform(.45, .85), rng.uniform(.25, .55), .03, ramp('#679C45', ['#A6D768', '#B9DF7E'][i % 2], 0, .75))
    for i in range(4):
        a = i * 1.7 + .5; d = V(math.cos(a), 0, math.sin(a)); t = d * .22 + V(0, .95 + .08 * (i % 3), 0); A.add('root', ribbon([(0, 0, 0), d * .06 + V(0, .5, 0), t], [.008, .008, .006], V(-d[2], 0, d[0]), (0, 1, 0)), '#B9CC74'); A.add('root', ellm(t, (.028, .1, .028), (0, 0, -14 * d[0]), 6, 4), '#EBD798')
    return A


def reeds():
    A = Asset('reeds', 128, ao=0, grade=0, ground=False); rng = np.random.default_rng(8)
    for i in range(12): a = i * 2.4; r = rng.uniform(.03, .28); blade(A, (r * math.cos(a), -.05, r * math.sin(a)), a, rng.uniform(.9, 1.6), rng.uniform(.12, .4), .036, ramp('#4E8A45', ['#93C65C', '#7DB552'][i % 2], 0, 1.3))
    for i, (x, z, h) in enumerate([(.05, .02, 1.7), (-.16, .1, 1.45), (.17, -.12, 1.35)]):
        A.add('root', tube([(x, 0, z), (x * 1.2, h * .6, z), (x * 1.5, h, z * 1.2)], .014, 5), '#8FB457'); A.add('root', cylm((x * 1.42, h - .24, z * 1.16), (x * 1.5, h, z * 1.2), .05, None, 8, .02), '#8A5230')
    return A


def fern():
    A = Asset('fern', 128, ao=.25, grade=0); rng = np.random.default_rng(2)
    for i in range(8):
        a = i * math.tau / 8 + rng.uniform(-.2, .2); d = V(math.cos(a), 0, math.sin(a)); s = V(-d[2], 0, d[0]); L = rng.uniform(.55, .8); T = np.linspace(0, 1, 9)
        pts = [d * L * t + V(0, .02 + L * (1.25 * t - 1.05 * t * t), 0) for t in T]
        A.add('root', ribbon(pts, [.012] * 8 + [0], s, V(0, 1, 0) + d * .2), '#5E9A42')
        for t, p in zip(T[1:], pts[1:]):
            for k in (-1, 1): e = s * k * .24 * math.sin(math.pi * min(1, t * .82 + .14)) + d * .07; q = p + e + V(0, -.05, 0); A.add('root', ribbon([p, (p + q) / 2 + V(0, .012, 0), q], [.02, .038, 0], d, V(0, 1, 0) + d * .2), ramp('#4F9440', '#93D163', .05, .5))
    return A


def wheat():
    A = Asset('wheat', 128, ao=0, grade=0, ground=False); rng = np.random.default_rng(4)
    for i in range(9):
        a = i * 2.4; r = .24 * math.sqrt((i + .5) / 9); d = V(math.cos(a), 0, math.sin(a)); o = d * r; h = rng.uniform(.85, 1.1); t = o + d * .1 + V(0, h, 0)
        A.add('root', ribbon([o, o + d * .02 + V(0, h * .55, 0), t], [.012, .012, .008], V(-d[2], 0, d[0]), (0, 1, 0)), ramp('#B79A48', '#F0D07A', 0, .9)); A.add('root', ellm(t + V(0, .05, 0), (.035, .12, .035), (0, 0, -10 * d[0]), 6, 5), '#F5CF6C')
        if i % 2: blade(A, o, a, h * .6, .5, .02, ramp('#B79A48', '#EBD07E', 0, .6), 2)
    return A


def tulip():
    A = Asset('tulip', 64, ao=.15, grade=0, ground=False); A.add('root', tube([(0, 0, 0), (.01, .2, 0), (0, .36, .01)], .012, 5), '#5FA848')
    for a in (.3, 3.3): blade(A, (0, 0, 0), a, .28, .5, .03, ramp('#4F9440', '#8CCB62', 0, .25), 2)
    A.node('petals'); A.add('petals', lathe([(0, .33), (.055, .35), (.072, .41), (.055, .47), (.062, .5)], (0, 0, .01), 7), '#FFFFFF'); A.add('petals', ellm((0, .44, .01), (.045, .05, .045), None, 7, 5), '#FFFFFF'); return A


def lavender():
    A = Asset('lavender', 64, ao=.1, grade=0, ground=False); A.node('petals')
    for i in range(6):
        a = i * 1.05; d = V(math.cos(a), 0, math.sin(a)); t = d * (.13 if i else .02) + V(0, .42 + .05 * (i % 3), 0); A.add('root', tube([d * .02, t * V(.6, .5, .6), t], .009, 4), '#7FAE5E')
        for j in range(4): A.add('petals', ellm(t + V(0, .035 * j - .03, 0), (.034 - .005 * j, .022, .034 - .005 * j), None, 6, 4), '#FFFFFF')
    return A


def mushrooms():
    A = Asset('mushrooms', 128, ao=.2)
    for x, z, s, c in ((0, 0, 1, '#E2553B'), (.2, .1, .62, '#E2553B'), (-.14, .15, .5, '#F0943C')):
        A.add('root', lathe([(.07 * s, 0), (.05 * s, .2 * s)], (x, 0, z), 9), '#FFF3DC'); A.add('root', lathe([(.06 * s, .17 * s), (.17 * s, .18 * s), (.165 * s, .25 * s), (.1 * s, .34 * s), (0, .37 * s)], (x, 0, z), 12), paint(c, *[('#FFFFFF', ell((x + .11 * s * math.cos(q), .29 * s, z + .11 * s * math.sin(q)), (.032 * s,) * 3), .008) for q in range(6)]))
    return A


def stump():
    A = Asset('stump', 256, ao=.6); f = su(.1, cap((0, 0, 0), (0, .45, 0), .4, .34), *[cap((0, .15, 0), (.68 * math.cos(a), 0, .68 * math.sin(a)), .15, .06) for a in (.3, 1.7, 2.9, 4.2, 5.3)])
    A.field('root', isect(isect(f, half('y', 0, -1)), half('y', .46)), bark('#8A5F3C'), 420, 60)
    def rings(p): r = np.hypot(p[:, 0], p[:, 2]); return rgb('#EBC48C') * (1 - .18 * (np.sin((r + (fbm(p * 5, 1) - .5) * .04) * 95) > .2))[:, None]
    A.add('root', lathe([(.33, 0), (.32, .02), (0, .02)], (0, .455, 0), 18), rings); P = np.array([(.36, .1, .2), (-.33, .1, .25), (.1, .12, -.38), (-.4, .08, -.1)]); A.add('root', leaves(P, P * V(1, 0, 1) + V(0, .3, 0), .28, 2, 0, .8), '#6DB34F'); return A


def boulder():
    A = Asset('boulder', 256, ao=.6); f = su(.12, ell((0, .5, 0), (.95, .75, .8)), ell((.75, .28, .3), (.5, .42, .45))); rng = np.random.default_rng(12)
    for _ in range(9): d = rng.normal(size=3); d[1] = abs(d[1]) * .8; d /= np.linalg.norm(d); k = .5 * d[1] + rng.uniform(.66, .82) * np.linalg.norm(d * V(.95, .75, .8)); f = sub(f, F(lambda p, d=d, k=k: k - p @ d, (-9,) * 3, (9,) * 3), .04)
    def col(p): c = paint('#B9B3AC', ('#D9D3CA', half('y', .7, -1), .3), grain=.14, gf=(4, 4, 4))(p); m = np.clip((p[:, 1:2] - .72 + (fbm(p * 2.6, 3)[:, None] - .5) * 1.1) / .06, 0, 1); return c * (1 - m) + (rgb('#86B858') * (.85 + .3 * fbm(p * 12, 6)[:, None])) * m
    A.field('root', isect(f, half('y', 0, -1)), col, 420, 60); return A


def lily():
    A = Asset('lily', 128, ao=.2, ground=False, grade=0)
    for x, z, r, a in ((0, 0, .34, .4), (.55, .2, .24, 2), (.12, .52, .2, 4)):
        P = [(0, 0)] + [(r * math.cos(a + t), r * math.sin(a + t)) for t in np.linspace(.22, math.tau - .22, 15)]; v = np.array([(x + p, .02 + .015 * (i > 0), z + q) for i, (p, q) in enumerate(P)]); t = np.array([(0, i + 1, i) for i in range(1, 15)]); A.add('root', (v, t, np.tile(V(0, 1, 0), (14, 3, 1))), paint('#5DB05A', ('#8FD673', ell((x, 0, z), (r * .55, .3, r * .55)), .12)))
    for k in range(2):
        for i in range(6): a = i * math.tau / 6 + k * .5; d = V(math.cos(a), 0, math.sin(a)); o = V(.04, .04, .02); A.add('root', ribbon([o, o + d * (.09 - .03 * k) + V(0, .06 + .04 * k, 0), o + d * (.14 - .06 * k) + V(0, .12 + .06 * k, 0)], [.02, .05, 0], V(-d[2], 0, d[0]), V(0, 1, 0) + d * .3), '#FFC2DC' if k == 0 else '#FFE9F3')
    A.add('root', ellm((.04, .09, .02), (.035, .035, .035), None, 7, 5), '#FFD23F'); return A


def tr(A, h, r0, r1, col, forks, roots=5, seed=0, bend=.1):
    rs = [cap((0, .32, 0), ((r0 * 2.4) * math.cos(a), .02, (r0 * 2.4) * math.sin(a)), r0 * .6, .05) for a in (seed + i * math.tau / roots for i in range(roots))]
    f = su(.14, chain([(0, 0, 0), (bend, h * .5, 0), (0, h, 0)], [r0, (r0 + r1) / 2, r1], .06), *rs, *[cap((0, h * a, 0), e, r1 * .75, r1 * .38) for a, e in forks]); A.field('root', isect(f, half('y', .003, -1)), col, 520, 80)


def oak():
    A = Asset('oak', 512, ao=.75, ao_dist=1.1, grade=.24); tr(A, 2.5, .36, .24, bark('#85583A'), [(.75, (1.2, 3.1, .3)), (.8, (-1.15, 3.2, -.2)), (.85, (.1, 3.4, -.9))])
    f = warp(su(.28, *[ell(c, (r, r * .78, r)) for c, r in [((0, 3.75, 0), 1.35), ((1.35, 3.15, .35), .95), ((-1.3, 3.25, -.25), 1.0), ((.35, 3.05, 1.1), .85), ((-.3, 3.15, -1.15), .9), ((.55, 4.35, -.3), .85), ((-.55, 4.2, .35), .8)]]), .1, 2.2, 3); canopy(A, f, ['#5AA33F', '#86CC55', '#3F8638'], 1050, .36, 800, 3, 2.3, 4.9, .82, .3); return A


def birch():
    def bk(p): a = np.arctan2(p[:, 0], p[:, 2]); g = fbm(np.stack([np.sin(a) * 1.6, p[:, 1] * 9, np.cos(a) * 1.6], 1), 5, 2)[:, None]; return rgb('#F6F1E6') * (1 - .74 * np.clip((g - .6) * 12, 0, 1))
    A = Asset('birch', 512, ao=.6, ao_dist=.8, grade=.2); tr(A, 3.3, .17, .1, bk, [(.6, (.6, 2.9, .2)), (.72, (-.5, 3.3, -.15))], 4, 1, .12)
    f = warp(su(.3, *[ell(c, r) for c, r in [((0, 3.9, 0), (.82, 1.15, .82)), ((.55, 3.0, .2), (.62, .6, .6)), ((-.5, 3.3, -.2), (.6, .62, .58)), ((.05, 2.75, -.35), (.5, .42, .5))]]), .1, 2.6, 4); canopy(A, f, ['#8DC04A', '#C0DE68', '#6BA03E'], 700, .28, 520, 5, 2.3, 5, .8, .45); return A


def blossom():
    A = Asset('blossom', 512, ao=.55, ao_dist=.9, grade=.18); tr(A, 1.9, .25, .17, bark('#7A4E42'), [(.75, (1.0, 2.6, .25)), (.8, (-.95, 2.7, -.2)), (.9, (.1, 2.9, .7))], 5, 2, -.14)
    f = warp(su(.25, *[ell(c, (r, r * .76, r)) for c, r in [((0, 3.1, 0), 1.1), ((1.05, 2.65, .25), .78), ((-1.0, 2.75, -.2), .82), ((.2, 2.65, .85), .7), ((-.2, 2.7, -.85), .72), ((.2, 3.65, .1), .7)]]), .09, 2.5, 6); canopy(A, f, ['#F48FB6', '#FFD3E4', '#DB6C9B'], 900, .27, 700, 7, 2, 4.1, .82, .2); return A


def willow():
    A = Asset('willow', 512, ao=.6, ao_dist=1, grade=.1); tr(A, 2.6, .34, .24, bark('#7E6146'), [(.8, (1.0, 3.4, .3)), (.8, (-1.0, 3.45, -.3)), (.85, (0, 3.5, .9))], 6, 0, .16); cols = ['#7DB04C', '#ACD76B', '#5C9440']
    f = warp(su(.35, ell((0, 3.75, 0), (1.55, .75, 1.5)), ell((.7, 3.55, .5), (1.05, .6, 1.0)), ell((-.7, 3.6, -.5), (1.1, .6, 1.0))), .08, 2.2, 2); canopy(A, f, cols, 480, .32, 560, 4, 3, 4.5, .85, .4); A.node('strands'); rng = np.random.default_rng(6)
    for i in range(74):
        a = i * 2.4; r = 1.72 * math.sqrt((i + 8) / 82); d = V(math.cos(a), 0, math.sin(a)); L = rng.uniform(1.3, 2.5) * (.55 + .45 * r / 1.7); y = 3.62 + .25 * (1 - r / 1.7); T = np.linspace(0, 1, 8); s = V(-d[2], 0, d[0]); s = s * .9 + d * rng.normal(0, .5); s /= np.linalg.norm(s)
        A.add('strands', ribbon([d * (r + .22 * math.sin(t * 1.6)) + V(0, y - L * t, 0) for t in T], [.05, .13, .07, .12, .06, .1, .05, 0], s, d + V(0, .5, 0)), foliage(cols, y - L, y + .4, i % 5))
    return A


def snowtree():
    """A bare winter tree with snow resting on its branches."""
    A = Asset('snowtree', 256, ao=.45, grade=.1); rng = np.random.default_rng(9); seg = []
    def grow(o, d, L, r, n):
        e = o + d * L; seg.append((o, e, r, r * .62))
        if n:
            for k in range(3 if n > 1 else 2):
                a = rng.uniform(0, math.tau) if n < 2 else k * 2.1 + rng.uniform(-.4, .4); q = d * .8 + V(math.cos(a), .35, math.sin(a)) * .75; grow(e - d * L * .12 * k, q / np.linalg.norm(q), L * rng.uniform(.58, .72), r * .58, n - 1)
    grow(V(0, 0, 0), V(.04, 1, 0), 1.7, .2, 3); B = bark('#7B6257')
    for o, e, r, q in seg:
        A.add('root', cylm(o, e, r, q, 7 if r > .05 else 5, 0), B); d = e - o
        if abs(d[1]) / np.linalg.norm(d) < .86: A.add('root', ellm((o + e) / 2 + V(0, r * .9, 0), (r * 1.1, r * .8, np.linalg.norm(d) * .5), orient(d / np.linalg.norm(d)), 7, 5), '#FFFFFF')
    A.field('root', isect(warp(ell((0, 0, 0), (.55, .22, .5)), .03, 3), half('y', 0, -1)), '#FFFFFF', 100, 26); return A


def drift():
    A = Asset('drift', 256, ao=.3, grade=0); f = isect(warp(su(.3, ell((0, 0, -.1), (1.9, .62, .75)), ell((1.1, 0, .15), (1.1, .4, .75)), ell((-1.0, 0, .2), (1.0, .32, .8))), .07, 1.6), half('y', 0, -1)); A.field('root', f, paint('#FFFFFF', ('#D3E4F5', half('y', .14), .2)), 340, 70); return A


def bank(name, snow=False):
    A = Asset(name, 256, ao=.5, grade=0); rng = np.random.default_rng(5); f = isect(warp(rbox((0, 0, -.12), (2.25, .13, .42), .12), .07, 1.5, 3), rbox((0, 0, 0), (2.03, 1, 2), 0)); top, sidec = ('#FFFFFF', '#B9D3E8') if snow else ('#8FC463', '#A67C52')
    def col(p): m = np.clip((p[:, 1:2] - .085 + (fbm(p * 5, 2)[:, None] - .5) * .09) / .025, 0, 1) * np.clip((.24 - p[:, 2:3] + (fbm(p * 4, 8)[:, None] - .5) * .2) / .05, 0, 1); return rgb(sidec) * (.8 + .4 * fbm(p * 8, 4)[:, None]) * (1 - m) + rgb(top) * (.9 + .2 * fbm(p * 7, 5)[:, None]) * m
    A.field('root', isect(f, half('y', -.02, -1)), col, 420, 90)
    for i in range(11): x = -1.85 + i * .37 + rng.uniform(-.1, .1); r = rng.uniform(.09, .24); A.field('root', warp(ell((x, .02, .3 + rng.uniform(-.06, .1)), (r * 1.2, r * .75, r)), .02, 5, i), paint(['#BDB6AC', '#A8A199', '#CFC8BC'][i % 3], *([('#FFFFFF', half('y', r * .45, -1), .03)] if snow else []), grain=.14, gf=(6, 6, 6)), 70, 24)
    return A


def hill(name, cols, r, seed, rocky=False):
    A = Asset(name, 512, ao=.35, ao_dist=3, grade=.22, ground=False); a, b, c = map(rgb, cols)
    def fn(p):
        t = fbm(p * .22, seed, 3)[:, None]; k = np.clip((t - .42) * 5, 0, 1); q = a * (1 - k) + b * k
        if rocky: m = np.clip((p[:, 1:2] - r[1] * .42 + (fbm(p * .35, seed + 3)[:, None] - .5) * r[1] * .9) / .5, 0, 1); q = q * (1 - m) + c * m
        else: n = np.clip((fbm(p * 1.1, seed + 6, 2)[:, None] - .62) * 14, 0, 1); q = q * (1 - n) + c * n
        return q
    if rocky:
        def cone(p): q = np.hypot(p[:, 0], p[:, 2] * r[0] / r[2]); ang = np.arctan2(p[:, 2], p[:, 0]); return (p[:, 1] - r[1] * (1 - q / (r[0] * (1 + .13 * np.sin(ang * 5 + seed)))) + (fbm(p * .3, seed) - .5) * r[1] * .42) * .6
        f = F(cone, (-r[0] * 1.2, -.5, -r[2] * 1.2), (r[0] * 1.2, r[1] * 1.25, r[2] * 1.2))
    else: f = warp(su(2, ell((0, -1, 0), r), ell((r[0] * .55, -1, r[2] * .1), (r[0] * .65, r[1] * .68, r[2] * .8))), .5, .16, seed)
    A.field('root', isect(f, ground_cut()), fn, 900, 70); return A


def cloud(name, blobs):
    A = Asset(name, 256, ao=.25, ao_dist=1.6, ground=False, grade=.12); f = isect(warp(su(.1, *[ell(c, (r, r * .84, r * .85)) for c, r in blobs]), .06, 1.6, 2), half('y', -.45, -1)); A.field('root', f, paint('#FFFFFF', ('#DCE6F2', half('y', -.1), .5), grain=0), 700, 70); return A


def flag():
    A = Asset('flag', 128, ao=.3, grade=0); A.add('root', cylm((0, 0, 0), (0, 3.6, 0), .05, .035, 8, 0), '#F3EADB'); A.add('root', lathe([(.16, 0), (.15, .08), (.06, .12)], (0, 0, 0), 10), '#8E8478'); A.add('root', ellm((0, 3.66, 0), (.085, .085, .085), None, 10, 7), '#E9C04A'); A.node('cloth'); X = np.linspace(0, 1.35, 11); vs, ts, ns = [], [], []
    for x in X: h = .42 - .16 * x; vs += [(x + .03, 3.1 + h * k - .03 * x, 0) for k in (-1, -.33, .33, 1)]
    for i in range(10):
        for j in range(3):
            a = i * 4 + j
            for t in ((a, a + 4, a + 5), (a, a + 5, a + 1)): ts.append(t); ns.append([V(0, .25, .97)] * 3)
    A.add('cloth', two(vs, ts, ns), lambda p: np.where((np.abs(p[:, 1] - 3.1 + .03 * p[:, 0]) < .1)[:, None], rgb('#FFFFFF'), rgb('#C9C9C9'))); return A


def bunting():
    """Four metres of rope with little flags. The rope hangs at y = -.35 (1 - (x/2)^2)."""
    A = Asset('bunting', 128, ao=0, grade=0, ground=False); Y = lambda x: -.35 * (1 - (x / 2) ** 2); A.add('root', tube([(x, Y(x), 0) for x in np.linspace(-2, 2, 17)], .014, 5), '#F3EADB')
    for i in range(9):
        x = -1.78 + i * .445; vs = [(x + s * .17 * (1 - k), Y(x + s * .17) * (1 - k) + Y(x) * k - .42 * k, 0) for k in (0, .33, .66) for s in (-1, 1)] + [(x, Y(x) - .42, 0)]; ts, ns = [], []
        for t in ((0, 2, 3), (0, 3, 1), (2, 4, 5), (2, 5, 3), (4, 6, 5)): ts.append(t); ns.append([V(0, .3, .954)] * 3)
        A.add('root', two(vs, ts, ns), ['#E2553B', '#F6C445', '#4FA3D8', '#6DBB57', '#F08DB4'][i % 5])
    return A


def windmill():
    A = Asset('windmill', 512, ao=.6, ao_dist=1); A.add('root', lathe([(1.75, 0), (1.7, .9)], (0, 0, 0), 8), bricks('#B9ADA0', '#DDD3C4', .7, .3, .14)); A.add('root', lathe([(1.62, .9), (1.02, 5.6)], (0, 0, 0), 8), lambda p: rgb('#F4E7CF') * (.93 + .1 * fbm(p * V(3, 1, 3), 3)[:, None]) * (1 - .14 * (np.abs((p[:, 1] * 2.2) % 1 - .5) > .46))[:, None])
    A.add('root', lathe([(1.25, 5.55), (1.28, 5.7), (.85, 6.35), (0, 6.95)], (0, 0, 0), 8), '#B4483A'); A.add('root', boxm((0, .95, 1.55), (.85, 1.8, .2), .05, (-7, 0, 0)), planks('#8A5F3C', '#5E3E26', 'x', .22, 2)); A.node('glow')
    for y, z in ((2.9, 1.3), (4.4, 1.13)): A.add('glow', boxm((0, y, z), (.5, .62, .08), .03, (-7, 0, 0)), '#FFD98A'); A.add('root', boxm((0, y, z + .04), (.06, .66, .06), .01, (-7, 0, 0)), '#8A5F3C'); A.add('root', boxm((0, y, z + .04), (.54, .06, .06), .01, (-7, 0, 0)), '#8A5F3C')
    A.add('root', cylm((0, 5.75, .6), (0, 5.75, 1.6), .13, None, 9, .02), '#6B4A30'); A.node('rotor', (0, 5.75, 1.6)); A.add('rotor', ellm((0, 5.75, 1.62), (.24, .24, .16), None, 12, 8), '#B4483A')
    for k in range(4):
        a = k * math.pi / 2 + .4; u = V(math.cos(a), math.sin(a), 0); v = V(-u[1], u[0], 0); o = V(0, 5.75, 1.62); g = math.degrees(a); A.add('rotor', boxm(o + u * 1.75, (3.4, .11, .08), .015, (0, 0, g)), wood('#8A5F3C', 'y')); A.add('rotor', boxm(o + u * 2.05 + v * .32, (2.5, .54, .03), .008, (0, 0, g)), '#FFF4DC')
        for j in range(6): A.add('rotor', boxm(o + u * (.85 + j * .48) + v * .3, (.045, .62, .06), .006, (0, 0, g)), '#A87A4B')
    return A


def pinwheel():
    A = Asset('pinwheel', 128, ao=.15, grade=0); A.add('root', cylm((0, 0, 0), (0, 1.05, 0), .022, None, 6, 0), '#F3EADB'); A.node('rotor', (0, 1.05, .05))
    for k in range(6):
        a = k * math.pi / 3; u = V(math.cos(a), math.sin(a), 0); v = V(-u[1], u[0], 0); o = V(0, 1.05, .05); vs = [o, o + u * .34, o + u * .24 + v * .19 + V(0, 0, .07)]; A.add('rotor', two(vs, [(0, 1, 2)], [[V(0, 0, 1)] * 3]), ['#E2553B', '#F6C445', '#4FA3D8'][k % 3])
    A.add('rotor', ellm((0, 1.05, .08), (.045, .045, .03), None, 8, 5), '#FFF4DC'); return A


def clothesline():
    A = Asset('clothesline', 256, ao=.3, grade=0); w = wood('#9A6A42')
    for k in (-1, 1): A.add('root', cylm((k * 1.8, 0, 0), (k * 1.8, 2.2, 0), .07, .055, 8, .01), w); A.add('root', boxm((k * 1.8, 2.1, 0), (.08, .08, .7), .015), w)
    A.add('root', cylm((-1.8, 2.12, 0), (1.8, 2.12, 0), .012, None, 5, 0), '#F3EADB'); A.node('cloth')
    def sheet(x, w, h, col, cut=None):
        n, m = 6, 7; vs = [(x + (i / n - .5) * w * (1 if cut is None else cut(j / m)), 2.12 - h * j / m, 0) for j in range(m + 1) for i in range(n + 1)]; ts, ns = [], []
        for j in range(m):
            for i in range(n):
                a = j * (n + 1) + i
                for t in ((a, a + n + 1, a + n + 2), (a, a + n + 2, a + 1)): ts.append(t); ns.append([V(0, .2, .98)] * 3)
        A.add('cloth', two(vs, ts, ns), col)
    sheet(-1.05, .95, 1.15, lambda p: np.where((np.abs((p[:, 0] * 5) % 1 - .5) < .2)[:, None], rgb('#7FB4DE'), rgb('#FFF9EE'))); sheet(.12, .8, .8, '#E2553B', lambda t: 1.15 if t < .3 else .72); sheet(1.15, .8, 1.0, lambda p: np.where((np.hypot((p[:, 0] * 5) % 1 - .5, (p[:, 1] * 5) % 1 - .5) < .24)[:, None], rgb('#FFFFFF'), rgb('#F6C445')))
    return A


ALL = [grass1, grass2, reeds, fern, wheat, tulip, lavender, mushrooms, stump, boulder, lily, oak, birch, blossom, willow, snowtree, drift, lambda: bank('bank'), lambda: bank('bank_snow', True),
       lambda: hill('hill1', ['#7FB85A', '#9BCB6B', '#5C9A48'], (15, 7.5, 11), 1), lambda: hill('hill2', ['#8CC063', '#78AE55', '#A9D378'], (11, 10, 9), 4), lambda: hill('mountain1', ['#8FA3BA', '#A9BACD', '#FFFFFF'], (17, 19, 13), 2, True), lambda: hill('mountain2', ['#9AAEC4', '#8598B0', '#FFFFFF'], (13, 13, 12), 7, True),
       lambda: cloud('cloud1', [((0, 0, 0), 1.0), ((1.1, -.15, .1), .72), ((-1.1, -.12, 0), .78), ((.45, .5, -.1), .75), ((-.5, .35, .15), .7), ((1.85, -.25, 0), .42), ((-1.9, -.25, .1), .45)]), lambda: cloud('cloud2', [((0, 0, 0), .8), ((.9, .05, 0), .85), ((1.8, -.15, .1), .6), ((-.9, -.12, .1), .62), ((.6, .5, 0), .6), ((-1.6, -.24, 0), .38)]),
       flag, bunting, windmill, pinwheel, clothesline]
NAMES = ['grass1', 'grass2', 'reeds', 'fern', 'wheat', 'tulip', 'lavender', 'mushrooms', 'stump', 'boulder', 'lily', 'oak', 'birch', 'blossom', 'willow', 'snowtree', 'drift', 'bank', 'bank_snow', 'hill1', 'hill2', 'mountain1', 'mountain2', 'cloud1', 'cloud2', 'flag', 'bunting', 'windmill', 'pinwheel', 'clothesline']
