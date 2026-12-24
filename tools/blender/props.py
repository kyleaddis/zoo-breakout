from kit import *

LEAF = ['#5FAE45', '#7CC957', '#4A9440']


def foliage(cols=LEAF, y0=0, y1=1, seed=0):
    a, b, c = map(rgb, cols)
    def fn(p):
        t = np.clip((p[:, 1] - y0) / (y1 - y0) + (fbm(p * 3, seed, 2) - .5) * .7, 0, 1)[:, None]; n = fbm(p * 9, seed + 4, 2)[:, None]
        return (c * (1 - t) + a * t) * (1 - .55 * np.clip((n - .45) * 3, 0, 1) * t) + b * .55 * np.clip((n - .45) * 3, 0, 1) * t
    return fn


def bark(c='#8A5A38'):
    B = rgb(c)
    def fn(p):
        a = np.arctan2(p[:, 0], p[:, 2]); g = fbm(np.stack([np.sin(a) * 5, p[:, 1] * 1.6, np.cos(a) * 5], 1), 2, 3)[:, None]
        return B * (1.12 - .5 * np.clip((g - .48) * 5, 0, 1))
    return fn


def canopy(A, f, cols, n, size, tris, seed, y0, y1, blend=.8, droop=.25, ymin=-9):
    m = A.field('root', f, foliage(cols, y0, y1, seed), tris, 60); P, N = scatter_on(m, n, seed, ymin)
    A.add('root', leaves(P, N, size, seed, droop, blend), foliage(cols, y0 - .3, y1 - .3, seed + 1))


def tree(name, seed, blobs, h=2.3, lean=0):
    A = Asset(name, 512, ao=.7, ao_dist=.9, grade=.2)
    roots = [cap((0, .25, 0), (.42 * math.cos(a), .02, .42 * math.sin(a)), .15, .05) for a in (seed + i * 1.57 for i in range(4))]
    tr = su(.14, chain([(0, 0, 0), (lean * .4, h * .5, 0), (lean, h, 0)], [.25, .19, .17], .06), *roots, cap((lean * .5, h * .62, 0), (lean + .6, h * .98, .25), .1, .07), cap((lean * .5, h * .7, 0), (lean - .55, h * 1.0, -.2), .1, .07))
    A.field('root', isect(tr, half('y', .003, -1)), bark(), 420, 70)
    f = warp(su(.35, *[ell(c, (r, r * .86, r)) for c, r in blobs]), .1, 2.3, seed)
    canopy(A, f, LEAF, 520, .36, 620, seed, 1.7, 4.0); return A


def tree1(): return tree('tree1', 1, [((0, 2.85, 0), 1.15), ((.72, 2.45, .3), .78), ((-.65, 2.5, -.3), .8), ((.1, 3.5, .1), .72), ((-.2, 2.4, .65), .62)])
def tree2(): return tree('tree2', 5, [((.1, 2.7, 0), 1.05), ((-.75, 2.9, .2), .75), ((.8, 3.05, -.15), .72), ((.05, 3.65, -.1), .78), ((.35, 2.35, .6), .6)], 2.3, .12)


def acacia():
    A = Asset('acacia', 512, ao=.7, ao_dist=1); r = [cap((0, .3, 0), (.5 * math.cos(a), .02, .5 * math.sin(a)), .17, .05) for a in (0, 1.6, 3.1, 4.7)]
    A.field('root', isect(su(.14, chain([(0, 0, 0), (.08, 2.4, 0), (0, 3.9, 0)], [.28, .2, .17], .06), *r, *[cap((0, 3.7, 0), e, .13, .07) for e in ((1.3, 5.3, .3), (-1.2, 5.3, -.2), (.2, 5.4, -1.1), (-.2, 5.35, 1.1))]), half('y', .003, -1)), bark('#8F6440'), 620, 110)
    f = warp(su(.3, ell((0, 5.6, 0), (2.1, .42, 1.9)), ell((1.1, 5.85, -.5), (1.2, .4, 1.1)), ell((-.9, 5.8, .5), (1.2, .38, 1.1))), .09, 2, 3)
    canopy(A, f, ['#6FB04A', '#93CC5E', '#568F3E'], 620, .34, 700, 3, 5.2, 6.2, .85, .05); return A


def pine():
    A = Asset('pine', 512, ao=.7, ao_dist=.8, grade=.18); A.field('root', isect(su(.1, cap((0, 0, 0), (0, 1, 0), .2, .15), *[cap((0, .2, 0), (.36 * math.cos(a), .02, .36 * math.sin(a)), .12, .05) for a in (0, 2.1, 4.2)]), half('y', .003, -1)), bark('#7A5236'), 200, 50)
    snow = []
    for i, (y, r, h) in enumerate([(.72, 1.45, 1.35), (1.62, 1.16, 1.25), (2.5, .85, 1.15), (3.3, .52, 1.0)]):
        def cone(p, y=y, r=r, h=h, i=i, off=0, cut=0):
            a = np.arctan2(p[:, 2], p[:, 0]); q = np.hypot(p[:, 0], p[:, 2]); lob = 1 + .1 * np.abs(np.sin(a * 4.5 + i)) + .04 * np.sin(a * 7 + i * 2)
            t = np.clip((p[:, 1] - y) / h, -.2, 1); R = r * lob * (1 - np.clip(t, 0, 1)) ** .85; droop = .16 * (q / r) ** 2
            return np.maximum((q - R) * .62, y - droop - p[:, 1] + cut) - off
        f = F(cone, (-r * 1.2, y - .3, -r * 1.2), (r * 1.2, y + h + .05, r * 1.2))
        A.field('root', f, foliage(['#3E9468', '#57B381', '#246B4B'], y - .2, y + h, i), 420, 62)
        s = F(lambda p, c=cone, y=y, r=r, i=i: np.maximum(c(p, off=.055), y + .2 + .13 * np.sin(np.arctan2(p[:, 2], p[:, 0]) * 6 + i * 2) + .07 * np.sin(np.arctan2(p[:, 2], p[:, 0]) * 11) - p[:, 1]), f.lo - .07, f.hi + .08)
        A.field('root', s, paint('#FFFFFF', ('#DCEAF7', half('y', y + .3), .25)), 520, 62)
    return A


def bush(name='bush', berries=False):
    A = Asset(name, 256, ao=.7); f = isect(warp(su(.2, ell((0, .45, 0), (.75, .5, .65)), ell((.45, .35, .2), (.45, .36, .42)), ell((-.45, .38, -.1), (.45, .38, .45))), .06, 4, 2), half('y', 0, -1))
    m = A.field('root', f, foliage(LEAF, 0, .9, 2), 360, 44); P, N = scatter_on(m, 230, 2, .1); A.add('root', leaves(P, N, .26, 2, .1, .8), foliage(LEAF, -.1, .8, 5))
    if berries:
        P, N = scatter_on(m, 20, 7, .25)
        for i, (p, n) in enumerate(zip(P, N)): A.add('root', ellm(p + n * .09, (.075, .075, .075), None, 9, 6), ['#7A3FB5', '#C23A66'][i % 2])
    return A


