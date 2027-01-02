"""Pictures for the devil's skull: blood that draws itself, and the caretaker's map. Run: Blender -b -P make_scene8_pictures.py -- OUTDIR
Sigil_Floor, Sigil_Stream, Sigil_Wall, Sigil_Small, Map_Graveyard (which also makes Map_Graveyard_Normal). ONLY=Sigil_Wall,... makes only those.
PREVIEW=/some/folder also writes what each sigil looks like when it is 20, 40, 60, 80 and 100 percent drawn.
The sigils are not pictures to look at but instructions for the shader Graveyard/Blood Sigil, 16 bits per channel:
red = the shape, green = when the blood gets there (0 first, 1 last), blue = how thick it lies, alpha = 1."""
import sys, os, zlib, struct
import numpy as np
from math import sin, cos, pi, radians, atan2, hypot, ceil
OUT = sys.argv[sys.argv.index('--')+1]; os.makedirs(OUT, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__))
ONLY = set(filter(None, os.environ.get('ONLY', '').split(','))); PREVIEW = os.environ.get('PREVIEW')
want = lambda name: not ONLY or name in ONLY
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
mix = lambda a, b, t: np.asarray(a)*(1-t[..., None])+np.asarray(b)*t[..., None]
def fbm(n, seed, h, w, o=5, m=None):            # soft noise, 0 to 1. n: patches across, m: patches down (as many as fit, if not given)
    t = 0; r = np.random.default_rng(seed); a = 1; s = 0; m = m or max(1, round(n*h/w))
    for k in range(o):
        p, q = n*2**k, m*2**k; g = r.random((q+2, p+2)).astype(np.float32); y, x = np.linspace(0, q, h, endpoint=False), np.linspace(0, p, w, endpoint=False); i, j = y.astype(int), x.astype(int); v, u = (y-i)[:, None].astype(np.float32), (x-j)[None].astype(np.float32); v, u = v*v*(3-2*v), u*u*(3-2*u); A = g[i]; B = g[i+1]
        t = t+a*((A[:, j]*(1-u)+A[:, j+1]*u)*(1-v)+(B[:, j]*(1-u)+B[:, j+1]*u)*v); s += a; a *= .55
    return np.clip((t/s-.5)*1.8+.5, 0, 1)
def blur(a, r):                                 # three box filters: near enough to a soft one
    for _ in range(3):
        for ax in (0, 1): k = 2*r+1; p = np.pad(a, [(r+1, r) if i == ax else (0, 0) for i in range(a.ndim)], mode='edge'); c = np.cumsum(p, ax, dtype=np.float64); a = (np.take(c, range(k, c.shape[ax]), ax)-np.take(c, range(0, c.shape[ax]-k), ax))/k
    return a.astype(np.float32)
def save(name, a, bits=8, folder=None):         # rows from the top. Every row is stored as its difference from the one above, which packs better
    top = 2**bits-1; a = (np.clip(a, 0, 1)*top+.5).astype(np.uint32); h, w, n = a.shape; a = a.astype('>u2' if bits == 16 else np.uint8); raw = np.frombuffer(a.tobytes(), np.uint8).reshape(h, -1); up = raw.copy(); up[1:] -= raw[:-1]
    ch = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d)); f = f'{folder or OUT}/{name}.png'
    open(f, 'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR', struct.pack('>IIBBBBB', w, h, bits, 2 if n == 3 else 6, 0, 0, 0))+ch(b'IDAT', zlib.compress(np.concatenate([np.full((h, 1), 2, np.uint8), up], 1).tobytes(), 7))+ch(b'IEND', b'')); print('picture', name, f'{w} x {h}, {bits} bits')

# ================================================================ how it will look: the shader's sums done here, for the eye only
lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c)/12.92, ((np.asarray(c)+.055)/1.055)**2.4)
def under(name, h, w, metres, X=0, Y=0):        # what it lies on, in linear light: boards, plaster with the map on it, or earth. X, Y: the middle of this piece
    if name == 'Sigil_Wall':
        c = mix((.34, .30, .22), (.46, .41, .31), fbm(5, 1, h, w, 6)); f = f'{OUT}/Map_Graveyard.png'
        if os.path.exists(f): m = read(f); mh, mw = m.shape[:2]; u = (((np.arange(w)+.5)/w-.5)*metres+X)/1.50+.5; v = .5-((.5*h-np.arange(h)-.5)/w*metres+Y-.04)/1.86; i, j = np.nonzero((v >= 0) & (v < 1))[0], np.nonzero((u >= 0) & (u < 1))[0]; c[np.ix_(i, j)] = m[np.ix_((v[i]*mh).astype(int), (u[j]*mw).astype(int))]
    elif name == 'Sigil_Small': c = mix((.10, .085, .06), (.20, .22, .12), fbm(60, 2, h, w, 4))
    else: x = np.arange(w)/w*metres/.16; i = x.astype(int); g = fbm(140, 3, h, w, 3, 4); c = mix((.14, .095, .065), (.33, .235, .165), np.clip(.25+.35*np.random.default_rng(4).random(400)[i][None]+.45*(g-.5), 0, 1)); c = c*(1-.75*(np.minimum(x % 1, 1-x % 1) < .02))[None, :, None]
    return lin(c)
def read(f):                                    # only what save() writes
    d = open(f, 'rb').read(); p, z = 8, b''
    while p < len(d):
        n, = struct.unpack('>I', d[p:p+4]); t = d[p+4:p+8]
        if t == b'IHDR': w, h, bits, kind = struct.unpack('>IIBB', d[p+8:p+18])
        if t == b'IDAT': z += d[p+8:p+8+n]
        p += 12+n
    q = 3 if kind == 2 else 4; a = np.frombuffer(zlib.decompress(z), np.uint8).reshape(h, -1)[:, 1:]; a = np.cumsum(a, 0, dtype=np.uint8); return a.reshape(h, w, q)/255. if bits == 8 else np.frombuffer(a.tobytes(), '>u2').reshape(h, w, q)/65535.
def shade(a, metres, bg, drawn, lamps, eye, wet=1., glow=0., ambient=.05, at=(0, 0), thin=3.6, deep_=.009, front=.04, swell=.7, shine=.8):     # lamps: (x, y, height, strength)
    R, G, B = (a[..., i].astype(np.float32) for i in range(3)); h, w = R.shape; px = metres/w; reach = drawn*1.04; dif = lambda q, ax: (np.roll(q, -1, ax)-np.roll(q, 1, ax))/(2*px); one = lambda ax: np.minimum(np.abs(np.roll(G, -1, ax)-G), np.abs(np.roll(G, 1, ax)-G))/px; speed = np.clip(np.hypot(one(1), one(0)), .01, 1)
    since = np.maximum(reach-G, 0); settled = np.clip(since/.03, 0, 1); behind = since/speed; here = np.maximum(ss(0, .008, behind), settled); fresh = np.maximum(np.exp(-((behind-front)/(front*.7))**2), .6*np.exp(-since/.008)*here)*(1-settled); rise = 1-np.exp(-behind/(front*.5)); rise = rise+(1-rise)*settled
    cover, T = R*here, B*here*rise*(1+swell*fresh); sx, sy = dif(T, 1)*deep_*(.4+.6*wet), -dif(T, 0)*deep_*(.4+.6*wet); y, x = np.mgrid[:h, :w].astype(np.float32); x = (x-w/2)*px+at[0]; y = (h/2-y)*px+at[1]
    sx = sx+.02*np.sin(x*71+2.7*np.sin(y*43)); sy = sy+.02*np.sin(y*67+2.9*np.sin(x*39)); q = np.maximum(1, np.hypot(sx, sy)/1.2); n = np.dstack([-sx/q, -sy/q, np.ones_like(sx)]); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    v = np.dstack([eye[0]-x, eye[1]-y, np.full_like(x, eye[2])]); v /= np.linalg.norm(v, axis=-1, keepdims=True); a2 = (.75+(.20-.75)*wet)**4; fall, shin, ground = np.full((h, w), ambient, np.float32), np.zeros((h, w), np.float32)+ambient*.05*wet, np.full((h, w), ambient, np.float32)
    for lx, ly, lz, power in lamps:
        l = np.dstack([lx-x, ly-y, np.full_like(x, lz)]); d2 = (l*l).sum(-1); l /= np.sqrt(d2)[..., None]; e = power/d2; nl = np.clip((n*l).sum(-1), 0, 1); hv = l+v; hv /= np.linalg.norm(hv, axis=-1, keepdims=True); nh, lh = np.clip((n*hv).sum(-1), 0, 1), np.clip((l*hv).sum(-1), 0, 1)
        fall += e*nl; ground += e*l[..., 2]; shin += e*nl*np.minimum(a2/((nh*nh*(a2-1)+1.00001)**2*np.maximum(.1, lh*lh)*(a2**.5*4+2)), 200)*(.04+.6*(1-lh)**5)
    deep = np.clip(T*1.1, 0, 1); c = lin((.20, .004, .004))*((thin+(.55-thin)*np.sqrt(deep))*(1+.5*fresh))[..., None]; r = c[..., 0]; brown = np.dstack([r*.55, r*.16+c[..., 1], r*.09+c[..., 2]]); c = brown+(c-brown)*wet; al = cover*(.80+.17*np.clip(T*2.5, 0, 1))
    heart = np.clip(T*1.7, 0, 1); out = bg*ground[..., None]*(1-al)[..., None]+c*(fall*al)[..., None]+(shin*shine*cover)[..., None]+np.array((3.2, .2, .03))*(glow*(.12+.88*heart*heart)*(1-.3*(.5+.5*np.sin(G*45)))*(1+fresh)*cover)[..., None]; out = 1-np.exp(-out*1.4); return np.where(out <= .0031308, out*12.92, 1.055*np.maximum(out, 1e-9)**(1/2.4)-.055)
def preview(name, a, metres):
    h, w = a.shape[:2]; s = half(a) if w > 1024 else a; bg = under(name, *s.shape[:2], metres); floor = name != 'Sigil_Wall'; q = metres/4.6; lamps = [(-1.9*q, 1.5*q, 1.5*q, 3.0*q*q), (.5*q, -2.3*q, 1.5*q, 2.8*q*q)]; eye = (0, -2.9*q, 1.7*q) if floor else (0, 0, 2.6); os.makedirs(PREVIEW, exist_ok=True)
    shots = [shade(s, metres, bg, d, lamps, eye) for d in (.2, .4, .6, .8, 1.)]; shots.append(shade(s, metres, bg, 1., [], eye, glow=.55, ambient=.002)); g = np.full((s.shape[0], 8, 3), .5); save(name+'_steps', np.concatenate([np.concatenate([shots[0], g, shots[1], g, shots[2]], 1), np.full((8, s.shape[1]*3+16, 3), .5), np.concatenate([shots[3], g, shots[4], g, shots[5]], 1)], 0)[::2, ::2], folder=PREVIEW); save(name+'_done', shots[4], folder=PREVIEW)
CLOSE = dict(Sigil_Floor=[(0, 0, .8, 1., 'pool'), (.95, 1.37, .9, 1., 'tip'), (.15, .54, .7, .54, 'front'), (0, 2.0, .7, 1., 'stream')], Sigil_Wall=[(.21, .66, .7, 1., 'pin'), (0, -1.2, .8, .2, 'climb'), (1.1, .5, .9, 1., 'cracks')], Sigil_Small=[(0, -.6, .5, 1., 'close')])        # x, y, how wide, how far drawn
def closer(name, a, metres, x, y, size, drawn=1., f='close', **k):          # a piece of it, pixel for pixel, twice as large
    h, w = a.shape[:2]; px = w/metres; n = int(size*px/2); cx, cy = int((x+metres/2)*px), int((h/px/2-y)*px); cx, cy = min(max(cx, n), w-n), min(max(cy, n), h-n); c = a[cy-n:cy+n, cx-n:cx+n]; X, Y = cx/px-metres/2, h/px/2-cy/px; bg = under(name, 2*n, 2*n, size, X, Y)
    c = shade(c, size, bg, drawn, [(X-size*.45, Y+size*.35, size*.55, size*size*.62)], (X, Y-size*1.1, size*.9), at=(X, Y), **k); save(f'{name}_{f}', np.repeat(np.repeat(c, 2, 0), 2, 1) if n < 400 else c, folder=PREVIEW)

