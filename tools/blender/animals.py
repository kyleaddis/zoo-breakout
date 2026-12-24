from kit import *

INK = '#2A1B1A'


def eyes(A, f, x, y, s, white=True, iris='#7A4A2C', z0=6, lean=.35, parent='body', lid=None):
    """Glossy eyes snapped to the head surface, on their own node so they can blink."""
    pr = [march(f, k * x, y, z0) for k in (-1, 1)]
    A.node('eyes', (0, y, pr[1][0][2]), parent)
    for (p, n), k in zip(pr, (-1, 1)):
        n = n * (1 - lean) + V(0, 0, 1) * lean; n /= np.linalg.norm(n); r = orient(n)
        R = rotm(r); c = p - n * s * .28
        if white: A.add('eyes', ellm(c - n * s * .1, (s * 1.12, s * 1.2, s * .6), r), '#FFFDF6')
        q = c + n * s * .06
        def col(P, q=q, s=s):
            t = np.clip((P[:, 1] - q[1]) / s * .9 + .75, 0, 1)[:, None]
            return rgb(iris) * (1 - t) + rgb(INK) * t
        A.add('eyes', ellm(q, (s * .84, s * .98, s * .6), r, 16, 10), col)
        A.add('eyes', ellm(q + R @ V(.26 * s, .36 * s, .47 * s), (s * .29, s * .31, s * .16), r, 10, 6), '#FFFFFF')
        A.add('eyes', ellm(q + R @ V(-.28 * s, -.34 * s, .47 * s), (s * .14, s * .15, s * .1), r, 8, 5), '#FFFFFF')


def smile(A, f, y, w, r=.012, node='body', z0=6, drop=None, split=True, color=INK):
    drop = w * .45 if drop is None else drop
    if not split:                                       # one simple curve
        pts = []
        for i in range(13):
            x = w * (i / 6 - 1); p, n = march(f, x, y - drop * (1 - (x / w) ** 2), z0); pts.append(p + n * r * .15)
        return A.add(node, tube(pts, r, 6), color)
    for k in (-1, 1):
        pts = []
        for i in range(8):
            t = i / 7; x = k * w * t; yy = y - drop * math.sin(math.pi * min(1, t * 1.0)) * .9 + drop * .5 * t
            p, n = march(f, x, yy, z0); pts.append(p + n * r * .15)
        A.add(node, tube(pts, r, 6, taper=False), color)


def on(f, x, y, z0=6): return march(f, x, y, z0)


def legs(A, spots, top, r0, r1, col, foot=None, footc=None, tris=260, splay=0, names=None):
    """Tapered legs with rounded paws, one joint each at the hip."""
    for i, (x, z) in enumerate(spots):
        n = A.node(names[i] if names else f'leg{i}', (x, top, z), 'body'); k = 1 if x > 0 else -1
        fr = foot or (r1 * 1.35, r1 * .85, r1 * 1.65)
        f = su(r1 * .8, cap((x, top, z), (x + k * splay, fr[1] * 1.2, z), r0, r1), ell((x + k * splay, fr[1] * .86, z + fr[2] * .3), fr))
        f = isect(f, half('y', .004, -1))
        A.field(n, f, col, tris, res=46)
        if footc:
            for j in (-1, 0, 1):
                p = V(x + k * splay + j * fr[0] * .52, fr[1] * .62, z + fr[2] * (1.2 - .13 * abs(j)))
                A.add(n, ellm(p, (fr[0] * .2, fr[1] * .34, fr[2] * .14), None, 8, 6), footc)


def ear(c, r, rot, cup=.6):
    o = ell(c, r, rot); R = rotm(rot); d = R @ V(0, -r[1] * .06, r[2] * .95)
    return sub(o, ell(V(*c) + d, (r[0] * cup, r[1] * (cup + .12), r[2] * .8), rot), .02)


def inner(c, r, rot, cup=.68):
    R = rotm(rot); return ell(V(*c) + R @ V(0, -r[1] * .06, r[2] * 1.0), (r[0] * cup, r[1] * (cup + .1), r[2] * 1.02), rot)


def fox():
    A = Asset('fox'); A.node('body'); O, W, D = '#F07F2E', '#FFF3E2', '#4B2E27'
    er = [((.21, 1.52, .5), (.125, .27, .075), (-8, 8, -17))]
    head = su(.12, ell((0, 1.2, .56), (.37, .31, .32)), sym(ell((.23, 1.09, .6), (.17, .14, .17), (0, 0, 20))), cap((0, 1.1, .78), (0, 1.07, 1.03), .15, .068))
    f = su(.1, ell((0, .76, .2), (.33, .33, .36)), ell((0, .74, -.24), (.32, .31, .36)), cap((0, .85, .33), (0, 1.1, .5), .25, .22), head)
    f = su(.05, f, sym(ear(*er[0])))
    A.field('body', f, paint(O,
        (W, su(.05, ell((0, .7, .55), (.24, .34, .28)), sym(ell((.25, 1.03, .72), (.2, .14, .28), (0, 0, 24))), ell((0, 1.0, .93), (.16, .1, .24))), .012, .035, 13),
        ('#D9621E', ell((0, 1.04, -.1), (.13, .12, .62)), .06, .03),
        (D, isect(sym(ell(er[0][0], (.2, .4, .2), er[0][2])), half('y', 1.6, -1)), .012, .02),
        ('#FFE3D0', sym(inner(*er[0])), .012)), 3000)
    A.add('body', ellm((0, 1.1, 1.085), (.062, .05, .048)), '#2B1A1C'); A.add('body', ellm((.015, 1.127, 1.11), (.02, .012, .014), None, 8, 5), '#A08A92')
    smile(A, f, 1.03, .1, .011)
    eyes(A, f, .155, 1.225, .083)
    legs(A, [(-.19, .34), (.19, .34), (-.2, -.34), (.2, -.34)], .56, .135, .078, paint(O, (D, half('y', .33), .012, .04, 18)), footc='#2E1C19')
    t = [(0, .8, -.5), (0, .86, -.76), (0, 1.08, -1.0), (0, 1.38, -1.1), (0, 1.62, -1.02)]
    A.node('tail', t[0], 'body')
    A.field('tail', chain(t, [.075, .17, .215, .17, .03], .12), paint(O, (W, half('y', 1.27, -1), .014, .07, 9), ('#D9621E', cap(t[0], t[1], .11), .07)), 800)
    return A


