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
SOOT = (.055,.052,.055); DAMP = (.10,.105,.095); BLOOD = (.13,.045,.03)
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
# WoodTar: the same boards, tarred black again and again. It has run, and stands thick in places. WoodBlood: a table that has drunk blood for a hundred years
tar = np.clip(ss(.40, .62, fbm(5, 3, 7001, 5))*.6+ss(.50, .78, fbm(44, 2, 7003, 3))*.8, 0, 1)*edge; wear = ss(.62, .80, fbm(6, 3, 7005, 6))*(1-tar)
ct = mix(c*.50, (.052,.045,.041), .30+.60*tar); ct = mix(ct, c*.80, wear*.55); save('WoodTar', ct, edge*.8+grain*.32*(1-.7*tar)+tar*.30-split*.35, 6)
soak = ss(.34, .66, fbm(3, 2, 7011, 6)); cb = mix(c*np.asarray((.62,.46,.42)), (.085,.022,.018), soak*.68); cb = mix(cb, (.035,.010,.010), ss(.62, .80, fbm(5, 4, 7013, 5))*.85); save('WoodBlood', cb, edge*.8+grain*.45-split*.5, 6)
# Iron: dark hammered metal with rust
f = fbm(12, 12, 90, 4); rust = ss(.46, .66, fbm(5, 5, 95, 5))
cu, _, _ = voronoi(13, 7021, .25); dent = ss(.05, .55, cu); gone = ss(.50, .72, fbm(4, 4, 7023, 6)); green = ss(.66, .80, fbm(7, 7, 7025, 5)); cc = mix(mix((.36,.155,.085), (.58,.28,.16), paint(f)), (.075,.045,.038), gone*.85); save('Copper', mix(cc, (.14,.22,.17), green*.38), -dent*.5+green*.10*fbm(60, 60, 7027, 2), 4)      # hammered, black from the fire, green where it has stood wet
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
c = mix((.17,.165,.175), (.40,.385,.375), .15+.7*f)*(1-.7*cr[..., None]); c = mix(c, MOSS, ss(.64, .76, fbm(4, 4, 180, 6))*.4); cr2 = cracks(4, 184, .03, .45); dirt = ss(.42, .7, fbm(3, 3, 187, 6))
c = mix(c, (.06,.052,.05), dirt*.7)*(1-.8*cr2)[..., None]; c = mix(c, BLOOD, ss(.66, .80, fbm(3, 3, 191, 6))*.55)     # old stains soaked into the stone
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
s = np.maximum(fbm(70, 7, 821, 3), fbm(50, 9, 825, 3, (U+V) % 1, V)); wet = ss(.55, .75, fbm(5, 4, 829, 4)); save('RatFur', mix(mix((.120,.098,.080), (.460,.380,.310), paint(s)), (.085,.062,.052), wet*.6), s, 7)       # greasy, clumped fur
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
flat('Gold', (.50,.31,.07), (.88,.62,.20), 551, 9)       # old gold, for Lenora's necklace
flat('PetalDead', (.20,.075,.07), (.40,.17,.13), 441, 14); flat('PetalPale', (.36,.30,.22), (.62,.55,.42), 451, 14); flat('StemDead', (.13,.12,.07), (.28,.25,.14), 461, 20)
flat('Skin', (.36,.285,.25), (.53,.435,.385), 581, 5, 2); flat('Leaf', (.04,.052,.032), (.135,.165,.085), 591, 18)
flat('Plush', (.24,.16,.105), (.43,.31,.21), 471, 60, 6); flat('ToyRed', (.34,.09,.075), (.52,.18,.14), 481); flat('ToyBlue', (.12,.22,.31), (.24,.37,.46), 491); flat('ToyYellow', (.48,.36,.12), (.68,.54,.24), 501)
flat('Porcelain', (.52,.50,.46), (.76,.73,.67), 511); flat('Paper', (.47,.41,.31), (.62,.55,.43), 521, 14); flat('Leather', (.10,.07,.055), (.22,.155,.115), 531, 16); flat('BottleGlass', (.03,.08,.05), (.08,.17,.11), 541)

flat('Bone', (.27,.225,.155), (.60,.535,.40), 551, 16, 4)
_, b, _ = voronoi(7, 561, .5); hot = 1-ss(.02, .16, b+.12*(fbm(20, 20, 563, 3)-.5)); save('Embers', mix(mix((.03,.022,.02), (.12,.05,.035), fbm(9, 9, 565)), (1., .33, .06), hot), -hot*.4, 5)
flat('Eyes', (.85,.07,.03), (1.,.16,.05), 571)

flat('BookRed', (.13,.038,.034), (.27,.085,.07), 601, 40, 4); flat('BookBlue', (.045,.065,.10), (.11,.15,.205), 611, 40, 4); flat('BookGreen', (.05,.07,.045), (.125,.155,.095), 621, 40, 4)
# PageEdge: hundreds of thin sheets seen from the side; they run along V
f = .55*noise(150, 5, 631)+.45*noise(420, 9, 633); save('PageEdge', mix((.25,.19,.115), (.66,.575,.42), np.clip(f*1.25-.1, 0, 1))*(1-.35*ss(.55, .8, fbm(4, 4, 635, 5)))[..., None], f, 5)
# CoatWool: heavy twill, rubbed thin and dusty. Ticking: striped pillow cotton, yellowed
tw = .5+.5*np.sin(2*np.pi*(U*90+V*90)); f = fbm(6, 6, 641, 6); c = mix((.090,.083,.072), (.215,.195,.163), .25*tw+.75*f*.8+.2*noise(200, 200, 643)); c = mix(c, (.24,.22,.185), ss(.6, .8, fbm(5, 5, 645, 6))*.35); save('CoatWool', c, tw*.35+noise(180, 180, 647)*.35+f*.2, 2.5)
q = U*4 % 1; st = lambda a, w: 1-ss(w, w+.012, np.abs(q-a)); s_ = np.maximum(st(.5, .10), np.maximum(st(.32, .016), st(.68, .016))); th = .5+.5*np.sin(2*np.pi*V*170)*np.sin(2*np.pi*U*170); f = fbm(5, 5, 651, 6); c = mix((.47,.425,.33), (.62,.575,.47), f); c = mix(c, (.115,.135,.175), s_*(.72+.28*f))
c = mix(c, (.29,.215,.12), ss(.56, .82, fbm(3, 3, 653, 6))*.6); save('Ticking', c*(.9+.1*th)[..., None], th*.3, 1.5)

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

