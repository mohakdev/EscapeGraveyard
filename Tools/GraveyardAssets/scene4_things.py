# The things of Scene 4: the last tomb, which can be entered, the man who lies in it, and his broken looking-glass.
# Loaded by make_models.py, not run by itself. Real metres.
for n in ('Silver', 'MirrorOld', 'MirrorMist', 'Shroud'):  # set in Unity. Shroud is the picture that shroud_paint() makes
    MATS[n] = bpy.data.materials.new(n); TILE[n] = 1
TW, TL, TH, TT = 2.0, 2.7, 2.75, .30            # half width, half length, height of the walls and their thickness
TF = .22                                        # the floor
CH0, CH1, CHW, CHZ = .15, 2.36, .50, 1.00       # the stone chest at the back: its foot and head ends (y), half width, rim
HIP = (0, 1.25, .70)                            # where the dead man bends: he could sit up, until that scare was taken out

def shrouded(x, y, z, seed, long=1.72):      # somebody wrapped up and tied, on their back, head towards +Y. x, y: the middle, z: what they lie on
    m = M(); R = random.Random(seed); n = 16; P = ((0, .035, .05), (.03, .075, .15), (.09, .085, .20), (.15, .070, .13), (.32, .105, .12), (.46, .125, .165), (.60, .150, .150), (.86, .185, .185), (1.10, .195, .20), (1.32, .225, .215), (1.42, .200, .19), (1.47, .110, .150), (1.52, .092, .175), (1.60, .095, .200), (1.68, .075, .165), (1.72, .020, .07))
    k = [R.uniform(-.012, .012) for _ in P]
    m.rings([[(x+j+w*cos(2*pi*i/n)*(1+.03*sin(i*2.7+q)), y-long/2+s*long/1.72, z+h*(.5+.5*sin(2*pi*i/n))*(1 if sin(2*pi*i/n) > 0 else 1)+R.uniform(-.004, .004)) for i in range(n)] for q, ((s, w, h), j) in enumerate(zip(P, k))], 'Cloth')
    for s, w, h in ((.22, .092, .125), (.70, .168, .165), (1.20, .213, .210), (1.455, .135, .160)):     # what they are tied with
        C = [(x+w*1.03*cos(2*pi*i/18), y-long/2+s*long/1.72+.012*sin(i*1.3), z+h*(.5+.53*sin(2*pi*i/18))) for i in range(18)]
        m.tube(C+[C[0]], [.006]*19, 5, 'Leather')
    o = obj(m.mesh('dead')); wrap(o, ('Cloth',), x, z+.09, .19, 'Y'); return o
def dead_arm(m, x, y, z, sx, seed):             # an arm of bone that has slid out over the edge of a shelf and hangs down
    R = random.Random(seed); e = V((x+sx*-.05, y, z+.03)); w = V((x-sx*.13, y+.03, z-.20)); m.tube([(x+sx*.28, y-.05, z+.06), e.lerp(V((x+sx*.28, y-.05, z+.06)), .5), e], [.020, .014, .019], 7, 'Bone')
    for q in (-.010, .010): m.tube([e+V((0, q, 0)), e.lerp(w, .5)+V((0, q*1.7, 0)), w+V((0, q, 0))], [.010, .007, .009], 6, 'Bone')
    for i in range(4):
        a = w+V((-sx*.010, (i-1.5)*.017, -.02)); b = a+V((-sx*.012, (i-1.5)*.010, -.070)); c = b+V((sx*.008, 0, -.040-.004*(i % 2))); m.tube([w+V((0, (i-1.5)*.008, 0)), a, b, c, c+V((sx*.012, 0, -.026))], [.006, .0062, .0062, .0052, .0028], 5, 'Bone')
    m.tube([w+V((0, -.018, 0)), w+V((-sx*.012, -.045, -.030)), w+V((-sx*.010, -.055, -.065))], [.006, .006, .003], 5, 'Bone')