def bunny():
    A = Asset('bunny'); A.node('body'); C, P, W = '#E9D8C6', '#F59DB2', '#FFFAF2'
    e = ((.13, 1.72, .33), (.098, .42, .07), (-9, 5, -11))
    f = su(.12, ell((0, .56, -.12), (.4, .4, .45)), ell((0, .62, .22), (.31, .33, .3)), ell((0, 1.07, .4), (.35, .32, .32)),
           sym(ell((.13, .96, .62), (.13, .105, .11))), sym(ell((.27, .42, -.2), (.17, .25, .27))))
    f = su(.045, f, sym(ear(*e)))
    A.field('body', f, paint(C, (W, su(.05, ell((0, .55, .5), (.22, .31, .26)), ell((0, .95, .72), (.22, .13, .16))), .014, .03, 14),
        ('#D3B99F', ell((0, .98, -.35), (.2, .2, .4)), .08, .03), (P, sym(inner(*e, .62)), .012), ('#F9BCC5', sym(ell((.27, .99, .6), (.075, .05, .12))), .03)), 3000)
    A.add('body', ellm((0, 1.035, .735), (.05, .036, .034)), '#E8708C')
    smile(A, f, .985, .075, .01)
    A.add('body', boxm((0, .895, .715), (.075, .07, .025), .012), '#FFFFFF')
    eyes(A, f, .165, 1.14, .088, white=False, iris='#8A4B3A')
    legs(A, [(-.16, .3), (.16, .3), (-.23, -.2), (.23, -.2)], .42, .1, .078, paint(C, (W, half('y', .16), .014, .03, 18)), foot=(.1, .072, .19), footc='#F7C6CC')
    A.node('tail', (0, .62, -.52), 'body')
    A.field('tail', warp(ell((0, .64, -.6), (.17, .17, .16)), .02, 13), W, 360, 40)
    return A


def raccoon():
    A = Asset('raccoon'); A.node('body'); G, L, K = '#8C8995', '#E6E2E6', '#2C2A33'
    e = ((.235, 1.42, .47), (.115, .145, .06), (-5, 10, -26))
    head = su(.1, ell((0, 1.15, .54), (.385, .29, .3)), sym(ell((.27, 1.04, .56), (.15, .12, .15), (0, 0, 25))), cap((0, 1.05, .75), (0, 1.03, .93), .14, .075))
    f = su(.11, ell((0, .7, .18), (.35, .33, .35)), ell((0, .72, -.25), (.38, .36, .38)), cap((0, .8, .3), (0, 1.05, .48), .25, .22), head)
    f = su(.045, f, sym(ear(*e)))
    A.field('body', f, paint(G, (L, ell((0, .55, .42), (.24, .3, .32)), .014, .04, 14), ('#6E6B78', ell((0, 1.05, -.2), (.2, .16, .6)), .08, .04),
        (L, su(.03, sym(ell((.21, 1.1, .75), (.23, .175, .3), (0, 0, 14))), ell((0, 1.0, .85), (.16, .1, .2))), .012, .02, 15),
        (K, sym(ell((.185, 1.125, .82), (.175, .085, .4), (0, 0, -20))), .012, .018, 15), (K, ell((0, 1.36, .75), (.035, .2, .3)), .014, .015),
        (L, sym(inner(*e)), .012)), 3000)
    A.add('body', ellm((0, 1.065, .985), (.06, .046, .045)), '#1B181E'); A.add('body', ellm((.014, 1.09, 1.01), (.018, .011, .012), None, 8, 5), '#9A96A8')
    smile(A, f, .985, .095, .011)
    eyes(A, f, .165, 1.15, .078, iris='#6B4A30')
    legs(A, [(-.2, .32), (.2, .32), (-.21, -.32), (.21, -.32)], .55, .13, .08, paint(G, (K, half('y', .3), .014, .04, 18)), footc='#17151B')
    t = [(0, .78, -.52), (0, .92, -.8), (0, 1.16, -1.02), (0, 1.46, -1.1), (0, 1.7, -1.04)]; A.node('tail', t[0], 'body')
    def rings(p):
        u = -p[:, 2] * .5 + p[:, 1] * .9; m = (np.sin(u * 17 + 1.2 + (fbm(p * 14, 3) - .5) * 1.4) > 0)[:, None]
        return np.where(m, rgb(K), rgb('#A6A2AE')) * (1 + (fbm(p * V(18, 8, 18), 2)[:, None] - .5) * .15)
    A.field('tail', chain(t, [.09, .16, .185, .16, .07], .1), rings, 800)
    return A