def rock(name, seed, c='#B3ACA4', r=(.5, .34, .4)):
    A = Asset(name, 128, ao=.6); f = ell((0, r[1] * .55, 0), r); rng = np.random.default_rng(seed)
    for _ in range(7):
        d = rng.normal(size=3); d[1] = abs(d[1]); d /= np.linalg.norm(d); k = rng.uniform(.62, .84) * np.linalg.norm(d * V(*r)); f = sub(f, F(lambda p, d=d, k=k: k + r[1] * .3 * d[1] - p @ d, (-9,) * 3, (9,) * 3), .03)
    A.field('root', f, paint(c, ('#8FA66E' if name == 'rock2' else '#D8D2C8', half('y', r[1] * 1.05, -1), .07, .08, 5), grain=.12, gf=(5, 5, 5)), 150, 40); return A


def bricks(c, mortar, w=.8, h=.3, var=.16, seed=0):
    B, Mo = rgb(c), rgb(mortar)
    def fn(p):
        r = np.floor(p[:, 1] / h); u = (p[:, 0] + p[:, 2] * .999) / w + (r % 2) * .5; n = np.floor(u); d = np.minimum((np.abs(u - n - .5) * -1 + .5) * w, (.5 - np.abs(p[:, 1] / h - r - .5)) * h)
        t = _hh(np.stack([n % round(4 / w), r, r * 0], 1), seed); m = np.clip((d - .012) / .012, 0, 1)[:, None]; hi = np.clip((p[:, 1] / h - r - .5) * 1.0, -.5, .5)[:, None] * .1
        k = B * (1 + (t[:, None] - .5) * 2 * var + hi) * (1 + (fbm(p * 7, seed)[:, None] - .5) * .2); return Mo * (1 - m) + k * m
    return fn


from kit import _h
def _hh(i, s): return _h(i.astype(np.int64), s)


def wall_brick(name='wall_brick', H=2.6):
    A = Asset(name, 512, ao=.55); W = bricks('#D67F58', '#EBC3A0'); A.add('root', boxm((0, H / 2, 0), (4, H, .92), 0), W); rng = np.random.default_rng(4)
    for r in range(1, int(H / .3) - 1):                              # a few bricks stand proud of the wall
        for n in range(5):
            if rng.random() < .16:
                x = (n + .5 - (r % 2) * .5) * .8 - 2 + (.8 if r % 2 else 0)
                if abs(x) < 1.6:
                    for z in (-1, 1): A.add('root', boxm((x, (r + .5) * .3, z * .465), (.74, .25, .07), .025), paint('#DE8D66', grain=.12))
    for i in range(3): A.add('root', boxm((-4 / 3 + i * 4 / 3, H + .07, 0), (4 / 3 - .015, .2, 1.16), .06), paint(['#F0D2AE', '#EACAA4', '#F3D8B7'][i], grain=.08))
    return A


def ice_paint(p):
    n = fbm(p * 2.2, 3, 3)[:, None]; c = rgb('#8CCBEA') * (1 - n) + rgb('#D5F1FC') * n; v = np.abs(fbm(p * 3.1, 8, 2) - .5)[:, None]; return c + (1 - np.clip(v / .02, 0, 1)) * .16


def wall_ice(name='wall_ice', H=2.8):
    A = Asset(name, 512, ao=.5); rng = np.random.default_rng(3); rows = max(1, round(H / .93)); h = H / rows
    for r in range(rows):
        o = .5 * (r % 2); k = [-2] + [x for x in np.arange(-2 + 1.0 + o * .7 - .35, 1.8, 1.33)] + [2]
        for a, b in zip(k, k[1:]):
            d = rng.uniform(-.03, .05); t = rng.uniform(.93, 1.05); A.add('root', boxm(((a + b) / 2, (r + .5) * h, 0), (b - a - .02, h - .02, .94 + d), .07), lambda p, t=t: np.clip(ice_paint(p) * t, 0, 1))
    snow = isect(warp(su(.12, rbox((0, H + .06, 0), (2.02, .15, .6), .12), *[cap((x, H + .02, z * .56), (x, H - q, z * .52), .13, .05) for x, z, q in ((-1.6, 1, .3), (-.9, 1, .16), (-.1, 1, .38), (.8, 1, .2), (1.5, 1, .34), (-1.2, -1, .3), (.3, -1, .3), (1.3, -1, .2))]), .035, 2.5), rbox((0, H, 0), (2, 2, 2), 0))
    A.field('root', snow, paint('#FFFFFF', ('#D9E9F8', half('y', H - .05), .15)), 700, 90); return A


def hedge(name='hedge', H=2.4):
    A = Asset(name, 512, ao=.75, ao_dist=.5, grade=.25); f = isect(warp(rbox((0, H / 2, 0), (2.3, H / 2, .52), .2), .09, 2.2, 5), rbox((0, H / 2, 0), (2, H, 1), 0)); g = ['#3F8A46', '#58A854', '#2B6638']
    m = A.field('root', f, foliage(g, 0, H, 3), 420, 60); P, N = scatter_on(m, int(150 * H), 3); k = np.abs(N[:, 0]) < .8; A.add('root', leaves(P[k], N[k], .32, 3, .1, .8), foliage(g, -.3, H - .2, 6)); return A


def wall_stone():
    A = Asset('wall_stone', 512, ao=.7, ao_dist=.3); A.add('root', boxm((0, 2.25, 0), (4.5, 4.5, .84), 0), '#8E8478'); rng = np.random.default_rng(8); y = 0
    for r, h in enumerate((.95, .85, .9, .8, 1.0)):
        x = -2.25; ws = [[1.3, 1.0, 1.25, .95], [.8, 1.35, 1.1, 1.25], [1.2, .9, 1.4, 1.0], [1.0, 1.3, .85, 1.35], [1.4, 1.05, 1.1, .95]][r]
        for w in ws:
            c = ['#CDBFA9', '#C0B09A', '#D8CCB7', '#B9AC9B'][rng.integers(4)]
            A.add('root', boxm((x + w / 2, y + h / 2, 0), (w - .03, h - .03, .98 + rng.uniform(-.06, .06)), .075), paint(c, ('#8FAE6A', half('y', y + .1), .1, .12, 3), grain=.14, gf=(4, 4, 4))); x += w
        y += h
    return A


def snowcap(x, y, z, r): return isect(warp(ell((x, y, z), r), .008, 12), half('y', y - .01, -1))


def fence(name, snow=False):
    A = Asset(name, 256, ao=.5); p, r = ('#8FA9BC', '#B4CCDC') if snow else ('#9A6A42', '#C08D5C')
    A.node('post'); A.node('rail'); A.add('post', lathe([(.115, 0), (.115, 1.2), (.095, 1.28), (0, 1.36)], (0, 0, 0), 9), wood(p, seed=2)); A.add('post', lathe([(.12, .98), (.128, 1.0), (.128, 1.08), (.12, 1.1)], (0, 0, 0), 9), '#E9D9B8' if not snow else '#7C95A8')
    for y, t in ((.45, 1.2), (.98, -1.6)): A.add('rail', boxm((0, y, .7), (.085, .16, 1.42), .025, (t, 0, 0)), wood(r, 'z', int(y * 9)))
    if snow:
        A.field('post', snowcap(0, 1.29, 0, (.15, .13, .15)), '#FFFFFF', 90, 24)
        for y in (.45, .98): A.field('rail', isect(warp(cap((0, y + .08, -.02), (0, y + .08, 1.42), .06, .06), .02, 4), rbox((0, y + .13, .7), (.2, .07, .71), 0)), '#FFFFFF', 140, 60)
    return A