def last_tomb():
    m = M(); W, L, H, T, F = TW, TL, TH, TT, TF; R = random.Random(1874)
    # ---- outside: the same tomb as in ruins(), a size larger and hollow. The door is higher than theirs: the player is 1.8 m tall and needs a little room over that
    m.box(-W-.2, W+.2, -L-.55, L+.2, -.4, F, 'Stone'); m.box(-.95, .95, -L-.95, -L-.5, -.4, .1, 'Stone')
    for q in ((-W, -.66, -L, -L+T, F-.02, H), (.66, W, -L, -L+T, F-.02, H), (-.66, .66, -L, -L+T, 2.32, H), (-W, -W+T, -L+T, L, F-.02, H), (W-T, W, -L+T, L, F-.02, H), (-W+T, W-T, L-T, L, F-.02, H)): m.box(*q, 'Limestone')
    m.box(-W-.14, W+.14, -L-.42, L+.14, H, H+.24, 'Stone')
    for sx in (-1, 1):
        m.lathe([(.25, .2), (.25, .35), (.175, .43), (.155, H-.3), (.215, H-.18), (.25, H)], 10, 'Stone', (sx*1.50, -L-.22))
        for sy in (-1, 1): m.box(*sorted((sx*(W-.12), sx*(W+.09))), *sorted((sy*(L-.24), sy*(L+.08))), .2, H, 'Stone')
        m.box(*sorted((sx*.66, sx*.88)), -L-.1, -L+.02, .2, 2.34, 'Stone')
    m.box(-1.0, 1.0, -L-.13, -L+.02, 2.32, 2.60, 'Stone'); text(m, 'MARSH', .17, 0, -L-.128, 2.40, .010, 'Iron')
    m.prism([(-W-.2, H+.24), (W+.2, H+.24), (0, H+1.36)], -L-.36, L+.08, 'Y', 'Stone')
    for sx in (-1, 1): m.prism([(0, H+1.38), (sx*(W+.34), H+.16), (sx*(W+.34), H+.27), (0, H+1.52)], -L-.52, L+.24, 'Y', 'RoofSlate')
    m.box(-.09, .09, -L-.4, -L-.24, H+1.41, H+2.31, 'Stone'); m.box(-.3, .3, -L-.39, -L-.25, H+1.84, H+2.02, 'Stone')
    # ---- inside. X, Y: half of the room; the dead lie in shelves along both sides, three high and two long
    X, Y, B, C = W-T, L-T, 1.08, 2.66
    m.box(-X, X, -L+.01, Y, F, F+.012, 'FloorSlabs')
    m.box(-X-.01, X+.01, Y-.05, Y+.01, F, C, 'StoneBrick')                              # brick on the back and round the door
    for sx in (-1, 1): m.box(*sorted((sx*.66, sx*(X+.01))), -Y-.01, -Y+.05, F, C, 'StoneBrick')
    m.box(-.66, .66, -Y-.01, -Y+.05, 2.32, C, 'StoneBrick'); m.box(-X-.01, X+.01, -Y-.01, Y+.01, C, C+.08, 'StoneBrick')
    for y in (-1.55, -.35, .85, 2.0): m.box(-B-.04, B+.04, y-.09, y+.09, C-.17, C+.01, 'Stone')                    # beams
    shelf = (.62, 1.26, 1.90); bays = ((-Y+.10, -.08), (.08, Y-.10))
    for sx in (-1, 1):
        s = lambda a, b: sorted((sx*a, sx*b))
        m.box(*s(B, X), -Y, Y, F, shelf[0]-.09, 'StoneBrick'); m.box(*s(B, X), -Y, Y, 2.54, C+.01, 'StoneBrick')
        for z in (*shelf, 2.54): m.box(*s(B-.03, X), -Y, Y, z-.09, z, 'Stone')
        for y0, y1 in ((-Y, bays[0][0]), (bays[0][1], bays[1][0]), (bays[1][1], Y)): m.box(*s(B-.012, X), y0, y1, shelf[0]-.02, 2.50, 'Stone')
        m.box(*s(X-.03, X+.01), -Y, Y, F, C, 'StoneBrick')
    def slab(sx, bay, tier, broken=None):       # a stone that closes one of the shelves
        y0, y1 = bays[bay]; z0 = shelf[tier]; z1 = z0+.55; P = broken or [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        m.prism([(y0+(y1-y0)*a, z0+(z1-z0)*b) for a, b in broken] if broken else P, *sorted((sx*(B+.02), sx*(B+.075))), 'X', 'Limestone')
        for y in () if broken else (y0+.45, y1-.45):
            c = V((sx*(B+.012), y, z0+.29)); m.tube([c+V((-sx*.012, .045*cos(a), .045*sin(a))) for a in [2*pi*i/12 for i in range(13)]], [.007]*13, 5, 'Iron'); m.box(*sorted((c.x, c.x-sx*.03)), y-.014, y+.014, c.z+.030, c.z+.058, 'Iron')
    mid = lambda bay: sum(bays[bay])/2
    dead = []; lie = lambda sx, bay, tier, seed: dead.append(shrouded(sx*(B+.30), mid(bay)+R.uniform(-.06, .06), shelf[tier], seed))
    slab(-1, 0, 0); lie(-1, 0, 1, 3); slab(-1, 0, 2); lie(-1, 1, 0, 5); lie(-1, 1, 1, 8); slab(-1, 1, 2)
    lie(1, 0, 0, 13); slab(1, 0, 1); lie(1, 0, 2, 21); slab(1, 1, 0); lie(1, 1, 2, 34)
    dead_arm(m, B+.02, -1.05, shelf[0], 1, 2); dead_arm(m, -B-.02, .55, shelf[1], -1, 4)
    slab(1, 1, 1, [(0, 0), (1, 0), (1, .62), (.86, .55), (.80, .72), (.61, .40), (.55, .46), (.38, .22), (.20, .34), (.12, .18), (0, .26)])       # broken in, and somebody looks out
    skull(m, B+.20, .95, shelf[1]+.30, 1, -pi/2+.25, .15); m.box(B+.10, B+.34, .80, 1.12, shelf[1], shelf[1]+.305, 'Wood')
    for _ in range(16):                         # what has come down lies about
        x, y = R.uniform(-1.0, 1.0), R.uniform(-2.2, 0)
        if abs(x) < .45: x = math.copysign(R.uniform(.62, 1.0), x)
        a = R.uniform(.02, .06); m.xf = Matrix.Translation((x, y, F+a*.4))@Matrix.Rotation(R.uniform(0, 3), 4, 'Z')@Matrix.Rotation(R.uniform(-.4, .4), 4, 'X'); m.box(-a, a, -a*.7, a*.7, -a*.5, a*.5, 'Stone'); m.xf = Matrix()
    for _ in range(26):                         # roots have come through the roof
        x, y, l = R.uniform(-1.0, 1.0), R.uniform(-2.2, 2.2), R.uniform(.10, .46); m.tube([(x, y, C+.02), (x+R.uniform(-.04, .04), y+R.uniform(-.04, .04), C-l*.5), (x+R.uniform(-.08, .08), y+R.uniform(-.08, .08), C-l)], [.011, .007, .002], 5, 'Bark')
    # ---- the stone chest, open at the head end
    m.box(-CHW-.09, CHW+.09, CH0-.09, Y, F, F+.14, 'Stone')
    for q in ((-CHW, CHW, CH0, CH0+.10), (-CHW, CHW, CH1-.10, CH1), (-CHW, -CHW+.10, CH0+.10, CH1-.10), (CHW-.10, CHW, CH0+.10, CH1-.10)): m.box(*q, F+.12, CHZ, 'Limestone')
    m.box(-CHW+.09, CHW-.09, CH0+.09, CH1-.09, F+.12, .53, 'Stone')
    for sx in (-1, 1): m.box(*sorted((sx*(CHW-.075), sx*(CHW+.03))), CH0-.03, CH0+.07, F+.14, CHZ-.01, 'Stone')
    m.box(-CHW-.03, CHW+.03, CH0-.03, CH0+.05, CHZ-.09, CHZ-.01, 'Stone'); text(m, 'A. MARSH', .105, 0, CH0-.004, .72, .008, 'Iron'); text(m, 'PHYSICIAN', .060, 0, CH0-.004, .60, .006, 'Iron')
    jag = [(CHW+.06, 1.16), (.31, 1.23), (.17, 1.13), (-.02, 1.20), (-.20, 1.10), (-.33, 1.17), (-CHW-.06, 1.07)]
    m.prism([(-CHW-.06, CH0-.07), (CHW+.06, CH0-.07)]+jag, CHZ, CHZ+.10, 'Z', 'Stone')      # the half of the lid that is still on
    m.xf = Matrix.Translation((-CHW-.29, 1.35, F+.02))@Matrix.Rotation(radians(17), 4, 'Y')@Matrix.Translation((0, 0, .54))      # the other half leans beside it
    m.prism([(-.52, -.54), (.40, -.54), (.46, -.2), (.38, .1), (.47, .38), (.36, .56), (-.52, .56)], -.045, .045, 'X', 'Stone'); m.xf = Matrix()
    o = join([obj(m.mesh('Last_Tomb', .012))]+dead); o.name = 'Last_Tomb'; export('Last_Tomb', [o])
    # ---- the gate: two leaves like the other tombs', each with its pivot at its hinge, on the floor
    P = []
    for sx, n_ in ((-1, 'R'), (1, 'L')):
        m = M(); s = lambda a, b: sorted((-sx*a, -sx*b))         # 0 at the hinge, .63 where the leaves meet
        for a in (0, .58): m.box(*s(a, a+.05), -.025, .025, 0, 2.07, 'Iron')
        for z in (.02, .73, 1.97): m.box(*s(0, .63), -.020, .020, z, z+.06, 'Iron')
        for i in range(4): x = .12+i*.13; m.box(*s(x-.013, x+.013), -.015, .015, .02, 2.03, 'Iron')
        m.box(*s(.01, .62), -.010, .010, .06, .73, 'Iron')
        for z in (.30, 1.70): m.lathe([(.022, z), (.022, z+.12)], 8, 'Iron', (0, 0))
        m.box(*s(.55, .62), -.045, .045, .96, .99, 'Iron')      # what the hand pushes against
        P.append(obj(m.mesh('Tomb_Gate_'+n_, .003), loc=(sx*.65, -L-.065, F+.012)))
    m = M(); y = -L-.13; chain(m, .06, y, .82, 1.25); chain(m, -.06, y, .9, 1.25); m.box(-.09, .09, y-.04, y+.03, .7, .88, 'Iron'); m.tube([(-.05, y, .87), (-.05, y, .94), (0, y, .97), (.05, y, .94), (.05, y, .87)], [.012]*5, 6, 'Iron'); P.append(obj(m.mesh('Tomb_Chain')))
    m = M(); R = random.Random(9); a, p = 0, V((.10, -L-.34, F+.014))      # the same chain in a heap on the threshold, its lock open
    for i in range(15):
        a += R.uniform(-1.1, 1.5); d = V((cos(a), sin(a), 0)); m.xf = Matrix.Translation(p+V((0, 0, .012*(i % 3))))@Matrix.Rotation(a, 4, 'Z')@Matrix.Rotation(R.uniform(-.2, .2), 4, 'Y')@Matrix.Rotation(pi/2*(i % 2), 4, 'X'); m.box(-.052, .052, -.022, .022, -.007, .007, 'Iron'); p += d*.055
    m.xf = Matrix.Translation((-.16, -L-.38, F+.035))@Matrix.Rotation(.6, 4, 'Z')@Matrix.Rotation(pi/2, 4, 'X'); m.box(-.09, .09, -.09, .09, -.035, .035, 'Iron'); m.tube([(-.05, .08, 0), (-.05, .20, 0), (0, .23, 0), (.05, .20, 0), (.05, .155, 0)], [.012]*5, 6, 'Iron'); m.xf = Matrix()
    P.append(obj(m.mesh('Tomb_Chain_Fallen'))); export('Last_Tomb_Gate', P)

def shroud_paint(lo, hi, MU, MX, MZ):           # Shroud: the same cloth as every other sheet here, and what has come through it in a hundred and fifty years. Across: once round him, his face in the middle. Up: from lo to hi, in metres from his hips
    import numpy as np
    W, H = 1024, 2048; a, u = np.meshgrid((np.arange(W)+.5)/W*2*pi-pi, lo+(np.arange(H)+.5)/H*(hi-lo)); x = .097*np.sin(a); front = np.clip(np.cos(a)*3, 0, 1); ss = lambda p, q, v: (lambda t: t*t*(3-2*t))(np.clip((v-p)/(q-p), 0, 1))
    def tiled(kind):
        im = bpy.data.images.load(f'{TEX}/Cloth_{kind}.png', check_existing=True); w, h = im.size; q = np.empty(w*h*4, np.float32); im.pixels.foreach_get(q); q = q.reshape(h, w, 4)[..., :3]
        return q[((u/1.2 % 1)*h).astype(int) % h, ((a*.19/1.2 % 1)*w).astype(int) % w]
    c = tiled('BaseColor'); n1, n2, n3 = st_fbm(a*2.2, u*7, 401), st_fbm(a*6, u*18, 402), st_fbm(a*14, u*5, 403)
    def lay(c, col, k): k = np.clip(k, 0, 1)[..., None]; return c*(1-k)+c*np.array(col)*k*.35+np.array(col)*k*.65*.5
    c = c*np.array((.93, .89, .81)); c = lay(c, (.42, .31, .19), ss(.50, .78, n1)*.45); c = lay(c, (.20, .14, .09), ss(.55, .80, n2)*.45)                   # damp, and old damp
    c = lay(c, (.16, .10, .06), (1-ss(-.35, .25, u+.25*(n1-.5)))*.75)                                                                # he has lain in it
    c = lay(c, (.20, .09, .05), ss(.45, .75, n1)*np.exp(-((u-.40)/.16)**2-(x/.075)**2)*front*1.2)                                        # something has soaked through his chest
    for q in (-1, 1):
        dx, du = x-q*.034, u-.832; r = np.sqrt((dx/.0215)**2+(du/.0185)**2)+.5*(n2-.5); c = lay(c, (.06, .035, .025), (1-ss(.55, 1.25, r))*front*1.25); c = lay(c, (.17, .09, .055), (1-ss(.9, 2.3, r))*front*.8)      # his eyes
        for o, w, long in ((-.006, .0032, .15), (.003, .0044, .26), (.010, .0026, .10)): d = np.abs(dx-o-.007*(n1-.5)*4*(-du)); c = lay(c, (.10, .05, .03), np.exp(-(d/w)**2)*ss(0, .02, -du)*(1-ss(long*.5, long, -du))*front*(.55+.6*n3))      # and what ran out of them
    e = np.sqrt((x/MX)**2+((u-MU)/MZ)**2)+.45*(n2-.5); c = lay(c, (.05, .022, .018), (1-ss(.85, 1.35, e))*front*1.3); c = lay(c, (.17, .06, .04), (1-ss(1.0, 2.3, e))*front*.95)      # the mouth, and round it
    for o, w, long in ((-.017, .004, .22), (-.004, .006, .34), (.008, .0035, .17), (.019, .0045, .27)): d = np.abs(x-o-.02*(n1-.5)); f = MU-MZ*.5-u; c = lay(c, (.13, .045, .03), np.exp(-(d/w)**2)*ss(0, .02, f)*(1-ss(long*.5, long, f))*front*(.6+.6*n3))
    for kind, pic in (('BaseColor', c), ('Normal', tiled('Normal'))):
        im = bpy.data.images.new('Shroud_'+kind, W, H); im.pixels.foreach_set(np.dstack([np.clip(pic, 0, 1), np.ones((H, W))]).astype(np.float32).ravel()); im.filepath_raw = f'{OUT}/Shroud_{kind}.png'; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); print('tex Shroud', kind)