def monkey():
    A = Asset('monkey'); A.node('body'); B, T = '#8B5534', '#F0C9A0'
    f = su(.11, ell((0, .98, 0), (.31, .38, .28)), ell((0, .76, -.02), (.3, .24, .27)), cap((0, 1.2, 0), (0, 1.42, .03), .2, .17),
           ell((0, 1.66, .04), (.37, .34, .32)), ell((0, 1.54, .25), (.23, .155, .14)))
    f = su(.05, f, cap((0, 1.96, .04), (.03, 2.1, .1), .05, .015))
    ears = sym(ear((.41, 1.66, .02), (.14, .16, .055), (0, 18, 0)))
    f = su(.035, f, ears)
    A.field('body', f, paint(B, (T, su(.03, sym(ell((.125, 1.7, .33), (.16, .155, .2))), ell((0, 1.53, .33), (.25, .16, .2))), .012, .01), (T, ell((0, .9, .28), (.22, .3, .16)), .014, .03, 15),
        (T, sym(ell((.42, 1.65, .075), (.095, .115, .06))), .014), ('#EFA58F', sym(ell((.24, 1.55, .33), (.07, .045, .1))), .03)), 3000)
    for k in (-1, 1): p, n = on(f, k * .035, 1.605); A.add('body', ellm(p, (.017, .013, .01), None, 8, 5), '#5B3020')
    smile(A, f, 1.54, .13, .013, split=False, drop=.075)
    eyes(A, f, .125, 1.735, .078, iris='#7A4322')
    limb = [('leg0', -.33, 1.24, .56), ('leg1', .33, 1.24, .56), ('leg2', -.17, .7, .64), ('leg3', .17, .7, .64)]
    for i, (n, x, y, L) in enumerate(limb):
        k = np.sign(x); arm = i < 2; A.node(n, (x, y, .02), 'body'); x2 = x + k * (.13 if arm else .02)
        end = (x2, y - L, .03); foot = ell((x2, .055, .1), (.1, .055, .16)) if not arm else su(.02, ell((x2, y - L - .04, .03), (.075, .09, .06)), ell((x2 - k * .06, y - L - .01, .08), (.03, .05, .03)))
        g = su(.05, cap((x, y, .02), end, .16 if not arm else .1, .075), foot)
        A.field(n, isect(g, half('y', .003, -1)), paint(B, (T, half('y', (y - L + .03) if arm else .13), .012, .02, 18)), 380, 50)
    t = [(0, .72, -.24), (0, .66, -.48), (0, .84, -.72), (0, 1.14, -.74), (0, 1.3, -.56), (0, 1.2, -.42), (0, 1.09, -.5)]; A.node('tail', t[0], 'body')
    A.field('tail', chain(t, [.055, .055, .055, .055, .053, .05, .045], .05), paint(B, ('#6E4026', half('z', -.7), .1)), 1100, 110)
    return A


def hippo():
    A = Asset('hippo'); A.node('body'); H, D, P = '#A392C4', '#7D6CA0', '#F3B0C0'
    head = su(.16, ell((0, 1.3, 1.12), (.52, .46, .5)), ell((0, 1.1, 1.62), (.58, .37, .4)), sym(ell((.27, 1.3, 1.74), (.19, .17, .2))), ell((0, .84, 1.5), (.46, .17, .4)))
    f = su(.2, ell((0, 1.02, -.05), (.84, .7, 1.2)), ell((0, 1.1, .75), (.62, .56, .5)), head)
    er = ((.4, 1.8, .92), (.13, .16, .07), (-5, 14, -28)); f = su(.05, f, sym(ear(*er)))
    f = su(.08, f, sym(ell((.25, 1.67, 1.23), (.16, .15, .16))))
    A.field('body', f, paint(H, ('#D6C6E4', ell((0, .5, .1), (.62, .42, 1.2)), .08, .05, 6), (P, ell((0, .82, 1.68), (.56, .09, .5)), .02, .01), ('#C2AEDB', ell((0, 1.05, 1.95), (.56, .3, .28)), .07, .03),
        (P, sym(inner(*er)), .016), ('#F0A3BC', sym(ell((.5, 1.12, 1.55), (.14, .1, .2))), .05), (D, sym(ell((.55, 1.45, -.5), (.12, .07, .09))), .02, .04), (D, sym(ell((.45, 1.58, -.15), (.08, .06, .07))), .02, .04), (D, sym(ell((.66, 1.2, -.2), (.06, .06, .08))), .02, .03)), 3400)
    for k in (-1, 1):
        p, n = on(f, k * .21, 1.34); A.add('body', ellm(p - n * .012, (.06, .045, .03), orient(n)), '#5A4A78')
        p, n = on(f, k * .24, .93); A.add('body', boxm(p + V(0, -.015, .0), (.1, .1, .07), .03), '#FFFBEF')
    eyes(A, f, .25, 1.69, .098, iris='#5B3A6E')
    legs(A, [(-.48, .72), (.48, .72), (-.5, -.72), (.5, -.72)], .62, .3, .225, H, foot=(.265, .15, .28), footc='#EADFF3')
    A.node('tail', (0, 1.2, -1.15), 'body'); A.field('tail', su(.04, cap((0, 1.2, -1.12), (0, 1.0, -1.34), .06, .035), ell((0, .95, -1.37), (.055, .08, .05))), paint(H, (D, half('y', 1.0), .02)), 160, 36)
    return A


