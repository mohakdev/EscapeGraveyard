# The road out, the tree at the end of it, and what the credits show close up. Loaded by make_models.py, which has the helpers.
# The road is laid out straight in (u, s, h): u metres to the right of the centre line, s along it, h up, and only then bent.
# It runs towards Unity +Z, which is Blender -Y, and Unity's right is Blender -X.

from mathutils.bvhtree import BVHTree
ROAD_L, ROAD_TURN = 20., 4.                     # metres and degrees in one piece
if 'Puddle' not in MATS:                        # standing water has no texture: it is only dark and smooth
    MATS['Puddle'] = bpy.data.materials.new('Puddle'); TILE['Puddle'] = 2
N3 = lambda x, y, z=0.: noise.noise(V((x, y, z)))
def raw(name, vs, fs, uvs, mats, slots, smooth_=False):       # a mesh with UVs of its own: uvs has one per corner of each face
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); L_ = me.uv_layers.new(name='UVMap').data; i = 0
    for k in slots: me.materials.append(MATS[k])
    for f, m in zip(me.polygons, mats): f.material_index = m; f.use_smooth = smooth_
    for f in uvs:
        for q in f: L_[i].uv = q; i += 1
    me.update(); return me

def facing(m, P, F, mat, ref):                  # add faces so that each one looks the way ref points: Unity does not draw the backs
    P = [V(p) for p in P]; out = []
    for f in F: n = sum(((P[f[i]]-P[f[0]]).cross(P[f[(i+1) % len(f)]]-P[f[0]]) for i in range(1, len(f)-1)), V((0, 0, 0))); r = ref(sum((P[i] for i in f), V((0, 0, 0)))/len(f)) if callable(ref) else V(ref); out.append(f if n.dot(r) >= 0 else f[::-1])
    m.add(P, out, mat)
def outward(me, skip=()):                       # turn every closed body in the mesh right side out, but for those with a face in skip
    bm = bmesh.new(); bm.from_mesh(me); seen = set(); n = 0; bm.faces.ensure_lookup_table(); skip = {bm.faces[i] for i in skip}
    for f0 in bm.faces:
        if f0 in seen: continue
        part = [f0]; seen.add(f0)
        for f in part:
            for v in f.verts:
                for g in v.link_faces:
                    if g not in seen: seen.add(g); part.append(g)
        c = sum((f.calc_center_median() for f in part), V((0, 0, 0)))/len(part); area = sum(f.calc_area() for f in part); lean = sum((f.normal*f.calc_area() for f in part), V((0, 0, 0))).length
        if lean < .35*area and not skip.intersection(part) and sum(f.normal.dot(f.calc_center_median()-c)*f.calc_area() for f in part) < 0: bmesh.ops.reverse_faces(bm, faces=part); n += len(part)
    bm.to_mesh(me); bm.free(); me.update(); return n