# ---- walls and floors, so every building has its own
def grime(c, seed, k=.6): return mix(c, SOOT, ss(.45, .75, fbm(3, 3, seed, 6))*k)
def stain(c, seed, lo=.68, k=.8): return mix(c, BLOOD, ss(lo, lo+.10, fbm(3, 3, seed, 6))*(.6+.4*fbm(30, 30, seed+7, 2))*k)
# BrickRed: small sooty bricks, 2 m
i, e, _ = bricks(24, 8, 1001, .002, .12); g = ss(.0012, .0045, e); f = paint(fbm(16, 16, 1005))
c = mix((.095,.048,.042), (.30,.150,.115), np.clip(.05+.55*i+.35*f, 0, 1)); c = mix((.13,.125,.12), c, g); c, h = aged(c, g, i, f, 1010, 2); save('BrickRed', grime(c, 1020), h, 7)
# Fieldstone: rough rubble in crumbling mortar, 3 m
_, b, i = voronoi(9, 1031, .35); g = ss(.05, .13, b); f = paint(fbm(10, 10, 1033)); c = mix((.15,.145,.14), (.40,.385,.35), np.clip(.05+.5*i+.4*f, 0, 1)); c = mix((.085,.08,.075), c, g)
c = mix(c, MOSS, ss(.6, .74, fbm(3, 3, 1035, 6))*.4); c, h = aged(c, g, i, f, 1040, 1); save('Fieldstone', c, h+ss(.05, .35, b)*.8, 8)
# Limestone: pale blocks gone yellow and black, 2 m
f = paint(fbm(5, 5, 1051)); v = 1-ss(0, .05, np.abs(fbm(4, 4, 1053, 6)-.5)); c = mix((.27,.25,.205), (.52,.485,.40), .15+.7*f)*(1-.3*v[..., None]); cr = cracks(4, 1055, .03, .5); st = streaks(1057)
c = grime(mix(c, DAMP, st*.75), 1059, .7)*(1-.75*cr)[..., None]; save('Limestone', c, f*.4-cr*.7-v*.15+fbm(60, 60, 1061, 2)*.15, 7)
def peel(c, seed, lo, under, bed):      # plaster or paper fallen away in patches, showing what is behind it
    n = fbm(4, 4, seed, 7); hole = ss(lo, lo+.012, n); lip = ss(lo-.025, lo, n)*(1-hole); return mix(mix(c, np.asarray(c)*.55, lip), under, hole), bed*hole-hole*.9+lip*.25
bi, be, _ = bricks(32, 10, 1071, .002, .12); bg = ss(.001, .004, be); lath = mix((.10,.095,.09), (.27,.15,.12), bg*np.clip(.2+.6*bi, 0, 1)); bed = bg*.5
# PlasterGreen: hospital wall, 5 m: gloss green to 1.4 m, dirty white above
f = paint(fbm(8, 8, 1081)); line = .28; low = (V < line).astype(float); band = 1-ss(.0015, .003, np.abs(V-line))
c = mix(mix((.33,.335,.29), (.50,.50,.43), f), mix((.095,.14,.115), (.17,.225,.18), f), low); c = mix(c, (.045,.05,.045), band)
c = mix(c, (.20,.165,.10), streaks(1083, 44, .5, .75)*.65); c = stain(c, 1085, .72, .75); c, h = peel(c, 1087, .66, lath, bed); cr = cracks(9, 1089, .02, .5); save('PlasterGreen', grime(c, 1091, .65)*(1-.6*cr)[..., None], h-cr*.4+band*.15, 6)
# PlasterCream: smoke-yellowed plaster, 4 m
f = paint(fbm(6, 6, 1101)); c = mix((.31,.27,.195), (.49,.435,.33), f); c = mix(c, DAMP, streaks(1103, 40, .5, .75)*.7); c = mix(c, (.10,.085,.07), ss(.30, 0, V)*.6)
c, h = peel(c, 1107, .63, lath, bed); cr = cracks(7, 1109, .02, .46); save('PlasterCream', grime(c, 1111, .7)*(1-.7*cr)[..., None], h+f*.12-cr*.45, 6)
# PlasterRoom: the same plaster in a room that is lived in: whole, brushed, a little smoke and a few hairline cracks, 4 m
f = paint(fbm(6, 6, 1141)); c = mix((.40,.355,.265), (.545,.49,.38), f); br = fbm(70, 9, 1143, 3); c = c*(.94+.12*br)[..., None]; c = mix(c, (.27,.225,.16), ss(.55, .85, fbm(3, 3, 1145, 5))*.45); c = mix(c, (.20,.165,.12), ss(.16, 0, V)*.45)
cr = cracks(5, 1149, .012, .60); save('PlasterRoom', c*(1-.5*cr)[..., None], f*.12+br*.05-cr*.3, 6)
# Wallpaper: faded damask hanging off the wall, 2.4 m
n = 6; a, b = (U*n) % 1-.5, (V*n+.5*(np.floor(U*n) % 2)) % 1-.5; r_ = np.hypot(a*1.5, b); t = np.arctan2(b, a*1.5); m = ss(.03, 0, r_-(.27+.10*np.cos(4*t)+.05*np.cos(8*t)))*ss(0, .03, np.abs(r_-.15)-.012); m = np.maximum(m, ss(.02, 0, np.abs(np.abs(a)-.47)-.006))
f = paint(fbm(6, 6, 1121)); c = mix(mix((.15,.065,.06), (.225,.105,.09), f), mix((.27,.20,.115), (.36,.275,.165), f), m*(.45+.55*fbm(8, 8, 1123, 4))); c = mix(c, (.07,.055,.045), streaks(1125, 30, .48, .74)*.75)
c, h = peel(c, 1127, .62, mix((.27,.24,.19), (.38,.34,.27), f), f*.2); save('Wallpaper', grime(c, 1129, .7), h+m*.06, 5)
# FloorTiles: cracked mortuary tiles with old blood in the grout, 2 m
n = 10; x, y = U*n % 1, V*n % 1; ix, iy = np.floor(U*n).astype(int) % n, np.floor(V*n).astype(int) % n; r = np.random.default_rng(1131).random((n, n))[iy, ix]; e = np.minimum(np.minimum(x, 1-x), np.minimum(y, 1-y)); g = ss(.025, .05, e); odd = ((ix+iy) % 2).astype(float)
c = mix((.36,.35,.30), (.085,.09,.085), odd)*(.75+.4*r)[..., None]; cr = cracks(8, 1133, .035, .42); gone = (r > .93)*g; c = mix(c, (.10,.085,.07), gone); c = mix((.045,.04,.036), c, g); c = mix(c, (.12,.10,.065), ss(.4, .7, fbm(4, 4, 1135, 6))*.6)
c = stain(c, 1137, .60, .9); c = mix(c, BLOOD, (1-g)*ss(.45, .6, fbm(3, 3, 1137, 6))*.8); save('FloorTiles', grime(c, 1139, .6)*(1-.75*cr)[..., None], g*.6-gone*.7-cr*.5+r*.1, 6)
# WallTiles: white mortuary tiles, crazed, some missing, dirt running from the grout, 1.2 m
n = 8; x, y = U*n % 1, V*n % 1; ix, iy = np.floor(U*n).astype(int) % n, np.floor(V*n).astype(int) % n; r = np.random.default_rng(1201).random((n, n))[iy, ix]; e = np.minimum(np.minimum(x, 1-x), np.minimum(y, 1-y)); g = ss(.018, .045, e); gone = (r > .95)*g; cr = cracks(7, 1203, .03, .52)
c = mix((.36,.37,.33), (.55,.555,.50), np.clip(.2+.5*r+.3*fbm(8, 8, 1205), 0, 1)); c = mix(c, (.17,.13,.10), gone); c = mix((.075,.065,.055), c, g); c = mix(c, (.19,.15,.085), streaks(1207, 40, .5, .75)*.7); c = mix(c, (.10,.09,.07), (1-ss(.03, .22, e))*.35)
save('WallTiles', grime(c, 1209, .45)*(1-.65*cr)[..., None], g*.5-gone*.6-cr*.4, 5)
# FloorBoards: black, warped boards with gaps and something spilt, 2.4 m
P = 14; k = np.floor(U*P).astype(int) % P; fu = U*P % 1; r = np.random.default_rng(1141).random(P)[k]; gr = fbm(90, 4, 1143, 4, U, (V+r) % 1); e = ss(.02, .07, np.minimum(fu, 1-fu)); end = ss(.002, .005, np.abs(((V+r) % .5)-.25))
c = mix((.11,.08,.066), (.31,.225,.17), np.clip(.05+.35*r+.55*paint(gr, 4), 0, 1)); sp = ss(.68, .75, fbm(60, 3, 1145, 3, U, (V+r) % 1)); nail = 1-ss(.10, .16, np.hypot((np.abs(fu-.5)-.28)*1., (np.abs(((V+r) % .5)-.25)-.012)*P))
c = stain(c, 1147, .62, .8)*(1-.75*sp)[..., None]; c = mix(c, (.03,.028,.03), nail*.8)*(.12+.88*(e*end))[..., None]; save('FloorBoards', grime(c, 1149, .75), e*end*.9+gr*.4-sp*.5+r*.3, 6)
# FloorSlabs: uneven black flagstones, joints dark and wet, 3 m
_, b, i = voronoi(5, 1151, .18); g = ss(.018, .05, b); f = paint(fbm(8, 8, 1153)); cr = cracks(6, 1155, .03, .40); c = mix((.085,.083,.09), (.29,.275,.265), np.clip(.05+.45*i+.45*f, 0, 1)); c = mix((.022,.019,.019), c, g)
c = stain(c, 1157, .60, .85); c = mix(c, BLOOD, (1-ss(.02, .11, b))*ss(.42, .6, fbm(3, 3, 1157, 6))*.75); c = mix(c, MOSS, ss(.68, .8, fbm(4, 4, 1159, 6))*.3); save('FloorSlabs', grime(c, 1161, .7)*(1-.8*cr)[..., None], g*.9+i*.35+f*.3-cr*.6, 7)
# SkinDead: waxy, with purple pooling; PageText: brown page with faded handwriting, 0.3 m
f = fbm(7, 7, 1171, 5); c = mix((.42,.40,.335), (.60,.575,.50), f); c = mix(c, (.30,.215,.26), ss(.56, .78, fbm(4, 4, 1173, 6))*.6); vein = 1-ss(0, .018, np.abs(fbm(5, 5, 1175, 5)-.5)); c = mix(c, (.24,.27,.30), vein*.35); save('SkinDead', mix(c, (.20,.14,.10), ss(.64, .92, fbm(9, 9, 1177, 4))*.22), f*.15+fbm(90, 90, 1179, 2)*.12, 2)
rows = 26; fy = V*rows % 1; k = np.floor(V*rows).astype(int); wob = .5+.28*(noise(170, rows, 1181)-.5)*2; ink = (1-ss(.07, .16, np.abs(fy-wob)))*(noise(34, rows, 1183, U, (k+.5)/rows) > .22); c = mix((.36,.30,.20), (.60,.52,.38), fbm(6, 6, 1185)); save('PageText', mix(c, (.10,.065,.045), ink*.8), fbm(20, 20, 1187, 2)*.1, 2)