def iron_bar(A, x, node='root', z=0, h=2.45):
    g = lambda c='#3C6B55': c
    A.add(node, cylm((x, 0, z), (x, h, z), .036, None, 8, 0), '#33604B'); A.add(node, lathe([(.02, 0), (.055, .035), (.03, .07), (.062, .13), (0, .3)], (x, h - .02, z), 8), '#E9C04A'); A.add(node, ellm((x, 1.35, z), (.055, .07, .055), None, 8, 5), '#33604B')


def iron_panel():
    A = Asset('iron_panel', 128, ao=.4, ground=False)
    for i in range(5): iron_bar(A, -.84 + i * .42)
    for y in (.3, 1.95, 2.2): A.add('root', boxm((0, y, 0), (2.1, .07, .07), .015), '#2C5341')
    for i in range(5): A.add('root', tube([(-.84 + i * .42 + .1 * math.cos(a), 2.075 + .1 * math.sin(a), 0) for a in np.linspace(0, math.tau, 13)[:-1]], .016, 5, True), '#E9C04A')
    return A


def iron_gate():
    A = Asset('iron_gate', 128, ao=.4, ground=False)
    for i in range(5): iron_bar(A, .22 + i * .4, h=2.1 + .3 * math.sin((i + .6) / 5 * 1.6))
    for y in (.25, 1.2, 1.95): A.add('root', boxm((1, y, 0), (1.96, .08, .08), .015), '#2C5341')
    A.add('root', tube([(1 + .34 * math.cos(a), 1.57 + .34 * math.sin(a), .05) for a in np.linspace(0, math.tau, 21)[:-1]], .03, 6, True), '#E9C04A'); A.field('root', ell((1, 1.5, .05), (.13, .11, .05)), '#E9C04A', 80, 24)
    for a in (-.17, -.06, .06, .17): A.add('root', ellm((1 + a, 1.68 - abs(a) * .4, .05), (.045, .055, .035), None, 8, 5), '#E9C04A')
    return A


def iron_post():
    A = Asset('iron_post', 256, ao=.5); A.add('root', boxm((0, 1.35, 0), (.42, 2.7, .42), .04), bricks('#C98A66', '#E8CDB0', .42, .27, .12)); A.add('root', boxm((0, .1, 0), (.54, .2, .54), .04), '#D9C4A4'); A.add('root', boxm((0, 2.76, 0), (.56, .14, .56), .04), '#E6D3B3'); A.add('root', ellm((0, 2.98, 0), (.17, .17, .17)), '#E9C04A'); return A


def cage():
    A = Asset('cage', 256, ao=.45); m, d = '#8496A3', '#5E707D'
    def bar(x, z): A.add('root', cylm((x, .05, z), (x, 2.2, z), .042, None, 8, 0), m)
    for i in range(9): bar(-1.5, -1.4 + i * .35); bar(1.5, -1.4 + i * .35)
    for i in range(1, 9): bar(-1.5 + i * .335, 1.5)
    for c, s in (((-1.5, 0), (.16, .14, 3.16)), ((1.5, 0), (.16, .14, 3.16)), ((0, 1.5), (3.16, .14, .16)), ((0, -1.5), (3.16, .14, .16))):
        for y in ((2.22, .06) if c[1] > -1 else (2.22,)): A.add('root', boxm((c[0], y, c[1]), s, .03), d)
    A.add('root', boxm((0, .03, 0), (2.95, .05, 2.95), .01), planks('#D9AE72', '#9A7142', 'x', .37, 2, 'z')); rng = np.random.default_rng(1)
    P = np.stack([rng.uniform(-1.3, 1.3, 90), np.full(90, .07), rng.uniform(-.2, 1.35, 90)], 1); A.add('root', leaves(P, np.tile(V(0, 1, 0), (90, 1)), .4, 1, 0, .95, .14), '#EBCB6B')
    A.add('root', lathe([(.2, 0), (.26, .1), (.22, .1), (.17, .04), (0, .04)], (-1.0, .06, .9), 14), '#D9574A'); A.add('root', lathe([(.21, 0), (0, .01)], (-1.0, .13, .9), 14), '#6EC1EA'); return A


def cage_door():
    A = Asset('cage_door', 128, ao=.4, ground=False)
    for i in range(8): A.add('root', cylm((.22 + i * .36, .1, 0), (.22 + i * .36, 2.1, 0), .042, None, 8, 0), '#8496A3')
    for y in (.12, 1.1, 2.1): A.add('root', boxm((1.5, y, 0), (2.95, .1, .1), .02), '#5E707D')
    A.add('root', boxm((2.8, 1.1, .02), (.26, .34, .14), .04), '#E9C04A'); A.add('root', ellm((2.8, 1.13, .1), (.04, .04, .02), None, 8, 5), '#4A3A20'); return A


def lamp(name='lamp', snow=False):
    A = Asset(name, 256, ao=.45, grade=.05); g = '#35624F'
    A.add('root', lathe([(.2, 0), (.2, .1), (.13, .18), (.1, .34), (.055, .42), (.05, 1.6), (.07, 1.63), (.05, 1.66), (.042, 2.85), (.1, 2.92), (.13, 3.0)], (0, 0, 0), 12), g)
    A.add('root', boxm((0, 2.72, 0), (.6, .045, .045), .015), g); A.node('glow'); A.add('glow', lathe([(.12, 0), (.2, .16), (.21, .3), (.16, .42)], (0, 3.0, 0), 12), '#FFEFB4')
    for i in range(4): a = i * math.pi / 2 + .78; A.add('root', tube([(.13 * math.cos(a), 3.0, .13 * math.sin(a)), (.215 * math.cos(a), 3.17, .215 * math.sin(a)), (.22 * math.cos(a), 3.3, .22 * math.sin(a)), (.17 * math.cos(a), 3.43, .17 * math.sin(a))], .014, 5), g)
    A.add('root', lathe([(.27, 0), (.27, .03), (.13, .16), (.04, .2), (.05, .25), (0, .3)], (0, 3.41, 0), 12), g)
    if snow: A.field('root', isect(warp(ell((0, 3.5, 0), (.3, .15, .3)), .015, 8), half('y', 3.47, -1)), '#FFFFFF', 160, 30)
    return A


def crate():
    A = Asset('crate', 256, ao=.6); A.add('root', boxm((0, 0, 0), (1.08, 1.08, 1.08), 0), planks('#CC9558', '#7E5630', 'y', .27, 3, 'x')); c = '#B27A42'
    for a in (-1, 1):
        for b in (-1, 1):
            A.add('root', boxm((a * .53, 0, b * .53), (.16, 1.2, .16), .025), wood(c, 'y', a + b + 3)); A.add('root', boxm((0, a * .53, b * .53), (.92, .16, .16), .025), wood(c, 'x', a - b + 4)); A.add('root', boxm((a * .53, b * .53, 0), (.16, .16, .92), .025), wood(c, 'z', a * 2 + b + 5))
            for z in (-1, 1): A.add('root', ellm((a * .53, b * .53, z * .61), (.025, .025, .015), None, 6, 4), '#6B5B4B')
    for z in (-1, 1): A.add('root', boxm((0, 0, z * .555), (.15, 1.3, .06), .015, (0, 0, 45 * z)), wood('#BE8850', 'y', 9)); A.add('root', boxm((z * .555, 0, 0), (.06, 1.3, .15), .015, (45 * z, 0, 0)), wood('#BE8850', 'y', 8))
    A.ground = False; return A


