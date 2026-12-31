# The things of Scene 3: five vessels for the altar in the church, and Lenora's necklace as it hangs from a hand and as it lies in a vessel.
# Loaded by make_models.py, not run by itself. Real metres.
BOWL_R, BOWL_H = .1425, .140                    # the rim, the same on all five, so that what is laid in one fits whichever the player takes
BOWL_OUT = [(.056, .030), (.088, .0375), (.112, .055), (.1275, .080), (.1360, .108), (.1400, .131), (BOWL_R, BOWL_H-.004), (BOWL_R-.0005, BOWL_H)]
BOWL_IN = [(.1365, BOWL_H), (.1335, .134), (.1290, .108), (.1190, .080), (.1040, .058), (.0800, .0425), (.0450, .0365), (.001, .0350)]
def between(P, x, i=0):                         # P: (radius, height) pairs. The height at a radius, or with i=1 the radius at a height
    P = sorted(P, key=lambda p: p[i]); x = min(max(x, P[0][i]), P[-1][i])
    for a, b in zip(P, P[1:]):
        if x <= b[i]: return a[1-i]+(b[1-i]-a[1-i])*(x-a[i])/max(b[i]-a[i], 1e-9)
def vessels():                                  # wide, low bowls. One set, made by five hands: rim, bands and foot differ. Each pivots under its foot, and they stand in a row, .42 apart
    N = 48; R = random.Random(1874); P = []
    feet = ([(.001, 0), (.078, 0), (.080, .006), (.074, .011), (.058, .018), (.050, .024)],            # flared, with studs
            [(.001, 0), (.082, 0), (.082, .008), (.070, .009), (.070, .017), (.056, .018), (.052, .025)],               # two steps
            [(.001, 0), (.084, 0), (.084, .005), (.066, .012), (.052, .023)],                          # scalloped
            [(.001, 0), (.073, 0), (.080, .006), (.080, .012), (.072, .018), (.054, .020), (.050, .025)],               # a thick roll
            [(.001, 0), (.076, 0), (.078, .010), (.060, .014), (.060, .020), (.050, .024)])            # a collar
    for i in range(5):
        m = M(); dent = R.uniform(0, 6.28); ang = [2*pi*k/N for k in range(N)]
        def off(a): return 1+.010*cos(2*a-dent)+.006*sin(5*a+dent)       # beaten by hand: never quite round
        def ring(r, z, foot=False):
            q = []
            for k, a in enumerate(ang):
                r_, z_ = r*off(a), z
                if foot and i == 2 and r > .06: r_ *= 1-.05*abs(sin(4*a))**6
                if z > BOWL_H-.007 and i == 3 and k % 6 == 0: z_ -= .0035                              # nicks in the rim
                if z > BOWL_H-.007 and i == 4: z_ -= .0016*(1-cos(3*a+dent))                           # a rim that has been dropped
                q.append((r_*cos(a), r_*sin(a), z_))
            return q
        m.rings([ring(r, z, True) for r, z in feet[i]]+[ring(r, z) for r, z in BOWL_OUT+BOWL_IN], 'Gold')
        for z, w in (((.124, .0065),), ((.070, .0035), (.082, .0035)), ((.096, .0045),), ((.062, .0035), (.118, .0045)), ((.090, .0080),))[i]:       # bands of iron round the outside
            q = [ring(between(BOWL_OUT, z+h, 1)+u, z+h) for u, h in ((-.003, -w), (.0024, -w*.6), (.0024, w*.6), (-.003, w))]     # an open hoop: rings() would close it with a lid
            m.add([p for c in q for p in c], [[j*N+k, j*N+(k+1) % N, ((j+1) % 4)*N+(k+1) % N, ((j+1) % 4)*N+k] for j in range(4) for k in range(N)], 'Iron')
        if i == 0:
            for k in range(8): a = 2*pi*k/8+.3; m.lathe([(.0065, .012), (.0055, .0205), (.0008, .0235)], 7, 'Iron', (.066*cos(a), .066*sin(a)))
        if i == 1:                              # a row of beads under the rim
            for k in range(36): a = 2*pi*k/36; r = between(BOWL_OUT, .122, 1)*off(a); m.lathe([(.0008, .1175), (.0036, .1195), (.0042, .1220), (.0036, .1245), (.0008, .1265)], 6, 'Gold', (r*cos(a), r*sin(a)))
        if i == 2:                              # two wires twisted round each other under the rim
            for side in (0, pi):
                n, k = 144, 5; vs = []
                for j in range(n):
                    a = 2*pi*j/n; t = side+18*a; r = between(BOWL_OUT, .126, 1)*off(a)+.0012+.0018*cos(t); z = .126+.0018*sin(t); vs += [((r+.0020*cos(e))*cos(a), (r+.0020*cos(e))*sin(a), z+.0020*sin(e)) for e in [2*pi*g/k for g in range(k)]]
                m.add(vs, [[j*k+e, j*k+(e+1) % k, ((j+1) % n)*k+(e+1) % k, ((j+1) % n)*k+e] for j in range(n) for e in range(k)], 'Iron')
        if i == 4:                              # rivets through the broad band
            for k in range(10): a = 2*pi*k/10+.2; r = (between(BOWL_OUT, .090, 1)+.0022)*off(a); m.lathe([(.0008, .0855), (.0040, .0875), (.0048, .0900), (.0040, .0925), (.0008, .0945)], 6, 'Iron', (r*cos(a), r*sin(a)))
        # what was in it last has dried in the bottom, with an uneven edge
        w1, w2 = R.uniform(0, 6.28), R.uniform(0, 6.28); edge = [.069+.006*sin(3*a+w1)+.004*sin(7*a+w2) for a in ang]      # stays on the flat of the bottom: further up its texture would turn
        rim_ = lambda lift: [(e*off(a)*cos(a), e*off(a)*sin(a), between(BOWL_IN, e)+lift) for a, e in zip(ang, edge)]
        m.rings([ring(.001, .0362), ring(.0450, .0377), rim_(.0005), rim_(-.0015), ring(.0450, .0345), ring(.001, .0335)], 'PetalDead')
        O = obj(m.mesh(f'Vessel_{i+1}'), loc=(-.84+.42*i, 0, 0))
        for p in O.data.polygons: p.use_smooth = O.data.materials[p.material_index].name == 'Gold'
        O.data.set_sharp_from_angle(angle=radians(38)); P.append(O)
    export('Vessels', P)