def marsh():                                    # a dead man under a sheet, from the hips. Pivot at the hips, upright, faces -Y. Mouth: the sheet is sucked into it. Marsh_Legs shares the tomb's pivot
    import numpy as np
    prof = ((-.62, .33, .20, 0), (-.40, .30, .19, 0), (-.18, .25, .165, 0), (0, .220, .150, 0), (.15, .200, .135, 0), (.30, .215, .140, 0), (.42, .240, .135, 0), (.50, .252, .115, .005), (.550, .244, .104, .004), (.585, .200, .098, 0), (.615, .138, .092, -.004), (.645, .100, .090, -.010), (.672, .090, .098, -.016), (.70, .094, .112, -.020), (.76, .099, .122, -.022), (.82, .100, .122, -.018), (.87, .092, .110, -.012), (.905, .070, .083, -.008), (.928, .038, .046, -.008), (.938, .002, .002, -.008))
    MU, MX, MZ = .730, .030, .043; U = np.array([p[0] for p in prof]); g = lambda q, c, w: math.exp(-((q-c)/w)**2); us = list(np.linspace(-.62, -.14, 16))+list(np.linspace(-.12, .60, 34))+list(np.linspace(.61, .938, 66)); N = 132; ss_ = lambda a, b, x: (lambda t: t*t*(3-2*t))(min(1, max(0, (x-a)/(b-a))))
    def seg(x, u, a, b): p, q = V((x, u)), V(b)-V(a); t = min(1, max(0, (p-V(a)).dot(q)/q.length_squared)); return (p-V(a)-q*t).length
    def point(u, a, mouth):
        w, d, cy = (float(np.interp(u, U, [p[i] for p in prof])) for i in (1, 2, 3)); c, s = cos(a), sin(a)           # a: 0 in front, positive towards +X
        x, y = w*s, cy-d*c*(1.10 if c < 0 and u < .6 else 1); n = noise.noise(V((s*2.2, c*2.2, u*2.6)))
        f = (.026*(1-ss_(-.5, .05, u))+.030*(1-ss_(.35, .66, u))+.006*(1-ss_(.6, .72, u)))*(.6*sin(a*11+5*n+u*3)+.5*sin(a*17-4*n)+n)                # folds hang from the shoulders
        x += s*f*.6; y -= c*f*.6; z = u; k = max(0, c)
        if k > 0:
            for q in (-1, 1): y -= .034*math.exp(-(seg(x, u, (q*.215, .20), (-q*.05, .33))/.036)**2)*k                     # his arms are crossed
            y -= .026*g(x, 0, .011+.12*max(0, .80-u))*g(u, .790, .024)+.012*g(x, 0, .010)*g(u, .822, .02)+.017*g(abs(x), .032, .022)*g(u, .862, .010)+.012*g(abs(x), .052, .015)*g(u, .790, .016)+.012*g(x, 0, .020)*g(u, .682, .012)
            y += .044*g(abs(x), .034, .0180)*g(u, .832, .0165)+.014*g(abs(x), .056, .014)*g(u, .745, .026)                  # eyes, and hollow cheeks
            e = math.hypot(x/MX, (u-MU)/MZ)
            if mouth:
                y += .075*math.exp(-e**4)-.007*g(e, 1.25, .22); z -= .034*g(x, 0, .06)*(1-ss_(.690, .740, u))*ss_(.60, .68, u)       # sucked in, tight round the edge, the jaw right down
                t = math.atan2(u-MU, x); y -= .0045*sin(t*13+1)*g(e, 1.9, .6)                                                 # and creases that run to it
            else: z = MU+(u-MU)*(.06+.94*ss_(.75, 1.9, e)) if e < 1.9 else z; y += .010*g(e, 0, .8)                          # shut, it is only a dark line
        return (x, y, z)
    shroud_paint(us[0], us[-1], MU, MX, MZ); grid_ = [(u, 2*pi*j/N-pi) for u in us for j in range(N+1)]; vs = [point(u, a, 0) for u, a in grid_]; n = N+1
    fs = [[i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j] for i in range(len(us)-1) for j in range(N)]
    me = sheet('Marsh', vs, fs, [(a/(2*pi)+.5, (u-us[0])/(us[-1]-us[0])) for u, a in grid_], 'Shroud'); o = obj(me)
    for p in me.polygons: p.use_smooth = True
    o.shape_key_add(name='Basis', from_mix=False); k = o.shape_key_add(name='Mouth', from_mix=False)
    for v, (u, a) in zip(k.data, grid_): v.co = point(u, a, 1)
    o.location = HIP; m = M(); R = random.Random(7); rs = []           # the rest of him, still under the sheet
    for y, w, h in ((.27, .06, .10), (.32, .13, .24), (.40, .13, .22), (.55, .13, .15), (.75, .17, .19), (.95, .20, .20), (1.15, .23, .23), (1.30, .24, .24), (1.40, .22, .16), (1.48, .14, .06)):
        rs.append([(w*cos(2*pi*i/24)*(1+R.uniform(-.03, .03)), y, .54+h*(.5+.5*sin(2*pi*i/24))+R.uniform(-.004, .004)) for i in range(24)])
    m.rings(rs, 'Cloth'); l = obj(m.mesh('Marsh_Legs')); wrap(l, ('Cloth',), 0, .66, .19, 'Y')
    export('Marsh', [o, l])