def bale():
    A = Asset('bale', 256, ao=.55, ground=False)
    def straw(p): g = fbm(p * V(4, 34, 4) + 3, 3, 3)[:, None]; return rgb('#F0CE72') * (1.12 - .42 * np.clip((g - .42) * 4, 0, 1))
    m = A.field('root', warp(rbox((0, 0, 0), (.58, .58, .58), .1), .022, 5), straw, 420, 40); P, N = scatter_on(m, 90, 2); A.add('root', leaves(P, N, .22, 2, -.1, .9, .13), '#F7DE92')
    for x in (-.27, .27): A.add('root', tube([(x, .62 * max(-1, min(1, 1.35 * math.sin(a))), .62 * max(-1, min(1, 1.35 * math.cos(a)))) for a in np.linspace(0, math.tau, 25)[:-1]], .022, 6, True), '#C2543F')
    return A


def bench():
    A = Asset('bench', 256, ao=.6)
    for z in (-.18, 0, .18): A.add('root', boxm((0, .46, z), (1.8, .07, .15), .02), wood('#C98F56', 'x', int(z * 20) + 9))
    for y in (.72, .92): A.add('root', boxm((0, y, -.29 - (y - .72) * .2), (1.8, .15, .06), .02, (-10, 0, 0)), wood('#C98F56', 'x', int(y * 20)))
    for k in (-.72, .72): A.add('root', tube([(k, 0, .24), (k, .38, .2), (k, .41, -.18), (k, .6, -.28), (k, 1.0, -.37)], .035, 7), '#35624F'); A.add('root', tube([(k, .4, -.15), (k, 0, -.3)], .035, 7), '#35624F'); A.add('root', tube([(k, .4, .2), (k, .64, .2), (k, .66, -.28)], .028, 7), '#35624F')
    return A


def sign():
    A = Asset('sign', 256, ao=.5); w = wood('#8A5F3C')
    for k in (-1, 1): A.add('root', cylm((k * 1.12, 0, -.16), (k * 1.12, 2.2, -.16), .085, .075, 9, .02), w); A.add('root', lathe([(.1, 0), (.11, .04), (0, .15)], (k * 1.12, 2.19, -.16), 9), '#E2553B')
    A.add('root', boxm((0, 1.75, -.07), (2.96, 1.24, .1), .035), wood('#A8743F', 'x', 3))
    for y in (-1, 1): A.add('root', boxm((0, 1.75 + y * .59, -.02), (3.02, .11, .14), .03), wood('#7B5030', 'x', 2))
    for x in (-1, 1): A.add('root', boxm((x * 1.46, 1.75, -.02), (.11, 1.24, .14), .03), wood('#7B5030', 'y', 4))
    P = np.array([(x, .02, z) for x, z in [(-1.12 + .13 * math.cos(i), -.16 + .13 * math.sin(i)) for i in range(7)] + [(1.12 + .13 * math.cos(i), -.16 + .13 * math.sin(i)) for i in range(7)]]); A.add('root', leaves(P, np.tile(V(0, 1, 0), (14, 1)), .3, 3, -.8, .9, .3), '#6DB34F'); return A


def gateframe(name='gateframe', ice=False):
    A = Asset(name, 512, ao=.5); b = (lambda p: np.clip(ice_paint(p) * .97, 0, 1)) if ice else bricks('#C98A66', '#E8CDB0', .6, .3, .13); cap_ = '#F6FBFF' if ice else '#E6D3B3'
    for s in (-1, 1): A.add('root', boxm((s * 3.1, 2.95, 0), (1.1, 5.9, 1.1), .06), b); A.add('root', boxm((s * 3.1, .2, 0), (1.34, .4, 1.34), .07), cap_); A.add('root', boxm((s * 3.1, 5.82, 0), (1.3, .2, 1.3), .05), cap_); A.add('root', ellm((s * 3.1, 7.3, 0), (.36, .36, .36), None, 16, 10), '#BFE9FA' if ice else '#E9C04A'); A.add('root', lathe([(.3, 0), (.2, .1), (.16, .18)], (s * 3.1, 6.92, 0), 12), cap_)
    A.add('root', boxm((0, 6.4, 0), (7.7, .95, 1.16), .07), b if ice else planks('#A8743F', '#6B4426', 'y', .32, 2, 'x')); A.add('root', boxm((0, 6.93, 0), (8.0, .16, 1.4), .05), cap_)
    if ice: A.field('root', isect(warp(su(.12, rbox((0, 7.03, 0), (4.0, .13, .72), .1), *[cap((x, 6.95, .66), (x, 6.95 - q, .64), .12, .03) for x, q in ((-3.6, .5), (-2.9, .3), (-2.2, .5), (2.2, .35), (2.8, .55), (3.6, .35))]), .04, 2), rbox((0, 7, 0), (4.1, 1, 2), 0)), '#FFFFFF', 800, 150)
    return A


def door_zoo():
    A = Asset('door_zoo', 256, ao=.5, ground=False); A.add('root', boxm((0, 0, 0), (2.44, 3.95, .2), .03), planks('#3F9A72', '#24654A', 'x', .35, 4))
    for y in (-1.5, 0, 1.5): A.add('root', boxm((0, y, 0), (2.44, .26, .32), .03), wood('#2F7D5B', 'x', 2))
    for y in (-1.5, 1.5):
        for x in (-.95, 0, .95): A.add('root', ellm((x, y, .16), (.05, .05, .03), None, 8, 5), '#E9C04A')
    return A


def portcullis():
    A = Asset('portcullis', 256, ao=.5, ground=False)
    for i in range(7): x = -2.1 + i * .7; A.add('root', boxm((x, .05, 0), (.2, 3.9, .2), .03), '#6FA9CC'); A.add('root', lathe([(0, -.28), (.13, 0), (.1, .03)], (x, -1.88, 0), 8), '#E8F6FD')
    for y in (-1.3, -.35, .6, 1.55): A.add('root', boxm((0, y, .06), (4.8, .2, .16), .03), '#4E89AF')
    for i in range(7): A.field('root', cap((-2.1 + i * .7 + .1, .45, .16), (-2.1 + i * .7 + .1, .45 - .3 - .12 * (i % 3), .15), .06, .012), '#EAF8FF', 40, 20)
    return A


def farm_gate():
    A = Asset('farm_gate', 256, ao=.5)
    for y in (.38, .85, 1.32, 1.75): A.add('root', boxm((1.28, y, 0), (2.52, .17, .07), .02), wood('#B98A58', 'x', int(y * 7)))
    for x in (.1, 2.46): A.add('root', boxm((x, 1.05, 0), (.17, 1.75, .14), .025), wood('#93683F', 'y', 3))
    A.add('root', boxm((1.28, 1.06, .06), (2.7, .15, .05), .02, (0, 0, 30)), wood('#A87A4B', 'x', 5)); return A


