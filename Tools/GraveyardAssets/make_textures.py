"""Tileable stylized textures (base colour + normal). Run: Blender -b -P make_textures.py -- OUTDIR"""
import numpy as np, zlib, struct, sys, os
OUT = sys.argv[sys.argv.index('--')+1]; os.makedirs(OUT, exist_ok=True)
N = 1024
V, U = np.meshgrid((np.arange(N)+.5)/N, (np.arange(N)+.5)/N, indexing='ij')  # row 0 = bottom
sm = lambda t: t*t*(3-2*t)
def ss(a, b, x): return sm(np.clip((x-a)/(b-a), 0, 1))
def noise(fu, fv, seed, u=U, v=V):
    g = np.random.default_rng(seed).random((fv, fu))
    x, y = u*fu, v*fv; xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    a, b = sm(x-xi), sm(y-yi); x0, x1, y0, y1 = xi%fu, (xi+1)%fu, yi%fv, (yi+1)%fv
    return (g[y0,x0]*(1-a)+g[y0,x1]*a)*(1-b)+(g[y1,x0]*(1-a)+g[y1,x1]*a)*b
def fbm(fu, fv, seed, o=5, u=U, v=V, gain=.5):
    t = 0; w = 1; s = 0
    for i in range(o): t = t+w*noise(fu*2**i, fv*2**i, seed+i, u, v); s += w; w *= gain
    return np.clip((t/s-.5)*1.7+.5, 0, 1)
def paint(x, n=5, k=.6):               # soft posterize -> brush-like bands
    q = x*n; f = np.floor(q); return x*(1-k)+k*(f+ss(.35, .65, q-f))/n
def voronoi(n, seed):
    r = np.random.default_rng(seed); P = r.random((n, n, 2)); I = r.random((n, n))
    x, y = U*n, V*n; xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    d1 = np.full((N, N), 9.); d2 = d1.copy(); idm = np.zeros((N, N))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cx, cy = xi+dx, yi+dy; p = P[cy%n, cx%n]
            d = np.hypot(cx+p[..., 0]-x, cy+p[..., 1]-y); c = d < d1
            d2 = np.where(c, d1, np.minimum(d2, d)); idm = np.where(c, I[cy%n, cx%n], idm); d1 = np.where(c, d, d1)
    return d1, d2-d1, idm
def bricks(rows, cols, seed, warp=.004, jit=.25):
    u = (U+warp*(noise(12, 12, seed+50)-.5)*2) % 1; v = (V+warp*(noise(12, 12, seed+60)-.5)*2) % 1
    r = np.floor(v*rows).astype(int) % rows; fv = v*rows % 1
    rng = np.random.default_rng(seed); idm = np.zeros((N, N)); e = np.zeros((N, N))
    for k in range(rows):
        b = (np.arange(cols)+rng.uniform(0, 2*jit, cols))/cols; sh = .5/cols*(k % 2)+.1*rng.random()
        ids = rng.random(cols); m = r == k; x = (u[m]-sh) % 1
        i = np.searchsorted(b, x, side='right')-1
        lo = np.where(i < 0, b[-1]-1, b[i]); hi = np.where(i+1 >= cols, b[0]+1, b[(i+1) % cols])
        idm[m] = ids[i % cols]; e[m] = np.minimum(x-lo, hi-x)
    return idm, np.minimum(e, np.minimum(fv, 1-fv)/rows), fv