# PageUI: the page behind the text on the reading screen: even in the middle, brown and foxed at the edges
ed = np.minimum(np.minimum(U, 1-U), np.minimum(V, 1-V))+.05*(fbm(9, 9, 1211, 5)-.5); c = mix((.70,.62,.47), (.76,.685,.54), fbm(5, 5, 1213, 6)); c = mix(c, (.40,.29,.17), (1-ss(-.01, .13, ed))*.75); c = mix(c, (.46,.33,.19), ss(.74, .80, fbm(38, 38, 1215, 2))*.35)
save('PageUI', c*(.96+.08*fbm(150, 150, 1217, 1))[..., None], c[..., 0]*0, 1)

# PageTorn: a page that was ripped out of the Handbook, for the reading screen: like PageUI, with a ragged left edge. Colour + alpha
res(2048)
if not ONLY or 'PageTorn' in ONLY:
    ed = np.minimum(np.minimum(U+.10, 1-U), np.minimum(V, 1-V))+.05*(fbm(9, 9, 1311, 5)-.5); c = mix((.70,.62,.47), (.76,.685,.54), fbm(5, 5, 1313, 6)); c = mix(c, (.40,.29,.17), (1-ss(-.01, .13, ed))*.75); c = mix(c, (.46,.33,.19), ss(.74, .80, fbm(38, 38, 1315, 2))*.35)
    n1 = lambda f, s: noise(1, f, s)-.5; w = .030+.040*n1(5, 1321)+.022*n1(17, 1323)+.012*n1(70, 1325)+.006*n1(260, 1327)+.030*np.exp(-((V-.985)/.03)**2)          # where the tear runs, and a corner that stayed behind
    fib = .010+.014*noise(1, 40, 1331)+.006*noise(1, 220, 1333); c = mix(c, (.86,.815,.70), (1-ss(0, 1, (U-w)/fib))*.9); c = c*(1-.22*np.exp(-((U-w-fib*1.15)/.006)**2))[..., None]      # the pale inside of the paper shows along it
    png('PageTorn', np.dstack([c*(.96+.08*fbm(300, 300, 1317, 1))[..., None], ss(-.0012, .0012, U-w)])); print('tex PageTorn')