def road_piece(name, turn, q):
    L = ROAD_L; R = random.Random(q); B = lambda u, s, h: (-u, -s, h)                # road to Blender
    hold = lambda s: smooth(0, 2.6, min(s, L-s))                                     # 0 at both ends, so that every piece ends in the same cross-section
    rut = lambda a: math.exp(-((a-.85)/.22)**2)+math.exp(-((a-2.38)/.22)**2)
    top = lambda u, s: -.055*(u/3.2)**2-.014*rut(abs(u))+hold(s)*.020*N3(u*.45, s*.33, q)     # the camber, worn down where the wheels run
    # ------------------------------------------------ asphalt
    m = M(); bites = [(sx, R.uniform(3, L-3), R.uniform(.25, .8), R.uniform(.12, .40)) for sx in (-1, 1) for _ in range(5)]
    def rim(sx, s):
        e = .13*N3(s*.8, sx*3.1, q+.5)+.10*N3(s*2.6, sx*5.7, q+1.5)
        for b, at, w, d in bites: e -= d*math.exp(-((s-at)/w)**2) if b == sx else 0
        return sx*(3.2+hold(s)*e)
    COLS = [0, .35, .62, .85, 1.08, 1.6, 2.12, 2.38, 2.60]; COLS = [-c for c in COLS[:0:-1]]+COLS; ROWS = 54; g = []; k = len(COLS)+4
    for s in [L*j/ROWS for j in range(ROWS+1)]:
        a, b = rim(-1, s), rim(1, s); row = [(a-.045, s, -.17), (a, s, top(3.2, s)-.012)]+[(u, s, top(u, s)) for u in COLS]+[(b, s, top(3.2, s)-.012), (b+.045, s, -.17)]; g += [B(*p) for p in row]
    facing(m, g, [[j*k+i, (j+1)*k+i, (j+1)*k+i+1, j*k+i+1] for j in range(ROWS) for i in range(k-1)], 'Asphalt', (0, 0, 1))
    def lay(pts, mat, lift):                    # something thin lying on the road: a fan round its middle
        c = (sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts)); P = [c]+list(pts); n = len(pts)
        a = sum(pts[i][0]*pts[(i+1) % n][1]-pts[(i+1) % n][0]*pts[i][1] for i in range(n)); f = [[0, i+1, (i+1) % n+1] for i in range(n)]
        m.add([B(u, s, top(u, s)+lift) for u, s in P], f if a > 0 else [t[::-1] for t in f], mat)
    def ribbon(rows, mat, lift):                # (u left, u right, s) all the way along
        for (a, b, s), (c, d, t) in zip(rows, rows[1:]): facing(m, [B(x, y, top(x, y)+lift) for x, y in ((a, s), (b, s), (d, t), (c, t))], [[0, 1, 2, 3]], mat, (0, 0, 1))
    # what lies on the road, by height: tar 2.8 mm, dirt 4, paint 5.5, puddles 7 and 8.5. Any closer and they flicker from a moving car
    def seam(pts, w, mat, lift):                # tar poured along a line
        P = [V(p) for p in pts]; out = []
        for i, p in enumerate(P): t = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); n = V((-t.y, t.x))*w/2*R.uniform(.65, 1.3)*(.35 if i in (0, len(P)-1) else 1); out.append((p-n, p+n))
        for (a, b), (c, d) in zip(out, out[1:]):
            facing(m, [B(x.x, x.y, top(x.x, x.y)+lift) for x in (a, b, d, c)], [[0, 1, 2, 3]], mat, (0, 0, 1))
    def blob(u0, s0, a, b, n, rough, seed):     # a rounded, uneven outline
        out = []
        for i in range(n): t = 2*pi*i/n; c, d = cos(t), sin(t); r = (abs(c)**2.6+abs(d)**2.6)**(-1/2.6)*(1+rough*(N3(c*1.1, d*1.1, seed)+.6*N3(c*2.7, d*2.7, seed+7))); out.append((u0+a*r*c, s0+b*r*d))
        return out
    for i in range(5):                          # the centre line: 2.2 m of paint every 4 m, chipped along its edges
        s0 = .9+4*i; n = 16; rows = []
        for j in range(n+1):
            a, b = [.062+.012*N3(j*.9, 2.7+e, q+i)-(.055 if R.random() < .13 else 0)-(.02 if j in (0, n) else 0) for e in (0, 5)]; rows.append((-a, b, s0+2.2*j/n+(R.uniform(-.03, .03) if 0 < j < n else 0)))
        ribbon(rows, 'LinePaint', .0055)
    for sx in (-1, 1):                          # what is left of the lines at the edges
        s = .8
        while s < L-1.6:
            l = R.uniform(.5, 2.4)
            if R.random() < .6:
                n = max(2, round(l/.18)); rows = [(sx*2.95-.036-.010*N3(j*.8, q, sx), sx*2.95+.036+.010*N3(j*.8, q+4, sx), s+l*j/n) for j in range(n+1)]
                if all(abs(rim(sx, c))-3.03 > 0 for _, _, c in rows): ribbon(rows, 'LinePaint', .0055)
            s += l+R.uniform(.1, 1.6)
    def patch(a, b, s0, l, skew, jog):          # newer asphalt let in, sealed round its edge with tar. jog: how far one half of it steps sideways
        nu, ns = max(3, round((b-a)/.4)), max(3, round(l/.45)); P = [[(a+(b-a)*i/nu+(jog if j > ns*.55 else 0)+R.uniform(-.03, .03), s0+l*j/ns+skew*(a+(b-a)*i/nu)+R.uniform(-.03, .03)) for i in range(nu+1)] for j in range(ns+1)]
        facing(m, [B(u, s, top(u, s)+(.011 if 0 < i < nu and 0 < j < ns else .0042)) for j, r in enumerate(P) for i, (u, s) in enumerate(r)], [[j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i] for j in range(ns) for i in range(nu)], 'DashPlastic', (0, 0, 1))
        for line in (P[0], P[-1], [r[0] for r in P], [r[-1] for r in P]):
            x, y = V(line[0]), V(line[-1]); d = (y-x).normalized(); seam([tuple(x-d*R.uniform(.02, .16))]+line[1:-1]+[tuple(y+d*R.uniform(.02, .16))], .070, 'Rubber', .0125)
    for a in {11: ((-2.45, -1.80, 3.2, 6.4, 0, .16), (.55, 2.10, 13.4, 1.5, .05, 0)), 23: ((-2.75, 2.80, 6.6, .62, .16, 0), (1.35, 1.95, 11.6, 4.4, 0, -.12)), 37: ((-1.60, .35, 4.2, 1.7, -.04, .22), (-2.80, -.45, 14.2, .70, -.10, 0))}[q]: patch(*a)
    for _ in range(4):                          # cracks poured full of tar
        u, s = R.uniform(-2.3, 2.3), R.uniform(1.5, L-6); d = R.uniform(-.8, .8); P = [(u, s)]
        for _ in range(R.randint(8, 15)):
            d += R.uniform(-.7, .7); d *= .8; u += .36*sin(d); s += .36*cos(d)
            if abs(u) > 2.7 or s > L-1: break
            P.append((u, s))
        if len(P) > 3: seam(P, R.uniform(.040, .060), 'Rubber', .0028)
    for u0, s0, a, b in [(R.choice([-2.38, -.85, .85, 2.38])+R.uniform(-.10, .10), R.uniform(2.5, L-2.5), R.uniform(.15, .30), R.uniform(.35, 1.1)) for _ in range(4)]: lay(blob(u0, s0, a, b, 22, .42, s0), 'Puddle', .0070)      # rain left in the ruts
    for _ in range(3):                          # potholes, full of water, in a ring of broken edges
        u0, s0, r = R.choice([-1, 1])*R.uniform(1.4, 2.6), R.uniform(2, L-2), R.uniform(.15, .30); o = blob(u0, s0, r, r*1.35, 16, .5, s0+3); big = [(u0+(u-u0)*R.uniform(1.18, 1.5), s0+(s-s0)*R.uniform(1.15, 1.4)) for u, s in o]; lay(big, 'Dirt', .0040); lay(o, 'Puddle', .0085)
        for _ in range(7): t = R.uniform(0, 6.28); stone = (u0+cos(t)*r*R.uniform(.9, 1.7), s0+sin(t)*r*R.uniform(1.1, 2.1), R.uniform(.010, .026)); m.rings([[B(stone[0]+z_*stone[2]*cos(t+2*pi*i/5), stone[1]+z_*stone[2]*sin(t+2*pi*i/5), top(stone[0], stone[1])+h_*stone[2]) for i in range(5)] for z_, h_ in ((.8, -.3), (1, .2), (.5, .8))], 'Asphalt')
    def lump(u, s, h, r, mat, flat=.8):         # six corners and a point
        t0 = R.uniform(0, 6.28); m.rings([[B(u+q_*r*cos(t0+2*pi*i/6)*R.uniform(.8, 1.2), s+q_*r*sin(t0+2*pi*i/6)*R.uniform(.8, 1.2), h+z*r*flat) for i in range(6)] for q_, z in ((.7, -.4), (1, .15), (.55, .75))], mat)
    for _ in range(30):                         # pieces of the edge, lying where they broke off
        sx = R.choice([-1, 1]); s = R.uniform(.8, L-.8); u = rim(sx, s)+sx*R.uniform(.02, .40); r = R.uniform(.04, .17); t0 = R.uniform(0, 6.28); n = R.randint(4, 6); tx, ty = R.uniform(-.25, .25), R.uniform(-.25, .25)
        P = [(r*cos(t0+2*pi*i/n)*R.uniform(.7, 1.25), r*sin(t0+2*pi*i/n)*R.uniform(.7, 1.25)) for i in range(n)]; m.rings([[B(u+x, s+y, -.125+z+x*tx+y*ty) for x, y in P] for z in (-.02, R.uniform(.025, .050))], 'Asphalt')
    for _ in range(40): sx = R.choice([-1, 1]); s = R.uniform(.5, L-.5); u = rim(sx, s)-sx*R.uniform(-.45, .55)**2*3; lump(u, s, top(u, s)+.004 if abs(u) < abs(rim(sx, s)) else -.120, R.uniform(.010, .030), 'Stone')
    for _ in range(60):                         # leaves, blown against the edges
        sx = R.choice([-1, 1]); s = R.uniform(.4, L-.4); u = sx*(3.15-abs(R.gauss(0, .6))); r = R.uniform(.025, .050); t0 = R.uniform(0, 6.28); c, d = cos(t0), sin(t0); z = top(u, s)+.007
        m.add([B(u+r*(x*c-y*d), s+r*(x*d+y*c), z+h) for x, y, h in ((-1.1, 0, 0), (0, -.55, R.uniform(.002, .02)), (1.2, 0, R.uniform(0, .02)), (0, .55, R.uniform(.002, .02)))], [[0, 1, 2], [0, 2, 3]], R.choice(['Leather', 'StemDead', 'StemDead', 'PetalDead']))
    surf = m
    # ------------------------------------------------ verge: gravel, a ditch, and grass up to a low bank
    P_U = [2.4, 3.25, 3.70, 4.10, 4.50, 4.92, 5.40, 6.00, 6.80, 7.80, 9.00, 10.4, 11.6, 12.8]
    P_H = {1: [-.150, -.125, -.165, -.330, -.450, -.440, -.260, -.020, .190, .370, .480, .560, .610, .630], -1: [-.150, -.120, -.150, -.250, -.330, -.320, -.180, .030, .250, .460, .590, .650, .690, .710]}
    P_A = [0, .010, .02, .04, .05, .05, .06, .09, .13, .16, .18, .18, .12, .10]     # how uneven each strip is
    def along(u, Y): i = next((i for i in range(len(P_U)-2) if u < P_U[i+1]), len(P_U)-2); t = (u-P_U[i])/(P_U[i+1]-P_U[i]); return Y[i]*(1-t)+Y[i+1]*t
    m = M(); nr = 44; OUT_ = [6.15, 6.95, 7.85, 8.9, 10.0, 11.3, 12.8]; pools = {sx: [(R.uniform(5, 8) if i == 0 else R.uniform(12, 15.5), R.uniform(1.0, 2.0), R.uniform(.13, .19)) for i in range(2)] for sx in (-1, 1)}; terrain = []
    for sx in (1, -1):
        P = []; H = P_H[sx]; b1 = lambda s: max(3.27, 3.62+hold(s)*(.62*N3(s*.42, sx*2.2, q)+.40*N3(s*1.5, sx*2.2, q+3))); b2 = lambda s: 5.42+hold(s)*(.55*N3(s*.45, sx*2.2, q+6)+.34*N3(s*1.6, sx*2.2, q+9))
        for j in range(nr+1):
            s0 = L*j/nr; w = hold(s0); a, b = b1(s0), b2(s0); U_ = [2.4, 3.22, a, a+(b-a)*.27, a+(b-a)*.52, a+(b-a)*.77, b]+OUT_; n = len(U_)
            for i, u in enumerate(U_):
                free = 0 < i < n-1; u += w*R.uniform(-.16, .16)*(1 if i > 6 else .25) if free else 0; s = s0+(w*R.uniform(-.13, .13) if free else 0); a_ = along(u, P_A)
                h = along(u, H)+a_*.35*N3(u*.8, 0, sx*4.4)+w*a_*(N3(u*.42, s*.42, q+sx*8)+.55*N3(u*1.3, s*1.3, q+sx*9))
                for sp, lp, dep in pools[sx]: h -= w*dep*math.exp(-((u-4.72)/.42)**2-((s-sp)/lp)**2)
                P.append(B(sx*u, s, h))
        for lo, hi, mat in ((0, 2, 'Gravel'), (2, 6, 'Dirt'), (6, n-1, 'Grass')):
            f = []
            for j in range(nr):
                for i in range(lo, hi): a = j*n+i; b = a+n; f += [[a, b, b+1], [a, b+1, a+1]] if (i+j) % 2 else [[a, b, a+1], [a+1, b, b+1]]
            facing(m, P, f, mat, (0, 0, 1))
    skin = BVHTree.FromPolygons([V(v) for v in m.v], m.f); ground = lambda u, s: (lambda h: h.z if h else 0)(skin.ray_cast(V(B(u, s, 5)), V((0, 0, -1)))[0])
    for sx in (-1, 1):                          # water where the ditch is deepest: the earth cuts its outline
        for sp, lp, dep in pools[sx]: z = min(P_H[sx])-dep*.40; P = [B(sx*(4.72+.85*cos(2*pi*i/16)), sp+lp*1.4*sin(2*pi*i/16), z) for i in range(16)]; facing(m, P, [list(range(16))], 'Puddle', (0, 0, 1))
    for sx in (-1, 1):
        for _ in range(3):                      # bare earth coming through the grass
            u0, s0, r = sx*R.uniform(6.6, 11.2), R.uniform(2.2, L-2.2), R.uniform(.45, 1.05); n = 13; sd = R.uniform(0, 99); P = []; f = []
            for k_, (t, up) in enumerate(((0, .035), (.45, .040), (.78, .018), (1, -.03))):
                for i in range(1 if k_ == 0 else n): c, d = cos(2*pi*i/n), sin(2*pi*i/n); q_ = r*t*(1+.55*N3(c*1.4, d*1.4, sd)); u, s = u0+q_*c, s0+q_*1.25*d; P.append(B(u, s, ground(u, s)+up*(1+.8*N3(u*4, s*4, sd))))
            for i in range(n):
                f.append([0, 1+i, 1+(i+1) % n])
                for k_ in (0, 1): a, b = 1+k_*n+i, 1+k_*n+(i+1) % n; f.append([a, a+n, b+n, b])
            facing(m, P, f, 'Dirt', (0, 0, 1))
            for _ in range(4): t = R.uniform(0, 6.28); u, s = u0+cos(t)*r*R.uniform(.2, 1), s0+sin(t)*r*R.uniform(.2, 1); lump(u, s, ground(u, s)+.01, R.uniform(.03, .10), 'Stone', .7)
        for _ in range(9): u, s = sx*(R.uniform(3.7, 5.6) if R.random() < .7 else R.uniform(6, 12)), R.uniform(.8, L-.8); lump(u, s, ground(u, s)+.01, R.uniform(.03, .13), 'Stone', .75)
        def tuft(u, s, n, H, mat):              # dead grass, standing where the mower never reached
            for _ in range(n):
                t = R.uniform(0, 6.28); c, d = cos(t), sin(t); g_ = .10*R.random(); p = V(B(u+c*g_, s+d*g_, ground(u, s)-.03)); o = V((-c, -d, 0)); h = H*R.uniform(.45, 1.15); lean = R.uniform(.15, 1.0); w = V((o.y, -o.x, 0))*R.uniform(.007, .015)*(1+H)
                a, b = p+o*h*lean*.35+V((0, 0, h*.62)), p+o*h*lean+V((0, 0, h*(1-.35*lean))); Q = [p-w, p+w, a+w*.7, a-w*.7, b]; m.add(Q+Q, [[0, 1, 2, 3], [3, 2, 4], [8, 7, 6, 5], [9, 7, 8]], mat)
        for _ in range(8):
            s0 = R.uniform(.6, L-.6); near = R.random() < .4; u0 = R.uniform(3.7, 4.3) if near else 5.5+abs(R.gauss(0, 1.0)); H = R.uniform(.16, .30) if near else R.uniform(.28, .60); mat = 'StemDead' if R.random() < .8 else 'Leaf'
            for _ in range(R.randint(3, 7)): u, s = u0+R.gauss(0, .20), min(L-.1, max(.1, s0+R.gauss(0, .45))); tuft(sx*max(3.45, u), s, R.randint(8, 13), H*R.uniform(.6, 1.1), mat)
        for _ in range(2):                      # sticks brought down by the wind
            u, s, d = sx*R.uniform(3.5, 5.8), R.uniform(1.5, L-2.5), R.uniform(0, 6.28); r = R.uniform(.012, .024); P = []
            for _ in range(6): P.append(V(B(u, s, max(ground(u, s), top(u, s) if abs(u) < 3.1 else -9)+r*1.1))); d += R.uniform(-.5, .5); l = R.uniform(.12, .26); u += l*sin(d); s += l*cos(d)
            m.tube(P, [r, r*.95, r*.8, r*.7, r*.5, r*.2], 5, 'Bark')
            for k_ in (2, 3): x = V((R.uniform(-1, 1), R.uniform(-1, 1), .5)).normalized()*R.uniform(.12, .28); m.tube([P[k_], P[k_]+x*.5+V((0, 0, .02)), P[k_]+x], [r*.5, r*.35, r*.1], 4, 'Bark')
    out = []; FINE = {'Rubber': .25, 'DashPlastic': .22, 'Gravel': 2, 'Puddle': 1}; r_ = random.Random(q+1)
    for what, mm in (('Road_Surface', surf), ('Ground_Verge', m)):
        me = mm.mesh(what, recalc=False); outward(me); uv = me.uv_layers[0].data; names = [x.name for x in me.materials]; spot = [(r_.uniform(.70, .84), r_.uniform(.27, .33)) for _ in range(12)]; wide = what == 'Ground_Verge'
        for f in me.polygons:
            mat = names[f.material_index]; t = TILE[mat]/FINE.get(mat, 1); k = round(L/t)/(L/t) if t < L else 1; flat = f.normal.z > .55 if mat in ('Asphalt', 'Grass', 'Dirt', 'Gravel') else f.normal.z > .92         # whole repeats in 20 m, so that the ground runs on across every join
            f.use_smooth = mat == 'Asphalt' and f.normal.z > .985 and f.area > .04
            for li, vi in zip(f.loop_indices, f.vertices):
                p = me.vertices[vi].co
                if mat == 'LinePaint': a, b = spot[int(-p.y//4) % 12]; uv[li].uv = (a+p.x*.30, b+(-p.y % 4)/3.6)        # a part of the picture that is mostly paint
                elif flat: uv[li].uv = (p.x/t, p.y/t*k)
                else: uv[li].uv *= FINE.get(mat, 1)
        c = radians(turn)/L
        for v in me.vertices:                   # and now bend it
            u, s = -v.co.x, -v.co.y; x, z, a = (u, s, 0) if not c else ((1-cos(c*s))/c, sin(c*s)/c, c*s)
            if c: x, z = x+u*cos(a), z-u*sin(a)
            v.co = V((-x, -z, v.co.z))
        me.update(); out.append(obj(me, what))
    old = [o.data for o in out]; export(name, out); [bpy.data.meshes.remove(x) for x in old]                   # or the next piece's would be called Road_Surface.001

def road_post():                                # concrete, painted white once, with a reflector for the headlights to find. Pivot on the ground
    R = random.Random(5); X = Matrix.Rotation(radians(6.5), 4, 'Y')@Matrix.Rotation(radians(-4), 4, 'X'); m = M(); m.xf = X
    def ring(z, w, c, chip=0):                  # a square with its corners cut; chip: how much of one corner is missing
        p = [(w, -w+c), (w, w-c), (w-c, w), (-w+c, w), (-w, w-c), (-w, -w+c), (-w+c, -w), (w-c, -w)]; return [(x-(chip if x > 0 and y > 0 else 0), y-(chip*.8 if x > 0 and y > 0 else 0), z+R.uniform(-.004, .004)*(z > .1)) for x, y in p]
    m.rings([ring(-.35, .066, .016), ring(.03, .066, .016), ring(.36, .064, .016, .003), ring(.62, .062, .016), ring(.70, .0615, .016)], 'LinePaint'); m.rings([ring(.70, .0615, .016), ring(.86, .0605, .016)], 'Rubber')
    m.rings([ring(.86, .0605, .016), ring(.93, .060, .016, .012), ring(.968, .059, .016, .034), ring(1.0, .036, .010, .020)], 'LinePaint')
    m.tube([(.034, .040, .90), (.040, .044, .962), (.046, .050, .985), (.050, .046, 1.012)], [.0045, .0045, .004, .0036], 5, 'Iron')             # the rod inside shows where the corner went
    def disc(n, r, y): return [(r*cos(2*pi*i/n), y, .78+r*sin(2*pi*i/n)) for i in range(n)]
    m.rings([disc(12, .043, .058), disc(12, .043, .068), disc(12, .036, .071), disc(12, .035, .064)], 'Iron')
    for a in (.6, 2.7, 4.9): m.lathe([(.0045, .855), (.0045, .860), (.002, .862)], 6, 'Iron', (.0615*cos(a), .0615*sin(a)))
    m.xf = Matrix()
    m.rings([[(q*cos(2*pi*i/9)*R.uniform(.8, 1.25)+.01, q*sin(2*pi*i/9)*R.uniform(.8, 1.25), z) for i in range(9)] for q, z in ((.34, -.09), (.25, -.012), (.16, .022), (.08, .046))], 'Dirt')
    for i in range(44):
        t = R.uniform(0, 6.28); o = V((cos(t), sin(t), 0)); p = o*R.uniform(.07, .20)+V((0, 0, -.03)); h = R.uniform(.12, .36); l = R.uniform(.15, 1.0); w = V((o.y, -o.x, 0))*R.uniform(.008, .015); a, b = p+o*h*l*.35+V((0, 0, h*.62)), p+o*h*l+V((0, 0, h*(1-.35*l))); Q = [p-w, p+w, a+w*.7, a-w*.7, b]; m.add(Q+Q, [[0, 1, 2, 3], [3, 2, 4], [8, 7, 6, 5], [9, 7, 8]], 'StemDead' if i % 4 else 'Leaf')
    body = obj(m.mesh('Road_Post', recalc=False)); me = body.data; outward(me); uv = me.uv_layers[0].data; k = me.materials.find('LinePaint')
    for f in me.polygons:                       # a part of the picture that is mostly paint, and bare concrete where the mud splashes
        if f.material_index == k:
            for li, vi in zip(f.loop_indices, f.vertices): p = X.inverted()@me.vertices[vi].co; uv[li].uv = (.77+(p.x if abs(f.normal.y) > .5 else p.y)*.75, .30+p.z*.60 if p.z > .1 else .16+p.z*.9)
    m = M(); m.xf = X; m.rings([disc(12, .0355, .064), disc(12, .0330, .0745), disc(12, .0200, .0790), disc(12, .0060, .0800)], 'Eyes'); export('Road_Post', [body, obj(m.mesh('Road_Post_Reflector'))])

def tree_struck():                              # what the car hits. Pivot on the ground in the middle of the trunk. The side that is hit is Blender +Y, Unity -Z: nothing of the tree sticks out there below 2.2 m
    R = random.Random(1874); vs, fs, uvs, mt, up = [], [], [], [], V((0, 0, 1)); out_ = lambda a: V((cos(a), sin(a), 0))
    def loft(rs, tu, tv0, lens, cap=True):      # rings of equal length; tu: how often the bark repeats round it, lens: metres along it
        k = len(rs[0]); o = len(vs); vs.extend(p for r in rs for p in r)
        for j in range(len(rs)-1):
            for i in range(k): i2 = (i+1) % k; fs.append([o+j*k+i, o+j*k+i2, o+(j+1)*k+i2, o+(j+1)*k+i]); mt.append(0); uvs.append([(tu*i/k, tv0+lens[j]), (tu*(i+1)/k, tv0+lens[j]), (tu*(i+1)/k, tv0+lens[j+1]), (tu*i/k, tv0+lens[j+1])])
        if cap: n = o+(len(rs)-1)*k; fs.append([n+i for i in range(k)]); mt.append(0); uvs.append([(.5+.05*cos(2*pi*i/k), .5+.05*sin(2*pi*i/k)) for i in range(k)])
    # ---- trunk: fluted, twisted, with burrs, and hollow on the road's side
    axis = lambda h: V((.09*sin(h*.95+.3)-.03+.24*smooth(1.1, 2.9, h), -.050*h*smooth(1.2, 3.4, h)-.03*sin(h*1.3), h)); wrap_ = lambda a: (a+pi) % (2*pi)-pi
    FLUTE = [(-1.20, .52, .30), (-.30, .40, .26), (.55, .10, .30), (2.60, .13, .28), (3.42, .50, .28), (4.30, .58, .32)]      # angle, reach, width: the big roots grow away from where the car comes
    BURR = [(-2.3, 1.55, .15, .24), (-.35, 1.75, .17, .30), (.35, 2.75, .10, .22), (4.6, .95, .10, .2), (2.35, 2.40, .13, .20), (.9, 1.62, .07, .16)]
    def girth(a, h):
        r = .46-.05*smooth(.2, 1.3, h)-.035*smooth(1.2, 2.4, h)+.07*smooth(2.5, 3.1, h); b = a+.38*h
        r *= 1+.17*N3(cos(b)*1.9, sin(b)*1.9, h*.45)+.13*N3(cos(b)*4.6, sin(b)*4.6, h*.55+9)+.06*N3(cos(b)*11, sin(b)*11, h*1.4+3)
        for t, d, w in FLUTE: g = math.exp(-(wrap_(a-t-.16*h)/w)**2); r += g*(d*math.exp(-max(h, -.05)/.20)+.10*min(1, d/.4)*math.exp(-max(h, 0)/1.3))
        for t, z, d, w in BURR: r += d*math.exp(-(wrap_(a-t)*.42/w)**2-((h-z)/w)**2)
        return r*(1-.80*smooth(3.0, 3.62, h)**1.5)
    skin_ = lambda a, h, off=0.: axis(h)+out_(a)*(girth(a, h)+off); n = 36; H_ = [-.35, -.10, 0, .07, .15, .25, .37, .52, .70, .88, 1.06, 1.24, 1.38, 1.50, 1.60, 1.70, 1.80, 1.90, 2.0, 2.10, 2.24, 2.42, 2.62, 2.84, 3.05, 3.25, 3.45, 3.62]
    loft([[skin_(2*pi*i/n, h) for i in range(n)] for h in H_], 3, 0, H_)
    for a0, d, w in FLUTE:                      # roots that go on along the ground, and into it
        if d < .2: continue
        P = []; a = a0; p = skin_(a, .02)-out_(a)*.26; l = R.uniform(.24, .30); p.z = .035
        for i in range(7): P.append(p.copy()); a += R.uniform(-.38, .38); p = p+out_(a)*l; p.z = .040-.034*i+R.uniform(-.012, .012)
        RR = [.035, .098, .094, .078, .060, .042, .015]; loft([[q+(V((-sin(a0), cos(a0), 0))*cos(2*pi*k/8)*1.2+up*sin(2*pi*k/8)*.9)*r*R.uniform(.85, 1.15) for k in range(8)] for q, r in zip(P, RR)], 1, R.random(), [i*l for i in range(7)])
    solid = BVHTree.FromPolygons(vs, fs)
    def on(a, h, off=0.): c = axis(h); hit = solid.ray_cast(c+out_(a)*2, -out_(a))[0]; return (hit if hit else skin_(a, h))+out_(a)*off      # on the trunk as it was built, not as it was meant
    knots = []
    for a0, h0, rx, rz in ((3.05, 1.86, .062, .150), (2.72, 1.30, .026, .040)):                               # hollows where limbs rotted away: a thick lip of bark that tried to close over the dark
        k = 16; o = len(vs); rnd = [R.uniform(.88, 1.14) for _ in range(k)]
        for f, off in ((.94, .003), (1.0, .030), (1.16, .060), (1.42, .052), (1.72, .020), (2.05, -.012)):
            for i in range(k): c, d = cos(2*pi*i/k), sin(2*pi*i/k); q = f*(rnd[i] if f < 1.8 else 1); vs.append(on(a0+rx*q*c*(1-.22*d)/.42, h0+rz*q*d+(rx*q*c)*.35, off*(rx/.062)**.6*(1.15 if d < 0 else 1)*(1 if f > 1.5 else rnd[(i*5) % k])))
        core = [on(a0+rx*1.35*cos(2*pi*i/k)*(1-.22*sin(2*pi*i/k))/.42, h0+rz*1.35*sin(2*pi*i/k)) for i in range(k)]; knots.append(len(fs))
        for j in range(5):
            for i in range(k):
                i2 = (i+1) % k; f = [o+j*k+i, o+j*k+i2, o+(j+1)*k+i2, o+(j+1)*k+i]; u = [(j*.05, i/k*.9), (j*.05, (i+1)/k*.9), (j*.05+.05, (i+1)/k*.9), (j*.05+.05, i/k*.9)]
                if (vs[f[1]]-vs[f[0]]).cross(vs[f[3]]-vs[f[0]]).dot(sum((vs[q] for q in f), V((0, 0, 0)))/4-(core[i]+core[i2])/2) < 0: f, u = f[::-1], u[::-1]
                fs.append(f); mt.append(0); uvs.append(u)
        f = [o+i for i in range(k)]; f = f if (vs[f[4]]-vs[f[0]]).cross(vs[f[8]]-vs[f[0]]).dot(out_(a0)) > 0 else f[::-1]; fs.append(f); mt.append(1); uvs.append([(.5+.1*cos(2*pi*i/k), .5+.1*sin(2*pi*i/k)) for i in range(k)])
    # ---- limbs: every joint is an elbow, every end a claw
    CLEAR = 2.75; SIDES, BEND = (9, 7, 5, 3), (.32, .44, .50, .46)
    def limb(p, d, L, r, dep, seg, side=1, lift=.10, stub=False):
        k = SIDES[dep]; P = [p.copy()]; Q = [r]; d = d.normalized(); lens = [0.]; ax = d.cross(up); ax = ax.normalized() if ax.length > .1 else V((1, 0, 0)); T = []
        for i in range(seg):
            t = (i+1)/seg; w = d.cross(ax).normalized()
            d = (d+(ax*side*(1 if i % 2 else -.8)*R.uniform(.5, 1.25)+w*R.uniform(-.9, .9))*BEND[dep]+up*(lift if t < .7 or dep < 2 else -.30)).normalized()
            if p.z < CLEAR and d.z < .15: d = (d+up*(.35-d.z)).normalized()
            l = L/seg*R.uniform(.8, 1.2); p = p+d*l; P.append(p.copy()); lens.append(lens[-1]+l); T.append(d.copy()); Q.append(max(r*(1-.80*t**.9) if not stub else r*(1-.22*t), (.03, .014, .010, .007)[dep]))
        if not stub: Q[-1] = .004
        rings_ = []; u = V((.31, .95, .05))
        for j, c in enumerate(P):               # carry the frame along, so that the bark does not twist at the elbows
            e = (P[min(j+1, len(P)-1)]-P[max(j-1, 0)]).normalized(); u = (u-e*u.dot(e)).normalized(); w = e.cross(u); knot = 1+(.25 if 0 < j < len(P)-1 and dep < 2 else 0)*R.random()
            rings_.append([c+(u*cos(2*pi*i/k)+w*sin(2*pi*i/k))*Q[j]*knot*(1+(.20*N3(i*1.7, j*.9, dep+r*50) if dep < 2 else 0)) for i in range(k)])
        if stub:                                # snapped off: long splinters round a hollow end
            rings_.append([P[-1]+(q-P[-1])*.80+T[-1]*r*R.choice([.3, .5, .9, 1.6, 2.6]) for q in rings_[-1]]); lens.append(lens[-1]+r); rings_.append([P[-1]-T[-1]*r*.5+(q-P[-1])*.30 for q in rings_[-2]]); lens.append(lens[-1]+r)
        loft(rings_, max(1, round(2*pi*r)), R.random(), lens); return P, Q, T
    def grow(p, d, L, r, dep, seg, **kw):
        P, Q, T = limb(p, d, L, r, dep, seg, **kw)
        if dep >= 3: return
        s = R.choice([-1, 1])
        for i in range(2 if dep == 0 else 1, len(P)):
            if dep and i < len(P)-1 and R.random() < (0, .18, .40)[dep]: continue
            e = T[min(i, len(T)-1)]; ax = e.cross(V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.3, .3)))).normalized(); s = -s
            for z in ((1, -1) if i == len(P)-1 and dep < 2 else (1,)):
                ang = radians(R.uniform(34, 74)); c = e*cos(ang)+ax*s*z*sin(ang)+up*(.14 if dep == 0 else 0)
                grow(P[i]-e*Q[i]*.4, c, L*R.uniform(.42, .64)*(1-.28*i/len(P)), max(Q[i]*.72, r*.22) if i < len(P)-1 else r*.24, dep+1, max(3, seg-1-(dep == 1)), side=s, lift=(.10, .05, .02, 0)[dep+1])
    o = axis(3.0)
    grow(o+V((-.10, .02, -.05)), V((-.34, .06, 1)), 5.0, .31, 0, 8, lift=.16)                                # the leader that is left
    P, Q, T = limb(o+V((.18, -.04, -.10)), V((.50, -.10, 1)), 2.1, .26, 0, 4, lift=.1, stub=True)              # the one that broke off long ago
    grow(P[2]-T[2]*.1, V((.8, -.35, .55)), 2.6, .105, 1, 6); grow(P[1]-T[1]*.1, V((.35, .75, .55)), 2.3, .09, 1, 6)
    grow(axis(2.80)+V((-.26, .05, 0)), V((-1, .28, .32)), 4.1, .18, 0, 8, lift=.03)                           # the long arm over the road (Unity +X)
    grow(axis(2.95)+V((-.02, -.24, 0)), V((-.10, -1, .45)), 3.5, .15, 0, 6, lift=.10); grow(axis(3.1)+V((.05, .22, .05)), V((.18, .8, .85)), 3.1, .125, 0, 6, lift=.14)
    limb(axis(2.32)+V((.28, -.12, 0)), V((1, -.35, .35)), .46, .085, 1, 3, stub=True); limb(axis(2.5)+V((-.26, -.18, 0)), V((-.9, -.7, .25)), .32, .07, 1, 2, stub=True)
    tree = raw('Tree_Struck', vs, fs, uvs, mt, ['Bark', 'Rubber'], True); outward(tree, knots); tree.set_sharp_from_angle(angle=radians(48)); tree = obj(tree); print(f'Tree_Struck: {max(v.z for v in vs):.2f} m tall, reaches x {-max(v.x for v in vs):.2f} to {-min(v.x for v in vs):.2f}, z {-max(v.y for v in vs):.2f} to {-min(v.y for v in vs):.2f} (Unity); below 2.2 m its front is at z {-max(v.y for v in vs if v.z < 2.2):.3f}, at bumper height {-max(on(pi/2+x*.1, .55).y for x in range(-5, 6)):.3f}')
    # ---- the wound: hidden until the crash
    m = M(); C = pi/2+.05; Hc = .65; Hh = .43; half = lambda h: .56*max(0, 1-abs((h-Hc)/Hh)**2.6)**.5*(1+.34*N3(h*4.2, 1.7)+.30*N3(h*13, 4.4)) if abs(h-Hc) < Hh else 0
    halfL = lambda h: half(h)*(1+.30*N3(h*7, 8.8)); reach = lambda h, t: (half(h) if t > 0 else halfL(h))*t; line = lambda a: .56+.05*sin(a*5+1)         # where the bumper went in
    NA, NH = 26, 34; hs = [Hc-Hh+.004+(2*Hh-.008)*j/NH for j in range(NH+1)]; col = [R.uniform(0, .010)+(.016 if R.random() < .22 else 0) for _ in range(NA+1)]; row = [R.uniform(0, .007) for _ in range(NH+1)]
    P = []
    for j, h in enumerate(hs):
        for i in range(NA+1): t = 2*i/NA-1; a = C+reach(h, t); near = math.exp(-((h-line(a))/.05)**2); P.append(on(a, h, .004+(col[i]+row[j]+.014*max(0, N3(i*.8, h*3.1))+.022*near*R.random())*(1-t**8)))
    k = NA+1; F = {'Cloth': [], 'PageEdge': [], 'Wood': []}
    for j in range(NH):
        for i in range(NA): a = C+reach(hs[j], 2*(i+.5)/NA-1); g_ = N3(i*.42, hs[j]*1.6, 3); F['Wood' if abs(hs[j]-line(a)) < .016 or (g_ > .42) else 'PageEdge' if g_ < -.16 else 'Cloth'].append([j*k+i+1, j*k+i, (j+1)*k+i, (j+1)*k+i+1])
    from_ = lambda c: V((c.x, c.y, 0))-V((axis(c.z).x, axis(c.z).y, 0))                                       # away from the middle of the trunk
    for mat in F: facing(m, P, F[mat], mat, from_)
    def shard(p, d, L, w, mat):                 # a splinter: a flat, bent, pointed slat
        d = d.normalized(); s = d.cross(V((0, 1, 0))).normalized(); o_ = s.cross(d); b = R.uniform(-.14, .14); q_ = R.uniform(-.5, .5)
        m.rings([[q+(s*x*f+o_*y*f)*w for x, y in ((-1, -.35), (1, -.35), (.8, .35), (-.8, .35))] for q, f in ((p-d*.03, .9), (p+d*L*.45+s*b*L*.3, 1), (p+d*L*.8+s*b*L*.8, .62), (p+d*L+s*(b*L+q_*w), .05))], mat)
    PALE = ['Cloth', 'Cloth', 'PageEdge', 'Wood']
    for _ in range(46):                         # where the fibres buckled they stand out, from above and from below
        t = R.uniform(-.92, .92); a = C+reach(.56, t); v_ = R.choice([-1, 1]); h = line(a)+v_*R.uniform(.02, .15); shard(on(a, h, .006), -up*v_+out_(a)*R.uniform(.35, 1.3)+V((R.uniform(-.3, .3), 0, 0)), R.uniform(.05, .17), R.uniform(.006, .017), R.choice(PALE))
    for _ in range(34):                         # and at the top and the bottom long strips have come away
        v_ = R.choice([-1, 1, 1]); t = R.uniform(-.8, .8); h = Hc+v_*Hh*R.uniform(.45, .93); a = C+reach(h, t); shard(on(a, h, .004), -up*v_+out_(a)*R.uniform(.10, .45)+V((R.uniform(-.12, .12), 0, 0)), R.uniform(.10, .30), R.uniform(.006, .015), R.choice(PALE))
    def bark(pts, inward, w, lift, th=.016):    # a broken lip of bark along pts (angle, height): thick, standing away from the wood on the inside, and running into the trunk on the outside
        rows = []
        for (a, h) in pts: q_ = R.uniform(.55, 1.25); l = lift*R.uniform(.35, 1.3); dx, dy = inward(a, h); e = R.uniform(-.25, .55)*w/.42; rows.append([on(a-dx*(w*q_)/.42, h-dy*w*q_, .001), on(a-dx*w*.45/.42, h-dy*w*.45, .012+l*.35), on(a+dx*e, h+dy*e*.42, .016+l), on(a+dx*e, h+dy*e*.42, .016+l-th), on(a-dx*w*.4/.42, h-dy*w*.4, .002)])
        P = [p for r in rows for p in r]; F_ = {'Bark': [], 'Wood': []}; mid = on(C, Hc)
        for j in range(len(rows)-1):
            for i in range(4): F_['Bark' if i < 2 else 'Wood'].append([j*5+i, j*5+i+1, (j+1)*5+i+1, (j+1)*5+i])
        facing(m, P, F_['Bark'], 'Bark', from_); facing(m, P, F_['Wood'], 'Wood', lambda c: (mid-c).normalized()*1.5-from_(c).normalized())
    lip = [Hc-Hh*.97+2*Hh*.97*i/26 for i in range(27)]
    bark([(C+halfL(h)*-1, h) for h in lip], lambda a, h: (1, 0), .060, .045); bark([(C+half(h), h) for h in lip], lambda a, h: (-1, 0), .060, .045)
    for v_ in (-1, 1): bark([(C-.30+.60*i/9, Hc+v_*(Hh-.02+.05*N3(i*.7, v_*3.3))) for i in range(10)], lambda a, h, v_=v_: (0, -v_), .070, .05)
    for _ in range(11):                         # tongues of bark, hanging or standing by one end
        s_ = R.choice([-1, 1]); h = Hc+R.uniform(-.85, .85)*Hh; a = C+reach(h, s_)*R.uniform(.9, 1.15); v_ = R.choice([-1, 1]); L_, w = R.uniform(.10, .26), R.uniform(.020, .042); b = R.uniform(.25, .9); Q_ = []
        for j in range(5): t = j/4; f = (1, 1.1, .85, .6, .1)[j]*R.uniform(.8, 1.2); z = h+v_*L_*t*(1-.25*b*t); c = on(a+.05*s_*t*t, max(.17, min(1.12, z)), .012+L_*b*t*t*.75); sd = V((-sin(a), cos(a), 0))*w*f; Q_.append((c-sd, c+sd))
        P = [p for r in Q_ for p in r]; n_ = out_(a)*.011; f = [[2*j, 2*j+1, 2*j+3, 2*j+2][::v_] for j in range(4)]; facing(m, P, f, 'Bark', n_); facing(m, [p-n_ for p in P], f, 'Wood', -n_)
        for e in (0, 1): sd = P[e]-P[1-e]; facing(m, [p for j in range(5) for p in (P[2*j+e], P[2*j+e]-n_)], [[2*j, 2*j+1, 2*j+3, 2*j+2] for j in range(4)], 'Wood', sd)
    for a, h, v_ in [(C+x, Hc+v_*Hh*.95, v_) for v_ in (-1, 1) for x in (-.22, .05, .28)]:                     # the bark has split above and below
        z = h; w = R.uniform(.008, .014); Q_ = []; L_ = R.uniform(.06, .14) if v_ > 0 else R.uniform(.04, .07)
        for j in range(6): t = j/5; Q_.append((on(a-w*(1-t)/.42, z, .004), on(a+w*(1-t)/.42, z, .004))); z += v_*L_/5; a += R.uniform(-.03, .03)
        facing(m, [p for r in Q_ for p in r], [[2*j, 2*j+1, 2*j+3, 2*j+2] for j in range(5)], 'Rubber', from_)
    def scrape(a, h, L_, n_, off):              # the car's paint, dragged across whatever stood out: a bundle of streaks
        for _ in range(n_):
            z = h+R.gauss(0, .028); l = L_*R.uniform(.25, 1); s0 = a+R.uniform(-.4, .4)*(L_-l)/.42; w = R.uniform(.0025, .0085); k_ = max(4, round(l/.022)); tilt = R.uniform(-.10, .10); run = []
            for i in range(k_+1):
                t = i/k_; x = s0+(t-.5)*l/.42; y = z+(t-.5)*l*tilt; f = min(1, 4*t+.1, 4*(1-t)+.1)*R.uniform(.6, 1.2); run.append((on(x, y+w*f, off), on(x, y-w*f, off)))
                if N3(x*9, y*30, 5) > .30 or i == k_:                                                          # it skipped here
                    if len(run) > 1: facing(m, [p for r in run for p in r], [[2*j, 2*j+1, 2*j+3, 2*j+2] for j in range(len(run)-1)], 'CarPaintBlue', from_)
                    run = []
    for s_ in (-1, 1):
        for h, l, n_ in ((.50, .26, 16), (.68, .30, 16), (.84, .20, 9)): scrape(C+s_*(abs(reach(h, s_))+.24), h+R.uniform(-.03, .03), l, n_, .006)
    scrape(C-.12, .73, .34, 12, .030); scrape(C+.18, .42, .26, 9, .028)
    wound = m.mesh('Tree_Struck_Wound', recalc=False); outward(wound); uv = wound.uv_layers[0].data; names = [x.name for x in wound.materials]
    for f in wound.polygons:
        mat = names[f.material_index]
        for li, vi in zip(f.loop_indices, f.vertices):
            p = wound.vertices[vi].co; a = math.atan2(p.y, p.x)*.42
            if mat == 'PageEdge': uv[li].uv = (a/.18, p.z/.6)                                                 # its fine lines are the grain
            elif mat == 'Cloth': uv[li].uv = (a/.45+.02, p.z/1.6+.35)
            elif mat == 'Wood': uv[li].uv = (a/.9, p.z/1.2)
            elif mat == 'CarPaintBlue': uv[li].uv = (.28+a*.25, .40+p.z*.22)                                 # the part of the picture without rust
    print(f'Tree_Struck: wound {sum(len(f.vertices)-2 for f in wound.polygons)} tris of the total'); export('Tree_Struck', [tree, obj(wound)])