def mix(a, b, t): return np.asarray(a)*(1-t[..., None])+np.asarray(b)*t[..., None]
def png(name, a):
    a = (np.clip(a, 0, 1)*255+.5).astype(np.uint8)[::-1]
    raw = b''.join(b'\0'+r.tobytes() for r in a)
    c = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
    open(f'{OUT}/{name}.png', 'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 2, 0, 0, 0))+c(b'IDAT', zlib.compress(raw, 6))+c(b'IEND', b''))
ONLY = set(filter(None, os.environ.get('ONLY', '').split(',')))   # optional: write just these textures
def save(name, col, h, s):             # h in tile units*s; OpenGL (+Y) normals, as Unity expects
    if ONLY and name not in ONLY: return
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*s; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*s
    n = np.stack([-dx, -dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lit = np.clip(1+(-dy*.5+dx*-.25)*.35, .75, 1.25)      # faint painted-in highlight
    png(name+'_BaseColor', col*lit[..., None]); png(name+'_Normal', n*.5+.5); print('tex', name)

# shared palette (sRGB)
ST_D, ST_L = (.27,.29,.34), (.55,.57,.60); MOSS = (.29,.36,.24); MORTAR = (.17,.18,.21)
EARTH_D, EARTH_L = (.15,.13,.12), (.31,.265,.225)

# Stone: weathered carved stone, moss patches, chips
f = paint(fbm(4, 4, 1)); chips = ss(.62, .72, fbm(14, 14, 9, 3)); moss = ss(.6, .72, fbm(3, 3, 20, 6))
c = mix(ST_D, ST_L, .38+.45*f); c = c*(1-.12*chips[..., None]); c = mix(c, MOSS, moss*.65)
save('Stone', c, f*.5-chips*.2+moss*fbm(40, 40, 3, 2)*.3, 7)
# StoneBrick: block walls
i, e, _ = bricks(6, 3, 5); g = ss(.006, .02, e); f = paint(fbm(6, 6, 31))
c = mix(ST_D, ST_L, np.clip(.12+.42*i+.38*f, 0, 1)); c = mix(MORTAR, c, g); c *= (1+.18*(g*(1-ss(.02, .032, e))))[..., None]
moss = ss(.62, .74, fbm(3, 3, 44, 6)); c = mix(c, MOSS, moss*.32)
save('StoneBrick', c, g*(.75+.25*i)+f*.25, 6)
# RoofSlate: overlapping shingles
i, e, fv = bricks(8, 7, 11, .003, .15); side = ss(.002, .008, e); f = paint(fbm(5, 10, 61))
c = mix((.15,.16,.22), (.34,.35,.44), np.clip(.1+.5*i+.35*f, 0, 1)); c = c*(.45+.55*side[..., None]); c = c*(1-.45*ss(.72, .98, fv))[..., None]
c = mix(c, MOSS, ss(.68, .78, fbm(4, 4, 70, 5))*.4)
save('RoofSlate', c, side*.35+(1-fv)*.8+f*.15, 5)
# Wood: vertical planks (grain along V)
P = 6; k = np.floor(U*P).astype(int) % P; fu = U*P % 1; r = np.random.default_rng(3).random(P)[k]
grain = fbm(48, 3, 80, 4, U, (V+r) % 1); edge = ss(.02, .07, np.minimum(fu, 1-fu))
c = mix((.17,.125,.105), (.40,.30,.235), np.clip(.1+.35*r+.5*paint(grain, 4), 0, 1))*(.4+.6*edge[..., None])
save('Wood', c, edge*.8+grain*.35, 5)
# Iron: dark hammered metal with rust
f = fbm(12, 12, 90, 4); rust = ss(.58, .75, fbm(5, 5, 95, 5))
save('Iron', mix(mix((.10,.11,.135), (.21,.225,.26), paint(f)), (.30,.18,.125), rust*.6), f*.5+rust*.2, 5)
# Bark: ridged, along V
w = (U+.03*(fbm(3, 3, 101, 3)-.5)) % 1; f = 1-np.abs(fbm(16, 2, 105, 4, w, V)*2-1); f = paint(f, 5)
save('Bark', mix((.13,.115,.12), (.36,.32,.31), f), f, 7)
# Grass: dull teal-green ground with blade strokes and bare patches
s = np.maximum(fbm(90, 22, 111, 2), fbm(70, 26, 115, 2, (U+V) % 1, V)); s = np.maximum(s, fbm(70, 26, 117, 2, (U-V) % 1, V))
big = fbm(4, 4, 120, 5); bare = ss(.66, .8, fbm(5, 5, 130, 6))
c = mix((.115,.165,.135), (.30,.385,.255), np.clip(.55*paint(s, 4)+.5*big-.12, 0, 1)); c = mix(c, mix((.15,.17,.145), (.31,.33,.27), .2+.6*s), bare*.6)
save('Grass', c, s*.7+big*.3-bare*.2, 6)
# Pavement: warmer worn flagstone surface with hairline cracks
f = paint(fbm(5, 5, 150)); _, b, _ = voronoi(5, 19); mask = ss(.5, .6, fbm(4, 4, 160, 3)); cr = (1-ss(.008, .03, b+.03*(fbm(30, 30, 170, 2)-.5)))*mask
c = mix((.30,.295,.31), (.57,.555,.54), .15+.7*f)*(1-.55*cr[..., None]); c = mix(c, MOSS, ss(.64, .76, fbm(4, 4, 180, 6))*.5)
save('Pavement', c, f*.4-cr*.6, 6)
# StainedGlass: leaded diamonds
a, b = (U*6+V*4) % 1, (U*6-V*4) % 1; lead = 1-ss(.05, .09, np.minimum(np.minimum(a, 1-a), np.minimum(b, 1-b)))
A, B = np.floor(U*6+V*4).astype(int), np.floor(U*6-V*4).astype(int)
# canonical diamond centre, wrapped, gives a tile-safe id
cu, cv = ((A+B+1)/12) % 1, ((A-B)/8) % 1; key = (np.rint(cu*12).astype(int) % 12)*8+np.rint(cv*8).astype(int) % 8
pal = np.array([(.78,.52,.20),(.62,.24,.18),(.24,.38,.50),(.80,.62,.32),(.30,.42,.32)]); pick = np.random.default_rng(8).choice(5, 200, p=[.35,.15,.18,.22,.10])
c = pal[pick[key]]*(.75+.4*fbm(8, 8, 190, 3))[..., None]
save('StainedGlass', mix(c, (.07,.075,.09), lead), lead*.8, 5)

# ---- horror expansion
# Gravel: grey chippings
d, b, i = voronoi(34, 201); g = ss(.02, .16, b); big = fbm(5, 5, 205)
c = mix((.24,.25,.27), (.60,.61,.62), np.clip(.05+.75*i+.25*big, 0, 1))*(.32+.68*g[..., None])
save('Gravel', c, g*.6+(1-d)*.5+i*.3, 6)
# Asphalt: worn, cracked, oil stained (4 m tile)
f = fbm(60, 60, 211, 3); big = paint(fbm(4, 4, 215)); _, b, _ = voronoi(6, 219); cr = (1-ss(.006, .022, b+.05*(fbm(30, 30, 221, 3)-.5)))*ss(.42, .55, fbm(3, 3, 225, 3)); oil = ss(.66, .78, fbm(5, 5, 231, 4))
c = mix((.115,.12,.135), (.27,.275,.29), .55*big+.4*f)*(1-.6*cr[..., None])*(1-.45*oil[..., None])
save('Asphalt', c, f*.5-cr*.8, 5)
# Car paint: faded colour eaten by rust, four colours
f = paint(fbm(4, 4, 241)); rust = ss(.52, .62, fbm(4, 4, 245, 6)); scr = ss(.7, .8, fbm(6, 90, 251, 3)); rc = mix((.17,.095,.07), (.40,.215,.125), fbm(18, 18, 255, 4))
for n, a, b in (('Red', (.27,.085,.08), (.45,.17,.15)), ('Blue', (.12,.18,.25), (.26,.35,.43)), ('Green', (.13,.19,.155), (.28,.36,.29)), ('Cream', (.38,.36,.31), (.60,.575,.50))):
    save('CarPaint'+n, mix(mix(a, b, f)*(1+.12*scr[..., None]), rc, rust), -rust*.35*fbm(40, 40, 257, 2)+f*.15, 5)
# CarGlass: grimy, cracked
_, b, _ = voronoi(5, 261); cr = 1-ss(.004, .014, b); dirt = fbm(5, 5, 265, 5)
save('CarGlass', mix(mix((.05,.065,.08), (.22,.24,.24), paint(dirt)), (.5,.55,.57), cr*.7), -cr*.4, 4)
save('Rubber', mix((.05,.05,.055), (.13,.13,.135), fbm(12, 12, 271)), fbm(20, 20, 275), 5)
# Needles: drooping conifer strokes along V
s = np.maximum(fbm(80, 10, 281, 2), fbm(60, 14, 285, 2, (U+V) % 1, V)); s = np.maximum(s, fbm(60, 14, 287, 2, (U-V) % 1, V))
save('Needles', mix((.045,.075,.07), (.17,.25,.205), np.clip(.7*paint(s, 4)+.4*fbm(4, 4, 291)-.2, 0, 1)), s, 7)
s = fbm(50, 8, 301, 3); save('Feather', mix((.03,.032,.045), (.125,.13,.18), paint(s)), s, 5)
f = fbm(30, 30, 311, 4); wear = ss(.5, .62, fbm(8, 8, 315, 5)); save('LinePaint', mix(mix((.45,.45,.43), (.62,.61,.57), f), (.2,.2,.215), wear*.85), f, 3)
save('LampGlass', mix((.85,.74,.52), (1,.92,.74), fbm(4, 4, 321)), f*.1, 2)

# ---- buildings, clean cars, grave keepsakes
f = paint(fbm(4, 4, 401)); dust = fbm(7, 7, 405, 5)
for n, a, b in (('Red', (.33,.05,.055), (.44,.09,.09)), ('Blue', (.07,.14,.25), (.12,.21,.35)), ('Silver', (.42,.44,.46), (.55,.57,.59)), ('Black', (.035,.037,.045), (.075,.08,.09))):
    save('CarPaintClean'+n, mix(mix(a, b, f), (.36,.35,.32), dust*.12), f*.05, 2)
save('CarGlassClean', mix(mix((.03,.04,.05), (.085,.10,.115), f), (.3,.31,.3), ss(.6, .9, dust)*.2), f*.03, 1)
save('Chrome', mix((.36,.38,.41), (.60,.62,.65), paint(fbm(3, 12, 411)))*(1-.08*ss(.6, .8, dust))[..., None], fbm(30, 30, 415, 2)*.1, 2)
w = fbm(6, 6, 421, 4); fold = 1-np.abs(fbm(9, 3, 425, 4)*2-1); stain = ss(.6, .75, fbm(3, 3, 431, 5))
save('Cloth', mix(mix((.40,.39,.36), (.70,.68,.62), np.clip(.25+.75*paint(fold), 0, 1)), (.42,.36,.27), stain*.5), fold*.8+fbm(120, 120, 435, 1)*.12, 5)
def flat(n, a, b, seed, k=6, s=3):          # simple two-tone hand-painted surface with grime
    f = paint(fbm(k, k, seed)); g = ss(.62, .78, fbm(5, 5, seed+5, 5)); save(n, mix(a, b, f)*(1-.4*g[..., None]), f*.3-g*.2, s)
flat('PetalDead', (.20,.075,.07), (.40,.17,.13), 441, 14); flat('PetalPale', (.36,.30,.22), (.62,.55,.42), 451, 14); flat('StemDead', (.13,.12,.07), (.28,.25,.14), 461, 20)
flat('Plush', (.24,.16,.105), (.43,.31,.21), 471, 60, 6); flat('ToyRed', (.34,.09,.075), (.52,.18,.14), 481); flat('ToyBlue', (.12,.22,.31), (.24,.37,.46), 491); flat('ToyYellow', (.48,.36,.12), (.68,.54,.24), 501)
flat('Porcelain', (.52,.50,.46), (.76,.73,.67), 511); flat('Paper', (.40,.35,.26), (.66,.60,.47), 521, 10); flat('Leather', (.10,.07,.055), (.22,.155,.115), 531, 16); flat('BottleGlass', (.03,.08,.05), (.08,.17,.11), 541)