# PageLetter: a letter somebody wrote and folded, kept in the Handbook, for the reading screen: greyer and finer than its pages, worn along the folds, whole on every side. Colour + alpha
res(2048)
if not ONLY or 'PageLetter' in ONLY:
    d = np.minimum(np.minimum(U, 1-U), np.minimum(V, 1-V)); ed = d+.05*(fbm(9, 9, 1411, 5)-.5); c = mix((.70,.665,.565), (.79,.76,.665), fbm(5, 5, 1413, 6)); c = c*(1-.035*ss(.55, .95, np.cos(V*2*np.pi*150)*.5+.5)-.05*ss(.90, 1, np.cos(U*2*np.pi*11)*.5+.5))[..., None]      # laid paper: fine lines across, a few down
    c = mix(c, (.42,.35,.25), (1-ss(-.012, .075, ed))*.6); c = mix(c, (.52,.42,.29), ss(.80, .86, fbm(38, 38, 1415, 2))*.3)
    r = np.hypot(U-.86, (V-.10)*1.32)+.035*(fbm(6, 6, 1417, 4)-.5); c = mix(c, (.50,.40,.27), (1-ss(.15, .20, r))*.22+np.exp(-((r-.19)/.008)**2)*.35)        # damp has crept in at one corner
    for a, b, k in ((V, U, .655), (V, U, .335), (U, V, .5)):                                    # folded in three, then once across
        x = a-k-.004*(noise(9, 9, 1421+int(k*100), b, b*0)-.5); wear = .55+.45*fbm(24, 24, 1431+int(k*100), 3)
        c = c*(1-.10*np.exp(-(np.maximum(x, 0)/.030)**2)*(x > 0))[..., None]; c = mix(c, (.90,.875,.79), np.exp(-((x+.0025)/.0028)**2)*.65*wear); c = mix(c, (.33,.26,.18), np.exp(-((x-.0016)/.0016)**2)*.6*wear)
    w = .004+.006*(fbm(60, 60, 1441, 3)-.35)
    png('PageLetter', np.dstack([c*(.97+.06*fbm(300, 300, 1443, 1))[..., None], ss(-.0012, .0012, d-w)])); print('tex PageLetter')

# TornStubs: what is left of the pages ripped out of the end of the Handbook, on the reading screen: over the bare back cover, from the spine (U 0) outwards. Colour + alpha
res(1024)
if not ONLY or 'TornStubs' in ONLY:
    col, al = np.zeros((N, N, 3)), np.zeros((N, N))
    for k, base in enumerate((.60, .46, .335, .22, .12)):                                       # widest first, each lying on the one before
        w = base+.22*(noise(1, 5, 1223+k)-.5)+.09*(noise(1, 19, 1233+k)-.5)+.035*(noise(1, 80, 1243+k)-.5)+.014*(noise(1, 330, 1253+k)-.5)
        if k < 2: w = w+(.27 if k == 0 else .20)*np.exp(-((V-(.17 if k == 0 else .70))/.05)**2)     # a longer strip that held on
        a = 1-ss(-.007, .007, U-w); sh = (1-ss(0, .11, U-w))*.5; col = col*(1-sh*(1-a))[..., None]; al = np.maximum(al, sh)
        torn = 1-ss(0, .045+.05*noise(1, 45, 1263+k), w-U); pg = mix((.60,.52,.38), (.74,.665,.52), fbm(4, 5, 1273+k, 5)); pg = mix(pg, (.86,.815,.70), torn*.85); row = V*26 % 1
        ink = (1-ss(.05, .12, np.abs(row-.5-.12*(noise(20, 26, 1283+k)-.5))))*(noise(9, 26, 1293+k) > .45)*(1-torn)*(U > .24); pg = mix(pg, (.13,.08,.055), ink*.6); pg = mix((.17,.115,.075), pg, ss(-.10, .30, U)); col = mix(col, pg, a); al = np.maximum(al, a)
    png('TornStubs', np.dstack([col, al*ss(0, .004, np.minimum(V, 1-V))])); print('tex TornStubs')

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
_, crk, _ = voronoi(34, 813, .5)           # dried blood crazes, flakes off in patches and fades unevenly
OLD = (1-.6*(1-ss(.015, .055, crk)))*(1-.7*ss(.66, .80, fbm(34, 34, 815, 4)))*(.7+.3*ss(.3, .7, fbm(4, 4, 817, 4)))
DRIED, DRIED_D = (.215,.062,.040), (.100,.034,.025)     # old blood is brown, not red
def mark(name, a, col=None, dark=DRIED_D):              # no colour given: dried blood
    if ONLY and 'Mark_'+name not in ONLY: return
    if col is None: col = DRIED; a = np.clip(a, 0, 1)*OLD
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
# Sigil: ringed upside-down star with runes. Not used in the scene at the moment; kept for later, still in fresh red
R = np.hypot(X, Y); a = np.maximum(brush(np.abs(R-.86), .020), brush(np.abs(R-.66), .015)); star = [(.66*np.sin(np.pi+4*np.pi*k/5), .66*np.cos(np.pi+4*np.pi*k/5)) for k in range(6)]
a = np.maximum(a, brush(seg(star), .019)); r = np.random.default_rng(871)
for k in range(15):
    t = 2*np.pi*k/15; pts = [(r.choice([-.045, 0, .045]), y) for y in (-.06, -.02, .02, .06)]
    P = [((.76+y)*np.sin(t)+x*np.cos(t), (.76+y)*np.cos(t)-x*np.sin(t)) for x, y in pts]; a = np.maximum(a, brush(seg(P), .010, .006)); x = r.choice([-.03, .03]); a = np.maximum(a, brush(seg([((.76+x)*np.sin(t)-.04*np.cos(t), (.76+x)*np.cos(t)+.04*np.sin(t)), ((.76+x)*np.sin(t)+.04*np.cos(t), (.76+x)*np.cos(t)-.04*np.sin(t))]), .009, .006))
mark('Sigil', a*dry, (.60,.05,.035), (.30,.025,.02))
# InvertedCross: painted, dripping
a = np.maximum(brush(seg([(0, .82), (.01, -.42)]), .062, .03), brush(seg([(-.40, -.06), (.40, -.03)]), .058, .03))
mark('InvertedCross', np.maximum(a, np.maximum(drips(881, 12, -.07, .38, .75), drips(883, 4, -.4, .05, .5)))*dry)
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
def write(name, lines, seed, *paint):     # paint: colours, if it isn't blood
    r = np.random.default_rng(seed); a = np.zeros((N, N)); w = 1.75/max(map(len, lines)); hgt = min(.66/len(lines), .62)
    for j, line in enumerate(lines):
        y = .80-hgt-hgt*1.7*j
        for k, ch in enumerate(line):
            if ch == ' ': continue
            x = (k-len(line)/2+.14)*w; o = r.normal(0, .02, 2)
            for st in FONT[ch].split('|'):
                pts = [(x+int(p[0])/2*w*.7+o[0]+r.normal(0, .007), y+int(p[1])/4*hgt+o[1]+r.normal(0, .012)) for p in st.split()]; a = np.maximum(a, brush(seg(pts), .027))
        a = np.maximum(a, drips(seed+j, 16, y+.03, .8, .14 if j < len(lines)-1 else .5, .008))
    mark(name, a*dry, *paint)
write('NoOneLeaves', ['NO ONE', 'LEAVES'], 911); write('HeIsBelow', ['HE IS', 'BELOW'], 921); write('HeIsBelow_Lime', ['HE IS', 'BELOW'], 925, (.74,.71,.64), (.40,.38,.33)); write('HeHearsYou', ['HE HEARS', 'YOU'], 941); write('PrayLouder', ['PRAY', 'LOUDER'], 951)
# Tally: days counted by the guard
a = np.zeros((N, N)); r = np.random.default_rng(931)
for row in range(4):
    for g_ in range(5 if row < 3 else 3):
        x, y = -.84+g_*.36, .62-row*.42; n_ = 4 if (row, g_) != (3, 2) else 2
        for k in range(n_): a = np.maximum(a, brush(seg([(x+k*.06+r.normal(0, .006), y), (x+k*.06+r.normal(0, .01), y+.24+r.normal(0, .02))]), .009, .006))
        if n_ == 4: a = np.maximum(a, brush(seg([(x-.04, y+.03), (x+.23, y+.2)]), .009, .006))
