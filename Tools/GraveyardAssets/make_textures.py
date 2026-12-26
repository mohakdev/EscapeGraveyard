"""Tileable stylized textures (base colour + normal). Run: Blender -b -P make_textures.py -- OUTDIR"""
import numpy as np, zlib, struct, sys, os
OUT = sys.argv[sys.argv.index('--')+1]; os.makedirs(OUT, exist_ok=True)
def res(n):                            # set the working resolution
    global N, U, V
    N = n; V, U = np.meshgrid((np.arange(N)+.5)/N, (np.arange(N)+.5)/N, indexing='ij')  # row 0 = bottom
res(1024)
sm = lambda t: t*t*(3-2*t)
def ss(a, b, x): return sm(np.clip((x-a)/(b-a), 0, 1))
def noise(fu, fv, seed, u=None, v=None):
    u = U if u is None else u; v = V if v is None else v
    g = np.random.default_rng(seed).random((fv, fu))
    x, y = u*fu, v*fv; xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    a, b = sm(x-xi), sm(y-yi); x0, x1, y0, y1 = xi%fu, (xi+1)%fu, yi%fv, (yi+1)%fv
    return (g[y0,x0]*(1-a)+g[y0,x1]*a)*(1-b)+(g[y1,x0]*(1-a)+g[y1,x1]*a)*b
def fbm(fu, fv, seed, o=5, u=None, v=None, gain=.5):
    t = 0; w = 1; s = 0
    for i in range(o): t = t+w*noise(fu*2**i, fv*2**i, seed+i, u, v); s += w; w *= gain
    return np.clip((t/s-.5)*1.7+.5, 0, 1)
def paint(x, n=5, k=.6):               # soft posterize -> brush-like bands
    q = x*n; f = np.floor(q); return x*(1-k)+k*(f+ss(.35, .65, q-f))/n
def voronoi(n, seed, warp=0):
    r = np.random.default_rng(seed); P = r.random((n, n, 2)); I = r.random((n, n))
    x, y = U*n, V*n
    if warp: x = x+warp*(fbm(n*2, n*2, seed+1000, 5)-.5); y = y+warp*(fbm(n*2, n*2, seed+2000, 5)-.5)
    x, y = x % n, y % n; xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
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
def cracks(n, seed, w=.02, cover=.5):  # jagged branching cracks, only in patches
    _, b, _ = voronoi(n, seed, 1.1); m = ss(cover, cover+.12, fbm(3, 3, seed+7, 3))
    return (1-ss(w*.3, w, b))*m
def streaks(seed, fu=36, lo=.52, hi=.8): # damp running down the wall
    return ss(lo, hi, fbm(fu, 2, seed, 4))*ss(.35, .65, fbm(4, 3, seed+9, 4))