def barn():
    A = Asset('barn', 1024, ao=.65, ao_dist=1.2); red, rd, wh = '#CC4438', '#8C2A24', '#FFF4E2'
    A.add('root', prism([(-3, 0), (3, 0), (3, 4.35), (1.7, 5.55), (0, 6.05), (-1.7, 5.55), (-3, 4.35)], -4.95, 4.95, 0), lambda p: np.where((np.abs(p[:, 2]) < 4.94)[:, None], planks(red, rd, 'z', .4, 2)(p), planks(red, rd, 'x', .4, 3)(p)))
    def shingle(p): r = np.floor((p[:, 1] * 2.1)); u = p[:, 2] / .5 + (r % 2) * .5; n = np.floor(u); t = _hh(np.stack([n, r, n * 0], 1), 2)[:, None]; e = np.clip(((p[:, 1] * 2.1 - r) - .08) / .1, 0, 1) * np.clip((.5 - np.abs(u - n - .5)) / .04, 0, 1); return rgb('#7D4A48') * (.85 + .3 * t) * (.62 + .38 * e[:, None])
    for s in (-1, 1):
        for a, b in (((3.35, 4.12), (1.72, 5.62)), ((1.78, 5.58), (0, 6.12))):
            d = V(b[0] - a[0], b[1] - a[1]); L = np.linalg.norm(d); A.add('root', boxm((s * (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .06, 0), (L + .1, .16, 10.6), .03, (0, 0, s * math.degrees(math.atan2(d[1], d[0])))), shingle)
    A.add('root', cylm((0, 6.2, -5.3), (0, 6.2, 5.3), .11, None, 8, .02), '#5E3634')
    for x in (-3, 3):
        for z in (-4.95, 4.95): A.add('root', boxm((x, 2.17, z), (.24, 4.35, .24), .03), wh)
    for x in (-1, 1): A.add('root', boxm((x * 3.02, 4.2, 0), (.1, .2, 9.9), .02), wh)
    X = -3.06                                                         # big double door, facing the path
    A.add('root', boxm((X, 1.55, 0), (.1, 3.1, 3.5), .02), planks('#B3392F', '#7A231E', 'z', .3, 5))
    for z in (-1.75, 0, 1.75): A.add('root', boxm((X - .06, 1.55, z), (.1, 3.2, .17), .02), wh)
    for y in (.1, 3.08): A.add('root', boxm((X - .06, y, 0), (.1, .17, 3.6), .02), wh)
    for z in (-.875, .875):
        for t in (-1, 1): A.add('root', boxm((X - .05, 1.58, z), (.07, 3.25, .13), .015, (t * 29, 0, 0)), wh)
    A.node('glow'); A.add('glow', boxm((X, 3.78, 0), (.09, .55, .8), .02), '#FFD98A')
    for y, z, a, b in ((3.48, 0, .1, 1.0), (4.08, 0, .1, 1.0), (3.78, -.45, .66, .1), (3.78, .45, .66, .1), (3.78, 0, .6, .05), (3.78, 0, .05, .9)): A.add('root', boxm((X - .06, y, z), (.08, a, b), .012), wh)
    for z in (-3.5, 3.5):
        A.add('glow', boxm((X, 2.2, z), (.08, .9, .9), .02), '#FFD98A')
        for y, q, a, b in ((1.72, 0, .1, 1.12), (2.68, 0, .1, 1.12), (2.2, -.5, 1.0, .1), (2.2, .5, 1.0, .1), (2.2, 0, .9, .05), (2.2, 0, .05, .9)): A.add('root', boxm((X - .05, y, z + q), (.08, a, b), .012), wh)
    A.add('root', boxm((0, 1.3, 5.0), (1.5, 2.6, .1), .02), planks('#B3392F', '#7A231E', 'x', .3, 5)); A.add('root', boxm((0, 4.5, 5.0), (1.1, 1.1, .1), .02), '#5A2A22')
    for x in (-.8, .8): A.add('root', boxm((x, 1.33, 5.04), (.14, 2.7, .1), .02), wh)
    A.add('root', boxm((0, 2.66, 5.04), (1.74, .14, .1), .02), wh)
    for y in (3.93, 5.07): A.add('root', boxm((0, y, 5.05), (1.3, .12, .1), .02), wh)
    for x in (-.6, .6): A.add('root', boxm((x, 4.5, 5.05), (.12, 1.2, .1), .02), wh)
    A.field('root', warp(ell((0, 4.12, 5.02), (.5, .22, .22)), .04, 7), '#EBCB6B', 160, 30); return A


def hometree():
    A = Asset('hometree', 1024, ao=.7, ao_dist=1.6); ang = [.55, 1.35, 2.3, 3.2, 4.1, 5.0, 5.9]
    f = su(.5, chain([(0, 0, 0), (.1, 3, 0), (0, 6.6, 0)], [2.75, 2.15, 1.9], .4), *[chain([(1.9 * math.sin(a), .9, 1.9 * math.cos(a)), (3.0 * math.sin(a), .25, 3.0 * math.cos(a)), (3.9 * math.sin(a), -.05, 3.9 * math.cos(a))], [.65, .36, .12], .2) for a in ang], cap((0, 5.2, 0), (2.8, 7.4, .6), .8, .45), cap((0, 5.2, 0), (-2.8, 7.5, .4), .8, .45))
    hole = su(.2, ell((0, 1.05, 2.9), (1.02, 1.35, 1.3)), cap((0, .3, 2.2), (0, .3, 3.6), .8, .8)); f = isect(sub(f, hole, .15), half('y', 0, -1)); W = rgb('#9A6A45')
    def bk(p): a = np.arctan2(p[:, 0], p[:, 2]); g = fbm(np.stack([np.sin(a) * 7, p[:, 1] * .7 + np.sin(a * 5) * .3, np.cos(a) * 7], 1), 2, 3)[:, None]; c = W * (1.15 - .62 * np.clip((g - .46) * 5, 0, 1)); m = np.clip(.5 - (hole(p)[:, None] - .03) / .06, 0, 1); return c * (1 - m) + rgb('#4A2C1C') * m
    A.field('root', f, bk, 4200, 100); A.add('root', tube([(1.1 * math.sin(a) * (1.0), 1.08 - 1.42 * math.cos(a), 2.72 - .28 * abs(math.cos(a)) - .1 * math.sin(a) ** 2) for a in np.linspace(.6, math.tau - .6, 22)], .13, 8), wood('#C08A5A')); A.node('glow')
    A.add('glow', ellm((0, .9, 1.75), (.75, .9, .1)), '#D98A3C')
    for k in (-1, 1):
        p, n = march(f, k * 1.05, 3.45); r = orient(n); R = rotm(r); A.add('glow', ellm(p, (.36, .4, .08), r), '#FFDF93'); A.add('root', tube([p + R @ V(.4 * math.cos(a), .44 * math.sin(a), .05) for a in np.linspace(0, math.tau, 19)[:-1]], .075, 7, True), wood('#C08A5A', 'x')); A.add('root', boxm(p + n * .07, (.06, .8, .06), .015, r), '#A87448'); A.add('root', boxm(p + n * .07, (.74, .06, .06), .015, r), '#A87448')
    for x, z, s, c in ((-1.75, 3.0, 1.1, '#E2553B'), (-2.1, 2.85, .7, '#F08A3C'), (1.95, 2.9, .9, '#E2553B')):
        A.add('root', lathe([(.09 * s, 0), (.07 * s, .3 * s)], (x, 0, z), 10), '#FFF3DC'); A.add('root', lathe([(.12 * s, .26 * s), (.26 * s, .28 * s), (.24 * s, .38 * s), (.14 * s, .5 * s), (0, .54 * s)], (x, 0, z), 14), paint(c, *[('#FFFFFF', ell((x + .16 * s * math.cos(q), .42 * s, z + .16 * s * math.sin(q)), (.045 * s,) * 3), .01) for q in range(6)]))
    g = ['#4E9A48', '#74BE58', '#35763C']; c = warp(su(.6, ell((0, 8.6, 0), (4.1, 2.1, 3.7)), ell((2.7, 7.8, .8), (2.2, 1.5, 2.1)), ell((-2.7, 7.9, .5), (2.3, 1.6, 2.1)), ell((.4, 10.0, -.4), (2.4, 1.4, 2.2))), .25, 1.0, 4); canopy(A, c, g, 1500, .75, 1500, 4, 6.4, 11, .8); return A


def biglog():
    A = Asset('biglog', 512, ground=False, ao=.6, ao_dist=.5); B = rgb('#8E603C')
    def bk(p): a = np.arctan2(p[:, 1], p[:, 2]); g = fbm(np.stack([p[:, 0] * .8, np.sin(a) * 6, np.cos(a) * 6], 1), 3, 3)[:, None]; c = B * (1.15 - .55 * np.clip((g - .46) * 5, 0, 1)); m = np.clip((p[:, 1:2] - .75 + (fbm(p * 1.6, 7)[:, None] - .5) * 1.4) / .12, 0, 1); return c * (1 - m) + rgb('#7DB554') * m
    def end(p): r = np.hypot(p[:, 1], p[:, 2]); k = np.sin((r + (fbm(p * 2, 1) - .5) * .12) * 32); return np.where((r > 1.3)[:, None], B, rgb('#EBC48C') * (1 - .16 * (k > .3))[:, None])
    f = warp(isect(cap((-9, 0, 0), (9, 0, 0), 1.44, 1.44), rbox((0, 0, 0), (4.68, 2, 2), 0)), .05, 1.6, 2); f = su(.15, f, cap((1.6, 1.1, .3), (2.1, 2.0, .6), .28, .2), cap((-2.6, 1.0, .7), (-3.0, 1.7, 1.1), .2, .12)); A.field('root', f, bk, 1500, 110)
    for s in (-1, 1): A.add('root', lathe([(0, -.02), (1.38, -.02), (1.36, .04), (0, .04)], (s * 4.7, 0, 0), 26, (0, 0, -90 * s)), end)
    P = V((2.12, 2.05, .62)) + np.random.default_rng(2).normal(0, .1, (22, 3)); A.add('root', leaves(P, np.tile(V(0, 1, 0), (22, 1)), .4, 2, .2, .7), '#6DB34F'); return A


def log():
    A = Asset('log', 128, ground=False, ao=.4); B = rgb('#A9754A')
    def bk(p): a = np.arctan2(p[:, 1], p[:, 2]); g = fbm(np.stack([p[:, 0] * 1.6, np.sin(a) * 3, np.cos(a) * 3], 1), 3, 3)[:, None]; return B * (1.12 - .45 * np.clip((g - .46) * 5, 0, 1))
    A.add('root', cylm((-1.38, 0, 0), (1.38, 0, 0), .3, .29, 12, .03), bk)
    for s in (-1, 1): A.add('root', lathe([(.25, 0), (.24, .025), (0, .025)], (s * 1.38, 0, 0), 12, (0, 0, -90 * s)), lambda p: rgb('#EBC48C') * (1 - .18 * (np.sin(np.hypot(p[:, 1], p[:, 2]) * 75) > .2))[:, None])
    return A


def lodge():
    A = Asset('lodge', 256, ao=.75, ao_dist=.3); A.field('root', isect(ell((0, .1, 0), (1.3, .72, .95)), half('y', 0, -1)), paint('#7A5236', grain=.2), 200, 30); rng = np.random.default_rng(6)
    for i in range(46):
        a = rng.uniform(0, math.tau); r = rng.uniform(.15, 1); y = .12 + .7 * math.sqrt(1 - r * r) + .04; c = V(1.25 * r * math.cos(a), y, .9 * r * math.sin(a)); d = V(math.cos(a + rng.normal(1.3, .6)), -.35 * r, math.sin(a + rng.normal(1.3, .6))); L = rng.uniform(.3, .6)
        A.add('root', cylm(c - d * L, c + d * L, rng.uniform(.035, .065), None, 6, 0), ['#A9754A', '#8E603C', '#C49363'][i % 3])
    return A


def owlpost():
    A = Asset('owlpost', 256, ao=.6); f = su(.08, cap((0, 0, 0), (0, 1.5, 0), .2, .15), *[cap((0, .2, 0), (.38 * math.cos(a), .02, .38 * math.sin(a)), .1, .04) for a in (.4, 2.5, 4.6)], cap((0, 1.05, 0), (.42, 1.3, .1), .075, .045)); A.field('root', isect(isect(f, half('y', 0, -1)), half('y', 1.58)), bark('#8A5F3C'), 420, 70)
    A.add('root', lathe([(.15, 0), (.145, .02), (0, .02)], (0, 1.58, 0), 12), '#EBC48C'); A.add('root', leaves(np.array([(.42, 1.32, .1)] * 7), np.tile(V(.3, 1, 0), (7, 1)), .24, 2, 0, .7), '#6DB34F'); return A


def snowman():
    A = Asset('snowman', 512, ao=.5); f = su(.06, ell((0, .68, 0), (.8, .72, .8)), ell((0, 1.72, 0), (.57, .54, .57)), ell((0, 2.52, 0), (.43, .41, .43))); A.field('root', isect(warp(f, .02, 3), half('y', 0, -1)), paint('#FFFFFF', ('#DBE8F6', half('y', .3), .3)), 1100, 80)
    A.field('root', cap((0, 2.48, .38), (.04, 2.44, .86), .075, .015), paint('#FF8B2B', grain=.1), 120, 36)
    for k in (-1, 1): p, n = march(f, k * .15, 2.62); A.add('root', ellm(p, (.05, .06, .035), orient(n)), '#26232C'); A.add('root', ellm(p + V(.015, .02, .03), (.014, .014, .01), None, 6, 4), '#FFFFFF')
    for i in range(7): x = -.2 + i * .4 / 6; p, n = march(f, x, 2.3 + 2.0 * x * x); A.add('root', ellm(p, (.026, .026, .02), None, 7, 5), '#26232C')
    for y in (1.52, 1.75, 1.98): p, n = march(f, 0, y); A.add('root', ellm(p, (.05, .05, .03), None, 8, 5), '#E2553B')
    A.add('root', tube([(.42 * math.cos(a), 2.17 + .02 * math.sin(3 * a), .42 * math.sin(a)) for a in np.linspace(0, math.tau, 21)[:-1]], .09, 8, True), lambda p: np.where((np.sin(np.arctan2(p[:, 0], p[:, 2]) * 10) > 0)[:, None], rgb('#E2553B'), rgb('#FFE9C9'))); A.add('root', boxm((.24, 1.88, .5), (.19, .56, .07), .03, (-14, 8, 8)), lambda p: np.where((np.sin(p[:, 1] * 30) > 0)[:, None], rgb('#E2553B'), rgb('#FFE9C9')))
    A.add('root', lathe([(.5, 0), (.52, .025), (.5, .05), (.33, .06), (.31, .46), (.29, .49), (0, .49)], (.02, 2.83, -.04), 20, (-6, 0, -6)), '#38406B'); A.add('root', lathe([(.335, 0), (.34, .02), (.335, .1), (.32, .11)], (.02, 2.9, -.045), 20, (-6, 0, -6)), '#F2C744')
    for k in (-1, 1): A.add('root', tube([(k * .5, 1.82, 0), (k * .85, 2.02, .08), (k * 1.15, 2.3, .1)], [.035, .03, .02], 6), '#7A5236'); A.add('root', tube([(k * .95, 2.11, .09), (k * 1.2, 2.12, .14)], [.022, .014], 5), '#7A5236'); A.field('root', su(.03, ell((k * 1.17, 2.34, .1), (.09, .12, .07)), ell((k * 1.07, 2.36, .13), (.04, .06, .04))), '#3F87D2', 90, 24)
    return A


def snowblock():
    A = Asset('snowblock', 256, ao=.45); A.field('root', isect(warp(su(.1, rbox((0, .8, 0), (.8, .8, .8), .16), ell((0, .1, 0), (1.0, .3, 1.0))), .03, 2), half('y', 0, -1)), paint('#FFFFFF', ('#CFE2F4', half('y', .5), .5)), 420, 44); return A


def icecube():
    A = Asset('icecube', 256, ao=.3, ground=False); A.add('root', boxm((0, 0, 0), (1, 1, 1), .07, None, 3), ice_paint); return A


def floe():
    A = Asset('floe', 256, ao=.3, ground=False); f = isect(warp(rbox((0, -.2, 0), (1.36, .42, 1.16), .16), .08, 1.4, 4), half('y', .16)); A.field('root', f, paint('#A8DDF3', ('#FFFFFF', half('y', .06, -1), .02, .04, 5)), 420, 60); return A


def haypile():
    A = Asset('haypile', 256, ao=.6)
    def straw(p): g = fbm(p * V(9, 22, 9), 3, 3)[:, None]; return rgb('#F0CE72') * (1.12 - .42 * np.clip((g - .42) * 4, 0, 1))
    m = A.field('root', isect(warp(su(.2, ell((0, 0, 0), (1, .8, .85)), ell((.3, .3, .1), (.55, .5, .5))), .05, 4), half('y', 0, -1)), straw, 360, 40); P, N = scatter_on(m, 260, 4); A.add('root', leaves(P, N, .42, 4, .1, .9, .12), straw); return A


def swing():
    A = Asset('swing', 256, ao=.55); w = wood('#A9754A')
    for z in (-1.45, 1.45):
        for x in (-.45, .45): A.add('root', cylm((x * 1.35, 0, z * 1.05), (x * .1, 3.15, z), .085, .07, 8, .015), w)
        A.add('root', boxm((0, 1.5, z * 1.02), (.75, .1, .1), .02), wood('#A9754A', 'x'))
    A.add('root', cylm((0, 3.15, -1.75), (0, 3.15, 1.75), .1, None, 10, .02), wood('#8E603C', 'z'))
    A.node('tire', (0, 3.15, -.35)); A.node('bananas', (0, 3.15, .75))
    A.add('tire', tube([(0, 3.1, -.35), (0, 1.55, -.35)], .025, 6), '#E8D6AC'); A.add('tire', tube([(0, 1.12 + .4 * math.sin(a), -.35 + .4 * math.cos(a)) for a in np.linspace(0, math.tau, 21)[:-1]], .125, 9, True), paint('#3E3C45', grain=.12))
    for i in range(6): a = i * 1.05; A.field('bananas', chain([(.03 * math.cos(a), 2.75, .75 + .03 * math.sin(a)), (.13 * math.cos(a), 2.6, .75 + .13 * math.sin(a)), (.14 * math.cos(a), 2.42, .75 + .14 * math.sin(a))], [.025, .05, .02], .02), paint('#FFD93B', ('#7A5A20', half('y', 2.43), .015)), 60, 22)
    A.add('bananas', tube([(0, 3.1, .75), (0, 2.72, .75)], .025, 6), '#E8D6AC'); return A


def truck(name, snow):
    A = Asset(name, 512, ao=.6, ao_dist=.6); c = '#4C95DB' if snow else '#E0533F'; d = '#2F6FAE' if snow else '#A93526'
    A.field('root', su(.08, rbox((0, .95, 1.9), (.92, .42, .62), .18), rbox((0, 1.35, 1.05), (.95, .8, .62), .2)), paint(c, ('#FFF4E2', half('y', .78), .01)), 900, 80); A.add('root', boxm((0, 1.72, 1.6), (1.5, .62, .12), .05, (-14, 0, 0)), '#BFE4F5')
    for k in (-1, 1): A.add('root', boxm((k * .945, 1.72, 1.08), (.06, .56, .72), .04), '#BFE4F5'); A.add('root', ellm((k * .58, .98, 2.52), (.16, .16, .07)), '#FFF0B0'); A.add('root', boxm((k * 1.12, 1.5, 1.5), (.18, .26, .08), .03), d)
    A.add('root', boxm((0, .85, 2.53), (.62, .26, .06), .03), '#4A4650'); A.add('root', boxm((0, .55, 2.55), (1.9, .18, .16), .05), '#E9E4D8'); A.add('root', boxm((0, .55, -.4), (1.5, .2, 4.2), .04), '#4A4650')
    A.add('root', boxm((0, .82, -1.0), (2.1, .16, 3.1), .03), wood('#B98A58', 'z')); 
    for k in (-1, 1): A.add('root', boxm((k * 1.0, 1.22, -1.0), (.12, .7, 3.1), .03), planks(c, d, 'y', .24, 3, 'z', .06))
    for z in (.5, -2.5): A.add('root', boxm((0, 1.22, z), (2.1, .7, .12), .03), planks(c, d, 'y', .24, 4, 'x', .06))
    for x in (-1, 1):
        for z in (1.75, -1.55): A.add('root', cylm((x * .72, .46, z), (x * 1.06, .46, z), .46, None, 18, .07), '#37353E'); A.add('root', cylm((x * 1.04, .46, z), (x * 1.09, .46, z), .22, None, 12, .02), '#E9E4D8')
    load = isect(warp(ell((0, 1.35, -1.0), (1.05, .75, 1.6)), .07, 2), rbox((0, 1.9, -1.0), (.93, 1, 1.42), 0)); A.field('root', load, '#FFFFFF' if snow else '#F0CE72', 500, 60)
    if not snow: P, N = scatter_on(field_mesh(load, 400, 50), 200, 3, 1.5); A.add('root', leaves(P, N, .4, 3, 0, .9, .12), '#F7DE92')
    return A


def star():
    A = Asset('star', 128, ground=False, ao=.25); A.add('root', prism([((.4 if i % 2 == 0 else .2) * math.cos(math.pi / 2 + i * math.pi / 5), (.4 if i % 2 == 0 else .2) * math.sin(math.pi / 2 + i * math.pi / 5)) for i in range(10)], -.1, .1, .045), paint('#FFD02E', ('#FFEA8A', half('y', .1, -1), .25), grain=0))
    for z in (-1, 1):
        for k in (-1, 1): A.add('root', ellm((k * .075, .03, z * .1), (.026, .042, .02), None, 8, 6), '#6B4210')
    return A


def key():
    A = Asset('key', 128, ground=False, ao=.4); c = '#FFC933'; A.add('root', tube([(.17 * math.cos(a), .22 + .17 * math.sin(a), 0) for a in np.linspace(0, math.tau, 19)[:-1]], .05, 8, True), c); A.add('root', cylm((0, .06, 0), (0, -.46, 0), .045, None, 9, .012), c); A.add('root', lathe([(.06, 0), (.075, .02), (.075, .05), (.06, .07)], (0, .0, 0), 10), '#E8A519')
    for y, w in ((-.4, .17), (-.27, .13)): A.add('root', boxm((w / 2 + .02, y, 0), (w, .07, .055), .012), c)
    return A


def lock():
    A = Asset('lock', 128, ground=False, ao=.4); A.add('root', boxm((0, 0, 0), (.46, .38, .18), .05), '#F2C230'); A.add('root', tube([(.14 * math.cos(a), .17 + .17 * math.sin(a), 0) for a in np.linspace(0, math.pi, 11)], .035, 8), '#9AA3AD'); A.add('root', ellm((0, .02, .09), (.045, .045, .02), None, 10, 6), '#4A3A20'); A.add('root', boxm((0, -.06, .09), (.035, .12, .03), .008), '#4A3A20'); return A


def button():
    A = Asset('button', 128, ground=False, ao=.3); A.add('root', lathe([(.36, 0), (.37, .05), (.32, .09), (0, .09)], (0, 0, 0), 20, (90, 0, 0)), '#6A6A74'); A.node('cap'); A.add('cap', lathe([(.26, .06), (.27, .16), (.2, .22), (0, .24)], (0, 0, 0), 20, (90, 0, 0)), '#FFFFFF'); return A


def leaf():
    A = Asset('leaf', 128, ground=False, ao=.2); A.field('root', su(.02, *[sub(ell((0, .02, .02), (.17, .045, .33), (0, 0, 0)), ell((0, .16, 0), (.1, .13, .5)), .03)]), paint('#6EDC52', ('#C9F7A0', ell((0, 0, 0), (.014, .2, .3)), .008), ('#3FA83B', half('z', -.2), .1)), 260, 40); A.add('root', tube([(0, 0, -.28), (.02, .04, -.42), (.03, .1, -.5)], .017, 6), '#4F9A3A'); return A


def berry():
    A = Asset('berry', 128, ground=False, ao=.5)
    for i, (x, y, z) in enumerate([(-.1, 0, 0), (.1, 0, .03), (0, .14, -.02), (0, -.03, .15), (0, -.06, -.13)]): c = ['#7B45C4', '#D93B68', '#8E55D6', '#E04B77', '#6A38AE'][i]; A.add('root', ellm((x, y, z), (.125, .125, .125), None, 12, 8), c); A.add('root', ellm((x - .035, y + .06, z + .09), (.03, .025, .02), None, 7, 5), '#FFFFFF')
    A.add('root', tube([(0, .2, 0), (.02, .32, 0)], .016, 6), '#4F9A3A'); A.add('root', leaves(np.array([(0, .27, 0)] * 4), np.array([(1, .4, 0), (-1, .4, 0), (0, .4, 1), (.2, .4, -1.)]), .22, 2, 0, .7), '#6DD04F'); return A


def grass():
    A = Asset('grass', 64, ao=.3, grade=.5); vs, ts, ns = [], [], []; rng = np.random.default_rng(3)
    for i in range(9):
        a = i * 2.4; r = rng.uniform(.02, .12); o = V(r * math.cos(a), 0, r * math.sin(a)); d = V(math.cos(a), 0, math.sin(a)); s = V(-d[2], 0, d[0]) * .032; h = rng.uniform(.26, .46); b = len(vs)
        vs += [o - s, o + s, o + V(0, h * .55, 0) + d * h * .14 - s * .8, o + V(0, h * .55, 0) + d * h * .14 + s * .8, o + V(0, h, 0) + d * h * .45]
        for t in ((0, 1, 3), (0, 3, 2), (2, 3, 4)):
            for q in (t, t[::-1]): ts.append([b + k for k in q]); ns.append([V(d[0] * .3, .954, d[2] * .3)] * 3)
    A.add('root', (np.array(vs), np.array(ts), np.array(ns)), '#8ED05E'); return A


def flower():
    A = Asset('flower', 64, ao=.2, grade=0); A.add('root', tube([(0, 0, 0), (.01, .15, .01), (0, .27, .02)], .012, 5), '#5FA848'); P = np.array([(0, .05, 0), (0, .06, 0)]); A.add('root', leaves(P, np.array([(1, .7, 0), (-1, .7, .3)]), .16, 1, 0, .8, .4), '#6DB34F'); A.node('petals'); A.add('root', ellm((0, .285, .025), (.034, .026, .034), None, 8, 5), '#FFC933')
    for i in range(5): a = i * math.tau / 5; A.add('petals', ellm((.062 * math.cos(a), .28, .025 + .062 * math.sin(a)), (.05, .015, .036), (0, -math.degrees(a), 0), 8, 5), '#FFFFFF')
    return A


def snowlump():
    A = Asset('snowlump', 128, ao=.4); A.field('root', isect(warp(su(.2, ell((0, 0, 0), (1, .5, .8)), ell((.45, 0, .3), (.55, .32, .5))), .05, 2.5), half('y', 0, -1)), paint('#FFFFFF', ('#D3E4F5', half('y', .12), .18)), 160, 30); return A


def crystal():
    A = Asset('crystal', 128, ao=.4)
    for x, z, h, t in ((0, 0, .8, (6, 0, -5)), (.17, .06, .5, (10, 0, -24)), (-.15, .05, .42, (8, 0, 25))): A.add('root', lathe([(.075, 0), (.1, h * .7), (0, h)], (x, -.03, z), 6, t, angle=20), paint('#8FD6F5', ('#E6FAFF', half('y', h * .55, -1), .15), grain=0))
    return A


ALL = [tree1, tree2, acacia, pine, bush, lambda: bush('berrybush', True), lambda: rock('rock1', 1), lambda: rock('rock2', 5, r=(.48, .4, .42)), lambda: rock('rock3', 9, r=(.55, .28, .38)),
       wall_brick, lambda: wall_brick('wall_brick_low', 1.2), wall_ice, lambda: wall_ice('wall_ice_low', 1.1), hedge, lambda: hedge('hedge_low', 1.1), wall_stone,
       lambda: fence('fence'), lambda: fence('fence_snow', True), iron_panel, iron_gate, iron_post, cage, cage_door, lamp, lambda: lamp('lamp_snow', True), crate, bale, bench, sign, gateframe, lambda: gateframe('gateframe_ice', True), door_zoo, portcullis,
       farm_gate, barn, hometree, biglog, log, lodge, owlpost, snowman, snowblock, icecube, floe, haypile, swing, lambda: truck('truck_snow', True), lambda: truck('truck_farm', False), star, key, lock, button, leaf, berry, grass, flower, snowlump, crystal]
NAMES = ['tree1', 'tree2', 'acacia', 'pine', 'bush', 'berrybush', 'rock1', 'rock2', 'rock3', 'wall_brick', 'wall_brick_low', 'wall_ice', 'wall_ice_low', 'hedge', 'hedge_low', 'wall_stone', 'fence', 'fence_snow', 'iron_panel', 'iron_gate', 'iron_post', 'cage', 'cage_door', 'lamp', 'lamp_snow', 'crate', 'bale', 'bench', 'sign', 'gateframe', 'gateframe_ice', 'door_zoo', 'portcullis', 'farm_gate', 'barn', 'hometree', 'biglog', 'log', 'lodge', 'owlpost', 'snowman', 'snowblock', 'icecube', 'floe', 'haypile', 'swing', 'truck_snow', 'truck_farm', 'star', 'key', 'lock', 'button', 'leaf', 'berry', 'grass', 'flower', 'snowlump', 'crystal']