# ================================================================ blood
# Everything is measured in metres from the middle of the picture, x to the right and y up.
half = lambda a: (a[::2, ::2]+a[1::2, ::2]+a[::2, 1::2]+a[1::2, 1::2])/4
def double(a, h, w):                            # twice as big, softly
    a = np.repeat(np.repeat(a, 2, 0), 2, 1)[:h, :w]; p = np.pad(a, 1, mode='edge'); return (p[:-2, 1:-1]+p[2:, 1:-1]+p[1:-1, :-2]+p[1:-1, 2:]+2*a)/6
class Blood:
    def __init__(s, w, h, metres, seed, rough=.004):    # metres: width of the picture. rough: how far its edges wander
        s.w, s.h, s.k = w, h, w/metres; s.r = np.random.default_rng(seed); s.W, s.H = metres, h/s.k
        s.F = np.full((h, w), -99., np.float32); s.G = np.ones((h, w), np.float32); s.L = np.full((h, w), 1/81., np.float32)       # how far inside the edge (pixels), when, and how steeply it rises from its edge
        n = lambda size, sd, o: fbm(max(1, round(metres/size)), sd, h, w, o)-.5
        s.edge = (n(.10, seed+1, 3)*1.3+n(.034, seed+2, 2)*.9+n(.013, seed+3, 2)*.28)*2*rough*s.k; s.lag, s.late = n(.035, seed+4, 3), n(.055, seed+5, 1)
    def lay(s, y0, y1, x0, x1, f, t, steep):    # merge something new into the picture. Whoever came first at a spot keeps the time there
        F, G = s.F[y0:y1, x0:x1], s.G[y0:y1, x0:x1]; new, old = f > 0, F > 0; take = np.where(new & old, t < G, np.where(new | old, new, f > F))
        s.G[y0:y1, x0:x1] = np.where(take, t, G); s.L[y0:y1, x0:x1] = np.where(new & (~old | (f > F)), steep, s.L[y0:y1, x0:x1]); s.F[y0:y1, x0:x1] = np.maximum(F, f)
    def stroke(s, P, wide, t, rough=1., bead=9., tongue=.7, step=.012, smooth=True):
        """P: points. wide: half its width, one number or one per point. t: (start, end) or one per point. bead: over how many pixels it rises from its edge. tongue: how far its middle runs ahead of its sides"""
        P = np.array(P, float); n = len(P); wide = np.broadcast_to(np.asarray(wide, float), n).copy(); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.asarray(t, float); t = t[0]+(t[1]-t[0])*d/max(d[-1], 1e-9) if len(t) == 2 and n != 2 or n == 2 else t
        m = max(2, int(d[-1]/step)+1); q = np.linspace(0, d[-1], m)
        if smooth and n > 2:                    # a soft curve through the points
            Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); i = np.clip(np.searchsorted(d, q, 'right')-1, 0, n-2); u = ((q-d[i])/np.maximum(d[i+1]-d[i], 1e-9))[:, None]; a, b, c, e = Q[i], Q[i+1], Q[i+2], Q[i+3]; X = .5*(2*b+(c-a)*u+(2*a-5*b+4*c-e)*u*u+(3*b-a-3*c+e)*u**3)
        elif smooth or n == 2: X = np.stack([np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1])], 1)
        else: X, q = P, d
        wd, tm = np.interp(q, d, wide)*s.k, np.interp(q, d, t); x, y = (X[:, 0]+s.W/2)*s.k-.5, (s.H/2-X[:, 1])*s.k-.5
        pad = wd.max()+14; x0, x1, y0, y1 = max(0, int(x.min()-pad)), min(s.w, int(x.max()+pad)+1), max(0, int(y.min()-pad)), min(s.h, int(y.max()+pad)+1)
        if x0 >= x1 or y0 >= y1: return X
        f, T = np.full((y1-y0, x1-x0), -99., np.float32), np.ones((y1-y0, x1-x0), np.float32); E = s.edge[y0:y1, x0:x1]*rough; J = s.late[y0:y1, x0:x1]
        for k in range(len(X)-1):
            ax, ay, bx, by = x[k], y[k], x[k+1], y[k+1]; r = max(wd[k], wd[k+1])+13; i0, i1, j0, j1 = max(y0, int(min(ay, by)-r)), min(y1, int(max(ay, by)+r)+2), max(x0, int(min(ax, bx)-r)), min(x1, int(max(ax, bx)+r)+2)
            if i0 >= i1 or j0 >= j1: continue
            yy, xx = np.mgrid[i0:i1, j0:j1].astype(np.float32); vx, vy = bx-ax, by-ay; l2 = max(vx*vx+vy*vy, 1e-9); u = np.clip(((xx-ax)*vx+(yy-ay)*vy)/l2, 0, 1); dist = np.hypot(xx-ax-u*vx, yy-ay-u*vy); w = wd[k]+(wd[k+1]-wd[k])*u; g = w-dist
            sl = (slice(i0-y0, i1-y0), slice(j0-x0, j1-x0)); perpx = (tm[k+1]-tm[k])/l2**.5; late = tm[k]+(tm[k+1]-tm[k])*u+perpx*(tongue*w*np.clip(dist/np.maximum(w, 1), 0, 1.3)**2+J[sl]*.045*s.k); on = g > f[sl]; f[sl] = np.where(on, g, f[sl]); T[sl] = np.where(on, late, T[sl])
        s.lay(y0, y1, x0, x1, f+E, T, 1/bead**2); return X
    def drop(s, x, y, r, t, grow=.01, stretch=1., turn=0., rough=.6, bead=7.):     # a round spot that swells from its middle
        cx, cy, q = (x+s.W/2)*s.k-.5, (s.H/2-y)*s.k-.5, r*s.k*stretch+10; x0, x1, y0, y1 = max(0, int(cx-q)), min(s.w, int(cx+q)+2), max(0, int(cy-q)), min(s.h, int(cy+q)+2)
        if x0 >= x1 or y0 >= y1: return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); xx -= cx; yy -= cy; c, n = cos(turn), sin(turn); d = np.hypot((xx*c-yy*n)/stretch, xx*n+yy*c); s.lay(y0, y1, x0, x1, r*s.k-d+s.edge[y0:y1, x0:x1]*rough, (t+grow*np.clip(d/(r*s.k), 0, 1.3)**2).astype(np.float32), 1/bead**2)
    def spatter(s, X, t, n, reach, big=.007, late=.01, along=None):        # drops thrown to both sides of a stroke
        t = np.interp(np.linspace(0, 1, len(X)), np.linspace(0, 1, len(t)), t)
        for _ in range(n):
            i = int(s.r.uniform(0, len(X)-1.01)); d = X[i+1]-X[i]; d = d/max(np.hypot(*d), 1e-9); q = reach*(.35+abs(s.r.normal(0, .5)))*s.r.choice([-1, 1]); a = X[i]+np.array([-d[1], d[0]])*q+d*s.r.normal(0, reach*.5); r = big*s.r.uniform(.22, 1)**1.7*(1.2-min(.8, abs(q)/reach*.5)); s.drop(a[0], a[1], max(r, .0016), min(.985, t[i]+late*s.r.uniform(.3, 1)), .004, s.r.uniform(1, 2.1), atan2(d[0]*np.sign(q), -d[1]*np.sign(q))+s.r.normal(0, .5), .3, 4.)
    def finish(s, name):
        f = s.F; R = ss(-.8, .8, f); inside = f > -.8; G = np.clip(s.G, 0, 1)
        # the time, carried on outwards past the edge, so that nothing foreign bleeds in when the picture is seen from afar
        lv = [(G*inside, inside.astype(np.float32))]
        while min(lv[-1][0].shape) > 2: lv.append(tuple(half(a) for a in lv[-1]))
        g = lv[-1][0]/np.maximum(lv[-1][1], 1e-6)
        for a, w in lv[-2::-1]: g = double(g, *a.shape); g = np.where(w > 1e-3, a/np.maximum(w, 1e-3)*np.minimum(w*4, 1)+g*(1-np.minimum(w*4, 1)), g)
        G = np.where(inside, G, g)
        # the thickness: the shape a liquid takes when it is held in by its own edge. Solved small first, then finer
        cov, L = [R], [s.L]
        for _ in range(3): cov.append(half(cov[-1])); L.append(half(L[-1])*4)
        B = np.zeros_like(cov[3])
        for lvl, n in ((3, 160), (2, 90), (1, 60), (0, 40)):
            c, l = cov[lvl], L[lvl]
            if lvl < 3: B = double(B, *c.shape)
            for _ in range(n): p = np.pad(B, 1, mode='edge'); B = (p[:-2, 1:-1]+p[2:, 1:-1]+p[1:-1, :-2]+p[1:-1, 2:]+l)/(4+l)*c
        B = np.clip(B*(.95+.22*s.lag), 0, 1); print(f'  {name}: covers {R.mean()*100:.1f}%, first {G[f > 0].min():.3f}, last {G[f > 0].max():.3f}'); a = np.dstack([R, G, B, np.ones_like(R)]); save(name, a, 16)
        if PREVIEW: preview(name, a, s.W); [closer(name, a, s.W, *c) for c in CLOSE.get(name, [])]
def wander(r, a, b, n, off):                    # points from a to b that stray to the sides
    a, b = np.array(a, float), np.array(b, float); d = b-a; side = np.array([-d[1], d[0]])/max(np.hypot(*d), 1e-9); w = np.cumsum(r.normal(0, 1, n+1)); w -= np.linspace(w[0], w[-1], n+1); w = w/max(np.abs(w).max(), 1e-9)*off; return [tuple(a+d*k/n+side*w[k]) for k in range(n+1)]
def surge(r, t0, t1, n, how=.5):                # it doesn't run evenly: n+1 times from t0 to t1
    v = r.uniform(1-how, 1+how, n); return t0+(t1-t0)*np.r_[0, np.cumsum(v)]/v.sum()
polar = lambda a, q, c=(0, 0): (c[0]+q*cos(radians(a)), c[1]+q*sin(radians(a)))
arc = lambda cx, cy, q, a, b, n=9: [(cx+q*cos(radians(a+(b-a)*k/n)), cy+q*sin(radians(a+(b-a)*k/n))) for k in range(n+1)]
# The signs between the rings. Made up; each fits a square from -0.5 to 0.5, its top away from the middle
SIGNS = [[[(0, .5), (0, -.5)], [(-.3, -.22), (.3, -.22)], arc(0, .30, .26, 200, 340)], [arc(0, .12, .27, 90, 450, 14), [(0, -.15), (0, -.5)], [(-.2, -.34), (.2, -.34)], [(0, .12), (.02, .12)]], [[(-.32, .45), (.32, .45), (-.32, -.45), (.32, -.45), (-.32, .45)], [(-.36, 0), (.36, 0)]], [[(0, .5), (0, -.5)], arc(0, .30, .32, 180, 360, 12), [(-.14, -.32), (.14, -.32)]],
         [[(-.46, 0), (-.2, .24), (.12, .25), (.46, 0)], [(-.46, 0), (-.2, -.24), (.12, -.25), (.46, 0)], arc(0, 0, .09, 0, 360, 8)], [[(0, .5), (-.20, .16), (-.28, -.12), (-.18, -.38), (0, -.46), (.18, -.38), (.28, -.12), (.20, .16), (0, .5)], [(-.42, -.10), (.42, -.10)]], [[(.26, .34), (.04, .47), (-.22, .32), (-.06, .08), (.20, -.12), (.10, -.38), (-.14, -.46), (-.32, -.28)], [(.27, .33), (.33, .20)]], [[(0, -.46), (-.38, .34), (.38, .34), (0, -.46)], [(-.42, -.02), (.42, -.02)]],
         [arc(.02, 0, .10, 0, 150, 5)+arc(-.03, 0, .22, 170, 330, 7)+arc(0, 0, .38, 350, 560, 10)], [arc(0, .28, .20, -90, 270, 12), [(0, .08), (0, -.5)], [(0, -.30), (.22, -.30)], [(0, -.48), (.28, -.48)]], [arc(.0, .24, .22, 20, 270, 9)+arc(0, -.2, .22, 90, -160, 9), [(-.36, .02), (.36, .02)]], [arc(-.24, 0, .34, -70, 70, 8), arc(.24, 0, .34, 110, 250, 8), [(0, .5), (0, -.5)]],
         [[(-.3, .3), (.3, .3), (.3, -.3), (-.3, -.3), (-.3, .3)], [(-.44, -.44), (.44, .44)]], [arc(0, -.18, .26, 0, 360, 14), arc(0, .34, .26, 200, 340, 8), [(0, -.18), (0, -.16)]], [[(-.40, .18), (.40, .18)], [(-.27, .18), (-.27, -.42)], [(0, .48), (0, -.26)], [(.27, .18), (.27, -.42)]]]