def mix(a, b, t): return np.asarray(a)*(1-t[..., None])+np.asarray(b)*t[..., None]
def png(name, a):                       # 3 channels, or 4 with alpha
    a = (np.clip(a, 0, 1)*255+.5).astype(np.uint8)[::-1]
    raw = b''.join(b'\0'+r.tobytes() for r in a)
    c = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
    open(f'{OUT}/{name}.png', 'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 6 if a.shape[2] == 4 else 2, 0, 0, 0))+c(b'IDAT', zlib.compress(raw, 6))+c(b'IEND', b''))
ONLY = set(filter(None, os.environ.get('ONLY', '').split(',')))   # optional: write just these textures
def save(name, col, h, s):             # h in tile units*s; OpenGL (+Y) normals, as Unity expects
    if ONLY and name not in ONLY: return
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*s; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*s
    n = np.stack([-dx, -dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lit = np.clip(1+(-dy*.5+dx*-.25)*.35, .75, 1.25)      # faint painted-in highlight
    png(name+'_BaseColor', col*lit[..., None]); png(name+'_Normal', n*.5+.5); print('tex', name)

# shared palette (sRGB)
ST_D, ST_L = (.27,.29,.34), (.55,.57,.60); MOSS = (.29,.36,.24); MORTAR = (.17,.18,.21)
SOOT = (.055,.052,.055); DAMP = (.10,.105,.095); BLOOD = (.21,.022,.018)
EARTH_D, EARTH_L = (.15,.13,.12), (.31,.265,.225)

# Stone: weathered carved stone, moss patches, chips
f = paint(fbm(4, 4, 1)); chips = ss(.62, .72, fbm(14, 14, 9, 3)); moss = ss(.6, .72, fbm(3, 3, 20, 6))
c = mix(ST_D, ST_L, .38+.45*f); c = c*(1-.12*chips[..., None]); c = mix(c, MOSS, moss*.5)
pits = ss(.72, .84, fbm(85, 85, 25, 2)); cr = cracks(4, 27, .03, .5); st = streaks(29)
c = c*(.62+.38*ss(.25, .6, fbm(3, 3, 33, 6)))[..., None]; c = mix(c, DAMP, st*.65); c = c*(1-.3*pits)[..., None]*(1-.75*cr)[..., None]
save('Stone', c, f*.5-chips*.2+moss*fbm(40, 40, 3, 2)*.3-pits*.15-cr*.6, 7)
# StoneBrick: block walls
i, e, _ = bricks(6, 3, 5); g = ss(.006, .02, e); f = paint(fbm(6, 6, 31))
c = mix(ST_D, ST_L, np.clip(.12+.42*i+.38*f, 0, 1)); c = mix(MORTAR, c, g); c *= (1+.18*(g*(1-ss(.02, .032, e))))[..., None]
moss = ss(.62, .74, fbm(3, 3, 44, 6)); c = mix(c, MOSS, moss*.25)
def aged(c, g, i, f, seed, k=1):       # crumbled edges, pits, cracks, damp and black mould on any brickwork
    ed = g*(1-ss(.012, .05/k, e+.03/k*(fbm(20*k, 20*k, seed, 4)-.5))); pits = g*ss(.70, .82, fbm(48*k, 48*k, seed+10, 3)); cr = cracks(3*k, seed+20, .035, .46)
    mould = ss(.5, .72, fbm(3*k, 3*k, seed+30, 6)); st = streaks(seed+40, 30*k)
    c = c*(.66+.34*(1-ed))[..., None]*(1-.4*pits)[..., None]; c = mix(c, DAMP, st*.6); c = mix(c, SOOT, mould*.62); c = c*(1-.8*cr)[..., None]
    return c, g*(.7+.3*i)+f*.25-ed*.3-pits*.3-cr*.7
c, h = aged(c, g, i, f, 600); save('StoneBrick', c, h, 7)
# RoofSlate: overlapping shingles
i, e, fv = bricks(8, 7, 11, .003, .15); side = ss(.002, .008, e); f = paint(fbm(5, 10, 61))
c = mix((.15,.16,.22), (.34,.35,.44), np.clip(.1+.5*i+.35*f, 0, 1)); c = c*(.45+.55*side[..., None]); c = c*(1-.45*ss(.72, .98, fv))[..., None]
c = mix(c, MOSS, ss(.68, .78, fbm(4, 4, 70, 5))*.4); gone = ss(.86, .87, i); cr = cracks(6, 73, .03, .5)
c = c*(1-.75*gone)[..., None]*(1-.6*cr)[..., None]; c = mix(c, SOOT, ss(.5, .75, fbm(3, 3, 76, 6))*.5)
save('RoofSlate', c, -gone*.5-cr*.3+side*.35+(1-fv)*.8+f*.15, 5)
# Wood: vertical planks (grain along V)
P = 6; k = np.floor(U*P).astype(int) % P; fu = U*P % 1; r = np.random.default_rng(3).random(P)[k]
grain = fbm(48, 3, 80, 4, U, (V+r) % 1); edge = ss(.02, .07, np.minimum(fu, 1-fu))
c = mix((.17,.125,.105), (.40,.30,.235), np.clip(.1+.35*r+.5*paint(grain, 4), 0, 1))*(.4+.6*edge[..., None])
split = ss(.70, .76, fbm(40, 2, 84, 3, U, (V+r) % 1))*edge; rot = ss(.52, .74, fbm(4, 3, 86, 6)); grey = ss(.45, .7, fbm(5, 3, 88, 5))
c = mix(c, np.asarray((.27,.25,.235))*(.5+.7*grain)[..., None], grey*.45); c = mix(c, (.045,.038,.035), rot*.65); c = c*(1-.7*split)[..., None]
save('Wood', c, edge*.8+grain*.45-split*.5-rot*.15*fbm(50, 50, 89, 2), 6)
# Iron: dark hammered metal with rust
f = fbm(12, 12, 90, 4); rust = ss(.46, .66, fbm(5, 5, 95, 5))
save('Iron', mix(mix((.10,.11,.135), (.21,.225,.26), paint(f)), (.30,.18,.125), rust*.85), f*.5+rust*.35*fbm(50, 50, 97, 2), 6)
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
c = mix((.30,.295,.31), (.57,.555,.54), .15+.7*f)*(1-.55*cr[..., None]); c = mix(c, MOSS, ss(.64, .76, fbm(4, 4, 180, 6))*.4); cr2 = cracks(4, 184, .03, .45); dirt = ss(.42, .7, fbm(3, 3, 187, 6))
c = mix(c, (.095,.085,.08), dirt*.6)*(1-.7*cr2)[..., None]
save('Pavement', c, f*.4-cr*.6-cr2*.6, 6)
# StainedGlass: leaded diamonds
a, b = (U*6+V*4) % 1, (U*6-V*4) % 1; lead = 1-ss(.05, .09, np.minimum(np.minimum(a, 1-a), np.minimum(b, 1-b)))
A, B = np.floor(U*6+V*4).astype(int), np.floor(U*6-V*4).astype(int)
# canonical diamond centre, wrapped, gives a tile-safe id
cu, cv = ((A+B+1)/12) % 1, ((A-B)/8) % 1; key = (np.rint(cu*12).astype(int) % 12)*8+np.rint(cv*8).astype(int) % 8
pal = np.array([(.50,.27,.09),(.52,.045,.035),(.13,.15,.20),(.62,.10,.05),(.20,.23,.14)]); pick = np.random.default_rng(8).choice(5, 200, p=[.20,.34,.14,.24,.08])
c = pal[pick[key]]*(.75+.4*fbm(8, 8, 190, 3))[..., None]
smash = np.isin(pick[key], (2, 4))*ss(.4, .5, noise(6, 4, 193)); c = c*(.35+.65*ss(.25, .6, fbm(4, 4, 195, 5)))[..., None]*(1-.8*smash)[..., None]
cr = (1-ss(.01, .035, voronoi(5, 197, .3)[1])); c = c*(1-.6*cr)[..., None]
save('StainedGlass', mix(c, (.05,.05,.055), lead), lead*.8-cr*.2, 5)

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

flat('Bone', (.27,.225,.155), (.60,.535,.40), 551, 16, 4)
_, b, _ = voronoi(7, 561, .5); hot = 1-ss(.02, .16, b+.12*(fbm(20, 20, 563, 3)-.5)); save('Embers', mix(mix((.03,.022,.02), (.12,.05,.035), fbm(9, 9, 565)), (1., .33, .06), hot), -hot*.4, 5)
flat('Eyes', (.85,.07,.03), (1.,.16,.05), 571)

# ---- demonic church and wall marks
# ChurchBrick: scorched blocks with blood seeping out of the joints. Covers 4 m, so its material tiles at 0.5
res(2048)
i, e, fv = bricks(12, 6, 705, .003); g = ss(.003, .010, e); f = paint(fbm(12, 12, 711))
c = mix((.17,.155,.155), (.47,.435,.41), np.clip(.08+.45*i+.4*f, 0, 1)); c = mix((.06,.05,.05), c, g)
c, h = aged(c, g, i, f, 720, 2); burn = ss(.46, .72, fbm(2, 2, 771, 6)); c = mix(c, SOOT, burn*.7)
src = ss(.66, .80, fbm(5, 5, 781, 4)); run = np.zeros((N, N))        # blood: starts at joints, then runs down
for k in range(0, 420, 6): run = np.maximum(run, np.roll(src*(1-ss(.002, .008, e)), -k, 0)*(1-k/420))
run = run*ss(.50, .62, fbm(110, 3, 787, 3)); joint = src*(1-g)
c = mix(c, BLOOD, np.clip(run*.85+joint*.7, 0, 1)); save('ChurchBrick', c, h+run*.06, 7)

# Marks: see-through pictures laid over walls and floors. Colour + alpha, not tileable
res(1024)
X, Y = U*2-1, V*2-1; rough = fbm(60, 60, 801, 3)-.5; blot = fbm(9, 9, 805, 5)
def seg(pts, taper=0):                  # distance to a polyline
    d = np.full((N, N), 9.)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        t = np.clip(((X-ax)*(bx-ax)+(Y-ay)*(by-ay))/max((bx-ax)**2+(by-ay)**2, 1e-9), 0, 1); d = np.minimum(d, np.hypot(X-ax-t*(bx-ax), Y-ay-t*(by-ay))+taper*t)
    return d
def brush(d, w, r=.012): return 1-ss(w*.75, w, d+rough*r*2)
def drips(seed, n, y0, spread, long, w=.012):       # runs falling from y0(x) with a bead at the end
    r = np.random.default_rng(seed); a = np.zeros((N, N))
    for _ in range(n):
        x = r.uniform(-spread, spread); top = y0(x) if callable(y0) else y0; end = max(-.94, top-long*r.uniform(.15, 1)**1.5); ww = w*r.uniform(.5, 1.5)
        xs = X-x-.012*np.sin(Y*r.uniform(5, 12)+x*9); a = np.maximum(a, (1-ss(ww*.6, ww, np.abs(xs)+rough*.006))*(Y > end)*(Y < top)); a = np.maximum(a, 1-ss(ww, ww*1.5, np.hypot(xs, (Y-end)*.6)))
    return a
def mark(name, a, col=(.42,.03,.022), dark=(.17,.016,.014)):
    if ONLY and 'Mark_'+name not in ONLY: return
    edge = ss(.9, .985, np.maximum(np.abs(X), np.abs(Y))); a = np.clip(a, 0, 1)*(1-edge)
    png('Mark_'+name, np.dstack([mix(dark, col, np.clip(blot*1.3-.1, 0, 1)), a])); print('mark', name)
dry = .72+.28*ss(.3, .55, fbm(30, 30, 811, 3))     # worn, flaking paint
# BloodDrips: sheet running down from a ledge
mark('BloodDrips', np.maximum(drips(821, 46, .9, .84, 1.7, .017), (1-ss(.0, .16, .93-Y+.25*(fbm(12, 2, 823, 3)-.5)))*(np.abs(X) < .86)*(Y < .93))*(.8+.2*dry))
# BloodSplat: burst with droplets and a few runs
r = np.random.default_rng(831); R = np.hypot(X, Y-.2); A = np.arctan2(Y-.2, X); a = 1-ss(.2, .24, R+.16*(noise(14, 1, 833, (A/(2*np.pi)) % 1, V*0)-.5)+.05*rough)
for _ in range(130):
    t = r.uniform(0, 2*np.pi); q = .2+abs(r.normal(0, .26)); z = r.uniform(.005, .032)*(1.1-min(q, 1)); dx, dy = X-q*np.cos(t), Y-.2-q*np.sin(t)
    a = np.maximum(a, 1-ss(z*.8, z, np.hypot((dx*np.cos(t)+dy*np.sin(t))*.45, -dx*np.sin(t)+dy*np.cos(t))))
mark('BloodSplat', np.maximum(a, drips(835, 9, .1, .2, .95, .014))*(.8+.2*dry))
# BloodPool / drag smear for floors
R = np.hypot(X*1.1, Y+.45)+.3*(fbm(4, 4, 841, 4)-.5); drag = (1-ss(.17, .3, np.abs(X+.08*np.sin(Y*4))+.1*(blot-.5)))*ss(.38, .6, fbm(46, 2, 843, 3))*(Y > -.5)*(1-ss(.5, .92, Y))
mark('BloodSmear', np.maximum(1-ss(.36, .42, R), drag*.85))
# Handprints: three hands dragged down the wall
a = np.zeros((N, N))
for hx, hy, rot, s in ((-.45, .45, .25, .30), (.12, .15, -.12, .32), (.55, .55, -.35, .28)):
    C, S = np.cos(rot), np.sin(rot); P = lambda x, y: (hx+s*(x*C-y*S), hy+s*(x*S+y*C))
    a = np.maximum(a, brush(seg([P(-.12, -.18), P(.12, -.12)]), s*.32, .02)*ss(.33, .5, fbm(16, 16, 851, 3)+.15))
    for x0, y0, x1, y1 in ((-.27, .1, -.42, .72), (-.09, .2, -.13, .95), (.10, .2, .13, .92), (.27, .12, .38, .70), (.28, -.2, .72, .08)):
        a = np.maximum(a, brush(seg([P(x0, y0), P(x1, y1)]), s*.085)); lx, ly = P(x0, y0)
        if y1 > .3: a = np.maximum(a, (1-ss(s*.05, s*.1, np.abs(X-lx)))*(Y < ly)*(Y > ly-.75)*ss(.40, .62, fbm(90, 4, 853, 2))*(1-ss(.1, .75, ly-Y))*.85)
mark('Handprints', a*dry)
# Claws: four deep gouges, twice
a = np.zeros((N, N)); r = np.random.default_rng(861)
for ox, oy, q, L in ((-.35, .75, .10, 1.3), (.30, .35, -.16, 1.05)):
    for k in range(4):
        x = ox+(k-1.5)*.15; y = oy-abs(k-1.4)*.09; l = L*r.uniform(.8, 1); pts = [(x+q*t+.02*np.sin(t*6+k), y-l*t) for t in np.linspace(0, 1, 9)]
        t = np.clip((y-Y)/l, 0, 1); a = np.maximum(a, 1-ss(.4, 1, seg(pts)/(.004+.026*np.sin(np.pi*np.clip(t*.93+.05, 0, 1))**.6)+rough*.5))
mark('Claws', a, (.50,.46,.41), (.10,.085,.08))     # pale, freshly cut stone
# Sigil: ringed upside-down star with runes
R = np.hypot(X, Y); a = np.maximum(brush(np.abs(R-.86), .020), brush(np.abs(R-.66), .015)); star = [(.66*np.sin(np.pi+4*np.pi*k/5), .66*np.cos(np.pi+4*np.pi*k/5)) for k in range(6)]
a = np.maximum(a, brush(seg(star), .019)); r = np.random.default_rng(871)
for k in range(15):
    t = 2*np.pi*k/15; pts = [(r.choice([-.045, 0, .045]), y) for y in (-.06, -.02, .02, .06)]
    P = [((.76+y)*np.sin(t)+x*np.cos(t), (.76+y)*np.cos(t)-x*np.sin(t)) for x, y in pts]; a = np.maximum(a, brush(seg(P), .010, .006)); x = r.choice([-.03, .03]); a = np.maximum(a, brush(seg([((.76+x)*np.sin(t)-.04*np.cos(t), (.76+x)*np.cos(t)+.04*np.sin(t)), ((.76+x)*np.sin(t)+.04*np.cos(t), (.76+x)*np.cos(t)-.04*np.sin(t))]), .009, .006))
mark('Sigil', a*dry, (.60,.05,.035), (.30,.025,.02))
# InvertedCross: painted, dripping
a = np.maximum(brush(seg([(0, .82), (.01, -.42)]), .062, .03), brush(seg([(-.40, -.06), (.40, -.03)]), .058, .03))
mark('InvertedCross', np.maximum(a, np.maximum(drips(881, 12, -.07, .38, .75), drips(883, 4, -.4, .05, .5)))*dry, (.60,.05,.035), (.30,.025,.02))
# Cracks and mould: age rather than gore
d = np.full((N, N), 9.); r = np.random.default_rng(891)
def branch(x, y, t, l, w):
    global d
    pts = [(x, y)]
    for _ in range(int(l/.05)):
        t += r.normal(0, .38); x += .05*np.cos(t); y += .05*np.sin(t); pts.append((x, y))
        if r.random() < .22 and w > .5: branch(x, y, t+r.choice([-1, 1])*r.uniform(.5, 1.1), l*.45, w*.6)
    d = np.minimum(d, seg(pts)/w)
branch(-.75, .85, -.9, 2.1, 1.); branch(-.2, .15, -2.2, .9, .8)
mark('Crack', 1-ss(.006, .014, d+rough*.006), (.03,.026,.026), (.01,.01,.01))
m = fbm(5, 5, 901, 6); fall = 1-ss(.25, .95, np.hypot(X, (Y-.35)*.8)+.5*(m-.5)); runs = ss(.45, .75, fbm(26, 2, 905, 4))*(1-ss(.35, .85, np.abs(X)))*(1-ss(.5, .95, -Y))*(Y < .5)
mark('Mould', np.maximum(fall*(.45+.55*ss(.35, .6, fbm(24, 24, 903, 4))), runs*.7)*.9, (.06,.062,.048), (.018,.02,.016))
# Writing: stroke letters on a 3 x 5 grid
FONT = {'A': '00 02 14 22 20|01 21', 'B': '00 04 13 02 20 00', 'C': '24 04 00 20', 'D': '00 04 22 00', 'E': '24 04 00 20|02 12', 'G': '24 04 00 20 22 12', 'H': '00 04|20 24|02 22', 'I': '10 14', 'L': '04 00 20', 'N': '00 04 20 24', 'O': '00 04 24 20 00', 'P': '00 04 24 22 02', 'R': '00 04 24 22 02 20', 'S': '24 04 02 22 20 00', 'T': '04 24|10 14', 'U': '04 00 20 24', 'V': '04 10 24', 'W': '04 00 12 20 24', 'Y': '04 12 24|12 10'}
def write(name, lines, seed):
    r = np.random.default_rng(seed); a = np.zeros((N, N)); w = 1.75/max(map(len, lines)); hgt = min(.66/len(lines), .62)
    for j, line in enumerate(lines):
        y = .80-hgt-hgt*1.7*j
        for k, ch in enumerate(line):
            if ch == ' ': continue
            x = (k-len(line)/2+.14)*w; o = r.normal(0, .02, 2)
            for st in FONT[ch].split('|'):
                pts = [(x+int(p[0])/2*w*.7+o[0]+r.normal(0, .007), y+int(p[1])/4*hgt+o[1]+r.normal(0, .012)) for p in st.split()]; a = np.maximum(a, brush(seg(pts), .027))
        a = np.maximum(a, drips(seed+j, 16, y+.03, .8, .14 if j < len(lines)-1 else .5, .008))
    mark(name, a*dry, (.60,.05,.035), (.30,.025,.02))
write('NoOneLeaves', ['NO ONE', 'LEAVES'], 911); write('HeIsBelow', ['HE IS', 'BELOW'], 921); write('HeHearsYou', ['HE HEARS', 'YOU'], 941); write('PrayLouder', ['PRAY', 'LOUDER'], 951)
# Tally: days counted by the guard
a = np.zeros((N, N)); r = np.random.default_rng(931)
for row in range(4):
    for g_ in range(5 if row < 3 else 3):
        x, y = -.84+g_*.36, .62-row*.42; n_ = 4 if (row, g_) != (3, 2) else 2
        for k in range(n_): a = np.maximum(a, brush(seg([(x+k*.06+r.normal(0, .006), y), (x+k*.06+r.normal(0, .01), y+.24+r.normal(0, .02))]), .009, .006))
        if n_ == 4: a = np.maximum(a, brush(seg([(x-.04, y+.03), (x+.23, y+.2)]), .009, .006))
mark('Tally', a*dry, (.05,.04,.036), (.02,.018,.018))