def road():
    road_piece('Road_Straight', 0, 11); road_piece('Road_Left', -ROAD_TURN, 23); road_piece('Road_Right', ROAD_TURN, 37); road_post(); tree_struck()
    a = radians(ROAD_TURN); r = ROAD_L/a; print(f'Bends end at x {r*(1-cos(a)):.4f}, z {r*sin(a):.4f}, turned {ROAD_TURN} degrees (Unity; x and the turn are negative for Road_Left)')

# ---------------------------------------------------------------- what the credits show close up. Pictures are set in Unity: every front has UVs 0 to 1 over the whole print
def lying(nu, nv, W, H, z, name, mat, back=None, base=0.):      # a sheet that lies with its top towards Unity +Z and its right towards Unity +X, so it reads as seen from above. z(p, q): height, p to the right and q to the top, from the middle
    P = [(-W/2+W*i/nu, -H/2+H*j/nv) for j in range(nv+1) for i in range(nu+1)]; k = nu+1; vs = [(-p, -q, base+z(p, q)) for p, q in P]; uv = [(p/W+.5, q/H+.5) for p, q in P]
    fs = []
    for j in range(nv):
        for i in range(nu): a = j*k+i; f = [[a, a+1, a+k+1], [a, a+k+1, a+k]] if (i < nu/2) == (j < nv/2) else [[a, a+1, a+k], [a+1, a+k+1, a+k]]; fs += f      # the diagonals run in to the corners, so that these can lift
    slots = [mat]; ms = [0]*len(fs); uvs = [[uv[i] for i in f] for f in fs]
    if back: n = len(vs); vs += [(x, y, h-.00015) for x, y, h in vs]; fs += [[n+i for i in f[::-1]] for f in fs]; uvs += [u[::-1] for u in uvs]; ms += [0 if back == mat else 1]*len(ms); slots += [back] if back != mat else []
    return raw(name, vs, fs, uvs, ms, slots, True)