def star_side(b, a, z, t0, t1, w, seed, bow=.012, spat=26):     # one side of the star: put down heavily, thinner on the way, a dab at the end
    r = np.random.default_rng(seed); n = 14; P = wander(r, a, z, n, bow); u = np.linspace(0, 1, n+1); wide = w*(1.0+.22*np.exp(-(u/.10)**2)+.16*np.exp(-((1-u)/.07)**2)-.12*np.sin(pi*u))*r.uniform(.86, 1.14, n+1); t = surge(r, t0, t1, n, .35); X = b.stroke(P, wide, t, 1.); b.spatter(X, t, spat, w*3.2); return X, t

def sigil_floor():                              # 4.6 m across, on the boards. The skull stands in the middle; the top of the picture is the side towards the end wall
    b = Blood(2048, 2048, 4.6, 8100, .0058); r = b.r; STAR, OUTER = 1.70, 2.05
    # it wells up under the skull
    b.drop(0, 0, .098, 0, .060, rough=2.4, bead=9)
    for a in np.arange(0, 360, 27): q = r.uniform(.040, .100); c = polar(a+r.normal(0, 8), q); b.drop(c[0], c[1], r.uniform(.030, .058), .100*q/.16, .040, r.uniform(1, 1.5), radians(-a), 1.9, 9)
    # and runs out along five thin runnels, to where the points of the star will be. Two points up, one down, for whoever stands at the bottom of the picture
    tips = [polar(-90+72*k, STAR) for k in range(5)]
    for k, p in enumerate(tips):
        n = 16; P = wander(r, polar(-90+72*k, .10), p, n, .055); t = surge(r, .10, .22, n, .6); X = b.stroke(P, np.linspace(.0135, .0062, n+1)*r.uniform(.75, 1.3, n+1), t, .7, 7); b.spatter(X, t, 9, .035, .005)
        for _ in range(3):                      # small ones that lose their way
            i = int(r.integers(3, n-3)); a = np.array(X[int(len(X)*i/n)]); q = r.uniform(.05, .15); d = radians(-90+72*k+r.choice([-1, 1])*r.uniform(28, 62)); b.stroke(wander(r, a, a+q*np.array([cos(d), sin(d)]), 4, .012), np.array([.0055, .0045, .004, .0038, .0055])*r.uniform(.8, 1.2), (t[i]+.004, t[i]+.045), .5, 6)
    # the star, without lifting the brush
    for k in range(5): star_side(b, tips[2*k % 5], tips[(2*k+2) % 5], .22+.096*k, .22+.096*(k+1), .0295, 8200+k, .014, 34)
    for k in range(5):
        p = tips[2*k % 5]; b.drop(p[0], p[1], .050, .22+.096*k-.004, .022, rough=1.4, bead=9)
        for _ in range(16): a, q = r.uniform(0, 360), .05+abs(r.normal(0, .075)); c = polar(a, q, p); b.drop(c[0], c[1], r.uniform(.002, .011)*(1.3-min(1, q/.2)), .222+.096*k+r.uniform(0, .008), .004, r.uniform(1, 2.4), radians(-a), .5, 4.)
    # the rings: the outer one closes from both sides, away from whoever watches; the inner one grows from the five points
    for side in (-1, 1):
        n = 64; u = np.linspace(0, 1, n+1); P = [polar(-90+side*181*q, OUTER+(.011*sin(q*17+side)+.008*sin(q*41+2*side))*min(1, q*8, (1.02-q)*8)) for q in u]; w = .0285*(1+.25*np.exp(-(u/.03)**2))*r.uniform(.80, 1.20, n+1); t = surge(r, .55, .885, n, .30); X = b.stroke(P, w, t, 1.); b.spatter(X, t, 70, .085)
    for k in range(5):
        for side in (-1, 1): n = 12; a = -90+72*k; t0 = max(.55, .235+.096*(k*3 % 5)); P = [polar(a+side*36.5*q, STAR+.018+.006*sin(q*9+k)) for q in np.linspace(0, 1, n+1)]; b.stroke(P, .0125*r.uniform(.72, 1.28, n+1), surge(r, t0, t0+.19, n, .4), .7, 7)
    # fifteen signs between them
    for k in range(15):
        a = -90+24*k+12; away = min(24*k+12, 360-24*k-12)/180; t0 = .80+.105*away; c = np.array(polar(a, (STAR+OUTER)/2+.010)); o, q = np.array(polar(a, 1)), np.array(polar(a-90, 1)); lines = SIGNS[k]; ln = [sum(hypot(x1-x0, y1-y0) for (x0, y0), (x1, y1) in zip(L, L[1:]))+.15 for L in lines]; at = t0
        for L, d in zip(lines, ln): dt = .045*d/sum(ln); P = [tuple(c+.212*(y+r.normal(0, .012))*o+.195*(x+r.normal(0, .012))*q) for x, y in L]; b.stroke(P, .0102*r.uniform(.80, 1.2, len(P)), (at, at+dt), .5, 6, smooth=len(P) > 6); at += dt
    # small runs that creep away from the thick lines
    for k in range(62):
        a = r.uniform(0, 360); on = r.random() < .6
        if on: p = np.array(polar(a, OUTER)); d = radians(a+(0 if r.random() < .65 else 180)+r.normal(0, 25)); t0 = .55+.33*abs((a+90+180) % 360-180)/180
        else: i = int(r.integers(5)); u = r.random(); p = np.array(tips[2*i % 5])*(1-u)+np.array(tips[(2*i+2) % 5])*u; d = atan2(tips[(2*i+2) % 5][1]-tips[2*i % 5][1], tips[(2*i+2) % 5][0]-tips[2*i % 5][0])+r.choice([-1, 1])*radians(r.uniform(55, 95)); t0 = .22+.096*(i+u)
        q = r.uniform(.04, .09)*(1+1.2*(r.random() < .25)); v = np.array([cos(d), sin(d)]); w = r.uniform(.0045, .0090); b.stroke(wander(r, p, p+v*q, 5, .006), np.array([1.9, 1.2, .9, .85, .95, 1.35])*w, (t0+.006, min(.985, t0+r.uniform(.03, .08))), .6, 7)
    # where the ring has closed it gathers, and a stream leaves for the wall
    b.drop(0, OUTER+.004, .062, .874, .024, 1.5, 0, 1.3, 9)
    n = 8; b.stroke([(.012*sin(k*1.3), OUTER-.01+.30*k/n) for k in range(n+1)], np.array([.050, .055, .059, .061, .059, .061, .060, .060, .060]), np.linspace(.885, 1.0, n+1)-.004, 1.1, 9, .45)
    b.finish('Sigil_Floor')

def sigil_stream():                             # 0.5 m wide, 0.75 m long: carries the stream over the boards from the top of Sigil_Floor to the foot of the wall, where it fans out into the runnels of Sigil_Wall
    b = Blood(512, 768, .5, 8300, .0058); r = b.r; lo, hi = -.375, .375; n = 10
    P = [(.012*sin(8*1.3)*(1-k/n)+.010*sin(k*.9)*min(1, k/3), lo-.01+.50*k/n) for k in range(n+1)]; b.stroke(P, np.linspace(.060, .066, n+1)*r.uniform(.93, 1.07, n+1), np.linspace(0, .62, n+1), 1.1, 9, .5)
    for k, x in enumerate(CLIMB): m = 5; t0 = .475+.022*abs(k-2.5); a = np.array((x*.18, .02)); z = np.array((x, hi+.01)); b.stroke([tuple(a+(z-a)*q+np.array((x*.45*sin(pi*q)*(1-q), 0))) for q in np.linspace(0, 1, m+1)], np.array([.030, .030, .026, .022, .020, .019]), np.linspace(t0, 1-.02*r.random(), m+1), .9, 9, .6)
    X = [np.array((0, y)) for y in np.linspace(lo, hi, 40)]; b.spatter(X, [0, .9], 40, .11, .008, .03); b.finish('Sigil_Stream')
CLIMB = (-.155, -.088, -.028, .036, .097, .160)       # where the runnels start at the foot of the wall
PINS = [(.639, .832), (.783, .105), (.109, .561), (.891, .456), (.370, .193)]       # Vane, Marsh, Pike, the fifth, Thorne: the star joins them in this order. (u, v) on the map
onwall = lambda u, v: ((u-.5)*1.50, .04+(v-.5)*1.86)        # the map is 1.50 x 1.86 m and hangs 4 cm higher than the middle of the blood
def sigil_wall():                               # 3.2 m across, upright, over the map on the end wall
    b = Blood(2048, 2048, 3.2, 8400, .0040); r = b.r; pins = [onwall(*p) for p in PINS]; low = -1.6
    def fall(x, y, t, long, w):                 # a run that gives in to gravity: thin, with a heavy bead at its end
        n = 7; u = np.linspace(0, 1, n+1); P = [(x+r.normal(0, .0016)+.004*sin(q*5+x*40), y-long*q) for q in u]; b.stroke(P, w*np.array([1.5, 1.05, .85, .78, .74, .78, .95, 1.25]), t+(min(.985, t+.05+.30*long)-t)*u**1.5, .45, 7)
    # it climbs, against all reason, and every runnel finds a pin
    goals = [(pins[4], .165, .013), (pins[2], .270, .0125), None, (pins[0], .300, .0145), (pins[1], .185, .0125), (pins[3], .255, .0125)]
    for k, g in enumerate(goals):
        a = np.array((CLIMB[k], low-.012)); z, t1, w = g if g else ((.03, -.02), .235, .010); z = np.array(z); n = 22; q = np.linspace(0, 1, n+1); wob = np.cumsum(r.normal(0, 1, n+1)); wob -= wob[0]+(wob[-1]-wob[0])*q; wob = wob/np.abs(wob).max()*.060
        P = [tuple((a[0]+(z[0]-a[0])*ss(.12, 1, i)+wob[j], a[1]+(z[1]-a[1])*i+.012*sin(j*2.1)*min(1, j, n-j))) for j, i in enumerate(q)]; t = surge(r, 0, t1, n, .65); X = b.stroke(P, w*np.linspace(1.35, .62, n+1)*r.uniform(.78, 1.25, n+1), t, .8, 7); b.spatter(X, t, 10, .035, .005)
        for _ in range(4): j = int(r.integers(3, n-2)); d = np.array((r.choice([-1, 1])*r.uniform(.4, 1), 1.)); L = r.uniform(.05, .17); b.stroke(wander(r, P[j], np.array(P[j])+d/np.hypot(*d)*L, 5, .012), w*np.array([.75, .6, .5, .42, .36, .5]), (t[j]+.004, min(.6, t[j]+.05)), .6, 6)
        for _ in range(2): j = int(r.integers(2, n-1)); fall(P[j][0], P[j][1], t[j]+.02, r.uniform(.03, .10), .0042)
    # along the red thread
    for k in range(5):
        a, z = pins[k], pins[(k+1) % 5]; t0 = .30+.07*k; X, t = star_side(b, a, z, t0, t0+.07, .0190, 8500+k, .006, 26); b.drop(a[0], a[1], .034, t0-.004, .018, rough=1.2, bead=9)
        for _ in range(7): u = r.uniform(.03, .97); fall(a[0]+(z[0]-a[0])*u, a[1]+(z[1]-a[1])*u-.012, t0+.07*u+.008, r.uniform(.03, .20)*(1+r.random()), r.uniform(.0036, .0062))
        for _ in range(14): an, q = r.uniform(0, 360), .035+abs(r.normal(0, .05)); c = polar(an, q, a); b.drop(c[0], c[1], r.uniform(.0014, .007)*(1.3-min(1, q/.14)), t0+r.uniform(0, .008), .004, r.uniform(1, 2.4), radians(-an), .5, 4.)
    # round the five points, thinly, from pin to pin; from each on outwards; and a ragged ring round them all, over the edge of the map
    C = (.02, -.09); by = sorted(range(5), key=lambda k: atan2(pins[k][1]-C[1], pins[k][0]-C[0])); po = [(atan2(pins[k][1]-C[1], pins[k][0]-C[0]), hypot(pins[k][0]-C[0], pins[k][1]-C[1])) for k in by]; ring = lambda a: 1.035+.030*sin(3*a+1)+.022*sin(5*a+2.2)+.012*sin(11*a)
    for k in range(5):
        (a0, q0), (a1, q1) = po[k], po[(k+1) % 5]; a1 += 2*pi*(k == 4)
        for f0, f1 in ((0, .515), (1, .485)): n = 9; u = np.linspace(f0, f1, n+1); P = [(C[0]+q*cos(a), C[1]+q*sin(a)) for a, q in ((a0+(a1-a0)*i, q0+(q1-q0)*ss(0, 1, i)+.075*sin(pi*i)) for i in u)]; b.stroke(P, .0088*r.uniform(.7, 1.3, n+1), surge(r, .60, .70, n, .5), .8, 7)
        n = 8; q = np.linspace(q0, ring(a0)+.004, n+1); off = np.cumsum(r.normal(0, .022, n+1)); off -= off[0]; P = [(C[0]+i*cos(a0+o), C[1]+i*sin(a0+o)) for i, o in zip(q, off)]; b.stroke(P, .0125*r.uniform(.75, 1.25, n+1), surge(r, .605, .685, n, .5), .8, 7)
    for side in (-1, 1):
        n = 52; u = np.linspace(0, 1, n+1); an = -pi/2+side*u*pi*1.006; P = [(C[0]+ring(a)*cos(a)+r.normal(0, .004), C[1]+ring(a)*sin(a)+r.normal(0, .004)) for a in an]; t = surge(r, .635, .80, n, .45); X = b.stroke(P, .0190*r.uniform(.62, 1.32, n+1), t, 1.5); b.spatter(X, t, 44, .06, .006)
        for _ in range(26): j = int(r.integers(1, n)); fall(P[j][0], P[j][1]-.010, t[j]+.006, r.uniform(.03, .16)*(1+1.6*(r.random() < .25)), r.uniform(.0034, .0062))
    # the wall gives: cracks from the ring to every edge, in jerks, full to the brim
    def crack(x, y, a, w, t, speed, left, main):
        P, T, wd = [(x, y)], [t], [w]; aim = a
        while left > 0 and abs(x) < 1.63 and abs(y) < 1.63 and t < .999:
            d = r.uniform(.028, .105)*(1 if main else .75); a = aim+r.normal(0, .46); x += d*cos(a); y += d*sin(a); left -= d; t = min(1, t+d/speed*r.choice([.35, .8, 1.9], p=[.45, .35, .20])); w = max(.0016, w*(1-d*(.85 if main else 2.2))); P.append((x, y)); T.append(t); wd.append(w*r.uniform(.7, 1.35))
            if r.random() < (.36 if main else .16) and w > .0022: crack(x, y, aim+r.choice([-1, 1])*r.uniform(.45, 1.15), w*.62, t, speed*.9, r.uniform(.12, .48), False)
        if len(P) > 1:
            if not main: wd[-1] = .0008
            b.stroke(P, wd, T, .30, 2.6, .3, smooth=False)
    count = 17
    for k in range(count):
        a = 2*pi*(k+r.uniform(-.32, .32))/count; out = hypot(1.6/max(abs(cos(a)), abs(sin(a))), 0)-ring(a); crack(C[0]+ring(a)*cos(a), C[1]+ring(a)*sin(a), a, r.uniform(.0062, .0118), .75+r.uniform(0, .05), max(.35, out)/.19, 3., True)
        if k % 2: crack(C[0]+ring(a)*cos(a), C[1]+ring(a)*sin(a), a+pi+r.uniform(-.5, .5), .0050, .77+r.uniform(0, .05), 2.2, r.uniform(.10, .30), False)
    b.finish('Sigil_Wall')