mark('Tally', a*dry, (.05,.04,.036), (.02,.018,.018))
# ChalkX: where the skull goes. Two strokes, each gone over twice; chalk only takes on the high spots of the wood
a = np.zeros((N, N))
for x0, y0, x1, y1, w in ((-.74, .70, .72, -.74, .060), (-.70, .74, .76, -.68, .036), (.70, .76, -.76, -.70, .062), (.76, .69, -.69, -.75, .034)):
    a = np.maximum(a, brush(seg([(x0, y0), ((x0+x1)/2+.02, (y0+y1)/2-.015), (x1, y1)]), w, .014))
grain = ss(.30, .52, .55*fbm(120, 26, 961, 3)+.45*fbm(60, 60, 963, 3))
mark('ChalkX', a*(.28+.72*grain)*.94, (.90,.89,.84), (.72,.71,.67))

# ---- the ending: inside the car, and what the stranger is made of
res(1024)
# SeatVinyl: oxblood vinyl, grained, cracked by the sun until the foam shows, 0.6 m
f = paint(fbm(5, 5, 2001)); _, b, _ = voronoi(46, 2003, .4); gr = ss(.02, .16, b); cr = np.maximum(cracks(7, 2005, .030, .50), cracks(13, 2007, .022, .60)); wear = ss(.52, .76, fbm(4, 4, 2009, 6))
c = mix((.105,.040,.034), (.225,.090,.072), f)*(.80+.20*gr)[..., None]; c = mix(c, (.300,.165,.125), wear*.45); c = mix(c, (.46,.385,.245), ss(.35, .9, cr)*.75); c = mix(c, (.050,.030,.026), ss(.55, .8, fbm(3, 3, 2011, 6))*.6)
save('SeatVinyl', c, gr*.16-cr*.55+f*.15, 3)
# DashPlastic: black-brown moulded plastic, dusty, split by the heat, 0.5 m
_, b, _ = voronoi(70, 2021, .3); gr = ss(.02, .20, b); f = paint(fbm(5, 5, 2023)); dust = ss(.45, .80, fbm(6, 6, 2025, 6)); cr = cracks(4, 2027, .020, .58)
c = mix((.040,.036,.034), (.098,.088,.080), f)*(.86+.14*gr)[..., None]; c = mix(c, (.215,.195,.165), dust*.30); save('DashPlastic', c*(1-.85*cr)[..., None], gr*.14-cr*.7, 3)
# Headliner: perforated roof lining, brown from smoke and damp, 0.5 m
n = 40; x, y = U*n % 1-.5, V*n % 1-.5; hole = 1-ss(.10, .17, np.hypot(x, y)); f = fbm(6, 6, 2031, 6); ring = 1-ss(0, .030, np.abs(fbm(3, 3, 2033, 6)-.56))
c = mix((.215,.195,.155), (.360,.325,.255), f); c = mix(c, (.155,.115,.070), ss(.50, .74, fbm(3, 3, 2035, 6))*.7); c = mix(c, (.120,.085,.050), ring*.55); save('Headliner', c*(1-.62*hole)[..., None], -hole*.7+f*.15, 4)
# Carpet: matted, full of grit, 0.4 m
s = np.maximum(fbm(120, 60, 2041, 2), fbm(60, 120, 2043, 2)); f = fbm(5, 5, 2045, 6); c = mix((.045,.038,.034), (.150,.125,.105), np.clip(.55*s+.35*f, 0, 1)); c = mix(c, (.255,.215,.165), ss(.70, .80, fbm(60, 60, 2047, 2))*.5); save('Carpet', c, s, 6)
# BurialSuit: black wool that has lain in the ground for a hundred and fifty years: brown, mouldy, moth-eaten, 0.35 m
tw = .5+.5*np.sin(2*np.pi*(U*70+V*70)); f = fbm(6, 6, 2051, 6); soil = ss(.34, .84, fbm(4, 4, 2053, 7)); mould = ss(.58, .84, fbm(24, 24, 2055, 4))*ss(.48, .72, fbm(3, 3, 2057, 6)); moth = ss(.945, .965, fbm(60, 60, 2059, 2)); th = noise(200, 200, 2061)
c = mix((.032,.030,.032), (.088,.081,.075), .25*tw+.6*f+.2*th); c = mix(c, (.128,.098,.068), soil*(.35+.35*f)); c = mix(c, (.150,.150,.125), mould*.38); save('BurialSuit', c*(1-.7*moth)[..., None], tw*.30+th*.30+f*.25+soil*fbm(50, 50, 2063, 2)*.35-moth*.9, 3)
# SkinDried: skin gone to leather, drawn tight and folded, 0.5 m
f = fbm(5, 5, 2071, 6); fold = 1-ss(0, .060, np.abs(fbm(7, 16, 2073, 5)-.5)); fine = 1-ss(0, .050, np.abs(fbm(30, 60, 2075, 3)-.5)); spot = ss(.66, .80, fbm(12, 12, 2077, 4)); _, b, _ = voronoi(60, 2079, .4)
c = mix((.215,.150,.098), (.430,.325,.225), paint(f)); c = mix(c, (.095,.058,.038), fold*.60); c = mix(c, (.120,.078,.050), fine*.35); c = mix(c, (.115,.072,.050), spot*.55); save('SkinDried', c, f*.25-fold*.55-fine*.25+ss(.02, .2, b)*.12, 3)
# CarWindow: glass seen through, with grime and old wiper arcs. Colour + alpha, and its normal map is flat
if not ONLY or 'CarWindow' in ONLY:
    f = fbm(5, 5, 2081, 6); sm_ = ss(.40, .85, fbm(3, 8, 2083, 5)); sp = ss(.80, .86, fbm(70, 70, 2085, 2)); r = np.hypot(U-.3, V+.35); arc = ss(.35, .65, fbm(3, 90, 2087, 3, (r*3) % 1, r % 1))*.35
    png('CarWindow_BaseColor', np.dstack([mix((.115,.115,.105), (.300,.290,.255), f), np.clip(.035+.10*sm_+.16*sp+.05*arc, 0, 1)])); png('CarWindow_Normal', np.dstack([U*0+.5, U*0+.5, U*0+1])); print('tex CarWindow')