def elephant():
    A = Asset('elephant'); A.node('body'); E, D, P = '#98A5B5', '#76849A', '#EDB2BC'
    tr = [(0, 2.12, 1.68), (0, 1.75, 1.92), (0, 1.32, 1.98), (0, .95, 1.98), (0, .72, 2.12), (0, .72, 2.3)]
    f = su(.2, ell((0, 1.62, -.1), (.9, .82, 1.15)), ell((0, 1.8, .7), (.68, .68, .5)), ell((0, 2.42, 1.2), (.62, .6, .56)), ell((0, 2.12, 1.45), (.42, .4, .4)), sym(ell((.3, 2.0, 1.42), (.2, .2, .22))))
    f = su(.12, f, chain(tr, [.27, .215, .175, .15, .135, .125], .08))
    c, r, rot = (.94, 2.32, .92), (.56, .66, .1), (0, -24, 8)
    lobe = su(.12, ell(c, r, rot), ell((.88, 1.95, .95), (.34, .44, .09), (0, -24, 14)))
    f = su(.1, f, sym(lobe))
    base = paint(E, ('#B9C4D0', ell((0, 1.0, 0), (.7, .5, 1.1)), .1, .05, 5), (P, sym(isect(su(.1, ell((.97, 2.3, 1.02), (.4, .5, .12), rot), ell((.92, 1.98, 1.04), (.22, .33, .12), rot)), half('x', .5, -1))), .03, .02), ('#F0B4BE', sym(ell((.42, 2.15, 1.66), (.12, .09, .16))), .05))
    def wrinkles(p):
        col = base(p); m = (p[:, 2] > 1.62) & (p[:, 1] < 1.95); w = np.clip((np.sin(p[:, 1] * 46) - .72) * 3.5, 0, 1) * m
        return col * (1 - .2 * w[:, None])
    A.field('body', f, wrinkles, 4200, 100)
    for k in (-1, 1): A.add('body', tube([(k * .3, 1.96, 1.55), (k * .36, 1.72, 1.76), (k * .38, 1.62, 2.0), (k * .36, 1.68, 2.2)], [.085, .078, .056, .014], 10), '#FFF6E0')
    eyes(A, f, .33, 2.43, .092, iris='#4A5A7A')
    for k in (-1, 1):
        p, n = on(f, k * .34, 2.6); A.add('body', tube([p + V(-.1, -.012, .015), p + V(0, .03, .02), p + V(.1, -.012, .015)], .018, 6), D)
    legs(A, [(-.5, .62), (.5, .62), (-.52, -.68), (.52, -.68)], 1.2, .36, .275, paint(E, (D, isect(half('y', .5), half('y', .45, -1)), .02, .02)), foot=(.32, .17, .33), footc='#F3EADB', tris=340)
    A.node('tail', (0, 1.95, -1.15), 'body'); A.field('tail', su(.03, cap((0, 1.95, -1.12), (0, 1.35, -1.36), .055, .03), ell((0, 1.25, -1.38), (.06, .13, .06))), paint(E, ('#4B5568', half('y', 1.33), .02)), 180, 40)
    return A


def giraffe():
    A = Asset('giraffe', 512); A.node('body'); Y, S, C = '#F7C35B', '#B4652B', '#FFF0CF'
    def patches(p):
        q = p * 3.6; i = np.floor(q).astype(np.int64); d1 = np.full(len(p), 9.); d2 = d1.copy()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    c = i + np.array([dx, dy, dz]); o = np.stack([_n(c, 1), _n(c, 2), _n(c, 3)], 1)
                    d = np.linalg.norm(q - c - o, axis=1); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
        return d2 - d1
    from kit import _h as _n
    def coat(p, hi=99):
        m = np.clip((patches(p) - .17) / .05, 0, 1)
        low = np.clip((p[:, 1] - .75) / .15, 0, 1); belly = np.clip((p[:, 1] - 1.68) / .1, 0, 1) if hi == 'b' else 1
        m = (m * low * belly)[:, None]; b = rgb(Y) * (1 - .0) ; b = b * low[:, None] + rgb(C) * (1 - low[:, None])
        return b * (1 - m) + rgb(S) * m
    f = su(.14, ell((0, 2.02, .22), (.46, .5, .5)), ell((0, 1.98, -.35), (.44, .45, .5)), cap((0, 2.2, .45), (0, 2.75, .72), .32, .2))
    A.field('body', f, lambda p: coat(p, 'b'), 2000)
    n0 = V(0, 2.3, .55); A.node('neck', n0, 'body'); hd = V(0, 4.06, 1.2)
    head = su(.08, ell(hd, (.22, .23, .27)), cap(hd + V(0, -.03, .16), hd + V(0, -.12, .5), .16, .125), ell(hd + V(0, -.12, .53), (.15, .115, .12)))
    er = (hd + V(.3, .1, -.08), (.17, .08, .05), (0, 20, 22))
    nk = su(.1, cap((0, 2.35, .56), (0, 3.95, 1.1), .245, .15), head); nk = su(.04, nk, sym(ear(*er)))
    muz = ell(hd + V(0, -.16, .58), (.24, .15, .27))
    def ncol(p):
        col = coat(p); r = np.linalg.norm(p - hd, axis=1); m = np.clip((r - .5) / .08, 0, 1)[:, None]; m = np.where((p[:, 1:2] > 3.72) & (p[:, 2:3] > 1.05), 0, m)
        col = col * m + rgb(Y) * (1 - m); d = np.clip(.5 - muz(p) / .03, 0, 1)[:, None]; col = col * (1 - d) + rgb(C) * d
        d = np.clip(.5 - sym(inner(*er))(p) / .02, 0, 1)[:, None]; return col * (1 - d) + rgb('#F6BFA8') * d
    A.field('neck', nk, ncol, 2400, 120)
    A.field('neck', warp(chain([(0, 2.55, .42), (0, 3.2, .7), (0, 3.85, .93), (0, 4.2, 1.08)], [.05, .07, .07, .03], .04), .02, 12), '#8A4A22', 380, 80)
    for k in (-1, 1):
        A.add('neck', cylm(hd + V(k * .1, .16, -.02), hd + V(k * .125, .4, -.06), .035, .028, 8), Y); A.add('neck', ellm(hd + V(k * .127, .43, -.065), (.058, .058, .058), None, 10, 7), '#6B3A20')
        p, n = on(nk, k * .055, hd[1] - .08); A.add('neck', ellm(p, (.02, .014, .012), None, 8, 5), '#7A4A30')
    smile(A, nk, hd[1] - .165, .1, .011, 'neck')
    eyes(A, nk, .15, hd[1] + .04, .074, parent='neck', white=False)
    legs(A, [(-.24, .42), (.24, .42), (-.25, -.5), (.25, -.5)], 1.8, .17, .088, lambda p: np.where(p[:, 1:2] < .2, rgb('#6B4230'), coat(p)), foot=(.11, .1, .13), tris=360)
    A.node('tail', (0, 2.15, -.78), 'body'); A.field('tail', su(.03, cap((0, 2.15, -.78), (0, 1.5, -.98), .045, .025), ell((0, 1.38, -1.0), (.055, .15, .055))), paint(Y, ('#6B3A20', half('y', 1.5), .02)), 180, 40)
    return A