def newspaper():                                # folded, several sheets thick, just dropped on a desk. 0.30 x 0.42 m, pivot in the middle underneath
    R = random.Random(29); W, H = .30, .42; lift = lambda p, q, sx, sy, r, h: h*max(0, (sx*p/(W/2)+sy*q/(H/2)-2+r)/r)**1.8          # one corner, from r before it
    flat = lambda p, q: smooth(.155, .120, q)                                       # no waves at the top, where the date goes
    def z(p, q, k=1.): return .0009*k+flat(p, q)*(.0016*k*sin(p*21+q*13)*sin(q*17+.6)+.0011*k*sin(p*38-q*9))+.0030*k*math.exp(-((q+.004)/.012)**2)+.0045*k*smooth(.02, .15, p)*(1-.75*smooth(.10, .16, q))+lift(p, q, 1, -1, .62, .030*k)+lift(p, q, 1, 1, .30, .010*k)+lift(p, q, -1, -1, .26, .005*k)
    top = .0080; n = 9; vs, fs, uvs = [], [], []; page = lambda p, q: (p/W+.5, q/H+.5)
    def put(P, F, uv): o = len(vs); vs.extend(P); fs.extend([[o+i for i in f] for f in F]); uvs.extend(uv)
    for s_ in range(n):                         # the sheets under the front page, each a little out of line
        k = 1-(s_+.6)/(n+1); dz = top*(1-(s_+.6)/n)-.0002; a = radians(R.uniform(-.40, .40)); dx, dy = R.uniform(-.0008, .0034), R.uniform(-.0040, .0020); nu, nv = 13, 18; P, C = [], []
        for j in range(nv+1):
            for i in range(nu+1): p, q = -W/2+W*i/nu, -H/2+H*j/nv; x, y = p*cos(a)-q*sin(a)+dx*(i > 0), p*sin(a)+q*cos(a)+dy; P.append((-x, -y, max(.0002, dz+z(p, q, k)*(.15+.85*k)))); C.append(page(p, q))
        w = nu+1; f = [[j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i] for j in range(nv) for i in range(nu)]; o = len(P); edge = [i for i in range(w)]+[j*w+nu for j in range(1, nv+1)]+[nv*w+i for i in range(nu-1, -1, -1)]+[j*w for j in range(nv-1, 0, -1)]; e2 = len(edge)
        put(P+[(x, y, h-.0003) for x, y, h in P], f+[[o+i for i in x[::-1]] for x in f]+[[edge[i], o+edge[i], o+edge[(i+1) % e2], edge[(i+1) % e2]] for i in range(e2)], [[C[i] for i in x] for x in f]+[[(1-C[i][0], C[i][1]) for i in x[::-1]] for x in f]+[[(.010, .4), (.012, .4), (.012, .42), (.010, .42)]]*e2)      # from below the page reads the right way round; its cut edge is blank paper
    P = []                                      # the fold that holds them: round the back, on the left
    for j in range(17): q = -H/2+H*j/16; h = top+z(-W/2, q); P += [(W/2+.0046*sin(pi*i/6)*(1-.10*(j % 2)), -q, h/2+.0002+h/2*cos(pi*i/6)-.0002*(i == 0)) for i in range(7)]
    put(P, [[j*7+i, j*7+i+1, (j+1)*7+i+1, (j+1)*7+i] for j in range(16) for i in range(6)], [[(.012-.0018*x, (j+y)/16) for x, y in ((i, 0), (i+1, 0), (i+1, 1), (i, 1))] for j in range(16) for i in range(6)])
    front = lying(16, 22, W, H, z, 'Newspaper_Front', 'Paper', base=top); put([V(v.co)-V((0, 0, .00025)) for v in front.vertices], [list(f.vertices)[::-1] for f in front.polygons], [[(.5+front.vertices[i].co.x/W, .5-front.vertices[i].co.y/H) for i in list(f.vertices)[::-1]] for f in front.polygons])
    me = raw('Newspaper', vs, fs, uvs, [0]*len(fs), ['Paper'], True); outward(me); me.set_sharp_from_angle(angle=radians(40)); dz = z(0, .1555)+top; print(f'Newspaper: where the date goes the page lies {dz*1000:.2f} mm above the pivot, flat to {max(abs(z(p/1000, .1555+q/1000)+top-dz) for p in range(-62, 63, 4) for q in (-6, 0, 6))*1000:.2f} mm'); export('Newspaper', [obj(me), obj(front)])