# GlassBroken: the windscreen after the crash, over the whole pane: cracks running out from where he hit it. Colour + alpha
if not ONLY or 'GlassBroken' in ONLY:
    x, y = (U-.27)*1.59, (V-.52)*.78; r = np.hypot(x, y); a = np.arctan2(y, x)/(2*np.pi) % 1; R_ = np.random.default_rng(2101); al = np.zeros((N, N))
    for k in range(30):                          # long cracks: straight runs that change direction a little at a few points, thin and fading outwards
        at = (k+R_.uniform(-.42, .42))/30; knots = np.sort(R_.uniform(.08, 1.4, 5)); w = at+sum(R_.normal(0, .010)*np.clip(r-q, 0, None)/np.maximum(r, .05) for q in knots); d = np.abs((a-w+.5) % 1-.5)*2*np.pi*np.maximum(r, .01); end = R_.uniform(.30, 1.5); al = np.maximum(al, (1-ss(.0004, .0016, d))*(1-ss(end*.6, end, r))*R_.uniform(.55, 1))
    sg = a*30; seg_ = np.floor(sg).astype(int) % 30; part = sg % 1
    for k in range(8):                           # short straight pieces between them, like a spider's web with threads missing
        j0 = R_.uniform(-.016, .016, 31); j0[30] = j0[0]; ring_ = .17+.050*k+.007*k*k+(j0[seg_]*(1-part)+j0[seg_+1]*part)*(1+k*.5); al = np.maximum(al, (1-ss(.0004, .0015, np.abs(r-ring_)))*(R_.random(30)[seg_] > .35+.07*k)*.8)
    _, b, _ = voronoi(60, 2103, .35); craze = (1-ss(.02, .10, b))*(1-ss(.22, .42, r+.10*(fbm(6, 6, 2105)-.5))); fog_ = (1-ss(.20, .60, r))*.16
    png('GlassBroken', np.dstack([mix((.40,.44,.44), (.74,.78,.77), fbm(20, 20, 2107)), np.clip(np.maximum(np.maximum(al*.85, craze*.75), fog_+.05+.10*ss(.4, .85, fbm(4, 6, 2109, 5))), 0, 1)])); print('tex GlassBroken')
# StoneNew: a headstone cut last week: plain and pale, a faint fine grain, a few streaks where the rain runs down, 0.8 m
if not ONLY or 'StoneNew' in ONLY:
    f = fbm(4, 4, 2121, 4); grain = fbm(150, 150, 2127, 2)-.5; run = ss(.60, .80, fbm(30, 2, 2125, 3))*ss(.40, .70, fbm(5, 3, 2129, 3))
    c = mix((.53,.535,.515), (.65,.645,.61), f)*(1+.10*grain)[..., None]; save('StoneNew', mix(c, (.33,.345,.335), run*.38), f*.10+grain*.10, 1)

# ---- the devil's skull
def lines(seed, n, lo, hi, w, slant=.25):    # n straight scratches, mostly along V, wrapped at the edges so that they tile
    r = np.random.default_rng(seed); a = np.zeros((N, N))
    for _ in range(n):
        l = r.uniform(lo, hi); t = np.pi/2+r.normal(0, slant); c, s = np.cos(t), np.sin(t); x = (U-r.random()+.5) % 1-.5; y = (V-r.random()+.5) % 1-.5
        q = x*c+y*s; d = np.abs(-x*s+y*c+.02*q*q*r.normal(0, 1)); a = np.maximum(a, (1-ss(w*.3, w, d))*(1-ss(.55, 1, np.abs(q)/l))*r.uniform(.35, 1))
    return a