def links(m, C, size, closed=False):            # a chain along a path, the links lying flat and standing up in turn. The same shape as in lenora()
    L_ = [0]
    for a, b in zip(C, C[1:]+(C[:1] if closed else [])): L_.append(L_[-1]+(b-a).length)
    def at(s):
        s = s % L_[-1] if closed else min(max(s, 0), L_[-1]-1e-6); i = next(j for j in range(len(L_)-1) if L_[j+1] >= s); return C[i].lerp(C[(i+1) % len(C)], (s-L_[i])/max(L_[i+1]-L_[i], 1e-9))
    k = 2*round(L_[-1]/(.0500*size))
    for i in range(k):
        s = L_[-1]*(i+(0 if closed else .5))/k; c, d = at(s), (at(s+.004)-at(s-.004)).normalized(); u = d.cross(V((.13, .07, 1))).normalized(); up = u.cross(d); tilt = .25 if i % 2 else 1.75; w = (u*cos(tilt)+up*sin(tilt)).normalized(); N_ = d.cross(w); vs = []
        for j in range(10): q = 2*pi*j/10; p = c+(d*(.0185*cos(q))+w*(.0110*sin(q)))*size; o_ = (p-c).normalized(); vs += [p+(o_*cos(e)+N_*sin(e))*.0046*size for e in [2*pi*n/6 for n in range(6)]]
        m.add(vs, [[j*6+e, j*6+(e+1) % 6, ((j+1) % 10)*6+(e+1) % 6, ((j+1) % 10)*6+e] for j in range(10) for e in range(6)], 'Gold')
def drop(m, xf, size):                          # the drop of dark red glass in its gold claw, hanging down from the pivot
    o = m.xf; m.xf = xf@Matrix.Rotation(pi, 4, 'X')@Matrix.Scale(size, 4)
    m.lathe([(.0008, .0), (.0060, .0040), (.0092, .0100), (.0086, .0160), (.0050, .0215), (.0008, .0250)], 11, 'CarPaintCleanRed'); m.lathe([(.0070, .0040), (.0080, .0052), (.0070, .0064)], 12, 'Gold'); m.tube([(0, 0, -.004), (0, 0, .002)], [.0018, .0042], 7, 'Gold')
    for q in (-1, 1): m.tube([(q*.0088, 0, .013), (q*.0072, 0, .005), (q*.002, 0, 0)], [.0010, .0013, .0012], 5, 'Gold')
    m.xf = o
def necklace_offered():
    S = .62; soft = lambda O: [setattr(p, 'use_smooth', O.data.materials[p.material_index].name == 'Gold') for p in O.data.polygons]
    m = M(); n = 90; C = []                     # Necklace_Hanging: pivot between the fingers that hold it
    for i in range(n): t = 2*pi*i/n; k = (1-cos(t))/2; C.append(V((.034*sin(t)*(1-.35*k)+.004*sin(3*t), .003*sin(2*t), -.235*k**.8)))
    links(m, C, S, True); drop(m, Matrix.Translation((0, 0, -.243)), 2.1); a = obj(m.mesh('Necklace_Hanging')); soft(a); export('Lenora_Necklace_Hanging', [a])
    m = M(); C = []                             # Necklace_In_Vessel: shares the vessel's pivot. Heaped in the bowl, with the drop hanging out over the rim at the front (-Y)
    pts = []
    for i in range(80):                         # the heap
        t = i/79; a = -2.4+t*15.5; r = .064-.034*t+.008*sin(5*a); pts.append((r*cos(a), r*sin(a), between(BOWL_IN, r)+.0095+.020*t+.003*sin(3*a)))
    q = BOWL_R; front = lambda da, r, z: (r*sin(da), -r*cos(da), z)
    up = [(.30, .070, .056), (.24, .098, .066), (.20, .1140, .088), (.17, .1235, .112), (.15, .1300, .134), (.14, q-.003, BOWL_H+.0085), (.125, q+.0095, BOWL_H-.004), (.09, q+.0100, .117), (.045, q+.0080, .099)]
    pts += [front(*p) for p in up]+[front(0, q+.0070, .090)]+[front(-d, r, z) for d, r, z in up[::-1]]+[front(-.8, .050, .062)]
    P = [V(p) for p in pts]
    for i in range(len(P)-1): C += [P[i].lerp(P[i+1], k/3) for k in range(3)]
    for _ in range(2): C = [C[0]]+[(C[i-1]+C[i]*2+C[i+1])/4 for i in range(1, len(C)-1)]+[C[-1]]
    links(m, C, S*.86); drop(m, Matrix.Translation((0, -(q+.0070), .088)), 1.9)
    a = obj(m.mesh('Necklace_In_Vessel')); soft(a); export('Lenora_Necklace_In_Vessel', [a])