def toe_tag():                                  # buff card on a loop of string. Hangs from its pivot, the hole; front faces Blender -Y, Unity +Z. The loop goes round something upright behind it
    W, T_, B_ = .065, .012, -.108; H = T_-B_; bow = lambda x, z: .0012*smooth(-.02, -.085, z)*(1-(x/.0325)**2)+.0055*max(0, (x/.0325-z/.108-1.50)/.50)**1.7-.0026*smooth(-.02, -.108, z)     # + is towards the viewer
    n = 40; hole = lambda r, a0=0.: [(r*cos(a0+2*pi*i/24), r*sin(a0+2*pi*i/24)) for i in range(24)]; xs = [-W/2+W*i/8 for i in range(9)]; low = -.014
    ring = [(x, low) for x in xs]+[(W/2, T_-.013), (W/2-.0125, T_), (-W/2+.0125, T_), (-W/2, T_-.013)]; tris = tessellate_polygon([[V((x, z, 0)) for x, z in l] for l in (ring, hole(.0030))]); head = ring+hole(.0030); nz = 12
    grid_ = [(x, low+(B_-low)*j/nz) for j in range(nz+1) for x in xs]; pts = head+grid_; o = len(head); F = [list(t) for t in tris]+[[o+(j+1)*9+i, o+(j+1)*9+i+1, o+j*9+i+1, o+j*9+i] for j in range(nz) for i in range(8)]
    def way(f): a = sum(pts[f[i]][0]*pts[f[(i+1) % len(f)]][1]-pts[f[(i+1) % len(f)]][0]*pts[f[i]][1] for i in range(len(f))); return f if a > 0 else f[::-1]
    F = [way(f) for f in F]; f_ = lambda x, z, off=0.: (x, -bow(x, z)-off, z); uv = [(x/W+.5, (z-B_)/H) for x, z in pts]; front = raw('Toe_Tag_Front', [f_(x, z, .0011) for x, z in pts], F, [[uv[i] for i in f] for f in F], [0]*len(F), ['Paper'], True)
    m = M(); m.add([f_(x, z) for x, z in pts], [f[::-1] for f in F], 'Paper')
    rim = [(xs[i], B_) for i in range(9)]+[(W/2, low+(B_-low)*j/nz) for j in range(nz-1, -1, -1)]+ring[9:]+[(-W/2, low+(B_-low)*j/nz) for j in range(0, nz)]; k = len(rim); facing(m, [f_(x, z, .0011) for x, z in rim]+[f_(x, z) for x, z in rim], [[i, k+i, k+(i+1) % k, (i+1) % k] for i in range(k)], 'PageEdge', lambda c: V((c.x, 0, c.z+.048)))
    for off, d in ((.0011, 1), (0, -1)):        # the ring of tougher card round the hole, on both sides
        P = [(x, -off-d*e, z) for r, e in ((.0082, .0001), (.0078, .0007), (.0034, .0007), (.0030, -.0004)) for x, z in hole(r)]; m.add(P, [[j*24+i, j*24+(i+1) % 24, (j+1)*24+(i+1) % 24, (j+1)*24+i][::d] for j in range(3) for i in range(24)], 'PetalDead')
    def cord(pts, r=.00085, pitch=.0062):       # two strands laid round each other
        P = [V(p) for p in pts]; L_ = [0]
        for a, b in zip(P, P[1:]): L_.append(L_[-1]+(b-a).length)
        N = max(6, int(L_[-1]/pitch*6)); at = lambda s: (lambda i: P[i]+(P[i+1]-P[i])*((s-L_[i])/max(L_[i+1]-L_[i], 1e-9)))(max(0, min(len(P)-2, next((i for i in range(len(P)-1) if s <= L_[i+1]), len(P)-2)))); u = V((.2, .3, .9)); A, C_ = [], []
        for j in range(N+1): s = L_[-1]*j/N; e = (at(min(L_[-1], s+.001))-at(max(0, s-.001))).normalized(); u = (u-e*u.dot(e)).normalized(); w = e.cross(u); t = 2*pi*s/pitch; q = (u*cos(t)+w*sin(t))*r*.62; A.append(at(s)+q); C_.append(at(s)-q)
        m.tube(A, [r*.72]*(N+1), 5, 'Cloth'); m.tube(C_, [r*.72]*(N+1), 5, 'Cloth')
    def soft(P, n=6):                           # a smooth line through a few points
        P = [V(p) for p in P]; Q = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; return [.5*((2*Q[i])+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3) for i in range(1, len(Q)-2) for t in [k/n for k in range(n)]]+[P[-1]]
    KN = V((.0006, -.0012, .0250)); RC = V((0, .0165, .0290)); rr = .0158             # the knot; the middle of the loop and its radius
    cord(soft([KN+V((.0006, .001, 0))]+[RC+V((rr*sin(a), -rr*cos(a), .0022*sin(a*2+.5)-.0040*(1-cos(a))*-.35)) for a in [2*pi*i/14 for i in range(1, 14)]]+[KN+V((-.0010, .001, 0))]))
    cord(soft([KN+V((-.0006, 0, -.001)), (-.0024, -.0030, .0170), (-.0019, -.0036, .0075), (-.0006, -.0030, .0012), (0, .0004, -.0006), (.0010, .0032, .0010), (.0022, .0030, .0085), (.0020, .0006, .0165), KN+V((.0008, .0004, -.001))]))
    for a, b, c in (((.0052, -.0030, .0215), (.0098, -.0040, .0130), (.0112, -.0034, .0050)), ((-.0046, -.0034, .0226), (-.0090, -.0052, .0168), (-.0128, -.0052, .0118))):      # the ends, cut and coming apart
        cord(soft([KN, a, b, c])); d = (V(c)-V(b)).normalized()
        for _ in range(7): q = V(c); e = (d+V((random.uniform(-.7, .7), random.uniform(-.7, .7), random.uniform(-.7, .7)))).normalized(); m.tube([q-d*.001, q+e*.0022, q+(e+d)*.0024], [.0004, .0003, .0001], 3, 'Cloth')
    for j, (dx, dz, tilt) in enumerate(((0, 0, .5), (.0004, -.0016, -.6), (-.0002, .0014, .15))): m.xf = Matrix.Translation(KN+V((dx, 0, dz)))@Matrix.Rotation(tilt, 4, 'Y'); m.tube([(.0021*cos(2*pi*i/10), .0017*sin(2*pi*i/10), .0003*cos(i)) for i in range(11)], [.00105]*11, 6, 'Cloth')
    m.xf = Matrix(); body = m.mesh('Toe_Tag', recalc=False); outward(body); print(f'Toe_Tag: the loop (Unity) is round (0, {RC.z:.4f}, {-RC.y:.4f}), upright, clear width {2*(rr-.0014)*1000:.1f} mm; where the date goes the card lies at z {(.0011+bow(0, -.0865))*1000:.2f} mm, flat to {max(abs(bow(x/1000, -.0865+q/1000)-bow(0, -.0865)) for x in range(-26, 27) for q in (-3, 0, 3))*1000:.2f} mm'); export('Toe_Tag', [obj(body), obj(front)])
def ending_props(): newspaper(); toe_tag()