if not ONLY or ONLY & {'RobeBlack', 'StatueStone', 'BoneBurnt', 'ShovelSteel', 'ShovelWood'}:
    # RobeBlack: sackcloth dyed black: thick uneven threads over and under each other, some rubbed pale or worn through, grave dirt ground in, 0.5 m
    n = 84; w = .0016; u, v = (U+w*(fbm(10, 10, 3001, 3)-.5)*4) % 1, (V+w*(fbm(10, 10, 3002, 3)-.5)*4) % 1; i, j = np.floor(u*n).astype(int) % n, np.floor(v*n).astype(int) % n; x, y = u*n % 1-.5, v*n % 1-.5; r = np.random.default_rng(3003); tu, tv = r.random(n), r.random(n)
    over = np.cos(np.pi*(v*n-.5))*(1-2*(i % 2)); wide = lambda t, s: .33+.10*t+.13*s; su, sv = fbm(n, 9, 3004, 2, u, v), fbm(9, n, 3005, 2, u, v); round_ = lambda d, w: np.clip(1-(d/w)**2, 0, 1)**.5
    hu = round_(x, wide(tu[i], su))*(.62+.38*over); hv = round_(y, wide(tv[j], sv))*(.62-.38*np.cos(np.pi*(u*n-.5))*(1-2*(j % 2))); up = hu > hv; th = np.maximum(hu, hv); twist = .5+.5*np.sin(2*np.pi*np.where(up, v*n*2.2+x*1.3+su*2, u*n*2.2+y*1.3+sv*2))       # one thread lying over the other, each spun of two
    f = fbm(5, 5, 3006, 6); rub = ss(.46, .72, fbm(5, 6, 3007, 7)); pale = np.where(up, tu[i], tv[j]); dirt = ss(.46, .72, fbm(5, 5, 3008, 7, gain=.62)); gone = ss(.83, .88, fbm(26, 34, 3009, 3))*ss(.45, .7, fbm(3, 3, 3010, 5))*ss(.30, .55, np.where(up, su, sv)); fibre = noise(256, 256, 3011)
    c = mix((.020,.019,.022), (.108,.102,.100), np.clip(th*(.42+.30*f+.26*pale+.16*twist)+.10*fibre, 0, 1)); c = mix(c, (.215,.200,.180), th**2*rub*(.16+.45*(pale > .80))); c = mix(c, (.150,.110,.076), dirt*(.26+.50*(1-th))*(.4+.6*fbm(40, 40, 3012, 3))); c = mix(c, (.012,.011,.012), gone*.85)
    save('RobeBlack', c, th*.80*(1-.8*gone)+twist*th*.10+f*.5+dirt*fbm(60, 60, 3013, 2)*.18+fibre*.06, 5)
    # StatueStone: near-black basalt, still with the marks of the chisel, wet in places, with old blood run down it, 2 m
    res(2048)
    f = paint(fbm(5, 5, 3021)); g = fbm(170, 170, 3022, 2); pit = ss(.76, .86, fbm(70, 70, 3023, 3)); t = (U*.8+V*1.) ; ch = ss(.55, .95, .5+.5*np.sin(2*np.pi*((U*38+V*22)+1.6*fbm(7, 7, 3024, 3))))*ss(.42, .62, fbm(6, 6, 3025, 4)); cr = np.maximum(cracks(4, 3026, .022, .52), cracks(9, 3027, .02, .60)*.7)
    c = mix((.072,.073,.082), (.225,.220,.222), np.clip(.10+.62*f+.28*(g-.5), 0, 1)); c = c*(1+.22*ch)[..., None]; c = mix(c, (.27,.265,.255), ss(.74, .86, fbm(9, 9, 3028, 6))*.30)          # knocked and dusty
    wet = np.clip(ss(.50, .66, fbm(3, 3, 3029, 6))*.9+streaks(3030, 30, .52, .74)*.8, 0, 1); c = mix(c, (.042,.047,.056), wet*.72); c = mix(c, (.150,.170,.190), wet*ss(.60, .80, fbm(12, 5, 3031, 4))*.45)     # the sheen where water runs over it
    src = ss(.66, .82, fbm(4, 4, 3032, 5))*ss(.44, .62, fbm(26, 26, 3033, 3)); run = np.zeros((N, N))
    for k in range(0, 640, 5): run = np.maximum(run, np.roll(src, -k, 0)*(1-k/640)**.8)
    run = run*ss(.53, .62, fbm(100, 2, 3034, 3))*ss(.05, .40, run); bl = np.clip(np.maximum(run, src*.8), 0, 1); c = mix(c, mix((.118,.036,.026), (.050,.017,.014), ss(.3, .7, fbm(24, 10, 3035, 4))), bl*.88)
    c = c*(1-.45*pit)[..., None]*(1-.8*cr)[..., None]; save('StatueStone', c, (f*.35+g*.16+ch*.22-pit*.35)*(1-.65*wet)-cr*.8+bl*.10, 7)
    # BoneBurnt: bone that has been through the fire: brown-black, crazed, the cracks full of ash, 0.25 m
    res(1024)
    _, b, i = voronoi(7, 3041, .55); _, b2, _ = voronoi(19, 3042, .6); f = fbm(5, 5, 3043, 6); m = ss(.30, .62, fbm(3, 3, 3044, 5)); cr = (1-ss(.012, .055, b))*(.35+.65*m); fine = (1-ss(.02, .10, b2))*ss(.42, .60, fbm(4, 4, 3045, 5)); ash = 1-ss(.02, .22, b+.10*(fbm(30, 30, 3046, 3)-.5))
    c = mix((.040,.030,.026), (.150,.102,.072), np.clip(.15+.35*i+.55*paint(f), 0, 1)); worn = ss(.66, .82, fbm(5, 5, 3047, 6)); c = mix(c, (.335,.265,.185), worn*.62); c = mix(c, (.255,.245,.235), ash*m*.42); c = mix(c, (.470,.455,.435), np.maximum(cr*.80, fine*.42)*(.55+.45*fbm(24, 24, 3048, 3)))
    soot = ss(.55, .78, fbm(4, 4, 3049, 6)); c = mix(c, (.022,.019,.019), soot*.7*(1-cr*.5)); pit = ss(.79, .88, fbm(80, 80, 3050, 2)); save('BoneBurnt', c*(1-.45*pit)[..., None], f*.30+i*.10-cr*.55-fine*.28-pit*.16+worn*.08, 4)
    # ShovelSteel: an old blade: rust, dents, bright scratches from the stones, earth left in the pits, 0.4 m
    f = fbm(5, 5, 3061, 6); rust = ss(.36, .66, fbm(4, 4, 3062, 7)); deep = ss(.60, .78, fbm(9, 9, 3063, 6))*rust; pit = ss(.62, .74, fbm(34, 34, 3064, 4))*ss(.30, .60, rust+.2*f); dent = fbm(4, 4, 3065, 2); sc_ = np.maximum(lines(3066, 90, .05, .26, .0011), lines(3067, 40, .03, .12, .0014, .9))
    c = mix((.150,.155,.165), (.340,.345,.350), np.clip(.15+.7*paint(f), 0, 1)); c = mix(c, mix((.175,.098,.062), (.375,.205,.112), fbm(20, 20, 3068, 4)), rust*.82); c = mix(c, (.105,.056,.040), deep*.7); c = mix(c, (.560,.560,.550), sc_*(1-.55*rust)*.75); mud = ss(.52, .74, fbm(5, 7, 3069, 6)); c = mix(c, (.125,.096,.070), np.clip(pit*.85+mud*.45*fbm(50, 50, 3070, 3), 0, 1))
    save('ShovelSteel', c, dent*1.1+f*.15+rust*fbm(60, 60, 3071, 3)*.28-pit*.40-sc_*.18+mud*.10, 4)
    # ShovelWood: an ash handle gone grey, black where the hands go. The grain runs along V, 0.4 m
    w = (U+.012*(fbm(3, 2, 3081, 3)-.5)) % 1; ring = fbm(26, 1, 3082, 3, w, V); fine = fbm(150, 3, 3083, 3, w, V); pore = ss(.66, .80, fbm(180, 9, 3084, 2, w, V))*ss(.40, .62, ring); hand = ss(.40, .74, .55*fbm(2, 3, 3085, 6)+.45*fbm(40, 3, 3090, 4, w, V)); grey = ss(.45, .75, fbm(5, 3, 3086, 5)); split = ss(.80, .86, fbm(34, 1, 3087, 3, w, V))*ss(.40, .60, fbm(6, 3, 3088, 3)); nick = lines(3089, 26, .008, .03, .0022, 1.2)
    c = mix((.250,.180,.118), (.500,.395,.275), np.clip(.10+.55*paint(ring, 4)+.35*fine, 0, 1)); c = mix(c, np.asarray((.355,.335,.300))*(.75+.4*fine)[..., None], grey*.45); c = c*(1-.45*pore)[..., None]; c = mix(c, (.105,.070,.046), hand*.62); c = mix(c, (.030,.022,.018), np.maximum(split*.85, nick*.55))
    save('ShovelWood', c, ring*.35+fine*.18-pore*.16-split*.7-nick*.4, 3)