def broken_mirror():                            # a hand mirror. Pivot at the very top of the frame; the handle hangs down, the glass faces -Y
    R = random.Random(13); RX, RZ, CZ = .062, .080, -.090; m = M(); oval = lambda k, n=40: [(RX*k*cos(2*pi*i/n), CZ+RZ*k*sin(2*pi*i/n)) for i in range(n)]
    m.prism(oval(1.03), .0005, .0060, 'Y', 'Silver'); m.prism(oval(.80), .0060, .0085, 'Y', 'Silver'); m.prism(oval(.985), -.0005, .0006, 'Y', 'Rubber')       # its back, and the dark behind the glass
    n, k = 40, 8; ringed = []
    for i in range(n): a = 2*pi*i/n; ringed += [((RX+.0045+.0052*cos(b)*(1+.10*sin(a*12)))*cos(a), .0010+.0062*sin(b), CZ+(RZ+.0045+.0052*cos(b)*(1+.10*sin(a*12)))*sin(a)) for b in [2*pi*j/k for j in range(k)]]
    m.add(ringed, [[i*k+j, i*k+(j+1) % k, ((i+1) % n)*k+(j+1) % k, ((i+1) % n)*k+j] for i in range(n) for j in range(k)], 'Silver')
    m.rings([[(r*1.15*cos(2*pi*i/12), .001+r*.62*sin(2*pi*i/12), z) for i in range(12)] for r, z in ((.018, -.166), (.013, -.178), (.0075, -.190), (.0105, -.198), (.0080, -.206), (.0095, -.235), (.0110, -.262), (.0085, -.284), (.0125, -.292), (.0115, -.303), (.004, -.310))], 'Silver')
    for sx in (-1, 1): m.tube([(sx*.008, .001, -.188), (sx*.026, .001, -.184), (sx*.034, .001, -.170), (sx*.026, .001, -.162)], [.0045, .0040, .0036, .0045], 7, 'Silver')
    hit_ = V((.018, CZ+.020)); seeds = [hit_+V((cos(a), sin(a)))*r for a, r in [(R.uniform(-.2, .2)+2*pi*i/6, R.uniform(.012, .022)) for i in range(6)]]+[hit_+V((cos(a), sin(a)))*r for a, r in [(R.uniform(-.2, .2)+2*pi*i/9+.3, R.uniform(.045, .070)) for i in range(9)]]
    for i, s in enumerate(seeds):
        P = [V(p) for p in oval(.965)]
        for t in seeds:                         # what is nearer to this place than to any other
            if t is s: continue
            mid, d = (s+t)/2, (t-s).normalized(); inside = lambda p: (p-mid).dot(d) < -.00045; Q = []
            for a, b in zip(P, P[1:]+P[:1]):
                if inside(a): Q.append(a)
                if inside(a) != inside(b): u = ((mid-a).dot(d)-.00045)/(b-a).dot(d); Q.append(a.lerp(b, u))
            P = Q
            if not P: break
        if i in (1, 9) or len(P) < 3: continue  # two pieces are gone
        c = sum(P, V((0, 0)))/len(P); ax, az = R.uniform(-.045, .045), R.uniform(-.045, .045); y = lambda p: (p.x-c.x)*ax+(p.y-c.y)*az
        m.add([(p.x, -.0026+y(p), p.y) for p in P]+[(p.x, .0002, p.y) for p in P], [list(range(len(P))), [len(P)+q for q in reversed(range(len(P)))]]+[[q, (q+1) % len(P), (q+1) % len(P)+len(P), q+len(P)] for q in range(len(P))], 'MirrorOld')
    a = obj(m.mesh('Broken_Mirror'))
    for p in a.data.polygons: p.use_smooth = a.data.materials[p.material_index].name == 'Silver'
    a.data.set_sharp_from_angle(angle=radians(40)); pts = [(0, CZ)]+oval(.955, 40)
    mist = obj(sheet('Mirror_Mist', [(x, -.0052, z) for x, z in pts], [[0, 1+i, 1+(i+1) % 40] for i in range(40)], [(.5+x/.14, .5+(z-CZ)/.18) for x, z in pts], 'MirrorMist')); export('Broken_Mirror', [a, mist])