def sigil_small():                              # 1.6 m, burnt into grass and earth: broken by every blade, and quickly done, from the lowest point round
    b = Blood(1024, 1024, 1.6, 8600, .0068); r = b.r; STAR, OUTER = .585, .700; tips = [polar(-90+72*k, STAR) for k in range(5)]
    for k in range(5): star_side(b, tips[2*k % 5], tips[(2*k+2) % 5], .13*k, .13*(k+1), .0185, 8700+k, .010, 30)
    for k in range(5): p = tips[2*k % 5]; b.drop(p[0], p[1], .030, .13*k, .02, rough=1.6, bead=8)
    n = 60; u = np.linspace(0, 1, n+1); P = [polar(-90+362*q, OUTER+(.008*sin(q*23)+.006*sin(q*47))*min(1, q*8, (1.02-q)*8)) for q in u]; t = surge(r, .30, .985, n, .4); X = b.stroke(P, .0170*r.uniform(.66, 1.34, n+1), t, 1.4); b.spatter(X, t, 70, .06, .008)
    for k in range(5): a = -90+72*k; b.stroke([polar(a, STAR), polar(a+1.5, (STAR+OUTER)/2), polar(a, OUTER)], .0085, (max(.13*(3*k % 5), .30+.685*k/5)+.004, max(.13*(3*k % 5), .30+.685*k/5)+.03), 1., 7)
    for k in range(34):
        a = r.uniform(0, 360); p = np.array(polar(a, OUTER)); d = radians(a+(0 if r.random() < .6 else 180)+r.normal(0, 30)); q = r.uniform(.03, .08); t0 = .30+.685*((a+90) % 360)/360; w = r.uniform(.004, .008); b.stroke(wander(r, p, p+q*np.array([cos(d), sin(d)]), 4, .008), np.array([1.7, 1.1, .85, .8, 1.2])*w, (t0+.004, min(.99, t0+.05)), .8, 7)
    # grass stands up through it, and the ground drinks part of it
    y, x = np.mgrid[:b.h, :b.w]; blade = fbm(150, 8611, b.h, b.w, 2, 46); b.F -= (3.4*ss(.60, .80, blade)+5*ss(.66, .82, fbm(26, 8613, b.h, b.w, 3))).astype(np.float32); b.finish('Sigil_Small')

# ================================================================ the caretaker's map
# 1.50 x 1.86 m, for the end wall of his room. It shows x -62 to 30 and z -82 to 32 of the graveyard. Pen, a little watercolour, and years on a damp wall
MW, MH = 1650, 2046; K = MW/92.; at = lambda x, z: ((x+62)*K, (32-z)/114*MH)       # metres in Unity to pixels from the top left
FONT = os.path.join(HERE, '..', '..', 'Assets', 'Fonts', 'IMFeENit28P.ttf')
PLACES = [((.639, .832), 'the little plot', (0, 66, 'C')), ((.891, .456), 'mortuary,|unclaimed', (0, -66, 'C')), ((.783, .105), 'last|tomb', (50, -2, 'L')), ((.370, .193), 'storage room', (0, 54, 'C')), ((.109, .561), 'the dead oak', (24, 14, 'L')),
          ((.745, .917), 'guard room', (88, 14, 'L')), ((.674, .588), 'sealed tomb', (52, 15, 'L')), ((.565, .225), 'church', (0, -26, 'C')), ((.804, .842), 'corner plot', (62, 14, 'L')), ((.370, .785), 'crossing', (22, 6, 'L')),
          ((.185, .851), 'north lanes', (0, 52, 'C')), ((.304, .474), 'wood path', (2, 50, 'C')), ((.139, .467), 'no one', (23, 13, 'L')), ((.109, .193), 'west|lanes', (24, -4, 'L'))]        # (u, v) of the pin hole, v from the bottom; its name; where the name begins, in pixels from the hole
def lettering(txt, size, align='L', gap=1., seed=0, shaky=1.):     # the letters as triangles, in pixels, y down, on a line through 0; a hand that isn't quite steady
    import bpy
    c = bpy.data.curves.new('t', 'FONT'); c.body = txt; c.size = size; c.space_character = gap; c.font = bpy.data.fonts.load(FONT, check_existing=True); c.resolution_u = 6; c.align_x = {'L': 'LEFT', 'C': 'CENTER', 'R': 'RIGHT'}[align]; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles(); v = np.array([p.co[:2] for p in me.vertices]); t = np.array([p.vertices[:] for p in me.loop_triangles]); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    r = np.random.default_rng(seed); q = r.uniform(0, 6, 4); x, y = v[:, 0].copy(), -v[:, 1]; k = size/42*shaky; y = y+k*(1.1*np.sin(x/31+q[0])+.6*np.sin(x/13+q[1])); x = x+k*(.7*np.sin(x/19+q[2])+.35*np.sin(y/5+q[3])); return np.stack([x, y], 1)[t]
class Pen:                                      # ink and watercolour on paper: ink says how black, tint what colour the wash is
    def __init__(s, seed): s.ink, s.tint, s.r = np.zeros((MH, MW), np.float32), np.ones((MH, MW, 3), np.float32), np.random.default_rng(seed); s.used = np.zeros((MH, MW), bool); s.dry = fbm(330, seed+1, MH, MW, 2); s.pool = fbm(9, seed+2, MH, MW, 6)
    def box(s, P, pad=2): P = np.asarray(P, float).reshape(-1, 2); return max(0, int(P[:, 0].min()-pad)), min(MW, int(P[:, 0].max()+pad)+2), max(0, int(P[:, 1].min()-pad)), min(MH, int(P[:, 1].max()+pad)+2)
    def mask(s, P):                             # which pixels a shape covers
        x0, x1, y0, y1 = s.box(P); n = 3; X = x0+(np.arange((x1-x0)*n)+.5)/n; Y = (y0+(np.arange((y1-y0)*n)+.5)/n)[:, None]; m = np.zeros((len(Y), len(X)), bool)
        for (ax, ay), (bx, by) in zip(P, list(P[1:])+[P[0]]):
            if ay != by: m ^= ((ay > Y) != (by > Y)) & (X < (bx-ax)*(Y-ay)/(by-ay)+ax)
        return (slice(y0, y1), slice(x0, x1)), m.reshape(y1-y0, n, x1-x0, n).mean((1, 3)).astype(np.float32)
    def fill(s, P, col=None, k=1.):             # covers what is behind it, and may be coloured
        sl, m = s.mask(P); s.ink[sl] *= 1-m*k; s.used[sl] |= m > .3; w = np.ones(3) if col is None else np.array(col); s.tint[sl] = mix(s.tint[sl], 1-(1-w)*(.62+.62*s.pool[sl])[..., None], m*k)
    def shade(s, P, step=5, w=1.1, slant=1., k=.75, col=None):              # strokes across a shape. slant: how far they lean, 99 upright
        sl, m = s.mask(P); y, x = np.mgrid[sl]; q = (x if slant == 99 else y+slant*x)/step+.35*(s.pool[sl]-.5)*4; d = np.abs(q-np.round(q))*step/(1 if slant == 99 else hypot(1, slant)); a = 1-ss(w*.5-.35, w*.5+.65, d+.9*(s.dry[sl]-.45)); s.ink[sl] = np.maximum(s.ink[sl], a*m*k)
    def line(s, P, w=2.2, k=.95, wob=.7, close=False, ends=.55):         # a stroke of the pen: it wanders a little, presses in the middle and lifts at the ends
        P = [tuple(map(float, p)) for p in P]; P = P+[P[0]] if close else P; P = np.array(P); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L = d[-1]
        if L < .5: P = np.array([P[0], P[0]+.6]); d = np.array([0, .85]); L = .85
        n = max(2, int(L/6)+1); q = np.linspace(0, L, n); q = np.unique(np.r_[q, d]); X = np.stack([np.interp(q, d, P[:, i]) for i in (0, 1)], 1); f = s.r.uniform(0, 6.3, 4); amp = wob*min(1, L/40); X[:, 0] += amp*(np.sin(q/17+f[0])+.5*np.sin(q/7+f[1])); X[:, 1] += amp*(np.sin(q/19+f[2])+.5*np.sin(q/8+f[3])); wd = w*(1-(1-ends)*np.exp(-np.minimum(q, L-q)/(w*2.2)))*(1+.16*np.sin(q/23+f[1]))/2
        for (ax, ay), (bx, by), ra, rb in zip(X, X[1:], wd, wd[1:]):
            x0, x1, y0, y1 = s.box([(ax, ay), (bx, by)], max(ra, rb)+1.5)
            if x0 >= x1 or y0 >= y1: continue
            y, x = np.ogrid[y0:y1, x0:x1]; vx, vy = bx-ax, by-ay; u = np.clip(((x-ax)*vx+(y-ay)*vy)/max(vx*vx+vy*vy, 1e-9), 0, 1); dd = np.hypot(x-ax-u*vx, y-ay-u*vy)-(ra+(rb-ra)*u); a = np.clip(.5-dd, 0, 1)*k; s.ink[y0:y1, x0:x1] = np.maximum(s.ink[y0:y1, x0:x1], a)
    def shape(s, P, col=None, w=2., k=.95, wob=.6): s.fill(P, col); s.line(P, w, k, wob, True)
    def dot(s, x, y, r, k=.9): s.line([(x, y), (x+.4, y+.3)], r*2, k, 0, ends=1)
    def write(s, T, x, y, k=.96, halo=0, turn=0.):          # T from lettering()
        c, n = cos(radians(turn)), sin(radians(turn)); T = np.stack([T[..., 0]*c-T[..., 1]*n+x, T[..., 0]*n+T[..., 1]*c+y], -1); x0, x1, y0, y1 = s.box(T, 3+halo*2); m = np.zeros((y1-y0, x1-x0), np.float32); N = 4; big = np.zeros(((y1-y0)*N, (x1-x0)*N), bool)
        for t in T:
            t = (t-(x0, y0))*N; a0, a1, b0, b1 = int(t[:, 0].min()), int(t[:, 0].max())+2, int(t[:, 1].min()), int(t[:, 1].max())+2; a0, b0 = max(a0, 0), max(b0, 0); Y, X = np.mgrid[b0:b1, a0:a1]+.5; e = [(q[0]-p[0])*(Y-p[1])-(q[1]-p[1])*(X-p[0]) for p, q in zip(t, np.roll(t, -1, 0))]; h = (e[0] >= 0) & (e[1] >= 0) & (e[2] >= 0) | (e[0] <= 0) & (e[1] <= 0) & (e[2] <= 0); g = big[b0:b1, a0:a1]; g |= h[:g.shape[0], :g.shape[1]]
        m = big.reshape(y1-y0, N, x1-x0, N).mean((1, 3)).astype(np.float32); sl = (slice(y0, y1), slice(x0, x1))
        if halo: g = np.clip(blur(m, halo)*4.2, 0, 1)*.95; s.ink[sl] *= 1-g; s.tint[sl] = mix(s.tint[sl], np.ones(3), g*.75); s.used[sl] |= g > .2
        s.ink[sl] = np.maximum(s.ink[sl], np.clip(m*1.12, 0, 1)*k*(.86+.14*ss(.2, .6, s.dry[sl])))