def bear(name='bear', C='#8D5833', L='#C99763', N='#2A1C1A', cub='#6F4226', iris='#5B3720'):
    A = Asset(name); A.node('body')
    er = ((.32, 1.99, .88), (.16, .16, .08), (-4, 10, -22))
    head = su(.12, ell((0, 1.66, .98), (.5, .44, .43)), sym(ell((.27, 1.52, 1.04), (.24, .2, .22))), ell((0, 1.53, 1.38), (.235, .185, .2)))
    f = su(.18, ell((0, 1.05, -.2), (.76, .68, .82)), ell((0, 1.14, .5), (.64, .6, .5)), head); f = su(.06, f, sym(ear(*er)))
    A.field('body', f, paint(C, (L, ell((0, 1.5, 1.5), (.25, .2, .28)), .02, .03, 12), (L, ell((0, .95, .95), (.36, .3, .3)) if name == 'bear' else ell((0, .5, .1), (.5, .3, .8)), .03, .05, 9), (cub, ell((0, 1.72, -.3), (.34, .2, .85)), .1, .05, 8),
        (L, sym(inner(*er)), .02)), 3300)
    A.add('body', ellm((0, 1.625, 1.555), (.1, .072, .06)), N); A.add('body', ellm((.025, 1.665, 1.59), (.03, .017, .018), None, 8, 5), '#9A8A8A')
    smile(A, f, 1.475, .125, .015)
    eyes(A, f, .2, 1.76, .085, white=False, iris=iris)
    legs(A, [(-.42, .55), (.42, .55), (-.44, -.6), (.44, -.6)], .85, .3, .21, paint(C, (cub, half('y', .2), .05, .05, 9)), foot=(.25, .14, .3), footc='#3A2A26' if name == 'bear' else '#6E6A70')
    A.node('tail', (0, 1.3, -.95), 'body'); A.field('tail', ell((0, 1.32, -1.0), (.14, .14, .13)), C, 160, 30)
    return A


def polarbear(): return bear('polarbear', '#F4F1EA', '#FFFFFF', '#2B2A33', '#DDE2EA', '#38455E')


def seal():
    A = Asset('seal'); A.node('body'); G, L = '#8797AA', '#DCE5EC'
    f = su(.16, ell((0, .42, .05), (.48, .4, .72)), cap((0, .38, -.4), (0, .24, -.95), .32, .12), cap((0, .5, .45), (0, .85, .68), .34, .27), ell((0, .98, .76), (.37, .345, .36)), sym(ell((.1, .87, 1.06), (.125, .1, .1))))
    A.field('body', isect(f, half('y', .005, -1)), paint(G, (L, su(.05, ell((0, .25, .35), (.4, .36, .8)), ell((0, .82, 1.05), (.26, .17, .24))), .03, .03, 9), *[('#66768B', ell(c, (r, r, r)), .02, .03) for c, r in (((.3, .72, -.1), .09), ((-.24, .76, -.28), .1), ((.12, .8, .02), .06), ((-.36, .62, .1), .07), ((.34, .5, -.45), .07), ((-.1, 1.3, .6), .06), ((.14, 1.27, .58), .045))]), 2600)
    A.add('body', ellm((0, .965, 1.13), (.07, .05, .045)), '#2A2630')
    smile(A, f, .885, .085, .012)
    for k in (-1, 1):
        for j in range(3):
            y = .9 - j * .035; A.add('body', tube([(k * .14, y, 1.13), (k * .27, y + .015 - j * .02, 1.14), (k * .39, y + .01 - j * .045, 1.06)], [.006, .005, .003], 5), '#FFFFFF')
    eyes(A, f, .165, 1.06, .098, white=False, iris='#3B3A55')
    for i, k in enumerate((-1, 1)):
        A.node(f'leg{i}', (k * .38, .3, .3), 'body'); A.field(f'leg{i}', su(.06, cap((k * .36, .3, .3), (k * .64, .08, .24), .11, .07), ell((k * .7, .055, .18), (.19, .05, .14), (0, k * 25, 0))), paint(G, ('#66768B', half('y', .09), .04)), 300, 44)
    A.node('tail', (0, .22, -.95), 'body'); A.field('tail', su(.06, cap((0, .22, -.9), (0, .16, -1.05), .12, .08), sym(ell((.17, .11, -1.2), (.12, .05, .22), (0, 32, 0)))), paint(G, ('#66768B', half('z', -1.2), .06)), 420, 44)
    return A