# ---- Scene 0, the player's house: the same hands painted it, but somebody still lives here
if not ONLY or ONLY & {'WallpaperHome', 'SofaCloth', 'RugRed', 'CurtainCloth', 'Denim', 'Knit', 'Enamel'}:
    res(1024)
    # WallpaperHome: the pattern of Wallpaper in tobacco and olive, faded, smoke-stained, loose in only a few places, 2.4 m
    n = 6; a, b = (U*n) % 1-.5, (V*n+.5*(np.floor(U*n) % 2)) % 1-.5; r_ = np.hypot(a*1.5, b); t = np.arctan2(b, a*1.5); m = ss(.03, 0, r_-(.27+.10*np.cos(4*t)+.05*np.cos(8*t)))*ss(0, .03, np.abs(r_-.15)-.012); m = np.maximum(m, ss(.02, 0, np.abs(np.abs(a)-.47)-.006))
    f = paint(fbm(6, 6, 4121)); c = mix(mix((.235,.205,.135), (.330,.290,.195), f), mix((.150,.125,.080), (.215,.180,.115), f), m*(.45+.45*fbm(8, 8, 4123, 4))); c = mix(c, (.105,.085,.055), streaks(4125, 26, .56, .84)*.55); c = mix(c, (.16,.125,.075), ss(.58, .82, fbm(3, 3, 4127, 5))*.4)
    c, h = peel(c, 4129, .79, mix((.30,.265,.205), (.41,.365,.285), f), f*.2); save('WallpaperHome', grime(c, 4131, .35), h+m*.06, 5)
    # SofaCloth: brown-green corduroy, the ribs along V, worn pale where people sit, 0.6 m
    rib = .5+.5*np.sin(2*np.pi*U*34); f = paint(fbm(4, 4, 4141, 5)); worn = ss(.52, .78, fbm(3, 3, 4143, 5))*(.6+.4*noise(120, 60, 4144)); c = mix((.070,.068,.042), (.205,.180,.105), np.clip(.45*rib+.5*f, 0, 1)); c = mix(c, (.315,.270,.175), worn*.45*rib); c = mix(c, (.045,.032,.024), ss(.70, .84, fbm(4, 4, 4145, 5))*.7)
    save('SofaCloth', c, rib*.55*(1-.5*worn)+f*.25+noise(200, 200, 4147)*.1, 3)
    # RugRed: a cheap woven rug, 1.6 m a repeat: diamonds in a dark red field, trodden grey
    u, v = (U*4) % 1-.5, (V*4) % 1-.5; d = np.abs(u)+np.abs(v); w1 = ss(.03, 0, np.abs(d-.40)-.02); w2 = ss(.03, 0, np.abs(d-.25)-.035); w3 = ss(.02, 0, d-.10); th = .5+.5*np.sin(2*np.pi*V*150)*np.sin(2*np.pi*U*110); f = fbm(5, 5, 4161, 6)
    c = mix((.120,.040,.034), (.205,.075,.058), f); c = mix(c, (.335,.265,.165), w1*.8); c = mix(c, (.075,.080,.080), w2*.85); c = mix(c, (.310,.245,.150), w3*.8); c = c*(.78+.32*th)[..., None]; c = mix(c, (.165,.140,.115), ss(.55, .80, fbm(3, 4, 4163, 6))*.6); c = mix(c, (.040,.030,.026), ss(.72, .82, fbm(5, 5, 4165, 5))*.6); save('RugRed', c, th*.4+f*.25, 4)
    # CurtainCloth: thin rust-brown cotton with a woven stripe, sun-bleached, 1 m
    s_ = ss(.40, .46, np.abs((U*8) % 1-.5)); f = fbm(3, 2, 4181, 5); wv = noise(300, 300, 4183); c = mix((.235,.135,.080), (.355,.225,.140), np.clip(.7*f+.3*wv, 0, 1)); c = mix(c, (.150,.085,.055), s_*.6); c = mix(c, (.40,.315,.215), ss(.6, .85, fbm(4, 1, 4185, 4))*.4); save('CurtainCloth', c, wv*.3+f*.2+s_*.1, 2)
    # Denim: old work trousers, 0.35 m
    tw = .5+.5*np.sin(2*np.pi*(U*110+V*110)); f = fbm(5, 5, 4191, 6); c = mix((.050,.062,.085), (.135,.160,.200), np.clip(.30*tw+.65*f, 0, 1)); c = mix(c, (.235,.250,.270), ss(.60, .85, fbm(4, 6, 4193, 6))*.4); c = mix(c, (.075,.060,.045), ss(.66, .84, fbm(4, 4, 4195, 5))*.5); save('Denim', c, tw*.35+f*.3, 2.5)
    # Knit: the black wool of a balaclava, 0.12 m: rows of little v-shaped stitches
    u = (U*16) % 1; k = np.abs(u-.5)*2; q = (V*22+k*.45) % 1; st = ss(0, .30, q)*ss(1, .70, q)*(1-.75*ss(.82, 1, k)); st = st*(1-.6*ss(.12, 0, k)); f = fbm(4, 4, 4197, 4); fz = noise(260, 260, 4199); c = mix((.012,.011,.011), (.078,.072,.068), np.clip(st*.75+.2*f+.15*fz, 0, 1)); save('Knit', c, st*.9+fz*.15, 5)
    # Enamel: cream stove enamel gone yellow, chipped to the iron in a few places, 1.1 m
    f = paint(fbm(4, 4, 4211, 5)); c = mix((.42,.39,.30), (.56,.53,.43), f); c = mix(c, (.30,.23,.13), streaks(4213, 22, .58, .86)*.45); c = mix(c, (.22,.17,.11), ss(.66, .88, fbm(3, 3, 4215, 6))*.45); ch = ss(.86, .88, fbm(18, 18, 4217, 4)); c = mix(c, (.10,.055,.035), np.clip(ss(.835, .86, fbm(18, 18, 4217, 4))-ch, 0, 1)*.8); c = mix(c, (.045,.040,.040), ch); save('Enamel', c, f*.08-ch*.35+noise(160, 160, 4219)*.04, 3)

# ---- the moon over the graveyard: one picture of its face, not a tile. Grey only: Graveyard/Night Sky colours it, pale or blood red. Alpha is the disc
if not ONLY or 'Moon' in ONLY:
    res(1024)
    R = .97; x, y = (U*2-1)/R, (V*2-1)/R; r = np.hypot(x, y); z = np.sqrt(np.clip(1-r*r, 0, 1)); k = np.arctan2(r, z)/np.maximum(r, 1e-6)*.32; u, v = .5+x*k, .5+y*k       # laid over a ball, so that it crowds together at the rim
    wu, wv = u+.14*(fbm(6, 6, 5001, 5, u, v)-.5), v+.14*(fbm(6, 6, 5002, 5, u, v)-.5); rough = fbm(18, 18, 5008, 5, u, v)
    sea = ss(.50, .68, .60*fbm(3, 3, 5014, 3, wu, wv)+.25*fbm(9, 9, 5004, 4, wu, wv)+.15*rough); f = paint(fbm(9, 9, 5005, 6, wu, wv), 5, .5); g = fbm(50, 50, 5006, 4, u, v)
    c = .62+.30*f+.16*(g-.5); c = c*(1-sea)+(.27+.20*f+.08*(g-.5))*sea; h = np.zeros((N, N)); rays = np.zeros((N, N)); rng = np.random.default_rng(5007)
    for i in range(170):                   # craters: a dark floor, a thin broken rim, lit from the upper left, and streaks thrown out of the biggest
        big = i < 6; a, q = rng.uniform(0, 2*np.pi), np.sqrt(rng.random())*.95; px, py = np.cos(a)*q, np.sin(a)*q; pz = np.sqrt(1-q*q); s = rng.uniform(.06, .10) if big else .008+.042*rng.random()**3; deep = rng.uniform(.35, 1)
        ang = np.arccos(np.clip(x*px+y*py+z*pz, -1, 1))/s+.5*(rough-.5); h += deep*(ss(.72, .98, ang)*(1-ss(.98, 1.7, ang))*.6-(1-ss(.45, .98, ang))*.6)
        if i in (0, 3): t = np.arctan2(y-py, x-px)/(2*np.pi) % 1; rays = np.maximum(rays, ss(.48, .85, .7*noise(34, 1, 5030+i, t, V)+.3*rough)*np.exp(-ang*.16)*ss(.9, 1.5, ang))
    gx, gy = np.gradient(h, axis=1)*N/60, np.gradient(h, axis=0)*N/60; c = c+np.clip(-gx*.5+gy*.6, -1, 1)*.15*z**.4+np.clip(h, -1, .4)*.11+rays*.26
    c = c*(.50+.50*z**.55); png('Moon', np.dstack([c, c, c, 1-ss(.985, 1.0, r)])); print('tex Moon')