SLATE, TILE_, STONE_, WOODEN, LAWN, FOREST, SAND = (.74, .77, .80), (.86, .66, .55), (.93, .92, .88), (.82, .70, .54), (.86, .90, .72), (.68, .77, .58), (.95, .85, .68)

def tree(p, x, y, h, kind):                     # y: where it stands
    r = p.r; w = h*(.34 if kind else .42)
    if kind:                                    # a fir, in zigzag from the top
        n = 5; L, R_ = [], []
        for i in range(n+1): q = i/n; a = w*(.10+.90*q); yy = y-h*(1-q*.86); L += [(x-a, yy+2.5)]; R_ += [(x+a, yy+2.5)]
        for i in range(n): L.insert(2*i+1, (x-w*(.10+.90*(i+.45)/n)*.55, L[2*i][1]-1)); R_.insert(2*i+1, (x+w*(.10+.90*(i+.45)/n)*.55, R_[2*i][1]-1))
        P = [(x, y-h-3)]+R_+L[::-1]; p.line([(x-1.2, y-h*.14), (x-1.2, y+1)], 1.8); p.line([(x+1.8, y-h*.14), (x+1.8, y+1)], 1.8); p.shape([(a+r.normal(0, .8), b+r.normal(0, .6)) for a, b in P], np.array(FOREST)*r.uniform(.90, 1.04), 1.7)
        for i in range(1, n+1): q = i/n; a = w*(.10+.90*q); yy = y-h*(1-q*.86); p.line([(x+a*.10, yy-2), (x+a*.72, yy+1)], 1.2, .8); p.line([(x+a*.30, yy-5), (x+a*.62, yy-3)], 1., .7)
    else:                                       # a round one, in curls
        cy = y-h*.62; n = 11; P = []
        for i in range(n):
            a0 = 2*pi*i/n; c = (x+w*.72*cos(a0), cy+h*.30*sin(a0)); P += [(c[0]+w*.30*cos(a0+b), c[1]+w*.30*sin(a0+b)) for b in (-1., -.4, .3, .9)]
        p.line([(x-2.2, y-h*.34), (x-2.8, y+1)], 1.8); p.line([(x+2.4, y-h*.34), (x+3, y+1)], 1.8); p.shape(P, np.array((.76, .78, .50))*r.uniform(.92, 1.04), 1.7)
        for i in range(5): a = r.uniform(-.7, 1.3); q = r.uniform(.25, .75); c = (x+w*q*cos(a), cy+h*.30*q*sin(a)+2); p.line([(c[0]-4, c[1]-1), (c[0], c[1]+2.5), (c[0]+4, c[1]-1)], 1.2, .8)
def grave(p, x, y, kind, big=1.):               # a cross, a round or a square stone, an obelisk, and a stroke or two of grass at the foot
    b = big; r = p.r; lean = r.normal(0, .8)
    if kind == 0: P = [(-1.9, 0), (-1.9, -10), (-6, -10), (-6, -13.6), (-1.9, -13.6), (-1.9, -19), (1.9, -19), (1.9, -13.6), (6, -13.6), (6, -10), (1.9, -10), (1.9, 0)]
    elif kind == 1: P = [(-5.8, 0), (-5.8, -11)]+[(5.8*cos(a), -11-5.4*sin(a)) for a in np.linspace(pi, 0, 7)[1:-1]]+[(5.8, -11), (5.8, 0)]
    elif kind == 2: P = [(-5.8, 0), (-5.8, -14), (-2.5, -14), (0, -17), (2.5, -14), (5.8, -14), (5.8, 0)]
    else: P = [(-4.6, 0), (-4.6, -4), (-2.8, -4), (-2, -20), (0, -23), (2, -20), (2.8, -4), (4.6, -4), (4.6, 0)]
    p.shape([(x+a*b-lean*c*b*.07, y+c*b) for a, c in P], STONE_, 1.6, .92, .35)
    if kind: p.line([(x+3.4*b, y-2), (x+3.4*b, y-9.5*b)], 1., .6, .2); p.line([(x-2.6*b, y-9*b), (x+1.4*b, y-9*b)], .9, .55, .2)
    p.line([(x-7*b, y+1), (x-3*b, y+.6)], 1.1, .7, .3); p.line([(x+3*b, y+1), (x+8*b, y+.6)], 1.1, .7, .3)
def wall(p, x0, z0, x1, z1):                    # a dry-stone wall between two points in metres, along x or along z
    r = p.r; a, b = at(x0, z0), at(x1, z1); W, H = 5.0, 9.
    if abs(b[1]-a[1]) < abs(b[0]-a[0]):
        l, q, y = min(a[0], b[0])-W, max(a[0], b[0])+W, a[1]+3; p.shape([(l, y), (l, y-H-5), (q, y-H-5), (q, y)], STONE_, 1.7); p.line([(l, y-H), (q, y-H)], 1.2, .8); p.line([(l+1, y-H*.48), (q-1, y-H*.48)], 1., .6); x = l+r.uniform(5, 10)
        while x < q-4: p.line([(x, y-H+1), (x, y-H*.52)], 1., .7, .1); p.line([(x+5, y-H*.44), (x+5, y-1)], 1., .7, .1); x += r.uniform(9, 14)
    else:
        t, q, x = min(a[1], b[1])-W, max(a[1], b[1])+W, a[0]; p.shape([(x-W, t), (x+W, t), (x+W, q), (x-W, q)], STONE_, 1.7); y = t+r.uniform(5, 9); p.shape([(x-W, q-H), (x+W, q-H), (x+W, q+1), (x-W, q+1)], np.array(STONE_)*.93, 1.5)
        while y < q-H-2: p.line([(x-W+1, y), (x+W-1, y+r.normal(0, .8))], 1., .65, .1); y += r.uniform(8, 13)
def railing(p, P, h=15, post=4., light=False):  # iron railings along a line of points in metres
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        a, b = np.array(at(x0, z0)), np.array(at(x1, z1)); L = np.hypot(*(b-a)); flat_ = abs(b[1]-a[1]) < abs(b[0]-a[0]); m = max(1, round(L/(post*K)))
        if flat_:
            p.line([a-(0, h*.30), b-(0, h*.30)], 1.3, .85, .4); p.line([a-(0, h*.80), b-(0, h*.80)], 1.3, .85, .4)
            for i in range(int(L/6)+1): x = min(a[0], b[0])+i*6; p.line([(x, a[1]-1), (x, a[1]-h-(1.5 if i % 2 else 0))], 1.1, .8, .2)
        else: p.line([a-(2, 0), b-(2, 0)], 1.2, .85, .4); p.line([a+(2, 0), b+(2, 0)], 1.2, .85, .4); [p.line([(a[0]-2.6, y), (a[0]+2.6, y-1)], 1., .7, .1) for y in np.arange(min(a[1], b[1]), max(a[1], b[1]), 6)]
        for i in range(m+1):
            c = a+(b-a)*i/m; w, g = (3., h+4) if light else (4.6, h+8); p.shape([(c[0]-w, c[1]+2), (c[0]-w, c[1]-g), (c[0]+w, c[1]-g), (c[0]+w, c[1]+2)], STONE_, 1.5, .95, .3)
            if not light: p.shape([(c[0]-w-1.6, c[1]-g), (c[0], c[1]-g-5), (c[0]+w+1.6, c[1]-g)], STONE_, 1.4, .95, .2)
def roof_lines(p, P, n, k=.5):                  # rows of slates between two edges: P = (a0, a1, b0, b1), from a0-b0 across to a1-b1
    a0, a1, b0, b1 = [np.array(q, float) for q in P]
    for i in range(1, n):
        a, b = a0+(a1-a0)*i/n, b0+(b1-b0)*i/n; p.line([a, b], 1., k, .5); L = np.hypot(*(b-a)); c0, c1 = a0+(a1-a0)*(i-1)/n, b0+(b1-b0)*(i-1)/n; m = max(1, int(L/15))
        for j in range(m): q = (j+.5*(i % 2)+p.r.uniform(.1, .4))/m; e, f = a+(b-a)*min(q, 1), c0+(c1-c0)*min(q, 1); (p.r.random() < .62) and p.line([e, e+(f-e)*.9], .9, k*.85, .1)
def window(p, x, y, w, h, pointed=True):        # y: its sill
    P = [(x-w, y), (x-w, y-h*.62), (x-w*.6, y-h*.86), (x, y-h), (x+w*.6, y-h*.86), (x+w, y-h*.62), (x+w, y)] if pointed else [(x-w, y), (x-w, y-h), (x+w, y-h), (x+w, y)]
    p.shape(P, (.62, .62, .58), 1.5, .95, .2); p.line([(x, y), (x, y-h)], 1., .8, .1); p.line([(x-w, y-h*.42), (x+w, y-h*.42)], 1., .8, .1); p.shade(P, 3.2, 1., 1., .55)
def gabled(p, x0, x1, top, base, wall_h, gable, col, rows, windows=None):          # a long house whose ridge runs away from us, north to south
    xm = (x0+x1)/2; e = base-wall_h; a = e-gable; back = top+gable; o = 7
    p.shape([(x0-o, e+4), (xm, a-3), (xm, top), (x0-o, back)], col, 2.2); roof_lines(p, ((xm, a-3), (x0-o, e+4), (xm, top), (x0-o, back)), rows); p.shape([(x1+o, e+4), (xm, a-3), (xm, top), (x1+o, back)], np.array(col)*.90, 2.2); roof_lines(p, ((xm, a-3), (x1+o, e+4), (xm, top), (x1+o, back)), rows)
    p.shade([(x1+o, e+4), (xm, a-3), (xm, top), (x1+o, back)], 6, 1., -.9, .34); p.line([(xm-2.5, a), (xm-2.5, top)], 1.4, .9); p.shape([(x0, base), (x0, e), (xm, a+5), (x1, e), (x1, base)], STONE_, 2.2); p.line([(x0-o, e+4), (xm, a-3), (x1+o, e+4)], 3., .95, .3)
    for _ in range(26): x, y = p.r.uniform(x0+5, x1-12), p.r.uniform(e+6, base-6); p.line([(x, y), (x+p.r.uniform(4, 9), y)], 1., .45, .2)