def penguin():
    A = Asset('penguin'); A.node('body'); K, W, O = '#2B3145', '#FFFFFF', '#FF9E2C'
    f = su(.14, ell((0, .6, 0), (.42, .53, .38)), ell((0, 1.23, .02), (.36, .335, .32))); f = su(.04, f, cap((0, 1.55, 0), (.03, 1.68, -.06), .035, .01), cap((0, .32, -.32), (0, .2, -.5), .12, .04))
    A.field('body', f, paint(K, (W, su(.06, ell((0, .55, .36), (.32, .46, .3)), sym(ell((.125, 1.19, .3), (.165, .19, .22)))), .012, .008), ('#FFD36B', sym(ell((.3, .98, .2), (.12, .07, .16), (0, 0, -30))), .035), ('#FFB9B9', sym(ell((.2, 1.1, .32), (.06, .04, .1))), .03)), 2400)
    A.field('body', su(.02, cap((0, 1.17, .28), (0, 1.13, .47), .085, .022), ell((0, 1.12, .34), (.075, .035, .09))), paint(O, ('#E07A14', half('y', 1.13), .01)), 260, 40)
    eyes(A, f, .125, 1.27, .072, white=False, iris='#39405E')
    for k in (-1, 1):
        A.field('body', su(.03, ell((k * .17, .05, .16), (.12, .05, .16)), *[ell((k * .17 + j * .075, .04, .29), (.042, .036, .07)) for j in (-1, 0, 1)]), O, 260, 40)
    for i, k in enumerate((-1, 1)):
        A.node(f'leg{i}', (k * .37, .98, 0), 'body'); A.field(f'leg{i}', su(.05, ell((k * .47, .7, 0), (.065, .33, .17), (0, 0, k * 14)), cap((k * .36, .96, 0), (k * .42, .85, 0), .09, .07)), paint(K, ('#4A5270', half('y', .5), .08)), 320, 44)
    return A


def beaver():
    A = Asset('beaver'); A.node('body'); B, D, L = '#99602F', '#5E3820', '#D29A62'
    er = ((.25, 1.33, .4), (.09, .09, .05), (0, 10, -25))
    f = su(.13, ell((0, .55, -.1), (.44, .42, .48)), ell((0, .62, .22), (.36, .36, .32)), ell((0, 1.05, .48), (.37, .32, .32)), sym(ell((.15, .93, .68), (.17, .13, .14)))); f = su(.04, f, sym(ear(*er)))
    A.field('body', f, paint(B, (L, su(.05, ell((0, .5, .48), (.27, .33, .22)), ell((0, .92, .78), (.3, .15, .16))), .02, .04, 13), ('#7C4B22', ell((0, 1.0, -.3), (.26, .22, .5)), .08, .05, 10), (L, sym(inner(*er)), .015)), 2800)
    A.add('body', ellm((0, 1.03, .82), (.085, .058, .05)), '#2A1C18'); A.add('body', ellm((.02, 1.06, .85), (.025, .014, .014), None, 8, 5), '#96827A')
    for k in (-1, 1): A.add('body', boxm((k * .04, .815, .775), (.072, .12, .03), .014), '#FFF9E6')
    smile(A, f, .9, .12, .012)
    eyes(A, f, .165, 1.13, .076)
    legs(A, [(-.23, .3), (.23, .3), (-.26, -.22), (.26, -.22)], .36, .13, .09, paint(B, (D, half('y', .2), .02, .04, 14)), foot=(.12, .07, .17), footc='#2F1C12')
    A.node('tail', (0, .28, -.5), 'body')
    def scales(p):
        u = (p[:, 0] + p[:, 2]) * 13; v = (p[:, 0] - p[:, 2]) * 13; m = np.clip((np.maximum(np.abs(np.sin(u * 1.57)), np.abs(np.sin(v * 1.57))) - .9) * 12, 0, 1)[:, None]
        return rgb('#6B4A38') * (1 - .35 * m)
    A.field('tail', su(.06, cap((0, .3, -.45), (0, .2, -.62), .13, .08), ell((0, .15, -.95), (.29, .055, .42), (-6, 0, 0))), scales, 420, 50)
    return A


def owl():
    A = Asset('owl'); A.node('body'); B, L, D, O = '#94683F', '#F3DDB5', '#614126', '#F5A52E'
    f = su(.12, ell((0, .62, 0), (.4, .5, .36)), ell((0, 1.24, .02), (.42, .34, .35))); f = su(.05, f, sym(cap((.24, 1.42, .02), (.36, 1.74, -.02), .11, .012)), cap((0, .3, -.28), (0, .12, -.5), .16, .08))
    body = paint(B, (L, ell((0, .55, .34), (.29, .4, .28)), .014, .02, 14), ('#FBEBCB', sym(ell((.16, 1.24, .32), (.2, .215, .2))), .012, .012, 20), (D, isect(sym(ell((.3, 1.6, 0), (.14, .28, .14))), half('y', 1.5, -1)), .03, .03))
    def chest(p):
        c = body(p); y = p[:, 1] * 9; r = np.floor(y); x = p[:, 0] * 9 + (r % 2) * .5; d = np.hypot((x - np.floor(x) - .5), (y - r - .55) * 1.2)
        m = (np.abs(d - .3) < .07) & (y - r < .55) & (p[:, 2] > .14) & (p[:, 1] < .92) & (np.abs(p[:, 0]) < .25)
        return np.where(m[:, None], rgb('#B98A55'), c)
    A.field('body', f, chest, 2600)
    A.field('body', su(.02, cap((0, 1.2, .34), (0, 1.08, .45), .055, .012)), O, 140, 30)
    eyes(A, f, .165, 1.26, .125, white=False, iris='#E8901E')
    for k in (-1, 1):
        A.field('body', su(.02, cap((k * .15, .2, .08), (k * .15, .04, .12), .05, .045), *[cap((k * .15, .035, .12), (k * .15 + j * .07, .03, .27), .035, .022) for j in (-1, 0, 1)]), O, 260, 40)
    def feathers(p):
        v = p[:, 1] * 8 + np.abs(np.sin(p[:, 2] * 24)) * .35; m = np.clip((np.abs(v - np.floor(v) - .5) - .38) * 12, 0, 1)[:, None]
        return rgb('#7D5532') * (1 - .3 * m)
    for i, k in enumerate((-1, 1)):
        A.node(f'wing{i}', (k * .36, .96, 0), 'body'); A.field(f'wing{i}', su(.05, ell((k * .43, .66, -.02), (.075, .36, .25), (8, 0, k * 6)), cap((k * .42, .5, -.14), (k * .42, .28, -.24), .07, .03)), feathers, 420, 46)
    return A


