# The things of Scene 3: five chalices for the altar in the church, and Lenora's necklace as it hangs from a hand and as it lies in a chalice.
# Loaded by make_models.py, not run by itself. Real metres.
CUP_R, CUP_H = .083, .285                       # the rim, the same on all five, so that the necklace fits whichever the player takes
def chalices():                                 # one set, made by five hands: only foot, stem and knop differ. Each pivots under its foot, and they stand in a row, .42 apart
    N = 24; R = random.Random(1874); P = []
    bowl = [(.016, .150), (.034, .158), (.058, .176), (.073, .205), (.079, .240), (CUP_R, CUP_H-.004), (CUP_R+.0015, CUP_H), (CUP_R-.0035, CUP_H), (.0745, .240), (.068, .207), (.053, .182), (.030, .166), (.001, .162)]
    feet = ([(.001, 0), (.064, 0), (.066, .006), (.060, .012), (.040, .022), (.020, .040)],
            [(.001, 0), (.068, 0), (.068, .010), (.055, .012), (.053, .022), (.034, .026), (.018, .044)],
            [(.001, 0), (.062, 0), (.065, .005), (.058, .016), (.030, .034), (.021, .048)],
            [(.001, 0), (.066, 0), (.066, .008), (.062, .010), (.062, .016), (.028, .026), (.016, .046)],
            [(.001, 0), (.060, 0), (.064, .008), (.050, .020), (.046, .022), (.024, .038), (.017, .050)])
    knops = ([(.012, .070), (.026, .080), (.030, .090), (.026, .100), (.012, .110)],                    # a ball
             [(.011, .066), (.022, .072), (.022, .078), (.012, .084), (.012, .096), (.022, .102), (.022, .108), (.011, .114)],       # two rings
             [(.013, .064), (.031, .088), (.031, .092), (.013, .116)],                                  # a sharp disc
             [(.010, .060), (.020, .074), (.017, .088), (.024, .104), (.012, .118)],                    # a pear
             [(.012, .072), (.024, .078), (.027, .092), (.024, .106), (.012, .112)])
    for i in range(5):
        m = M(); dent = R.uniform(0, 6.28); prof = feet[i]+[(.013, .056)]+knops[i]+[(.011, .128), (.013, .142)]+bowl
        def ring(r, z):                         # beaten by hand: never quite round
            return [(r*(1+.016*cos(2*a-dent)+.010*sin(5*a+dent))*cos(a), r*(1+.016*cos(2*a-dent)+.010*sin(5*a+dent))*sin(a), z) for a in [2*pi*k/N for k in range(N)]]
        m.rings([ring(r, z) for r, z in prof], 'Gold')
        for z, r in (((.232, .0785),), ((.222, .077), (.250, .0805)), ((.240, .0792),), ((.214, .0752), (.224, .0772)), ((.246, .080),))[i]:      # raised bands round the bowl
            q = [ring(r+u, z+h) for u, h in ((-.003, -.004), (.0022, -.002), (.0022, .002), (-.003, .004))]       # an open hoop: rings() would close it with a lid
            m.add([p for c in q for p in c], [[j*N+k, j*N+(k+1) % N, ((j+1) % 4)*N+(k+1) % N, ((j+1) % 4)*N+k] for j in range(4) for k in range(N)], 'Iron')
        if i in (0, 3):                         # studs on the foot
            for k in range(6): a = 2*pi*k/6+.3; m.lathe([(.0055, .009), (.0045, .0165), (.0008, .0195)], 7, 'Iron', (.050*cos(a), .050*sin(a)))
        m.rings([[(r*cos(2*pi*k/N)+.002, r*sin(2*pi*k/N), z) for k in range(N)] for r, z in ((.046, .1735), (.040, .1765), (.001, .1768))], 'PetalDead')      # what was drunk from it last has dried in the bottom
        O = obj(m.mesh(f'Chalice_{i+1}'), loc=(-.84+.42*i, 0, 0))
        for p in O.data.polygons: p.use_smooth = O.data.materials[p.material_index].name == 'Gold'
        O.data.set_sharp_from_angle(angle=radians(38)); P.append(O)
    export('Chalices', P)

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
    m = M(); C = []                             # Necklace_In_Chalice: shares the chalice's pivot. Heaped in the bowl, with the drop hanging out over the rim at the front (-Y)
    pts = []
    for i in range(70):                         # the heap
        t = i/69; a = -2.4+t*15.5; r = .050-.022*t+.006*sin(5*a); pts.append((r*cos(a), r*sin(a), .1845+.030*t+.004*sin(3*a)))
    q = CUP_R; front = lambda da, r, z: (r*sin(da), -r*cos(da), z)
    pts += [front(.30, .045, .240), front(.24, .068, .278), front(.20, q-.001, CUP_H+.0085), front(.17, q+.0085, CUP_H-.004), front(.12, .0885, .262), front(.05, .0865, .240), front(0, .0855, .228),
            front(-.05, .0865, .240), front(-.12, .0885, .262), front(-.17, q+.0085, CUP_H-.004), front(-.20, q-.001, CUP_H+.0085), front(-.24, .068, .276), front(-.32, .048, .236), front(-.7, .046, .212)]
    P = [V(p) for p in pts]
    for i in range(len(P)-1): C += [P[i].lerp(P[i+1], k/3) for k in range(3)]
    for _ in range(2): C = [C[0]]+[(C[i-1]+C[i]*2+C[i+1])/4 for i in range(1, len(C)-1)]+[C[-1]]
    links(m, C, S*.86); drop(m, Matrix.Translation((0, -.0935, .226))@Matrix.Rotation(radians(-14), 4, 'X'), 1.9)
    a = obj(m.mesh('Necklace_In_Chalice')); soft(a); export('Lenora_Necklace_In_Chalice', [a])