def hipped(p, x0, x1, top, base, wall_h, col, rows, run=.30):         # a broad house with its ridge across
    e = base-wall_h; o = 8; r0, r1 = x0+(x1-x0)*run, x1-(x1-x0)*run; ry = top+(e-top)*.34
    p.shape([(x0-o, top+(e-top)*.30), (r0, ry), (r1, ry), (x1+o, top+(e-top)*.30), (x1-14, top), (x0+14, top)], np.array(col)*.94, 2.); p.shape([(x0-o, e+5), (r0, ry), (x0-o, top+(e-top)*.30)], np.array(col)*.98, 2.); p.shape([(x1+o, e+5), (r1, ry), (x1+o, top+(e-top)*.30)], np.array(col)*.88, 2.); p.shade([(x1+o, e+5), (r1, ry), (x1+o, top+(e-top)*.30)], 5, 1., -.9, .45)
    p.shape([(x0-o, e+5), (r0, ry), (r1, ry), (x1+o, e+5)], col, 2.2); roof_lines(p, ((r0, ry), (x0-o, e+5), (r1, ry), (x1+o, e+5)), rows); p.shape([(x0, base), (x0, e+5), (x1, e+5), (x1, base)], STONE_, 2.2); p.line([(x0-o, e+5), (x1+o, e+5)], 3., .95, .3)
    for _ in range(int((x1-x0)/9)): x, y = p.r.uniform(x0+5, x1-12), p.r.uniform(e+12, base-5); p.line([(x, y), (x+p.r.uniform(4, 9), y)], 1., .45, .2)
def tomb(p, x, z, big=1.):                      # a family vault: steps, four pillars, a pediment
    cx, y = at(x, z); y += 26*big; w, h = 36*big, 34*big; q = lambda a, b: (cx+a*big, y+b*big)
    p.shape([(cx-w-3, y-h), (cx-w+8, y-h-34*big), (cx+w-8, y-h-34*big), (cx+w+3, y-h)], SLATE, 1.9); p.shade([(cx-w-3, y-h), (cx-w+8, y-h-34*big), (cx+w-8, y-h-34*big), (cx+w+3, y-h)], 5.5, 1., 0, .5); p.shape([(cx-w, y), (cx-w, y-h), (cx+w, y-h), (cx+w, y)], STONE_, 1.9)
    p.shape([(cx-11*big, y), (cx-11*big, y-24*big), (cx+11*big, y-24*big), (cx+11*big, y)], (.60, .58, .54), 1.6); p.shade([(cx-11*big, y), (cx-11*big, y-24*big), (cx+11*big, y-24*big), (cx+11*big, y)], 3.4, 1.1, 1, .7)
    for a in (-31, -18, 18, 31): p.shape([q(a-3, 0), q(a-2.4, -31), q(a+2.4, -31), q(a+3, 0)], (.95, .93, .87), 1.4, .95, .2)
    p.shape([(cx-w-4, y-h+1), (cx, y-h-19*big), (cx+w+4, y-h+1)], (.95, .93, .87), 2.); p.line([(cx-w-5, y-h+2), (cx+w+5, y-h+2)], 2.4); p.shape([(cx-w-5, y+5), (cx-w-5, y), (cx+w+5, y), (cx+w+5, y+5)], STONE_, 1.6, .95, .3)

# where things are, in metres, read off the real graveyard
PATHS = [(0, 27.5, 0, 18), (-14, 18, 14, 18), (-14, 18, -14, -6.4), (-14, -9.4, -14, -28.4), (-14, -33.6, -14, -42), (14, 18, 14, 4), (-30, 4, 20, 4), (20, 4, 20, -10.6), (0, 4, 0, -10.2), (0, 6.4, 0, 4), (-30, -24, -14, -24), (-16, -42, -9.6, -42), (-16, -42, -16, -48), (-40, -48, -16, -48), (-40, -48, -40, -54.6), (-32, -48, -28, -48), (-28, -48, -28, -51),
         (-54, 22, -49.6, 22), (-54, 22, -54, -4.4), (-54, 6, -30, 6), (-38, 22, -30, 22), (-38, 22, -38, 14.4), (-30, 22, -30, -2.4), (-46, 6, -46, -2), (-54, -2, -38, -2), (-38, -2, -38, -4.4),
         (-54, -45.6, -54, -66), (-54, -50, -46, -50), (-46, -50, -46, -58), (-46, -58, -41.4, -58), (-54, -66, -41.4, -66), (-50.6, -74, -5.4, -74), (1.4, -50, 10, -50), (10, -50, 10, -58), (10, -58, 14.6, -58), (2, -57.4, 2, -74), (2, -66, 18, -66), (18, -66, 18, -74), (2, -74, 18, -74)]
BROKEN = [(-54, -7.4, -54, -10), (-54, -10, -51.6, -10), (-46, -9.6, -46, -10.4), (-38, -9, -38, -12.4), (-30, -5.4, -30, -8.6), (-46, -13.4, -46, -17), (-54, -18, -51.4, -18), (-38, -17.6, -38, -18.4), (-34, -18, -29.4, -18), (-54, -21.4, -54, -26.6), (-46, -25.6, -46, -26.4), (-38, -23.4, -38, -26.6), (-30, -21.4, -30, -28.4), (-33, -26, -31, -26), (-54, -33.4, -54, -38.4), (-46, -34, -43, -34), (-40, -34, -38, -34), (-38, -34, -38, -42), (-44, -42, -41, -42), (-38, -42, -36, -42), (-32, -42, -29.4, -42)]
WALLS = [(-50, 18, -40, 18), (-42, 25, -42, 18), (-34, 25.4, -34, 24.4), (-34, 19, -34, 9.4), (-52, 10, -34, 10), (-42, 2, -32, 2), (-34, 2, -34, -5), (-52, -6, -40, -6), (-26, 25.4, -26, 9.8), (-26, 2, -26, -22), (-26, -26, -26, -41.6), (-52, -46, -18, -46), (-6, -46, 10, -46), (14, -46, 25.6, -46), (-50, -53.4, -50, -58.4), (-42, -46.6, -42, -53.4), (-57.6, -70, -38.4, -70),
         (-2, -54, 6, -54), (6, -52, 6, -61.4), (6, -62, 21.6, -62), (14, -54, 21.6, -54), (4, -70, 8, -70), (-2, -70.4, -2, -77.6), (-10, 2, -7, 2), (3, 2, 6, 2), (-13, -8, -13, -17), (10, -10, 13, -10)]
TOMBS = [(0, -15, 1.12), (-45.4, 22, .86), (-49.8, 2, .86), (18.8, -50, .86), (18.8, -58, .86), (-42, -62, .86), (-54.4, -74, .86), (10, -70, .92)]
RIBS = dict(down=(.247, .502, .716), across=(.265, .510, .760))         # where it was folded: u, and v from the bottom. None of them runs through a pin hole
def compass(p, cx, cy, q):
    for a in range(0, 360, 6): L = .10 if a % 30 else .16; p.line([polar(a, q*.80, (cx, cy)), polar(a, q*(.80-L), (cx, cy))], 1., .75, 0, ends=1)
    for k, w in ((.80, 2.), (.84, 1.2), (.50, 1.2)): p.line(arc(cx, cy, q*k, 0, 360, 48), w, .9, .3)
    for off, k in ((45, .66), (0, 1.02)):
        for i in range(4):
            a = 90*i+off-90; tip, l, r_ = polar(a, q*k, (cx, cy)), polar(a-45, q*.20, (cx, cy)), polar(a+45, q*.20, (cx, cy)); p.shape([tip, l, (cx, cy)], (.96, .92, .82), 1.6, .95, .2); p.shape([tip, r_, (cx, cy)], (.96, .92, .82), 1.6, .95, .2); sl, m = p.mask([tip, r_, (cx, cy)]); p.ink[sl] = np.maximum(p.ink[sl], m*.88*(.8+.3*p.dry[sl]))
    for i, ch in enumerate('NESW'): x, y = polar(90*i-90, q*1.17, (cx, cy)); p.write(lettering(ch, 46 if ch == 'N' else 34, 'C', 1, i), x, y+(13 if ch == 'N' else 10), halo=5)