def keeper(kind):
    C = dict(zoo=dict(shirt='#5C9A4C', pants='#C9A56B', skin='#F4C39B', hair='#6B4327', boot='#5A3A25'), ice=dict(shirt='#3F87D2', pants='#33425F', skin='#F6CFB2', hair='#D08A33', boot='#3A3F52'), farm=dict(shirt='#C9483C', pants='#456BA3', skin='#DDA57F', hair='#6A4526', boot='#4B3324'))[kind]
    A = Asset('keeper_' + kind, ao=.38, ao_dist=.3); A.node('body'); S = C['skin']; puff = .035 if kind == 'ice' else 0
    torso = su(.08, ell((0, 1.38, 0), (.33 + puff, .24, .23 + puff)), ell((0, 1.08, .02), (.32 + puff, .27, .25 + puff)))
    def cloth(p):
        c = np.repeat(rgb(C['shirt'])[None], len(p), 0) * (1 + (fbm(p * 9, 1)[:, None] - .5) * .12)
        if kind == 'farm':
            a = (np.sin(p[:, 0] * 38) > .35).astype(float)[:, None]; b = (np.sin(p[:, 1] * 38) > .35).astype(float)[:, None]; c = c * (1 - .2 * a) * (1 - .2 * b)
            bib = (np.abs(p[:, 0]) < .17) & (p[:, 1] < 1.38) & (p[:, 2] > 0); st = (np.abs(np.abs(p[:, 0]) - .14) < .035) & (p[:, 1] >= 1.3); c = np.where((bib | st | (p[:, 1] < 1.02))[:, None], rgb(C['pants']), c)
        elif kind == 'ice':
            q = np.clip((np.abs(np.sin(p[:, 1] * 21)) - .1) / .1, 0, 1)[:, None]; c = c * (.78 + .22 * q); c = np.where((np.abs(p[:, 0:1]) < .012) & (p[:, 2:3] > 0), rgb('#24507F'), c)
        else:
            c = np.where((np.abs(p[:, 0:1]) < .012) & (p[:, 2:3] > 0), rgb('#40702F'), c)
        return c
    A.field('body', torso, cloth, 900, 64)
    A.add('body', lathe([(.33 + puff, 0), (.345 + puff, .02), (.345 + puff, .07), (.33 + puff, .09)], (0, .9, .01), 20, sz=.78), '#4A2F20'); A.add('body', boxm((0, .945, .275 + puff * .8), (.12, .09, .03), .01), '#F4C63D')
    A.field('body', su(.05, ell((0, .86, 0), (.29, .15, .21))), C['pants'], 240, 40)
    if kind == 'zoo':
        for k in (-1, 1):
            p, n = on(torso, k * .15, 1.38); A.add('body', boxm(p + V(0, 0, -.002), (.14, .13, .035), .012, orient(n)), '#4E8740'); A.add('body', boxm(p + V(0, .05, .012), (.15, .045, .035), .01, orient(n)), '#6BAB58')
        A.add('body', cylm((.15, 1.5, .2), (.15, 1.5, .245), .038, None, 10, .008), '#F4C63D')
        A.add('body', tube([(-.13, 1.55, .13), (-.1, 1.4, .24), (0, 1.28, .285), (.1, 1.4, .24), (.13, 1.55, .13)], .01, 5), '#2E2A33'); A.add('body', ellm((0, 1.26, .295), (.04, .035, .03), None, 8, 6), '#D9DDE3')
    if kind == 'ice': A.add('body', tube([(.2 * math.cos(a), 1.6 + .01 * math.sin(3 * a), .19 * math.sin(a)) for a in np.linspace(0, math.tau, 17)[:-1]], .075, 8, True), '#FFFFFF')
    if kind == 'farm': A.add('body', tube([(.14 * math.cos(a), 1.585, .13 * math.sin(a)) for a in np.linspace(0, math.tau, 17)[:-1]], .05, 8, True), '#F2C744')
    # limbs, in the order the walk cycle expects
    for i, k in ((0, -1), (1, 1)):
        n = A.node(f'leg{i}', (k * .15, .88, 0), 'body'); A.field(n, cap((k * .14, .86, 0), (k * .16, .2, 0), .15, .115), C['pants'], 240, 40)
        A.field(n, isect(su(.06, cap((k * .16, .24, 0), (k * .16, .1, 0), .125, .11), ell((k * .16, .08, .09), (.12, .1, .2))), half('y', .004, -1)), paint(C['boot'], ('#2B1C16', half('y', .045), .006)), 260, 40)
    for i, k in ((2, -1), (3, 1)):
        n = A.node(f'leg{i}', (k * .36, 1.5, 0), 'body'); hand = (k * .47, .9, .05); w = .12 if kind == 'ice' else .1
        A.field(n, su(.03, cap((k * .33, 1.49, 0), (k * .44, 1.2, 0), w + .01, w - .01), cap((k * .44, 1.2, 0), (k * .47, 1.0, .04), w - .01, w - .015)), cloth if kind != 'farm' else (lambda p: cloth(p * V(1, 1, 1) + V(0, 9, 0))), 260, 40)
        A.field(n, su(.025, ell(hand, (.07, .09, .07)), ell((k * .41, .93, .09), (.03, .055, .03))), S if kind != 'ice' else '#E2553B', 160, 30)
    # head
    hd = su(.07, ell((0, 1.92, .01), (.27, .28, .255)), ell((0, 1.83, .05), (.24, .19, .2)), cap((0, 1.55, 0), (0, 1.75, 0), .1, .11), sym(ell((.275, 1.9, 0), (.05, .075, .045))))
    A.field('body', hd, paint(S, ('#F59C8C', sym(ell((.16, 1.835, .22), (.065, .045, .1))), .035)), 1000, 60)
    A.field('body', ell((0, 1.875, .275), (.05, .048, .05)), paint(S, ('#EFA184', ell((0, 1.86, .3), (.06, .05, .05)), .04)), 100, 24)
    smile(A, hd, 1.8, .085, .011, split=False, drop=.04)
    A.field('body', sub(ell((0, 1.95, -.03), (.292, .28, .275)), su(.03, ell((0, 1.8, .22), (.27, .24, .26)), rbox((0, 1.55, 0), (.4, .19, .4))), .03), C['hair'], 420, 46)
    for k in (-1, 1): p, n = on(hd, k * .1, 2.03); A.add('body', tube([p + V(-.045, -.004, .008), p + V(0, .016, .012), p + V(.045, -.004, .008)], .014, 6), C['hair'])
    eyes(A, hd, .1, 1.94, .044, white=False, iris='#5A3A2A')
    if kind == 'zoo':
        A.add('body', lathe([(.25, .02), (.46, -.03), (.475, -.015), (.46, .0), (.29, .05), (.28, .16), (.23, .23), (.1, .26), (0, .245)], (0, 2.07, -.01), 24, (-5, 0, 0)), '#E9CF93'); A.add('body', lathe([(.292, 0), (.298, .01), (.292, .065), (.284, .07)], (0, 2.125, -.01), 24, (-5, 0, 0)), '#7A4E2C')
    elif kind == 'ice':
        hat = ell((0, 2.05, -.01), (.3, .27, .29)); hat = isect(hat, half('y', 2.03, -1))
        A.field('body', hat, lambda p: rgb('#E2553B') * (.86 + .14 * np.clip(np.abs(np.sin(np.arctan2(p[:, 0], p[:, 2]) * 14)) * 2, 0, 1))[:, None], 500, 44)
        A.add('body', tube([(.29 * math.cos(a), 2.06, .28 * math.sin(a) - .01) for a in np.linspace(0, math.tau, 21)[:-1]], .055, 8, True), '#FFFFFF'); A.field('body', warp(ell((0, 2.36, -.01), (.09, .09, .09)), .012, 22), '#FFFFFF', 200, 30)
    else:
        straw = lambda p: rgb('#EFCB6E') * (.82 + .18 * fbm(np.stack([np.arctan2(p[:, 0], p[:, 2]) * 3, np.hypot(p[:, 0], p[:, 2]) * 60, p[:, 1] * 50], 1), 1))[:, None]
        A.add('body', lathe([(.25, .02), (.4, .0), (.56, -.045), (.57, -.03), (.42, .025), (.28, .05), (.265, .17), (.2, .23), (0, .235)], (0, 2.07, -.01), 26, (-4, 0, 0)), straw); A.add('body', lathe([(.284, 0), (.292, .01), (.283, .06), (.27, .065)], (0, 2.125, -.01), 24, (-4, 0, 0)), '#C0392F')
        for k in (-1, 1): p, n = on(hd, k * .06, 1.825); A.field('body', cap(p + V(-k * .03, .008, .02), p + V(k * .075, -.02, .005), .03, .012), C['hair'], 90, 24)
        L = (.47, .56, .06)
        for y, r in ((.0, .1), (.27, .085)): A.add('leg3', cylm((L[0], L[1] + y, L[2]), (L[0], L[1] + y + .035, L[2]), r, None, 14, .01), '#3B3430')
        A.node('glow', L, 'leg3'); A.add('glow', cylm((L[0], L[1] + .035, L[2]), (L[0], L[1] + .27, L[2]), .066, .058, 14, .01), '#FFE08A')
        for a in range(4): t = a * math.pi / 2 + .78; A.add('leg3', cylm((L[0] + .085 * math.cos(t), L[1] + .03, L[2] + .085 * math.sin(t)), (L[0] + .072 * math.cos(t), L[1] + .275, L[2] + .072 * math.sin(t)), .009, None, 6, 0), '#3B3430')
        A.add('leg3', tube([(L[0], L[1] + .3 + .09 * math.sin(a), L[2] + .075 * math.cos(a)) for a in np.linspace(0, math.pi, 9)], .009, 6), '#3B3430')
    return A


ALL = [fox, bunny, raccoon, monkey, hippo, elephant, giraffe, polarbear, seal, penguin, beaver, owl, bear, lambda: keeper('zoo'), lambda: keeper('ice'), lambda: keeper('farm')]
NAMES = ['fox', 'bunny', 'raccoon', 'monkey', 'hippo', 'elephant', 'giraffe', 'polarbear', 'seal', 'penguin', 'beaver', 'owl', 'bear', 'keeper_zoo', 'keeper_ice', 'keeper_farm']