def map_graveyard():
    p = Pen(9000); r = p.r; yy, xx = np.mgrid[:MH, :MW]; busy = np.zeros((MH, MW), bool)
    def taken(x0, x1, y0, y1, claim=False):
        a = busy[max(0, int(y0)):max(0, int(y1)), max(0, int(x0)):max(0, int(x1))]
        if claim: a[:] = True
        return a.size == 0 or a.any()
    # ---- the washes: grass, and a deeper green under the wood
    edge = lambda x0, x1, z0, z1, soft, sd: (lambda a, b: ss(0, soft, np.minimum(np.minimum(xx-a[0], b[0]-xx), np.minimum(yy-b[1], a[1]-yy))+34*(fbm(14, sd, MH, MW, 5)-.5)))(at(x0, z0), at(x1, z1))
    lawn, wood = edge(-58, 26, -78, 26, 10, 9101), edge(-58, -26.6, -45, -6.6, 26, 9103); p.tint = mix(p.tint, 1-(1-np.array(LAWN))*(.35+.95*p.pool)[..., None], lawn*.62); p.tint = mix(p.tint, 1-(1-np.array((.76, .84, .64)))*(.35+.95*p.pool)[..., None], wood*.85); rim = np.clip(blur(lawn, 5)*lawn*(1-blur(lawn, 5))*4, 0, 1); p.tint *= (1-.10*rim)[..., None]
    # ---- the paths
    def lay(L, half_w, rag, sd):
        m = np.zeros((MH, MW), np.float32)
        for x0, z0, x1, z1 in L: (ax, ay), (bx, by) = at(min(x0, x1)-half_w, max(z0, z1)+half_w), at(max(x0, x1)+half_w, min(z0, z1)-half_w); m[int(ay):int(by), int(ax):int(bx)] = 1
        g = blur(m, 3)+rag*(fbm(70, sd, MH, MW, 4)-.5); body = ss(.44, .56, g); rim = (1-ss(.055, .135, np.abs(g-.5)))*(.45+.55*ss(.22, .42, fbm(60, sd+5, MH, MW, 2))); p.tint[:] = mix(p.tint, 1-(1-np.array(SAND))*(.6+.7*p.pool)[..., None], body); p.ink[:] = np.maximum(p.ink, rim*.82); return body > .5
    road = lay(PATHS, .82, .16, 9111); bits = lay(BROKEN, .72, .60, 9113); both = road | bits; Y, X = np.nonzero(both)
    for i in r.integers(0, len(X), 2600):       # flagstones, a joint here and there
        x, y = X[i]+.0, Y[i]+.0; a = r.choice([0, pi/2])+r.normal(0, .12); q = r.uniform(2.5, 6); x1, y1 = x+q*cos(a), y+q*sin(a)
        if both[min(MH-1, int(y1)), min(MW-1, int(x1))]: p.line([(x, y), (x1, y1)], .95, r.uniform(.35, .7), .15)
    busy |= blur(both.astype(np.float32), 4) > .08
    # ---- what stands where: first claim the ground, then let the graves and trees fill what is left
    names = []
    for i, ((u, v), name, (dx, dy, side)) in enumerate(PLACES):
        x, y = u*MW, (1-v)*MH; taken(x-24, x+24, y-24, y+24, True)
        for j, t in enumerate(name.split('|')): T = lettering(t, 45, side, 1.02, 9200+i*3+j, 1.); names.append((T, x+dx, y+dy+39*j)); b0, b1 = T.min((0, 1)), T.max((0, 1)); taken(x+dx+b0[0]-9, x+dx+b1[0]+9, y+dy+39*j+b0[1]-4, y+dy+39*j+b1[1]+26, True)
    things = []; stand = lambda y, f, *a: things.append((y, len(things), f, a))
    for x0, z0, x1, z1 in WALLS:                # broken into runs, as they are
        L = max(abs(x1-x0), abs(z1-z0)); n = max(1, round(L/5.)); cut = np.linspace(0, 1, n+1)
        for a, b in zip(cut, cut[1:]):
            g = .42/L*(n > 1); a, b = a+g*r.uniform(.3, 1.5), b-g*r.uniform(.3, 1.5); q = [x0+(x1-x0)*a, z0+(z1-z0)*a, x0+(x1-x0)*b, z0+(z1-z0)*b]; e, f_ = at(min(q[0], q[2]), max(q[1], q[3])), at(max(q[0], q[2]), min(q[1], q[3])); stand(f_[1], wall, p, *q); taken(e[0]-9, f_[0]+9, e[1]-14, f_[1]+22, True)
    for x, z, big in TOMBS: c = at(x, z); stand(c[1]+26*big, tomb, p, x, z, big); taken(c[0]-46*big, c[0]+46*big, c[1]-62*big, c[1]+48*big, True)
    # the mortuary
    def mortuary():
        (x0, y0), (x1, y1) = at(15, -11.5), at(25, -41.5); p.shape([(x0+62, y0+14), (x0+62, y0-16), ((x0+x1)/2, y0-34), (x1-62, y0-16), (x1-62, y0+14)], STONE_, 1.9); gabled(p, x0+4, x1-4, y0, y1+4, 58, 62, SLATE, 9)
        xm = (x0+x1)/2; window(p, xm, y1-62, 9, 15, False); [window(p, xm+a, y1-14, 11, 30, False) for a in (-58, 58)]; p.shape([(xm-17, y1+4), (xm-17, y1-40), (xm+17, y1-40), (xm+17, y1+4)], WOODEN, 1.9); p.line([(xm, y1+3), (xm, y1-39)], 1.5); p.dot(xm-4, y1-17, 1.4); p.dot(xm+4, y1-17, 1.4); cx, cy = at(18, -36.6); p.shape([(cx-8, cy+14), (cx-8, cy-30), (cx+8, cy-30), (cx+8, cy+10)], TILE_, 1.8); p.shape([(cx-10, cy-30), (cx-10, cy-35), (cx+10, cy-35), (cx+10, cy-30)], STONE_, 1.6)
    c0, c1 = at(15, -11), at(25, -41.5); stand(c1[1]+4, mortuary); taken(c0[0]-14, c1[0]+14, c0[1]-40, c1[1]+20, True)
    # the church: we look at its far end; the tower stands behind it, over the door
    def church():
        (x0, y0), (x1, y1) = at(-15.4, -46.2), at(-4.6, -65.2); xm = (x0+x1)/2; w = 52
        t0, t1 = y0+70, y0-86; p.shape([(xm-w, t0), (xm-w, t1), (xm+w, t1), (xm+w, t0)], STONE_, 2.2); p.shape([(xm-w-6, t1), (xm-w*.5, t1-40), (xm, t1-150), (xm+w*.5, t1-40), (xm+w+6, t1)], SLATE, 2.2)
        for i in range(1, 11): q = i/11; a = (w*.5*q/.73 if q < .73 else w*.5+(w*.5+6)*(q-.73)/.27); y = t1-150*(1-q); p.line([(xm-a+3, y), (xm, y+3), (xm+a-3, y)], 1., .55)
        p.shade([(xm, t1-150), (xm+w*.5, t1-40), (xm+w+6, t1), (xm+8, t1)], 5, 1., -.9, .45); p.line([(xm, t1-149), (xm, t1-178)], 2.2); p.line([(xm-8, t1-168), (xm+8, t1-168)], 2.); [p.line([(xm-w-(5 if k % 2 else 0), t1+4+k*13), (xm-w+(8 if k % 2 else 5), t1+4+k*13)], 1.1, .7, .1) or p.line([(xm+w+(5 if k % 2 else 0), t1+4+k*13), (xm+w-(8 if k % 2 else 5), t1+4+k*13)], 1.1, .7, .1) for k in range(6)]
        p.line([(xm-w-3, t1+44), (xm+w+3, t1+44)], 1.8); window(p, xm-17, t1+38, 9, 30); window(p, xm+17, t1+38, 9, 30); p.line(arc(xm, t1+62, 13, 0, 360, 16), 1.8); p.line([(xm, t1+62), (xm, t1+53)], 1.6); p.line([(xm, t1+62), (xm+6, t1+65)], 1.6)        # its clock
        gabled(p, x0+6, x1-6, y0+38, y1+2, 66, 78, SLATE, 9)
        for a in (-1, 1): q = xm+a*((x1-x0)/2-4); p.shape([(q-7, y1+4), (q-7, y1-52), (q, y1-60), (q+7, y1-52), (q+7, y1+4)], STONE_, 1.8)
        window(p, xm, y1-26, 16, 66); window(p, xm-44, y1-26, 10, 40); window(p, xm+44, y1-26, 10, 40); p.line(arc(xm, y1-106, 9, 0, 360, 14), 1.7); a = y1+2-66-78; p.line([(xm, a), (xm, a-22)], 2.2); p.line([(xm-7, a-14), (xm+7, a-14)], 2.)
    c0, c1 = at(-15.4, -44.6), at(-4.6, -65.2); stand(c1[1]+2, church); taken(c0[0]-12, c1[0]+12, c0[1]-20, c1[1]+20, True); taken((c0[0]+c1[0])/2-62, (c0[0]+c1[0])/2+62, c0[1]-250, c0[1], True)
    # the storage room
    def store():
        (x0, y0), (x1, y1) = at(-37.4, -51.6), at(-18.6, -68.4); xm = (x0+x1)/2; hipped(p, x0+6, x1-6, y0, y1, 66, TILE_, 10); [window(p, xm+a, y1-18, 14, 28, False) for a in (-128, -84, 84, 128)]; p.shape([(xm-38, y1), (xm-38, y1-48), (xm+38, y1-48), (xm+38, y1)], WOODEN, 2.); p.line([(xm, y1), (xm, y1-47)], 1.8)
        for a in (-1, 1): p.line([(xm+a*5, y1-4), (xm+a*34, y1-44)], 1.3, .8); p.line([(xm+a*5, y1-44), (xm+a*34, y1-44)], 1.2, .7); p.line([(xm+a*5, y1-4), (xm+a*34, y1-4)], 1.2, .7)
        cx = xm+92; p.shape([(cx-9, y0+36), (cx-9, y0-8), (cx+9, y0-8), (cx+9, y0+44)], TILE_, 1.8); p.shape([(cx-12, y0-8), (cx-12, y0-14), (cx+12, y0-14), (cx+12, y0-8)], STONE_, 1.6)
    c0, c1 = at(-37.4, -51.6), at(-18.6, -68.4); stand(c1[1], store); taken(c0[0]-14, c1[0]+14, c0[1]-24, c1[1]+20, True)
    # the guard room: somebody has a fire going, and there is a cat
    def guard():
        (x0, y0), (x1, y1) = at(2.6, 25.3), at(10.5, 19.7); hipped(p, x0+4, x1-4, y0, y1, 36, TILE_, 6, .16); window(p, x0+34, y1-9, 11, 19, False); window(p, x1-30, y1-9, 11, 19, False); xm = x0+76; p.shape([(xm-10, y1), (xm-10, y1-29), (xm+10, y1-29), (xm+10, y1)], WOODEN, 1.8); p.dot(xm+5, y1-13, 1.3); cx = x1-26; p.shape([(cx-7, y0+28), (cx-7, y0-6), (cx+7, y0-6), (cx+7, y0+30)], TILE_, 1.7)
        for k in range(5): a, b = cx+3+k*12+2.5*k*k, y0-14-k*7.5; p.shape(arc(a, b, 5+1.7*k, 0, 360, 12)[:-1], (.97, .95, .90), 1.6, .85, .5)
        a, b = x1+12, y1+3; p.shape([(a-6, b), (a-6.5, b-8), (a-3, b-13), (a-4.5, b-20), (a-1.5, b-18), (a+1.5, b-18), (a+4, b-20.5), (a+3.5, b-13), (a+6, b-7), (a+6, b)], (.35, .30, .26), 1.4, .95, .2); p.line([(a+6, b-1), (a+12, b-3), (a+12, b-9), (a+9, b-11)], 2.2)
    c0, c1 = at(2.4, 25.6), at(10.6, 19.4); stand(c1[1], guard); taken(c0[0]-8, c1[0]+34, c0[1]-20, c1[1]+18, True)
    # the little plot by the gate, with its railings and its pillar
    for q in ([(-10, 15), (10, 15)], [(-10, 15), (-10, 7)], [(10, 15), (10, 7)], [(-10, 7), (-2, 7)], [(2, 7), (10, 7)]): e, f_ = at(min(q[0][0], q[1][0]), max(q[0][1], q[1][1])), at(max(q[0][0], q[1][0]), min(q[0][1], q[1][1])); stand(f_[1], railing, p, q, 11, 4., True); taken(e[0]-8, f_[0]+8, e[1]-20, f_[1]+22, True)
    def pillar(): x, y = at(3.4, 11.2); p.shape([(x-13, y+4), (x-13, y-3), (x+13, y-3), (x+13, y+4)], STONE_, 1.6); p.shape([(x-9, y-3), (x-7, y-38), (x, y-46), (x+7, y-38), (x+9, y-3)], STONE_, 1.8); p.shade([(x+1, y-3), (x+1, y-44), (x+7, y-38), (x+9, y-3)], 3.6, 1., 1, .6); p.line([(x-5, y-12), (x+4, y-12)], 1.1, .7, .1); p.line([(x-5, y-17), (x+4, y-17)], 1.1, .7, .1)
    c = at(3.4, 11.2); stand(c[1], pillar); taken(c[0]-20, c[0]+20, c[1]-50, c[1]+26, True)
    # the dead oak, and a grave with nobody's name beside the last bit of path
    def oak():
        x, y = 180, 884; r_ = np.random.default_rng(9301)
        def limb(x, y, a, L, w, n):
            P = [(x, y)]
            for _ in range(4): a += r_.normal(0, .17); x += L/4*cos(a); y -= L/4*sin(a); P.append((x, y))
            p.line(P, w, .95, .3, ends=.75)
            if n: [limb(*P[r_.integers(2, 5)], a+q+r_.normal(0, .12), L*r_.uniform(.55, .78), w*.60, n-1) for q in ((-.62, .10, .72) if n > 1 else (-.5, .5))]
        p.fill([(x-9, y+2), (x-6, y-30), (x+6, y-30), (x+9, y+2)], (.80, .72, .60)); p.line([(x-15, y+3), (x-8, y-4), (x-6, y-34)], 2.2); p.line([(x+16, y+3), (x+8, y-4), (x+6, y-34)], 2.2); p.shade([(x, y), (x, y-34), (x+6, y-34), (x+9, y)], 3.2, 1., 1, .7); p.line([(x-3, y-8), (x-1, y-14), (x-2.5, y-22)], 1.4); [limb(x+q, y-32, a, L, 5.2, 3) for q, a, L in ((-4, 2.35, 34), (0, 1.62, 40), (4, .78, 33))]
    stand(886, oak); taken(110, 256, 772, 902, True); stand(1068, lambda: grave(p, 229, 1066, 1, 1.25)); taken(206, 252, 1030, 1078, True)
    # a barrow left out behind the store
    def barrow(): x, y = 668, 1856; p.line(arc(x-24, y-7, 8, 0, 360, 12), 1.9); p.dot(x-24, y-7, 1.5); p.shape([(x-18, y-26), (x+20, y-26), (x+11, y-9), (x-11, y-9)], WOODEN, 1.9); p.line([(x-24, y-7), (x+8, y-11), (x+40, y-21)], 2.2); p.line([(x+9, y-10), (x+12, y+1)], 2.); p.line([(x+2, y-27), (x-14, y-54)], 2.); p.shape([(x-9.6, y-52), (x-18, y-49), (x-24, y-60), (x-20, y-67), (x-12, y-63)], (.72, .72, .70), 1.6)
    stand(1858, barrow); taken(630, 716, 1786, 1866, True); cx, cy = 1158, 1186; taken(cx-128, cx+128, cy-142, cy+134, True); taken(970, 1070, 1112, 1180, True)
    # trees, thickly in the wood, some with leaves; and graves in rows, nearly straight
    z = lambda y: 32-y/MH*114; m = lambda x: x/K-62; trees = []
    for _ in range(9000):
        x, y = r.uniform(82, 616), r.uniform(700, 1378); h = r.uniform(40, 60)
        if all(hypot((x-a)/36, (y-b)/29) > 1 for a, b in trees) and not taken(x-13, x+13, y-h*.62, y+4): trees.append((x, y)); stand(y, tree, p, x, y, h, r.random() < .74)
    for x, z_ in ((-21.5, -31), (-9, -9.5), (7.5, -20), (22.5, 1.5), (-20.5, 12.5), (5.5, -40), (-5.5, -30), (-55.6, 12), (22.8, -71.5), (-37.5, -56.5), (12.5, -2.8), (23.5, 23)):
        a, b = at(x, z_)
        if not taken(a-16, a+16, b-40, b+4): stand(b, tree, p, a, b, 54, False); taken(a-22, a+22, b-52, b+8, True)
    n = 0
    for j, zz in enumerate(np.arange(24., -77.5, -3.15)):
        for xx_ in np.arange(-56.6, 25.8, 2.3):
            a, b = at(xx_+r.normal(0, .10), zz+r.normal(0, .12)); wood_ = -58 < xx_ < -26 and -46 < zz < -6; lanes = xx_ < -26 or zz < -46
            if wood_ or r.random() > (.60 if lanes else .84) or taken(a-10, a+10, b-26, b+6): continue
            stand(b, grave, p, a, b, int(r.choice(4, p=[.34, .32, .24, .10])), r.uniform(1.08, 1.26)); n += 1
    # ---- the railings round it all, and the gate
    railing(p, [(-58, 26), (-3, 26)]); railing(p, [(3, 26), (26, 26)])
    for x in (-58, 26): stand(5000, railing, p, [(x, 26), (x, -78)])
    def gate():
        for a in (-1, 1): x, y = at(a*2.9, 26); p.shape([(x-9, y+4), (x-9, y-44), (x+9, y-44), (x+9, y+4)], STONE_, 2.); p.shape([(x-12, y-44), (x-12, y-50), (x+12, y-50), (x+12, y-44)], STONE_, 1.8); p.shape(arc(x, y-57, 7, 0, 360, 12)[:-1], STONE_, 1.8); p.shade([(x+1, y+3), (x+1, y-43), (x+9, y-43), (x+9, y+3)], 3.8, 1., 1, .55); [p.line([(x-8, y-8-9*k), (x+8, y-8-9*k)], 1., .55, .1) for k in range(4)]
        x, y = at(0, 26); w = 2.9*K-10
        for a in (-1, 1): L = [(x+a*w, y-38), (x+a*w*1.02, y+13), (x+a*w*.38, y+20), (x+a*w*.36, y-46)]; p.line(L, 1.9, .95, .3, True); [p.line([(x+a*w*(1.02-.66*i/5), y+13+7*i/5), (x+a*w*(1-.64*i/5), y-38-8*i/5)], 1.3, .9, .2) for i in range(1, 5)]; p.line([(x+a*w, y-12), (x+a*w*.37, y-10)], 1.4)          # both leaves stand open
        p.line(arc(x, y-44, w, 180, 360, 14), 2.2); p.line(arc(x, y-44, w-7, 180, 360, 14), 1.5); [p.line([polar(a, w-7, (x, y-44)), polar(a, w, (x, y-44))], 1.1, .8, 0) for a in range(195, 360, 15)]
    for y, _, f_, a in sorted(things, key=lambda t: (t[0], t[1])): f_(*a)
    gate(); railing(p, [(-58, -78), (26, -78)]); print(f'  {len(trees)} trees, {n} graves')
    for _ in range(1500):                       # tufts of grass on what is left
        a, b = r.uniform(80, 1570), r.uniform(120, 1960)
        if not taken(a-6, a+6, b-8, b+3) and not p.used[max(0, int(b)-8):int(b)+3, int(a)-6:int(a)+6].any(): [p.line([(a+q, b), (a+q*1.9, b-r.uniform(4, 7))], 1., r.uniform(.4, .75), .1, ends=.3) for q in (-2, 0, 2)]
    # ---- names, the compass, a few birds
    compass(p, cx, cy, 104)
    for x, y, q in ((1010, 1150, 9), (1034, 1132, 7), (992, 1128, 6), (1052, 1156, 6), (1024, 1170, 5)): p.line([(x-q*1.5, y-q*.35), (x-q*.7, y-q*.75), (x, y), (x+q*.7, y-q*.8), (x+q*1.6, y-q*.3)], 1.7, .9, .2, ends=.3)
    for T, x, y in names: p.write(T, x, y, halo=7)
    # ---- the title on a ribbon
    xm, half_w, y0, y1 = 556, 392, 30, 104; bend = lambda x: 10*((x-xm)/half_w)**2-6; PALE = (.98, .94, .84)
    for a in (-1, 1):
        q = lambda d, y: (xm+a*(half_w+d), y); p.shape([q(-34, y0+26), q(84, y0+16), q(58, (y0+y1)/2+20), q(90, y1+20), q(-34, y1+22)], np.array(PALE)*.93, 2.); p.shade([q(-34, y0+26), q(84, y0+16), q(58, (y0+y1)/2+20), q(90, y1+20), q(-34, y1+22)], 6, 1., .3*a, .4); p.shape([q(-34, y1+bend(xm+half_w-34)), q(0, y1+bend(xm+half_w)), q(-34, y1+22)], (.52, .44, .34), 1.8)
    X = np.linspace(xm-half_w, xm+half_w, 25); p.shape([(x, y0+bend(x)) for x in X]+[(x, y1+bend(x)) for x in X[::-1]], PALE, 2.6); p.line([(x, y0+7+bend(x)) for x in X[1:-1]], 1.2, .8, .2); p.line([(x, y1-7+bend(x)) for x in X[1:-1]], 1.2, .8, .2)
    T = lettering('THE PARISH BURYING GROUND', 58, 'C', 1.02, 9400, .5); wide = T[..., 0].max()-T[..., 0].min(); T = T*min(1, (2*half_w-52)/wide); T[..., 1] += bend(T[..., 0]+xm); p.write(T, xm, (y0+y1)/2+17)
    # ---- how far is twenty paces, and the frame
    x0, y0, L = 1196, 2010, 15*K; [p.shape([(x0+L*i/4, y0), (x0+L*(i+1)/4, y0), (x0+L*(i+1)/4, y0-8), (x0+L*i/4, y0-8)], PALE, 1.5, .95, .2) or (i % 2 == 0 and p.shade([(x0+L*i/4, y0), (x0+L*(i+1)/4, y0), (x0+L*(i+1)/4, y0-8), (x0+L*i/4, y0-8)], 2.2, 2.4, 0, .9)) for i in range(4)]; p.write(lettering('twenty paces', 32, 'L', 1.03, 9410), x0+L+14, y0+3)
    for d, w in ((13, 4.2), (21, 1.4), (30, 1.4)): p.line([(d, d), (MW-d, d), (MW-d, MH-d), (d, MH-d)], w, .95, .5, True, ends=1)
    for i in range(0, 92, 4):                   # one box is two metres
        for e in (21, MH-30): x = 30+(MW-60)*i/92; sl = (slice(e, e+9), slice(int(x), int(x+(MW-60)/46))); keep = p.ink[sl]; p.ink[sl] = np.maximum(keep, .84*(.8+.3*p.dry[sl]))
    for i in range(0, 114, 4):
        for e in (21, MW-30): y = 30+(MH-60)*i/114; sl = (slice(int(y), int(y+(MH-60)/57)), slice(e, e+9)); p.ink[sl] = np.maximum(p.ink[sl], .84*(.8+.3*p.dry[sl]))
    # the ribbon and the gate lie over the frame
    # ---- the fourteen pin holes: a ring in red ink, a dot where the pin goes
    red = np.zeros((MH, MW), np.float32)
    for (u, v), *_ in PLACES:
        x, y = u*MW-.5, (1-v)*MH-.5; d = np.hypot(xx-x, yy-y); a = 1-ss(12.6, 17.5, d); p.ink *= 1-.97*a; p.tint = mix(p.tint, np.ones(3), a*.85); w = 1.55*(1+.22*np.sin(np.arctan2(yy-y, xx-x)+u*40)); red = np.maximum(red, 1-ss(w-.6, w+.6, np.abs(d-11.6))); p.ink = np.maximum(p.ink, 1-ss(1.6, 2.8, d))
    # ================ the sheet itself
    F = lambda n, sd, o=5, m=None: fbm(n, sd, MH, MW, o, m); U, V = (xx+.5)/MW, 1-(yy+.5)/MH
    c = mix((.775, .675, .485), (.875, .795, .620), F(4, 9501, 6))*(.965+.07*F(300, 9502, 1))[..., None]; fib = np.clip((F(40, 9503, 2, 700)-.66)*3, 0, 1)*.5+np.clip((F(520, 9504, 2, 50)-.70)*3, 0, 1)*.5; c = mix(c, (.60, .47, .29), fib*.16); wash = p.tint*(.955+.045*F(160, 9505, 2)[..., None]); c = c*(1-(1-wash)*.92)
    creases = [(xx-(q*MW+3*np.sin(yy*.006+i)), 9510+i) for i, q in enumerate(RIBS['down'])]+[(yy-((1-q)*MH+3*np.sin(xx*.007+i)), 9520+i) for i, q in enumerate(RIBS['across'])]; ink = p.ink*(.90+.10*F(26, 9506, 3)); worn = np.zeros((MH, MW), np.float32)
    for d, sd in creases: worn = np.maximum(worn, np.exp(-(d/2.6)**2)*ss(.42, .66, F(110, sd, 3)))
    cross = sum(np.exp(-((a/11)**2+(b/11)**2)) for a, _ in creases[:3] for b, _ in creases[3:]); worn = np.clip(np.maximum(worn, cross*1.1*F(60, 9507, 3)), 0, 1)
    c = mix(c, (.125, .080, .055), np.clip(ink*(1-.72*worn), 0, 1)); c = mix(c, (.50, .105, .065), red*(.86+.14*p.dry)); c = c*(1-.035*blur(p.ink, 5))[..., None]
    for d, sd in creases: c = c*(1+.045*np.exp(-((d+5)/5)**2)-.115*np.exp(-((d-1)/3)**2)-.035*np.exp(-((d-9)/14)**2))[..., None]; c = mix(c, (.60, .47, .30), np.exp(-(d/20)**2)*.10*F(12, sd+30, 4))
    c = mix(c, (.88, .80, .62), worn*.55)
    # a mug was put down on it once, and once again
    for mx, my, q, k in ((.448, .400, 60, .80), (.488, .383, 60, .42)): d = np.hypot(xx-mx*MW, yy-(1-my)*MH)+5*(F(7, 9530, 3)-.5); an = np.arctan2(yy-(1-my)*MH, xx-mx*MW); a = (np.exp(-((d-q)/3.2)**2)+.45*np.exp(-((d-q+6)/6)**2))*(.30+.70*ss(-.5, .8, np.sin(an+mx*9)))+.10*(d < q); c = mix(c, (.44, .28, .13), a*k)
    wet = .42*F(4, 9541, 6)+.62*ss(.70, 1.0, U)*ss(.72, 1., V)+.62*ss(.22, 0, U)*ss(.16, 0, V); c = mix(c, (.62, .48, .28), ss(.60, .62, wet)*.24); c = mix(c, (.42, .28, .15), np.exp(-((wet-.605)/.007)**2)*.42); c = mix(c, (.50, .34, .18), ss(.86, .94, F(130, 9543, 2))*ss(.40, .75, F(5, 9544, 4))*.30)
    e = np.minimum(np.minimum(xx, MW-1-xx), np.minimum(yy, MH-1-yy))+46*(F(9, 9551)-.5); c = mix(c, (.40, .27, .145), (1-ss(-12, 74, e))*.52); c = c*(.94+.10*F(3, 9552, 3))[..., None]; save('Map_Graveyard', c)
    # its surface: every panel lies at its own small angle, the sheet has cockled, and the creases never went flat again
    def tilt(t, cuts, k): h = 0*t; g = [0, *cuts, 1]; lvl = 0; return sum(np.where((t >= a) & (t < b), (sum((g[j+1]-g[j])*(1 if j % 2 else -1) for j in range(i))+(t-a)*(1 if i % 2 else -1)), 0) for i, (a, b) in enumerate(zip(g, g[1:])))*k
    h = blur((tilt(U, RIBS['down'], .050*MW)+tilt(V, RIBS['across'], .042*MH)).astype(np.float32), 3)+blur(F(5, 9561, 3), 6)*19+blur(F(17, 9563, 2), 3)*5.5+F(240, 9565, 2)*.42
    for i, (d, _) in enumerate(creases): h = h+(1.5 if i % 2 else -1.5)*np.exp(-(d/3.2)**2)
    for (u, v), *_ in PLACES: d = np.hypot(xx-u*MW, yy-(1-v)*MH); h = h-1.5*np.exp(-(d/2.4)**2)+.5*np.exp(-((d-4.5)/2)**2)
    gy, gx = np.gradient(h); n_ = np.dstack([-gx, gy, np.ones_like(gx)]); n_ /= np.linalg.norm(n_, axis=-1, keepdims=True); save('Map_Graveyard_Normal', n_*.5+.5)
# the map first: the previews of the blood on the wall are laid over it
for name, make in (('Map_Graveyard', map_graveyard), ('Sigil_Floor', sigil_floor), ('Sigil_Stream', sigil_stream), ('Sigil_Wall', sigil_wall), ('Sigil_Small', sigil_small)):
    if want(name): make()
