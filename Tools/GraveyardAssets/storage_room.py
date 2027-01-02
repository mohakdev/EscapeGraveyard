# The storage room beside the church, once called the burial store: everything for burying people. Tools, earth, coffins, and a room where the dead were boiled down to their bones, before there was a mortuary.
# Loaded by make_models.py, not run by itself. Real metres, pivot on the ground in the middle; the front door faces -Y. Build only this with ONLY=storage_room,skeletons,masks. The masks are sculpted in death_masks.py
# The five who lie, sit and hang in it are in skeleton.py, in the same space. If you move the table, the open coffin, the heap or the corner, move them too.
SX, SY, ST = 9.17, 8.17, .35                    # half width, half length, thickness of the outer walls
SC_, SF, PX, PW = 3.46, .07, 1.82, .35          # ceiling, floor, half width of the passage, thickness of its walls
DOORS = dict(front=(0, 2.08, 2.38), side=(-4.0, 1.34, 2.30), room=(1.66, 2.42))
SLITS = [(-1, -6.5), (-1, -1.9), (-1, 3.4), (-1, 6.3), (1, -6.2), (1, -3.2), (1, 3.3), (1, 6.3)]      # high barred windows in the long walls: side, y
FRONT = [-7.3, 6.0]; BACK = [-4.2, 3.6]                                                              # and in the short ones: x
SLIT = (.84, 2.44, 3.06)                        # their width, sill and top

# ---------------------------------------------------------------- small makers
def s_at(m, x, y, z=SF, a=0, tilt=0, roll=0): m.xf = Matrix.Translation((x, y, z))@Matrix.Rotation(a, 4, 'Z')@Matrix.Rotation(tilt, 4, 'X')@Matrix.Rotation(roll, 4, 'Y'); return m.xf
def s_board(m, a, b, w, t, R, mat='Wood', up=(0, 0, 1), worn=.004):      # a plank from a to b, never quite straight, its ends sawn badly. up: what its flat side looks at
    a, b = V(a), V(b); d = (b-a).normalized(); n = V(up); n = (n-d*n.dot(d)).normalized(); s = d.cross(n); L = (b-a).length; k = max(2, int(L/.45)+1); j = lambda q=worn: R.uniform(-q, q); bow = R.uniform(-.006, .006)*L; rs = []
    for i in range(k+1): f = i/k; c = a.lerp(b, f)+n*(bow*sin(pi*f)+j(.001)); e = (j(.008) if i in (0, k) else 0); w0, w1 = w/2+j(), w/2+j(); rs.append([c-s*w0-n*t/2+d*e, c+s*w1-n*t/2-d*e, c+s*w1+n*t/2-d*e, c-s*w0+n*t/2+d*e])
    o = len(m.v); m.rings(rs, mat); vert = abs((m.xf.to_3x3()@d).z) < .7
    for i in range(len(m.sw)-(4*k+2), len(m.sw)): m.sw[i] = int(vert)
def s_band(m, pts, w, t, side, mat='Leather'):  # a strap along points. side: which way its width goes
    P = [V(p) for p in pts]; s = V(side).normalized(); rs = []
    for i, p in enumerate(P): d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); n = s.cross(d).normalized(); rs.append([p-s*w/2, p+s*w/2, p+s*w/2+n*t, p-s*w/2+n*t])
    m.rings(rs, mat)
def s_link(m, c, along, flat, L=.052, w=.030, r=.0050, mat='Iron'):      # one link of a chain
    u = V(along).normalized(); f = V(flat); f = (f-u*f.dot(u)).normalized(); g = L/2-w/2; P = []
    for i in range(12): a = 2*pi*i/12; P.append(V(c)+u*(w/2*cos(a)+(g if cos(a) > 0 else -g))+f*(w/2*sin(a)))
    hoop(m, P, r, 5, mat)
def s_chain(m, a, b, sag=0, L=.052, r=.0050):   # a real chain from a to b
    a, b = V(a), V(b); step = L*.74; n = max(2, int(((b-a).length+sag*1.5)/step)); at_ = lambda t: a.lerp(b, t)-V((0, 0, sag*4*t*(1-t)))
    for i in range(n): p, q = at_(i/n), at_((i+1)/n); d = q-p; x = d.cross(V((.3, 1, .2))).normalized(); s_link(m, (p+q)/2, d, x if i % 2 else d.cross(x), L, L*.58, r)
def s_clad(m, R, a, b, put, n_, holes=(), top=SC_, mat='WoodTar', short=()):      # upright boards over a wall from a to b. put(u, z): the point on it; n_: which way it looks; holes: (middle, width, from, to); short: the boards that have lost their lower end
    n = V(n_); E = sorted({a, b}|{q for c, w, _, _ in holes for q in (c-w/2, c+w/2) if a < q < b}); i = 0
    for e0, e1 in zip(E, E[1:]):                # between two edges the same holes are cut out of every board
        k = max(1, round((e1-e0)/.205)); cut = [e0+(e1-e0)*(j+(R.uniform(-.16, .16) if 0 < j < k else 0))/k for j in range(k+1)]; Z = [(SF-.02, top)]
        for c, w, h0, h1 in holes:
            if abs((e0+e1)/2-c) < w/2: Z = [q for z0, z1 in Z for q in ((z0, min(z1, h0)), (max(z0, h1), z1)) if q[1]-q[0] > .05]
        for u0, u1 in zip(cut, cut[1:]):
            for z0, z1 in Z:
                if i in short and z0 < .2: z0 = R.uniform(.5, .9)
                s_board(m, V(put((u0+u1)/2, z0))+n*.016, V(put((u0+u1)/2, z1))+n*.016, u1-u0-.005, .026, R, mat, n, .0025)
            i += 1
def s_ring(m, x, y, z, r=.045, n_=(0, -1, 0)):  # an iron ring in a wall or beam, with its plate
    n = V(n_); u = n.orthogonal().normalized(); w = n.cross(u); c = V((x, y, z)); m.rings([[c+n*h+(u*cos(2*pi*i/8)+w*sin(2*pi*i/8))*q for i in range(8)] for h, q in ((-.01, .045), (.010, .043), (.014, .018), (.034, .014))], 'Iron'); hoop(m, [c+n*.036+V((0, 0, -r*.8))+V((0, 0, 1))*r*cos(a)+n.cross(V((0, 0, 1)) if abs(n.z) < .9 else V((1, 0, 0)))*r*sin(a) for a in [2*pi*i/14 for i in range(14)]], .0065, 6, 'Iron')
def s_rope(m, pts, r=.011, mat='Cloth'): rope(m, [V(p) for p in pts], r, max(3, int(sum((V(a)-V(b)).length for a, b in zip(pts, pts[1:]))/.09)), 3, 5)
def s_coil(m, c, R0, turns, r, R, n_=(0, -1, 0), mat='Leather'):         # rope hung over a peg
    n = V(n_); s = n.cross(V((0, 0, 1))).normalized(); c = V(c); P = []
    for i in range(turns*14+1): a = 2*pi*i/14; k = R0*(1+.05*sin(i*.7)+R.uniform(-.02, .02)); P.append(c+s*(k*.80*sin(a))+V((0, 0, k*1.25*cos(a)-k*1.2-.012*sin(i*.23)))+n*(.012+.016*((i*5) % 7)/7))
    m.tube(P, [r]*len(P), 5, mat); q = P[-1]; m.tube([q, q+V((0, 0, -.10))+s*.03, q+V((0, 0, -.26))+s*.02], [r, r, r*.9], 5, mat); m.tube([c+V((0, 0, .02))+n*.07, c+V((0, 0, -.05))+n*.065, c+V((0, 0, -.10))+n*.05, c+V((0, 0, -.11))-n*.005], [r]*4, 5, mat)
def s_peg(m, x, y, z, n_=(0, -1, 0)): n = V(n_); c = V((x, y, z)); m.tube([c-n*.02, c+n*.07, c+n*.105+V((0, 0, .012)), c+n*.115+V((0, 0, .045))], [.011, .010, .009, .007], 6, 'Iron')
def s_heap(m, x0, x1, y0, y1, h, mat='Dirt', g=.075, base=SF-.03):       # loose earth. h(x, y): how high
    nx, ny = max(2, int((x1-x0)/g)), max(2, int((y1-y0)/g)); q = nx+1; P = [(x0+(x1-x0)*i/nx, y0+(y1-y0)*j/ny) for j in range(ny+1) for i in range(nx+1)]; top = [V((x, y, max(base+.002, h(x, y)))) for x, y in P]; low = [V((x, y, base)) for x, y in P]; o = len(top); F = []
    for j in range(ny):
        for i in range(nx):
            a = [j*q+i, j*q+i+1, (j+1)*q+i+1, (j+1)*q+i]
            if max(top[k].z for k in a) < base+.01: continue
            F.append(a)
    E = {}
    for f in F:
        for a, b in zip(f, f[1:]+f[:1]): E[a, b] = 1
    F += [[k+o for k in f[::-1]] for f in F]+[[b, a, a+o, b+o] for a, b in E if (b, a) not in E]; use = sorted({k for f in F for k in f}); ids = {k: i for i, k in enumerate(use)}; A = top+low; m.add([A[k] for k in use], [[ids[k] for k in f] for f in F], mat)
def s_stone(m, c, r, R, mat='Stone'):           # a clod or a pebble
    bm = bmesh.new(); k = (R.uniform(.8, 1.3), R.uniform(.7, 1.1), R.uniform(.5, .8))
    for _ in range(12): n = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); bm.verts.new(V(c)+V([n[i]*k[i]*r*R.uniform(.8, 1) for i in range(3)]))
    h = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({v for v in h['geom_interior']+h['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS'); bm.verts.index_update(); m.add([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], mat); bm.free()
def s_sack(x, y, z, a, seed, long=.78, fat=.24, tall=.20, up=False, burst=False):      # a rotten sack, slumped. up: standing on its end
    R = random.Random(seed); n, k = 22, 15; rs = []; off = seed*3.1
    for j in range(k):
        t = j/(k-1); w = fat*(sin(pi*min(1, t*1.06+.03))**.42)*(1-.62*smooth(.80, .93, t)+.35*smooth(.94, 1, t)); h = tall*(sin(pi*min(1, t*1.05+.03))**.5)*(1-.60*smooth(.80, .93, t)+.30*smooth(.94, 1, t)); ring = []
        for i in range(n):
            b = 2*pi*i/n; q = noise.noise(V((cos(b)*1.4+off, sin(b)*1.4, t*3.2)))*.14+noise.noise(V((cos(b)*3.5+off, sin(b)*3.5, t*9)))*.07+.05*sin(b*9+seed)*smooth(.62, .9, t); u, v = w*(1+q)*cos(b), h*(1+q)*sin(b)
            if up: u, v = w*(1+q)*cos(b), w*.85*(1+q)*sin(b); ring.append((u+.03*sin(t*3+seed), v, t*long*(1-.02*q)))
            else: ring.append((t*long-long/2, u, max(.004, v*(1.25 if v > 0 else .55)+h*.55)))
        rs.append(ring)
    m = M(); m.xf = Matrix.Translation((x, y, z))@Matrix.Rotation(a, 4, 'Z'); m.rings(rs, 'Headliner'); t = .87; c = [(0+.03*sin(t*3+seed)+fat*.50*cos(b), fat*.44*sin(b), t*long) if up else (t*long-long/2, fat*.52*cos(b), tall*.27+tall*.44*sin(b)) for b in [2*pi*i/12 for i in range(13)]]; m.tube(c, [.008]*13, 5, 'Leather'); o = obj(m.mesh('sack')); return room_cloth(o, 'Headliner')
def s_bucket(m, x, y, z, r, h, a=0, full=None, tip=0):                    # staves and two hoops
    o = m.xf; m.xf = o@Matrix.Translation((x, y, z))@Matrix.Rotation(a, 4, 'Z')@Matrix.Rotation(tip, 4, 'X'); n = 13
    for i in range(n):
        b0, b1 = 2*pi*(i+.03)/n, 2*pi*(i+.97)/n; e = .006*sin(i*2.3); P = lambda q, zz: [(q*cos(b), q*sin(b), zz) for b in (b0, b1)]; A, B_ = P(r*.84, 0)+P(r*.84-.014, 0)[::-1], P(r, h+e)+P(r-.014, h+e)[::-1]; m.rings([A, B_], 'Wood')
    m.lathe([(r*.80, .012), (r*.80, .028)], n, 'Wood')
    for q in (.16, .74): rr = r*(.84+.16*q)+.003; m.lathe([(rr, h*q), (rr+.004, h*q), (rr+.006, h*q+.028), (rr+.001, h*q+.028)], 20, 'Iron')
    for s in (-1, 1): m.box(s*r-.012, s*r+.012, -.022, .022, h*.84, h+.035, 'Iron')
    m.tube([(r*cos(b), r*.55*sin(b)*(-1), h+.01+r*.10*sin(b)) for b in [pi*i/10 for i in range(11)]], [.006]*11, 5, 'Iron')
    if full: m.lathe([(.001, h*.86), (r*.45, h*.85), (r*.90, h*.78), (r*.86, h*.60)], 14, full)
    m.xf = o
def s_cross(m, h, w, t, R):                     # the plain wooden cross that stands on a grave until the stone is cut
    s_board(m, (0, 0, 0), (0, 0, h), w, t, R, up=(0, -1, 0)); s_board(m, (-h*.27, -t*.9, h*.70), (h*.27, -t*.9, h*.70+R.uniform(-.02, .02)), w*.95, t*.8, R, up=(0, -1, 0))
    for q in (-.018, .018): m.box(q-.005, q+.005, -t*1.42, -t*1.2, h*.70+q-.005, h*.70+q+.005, 'Iron')

def s_grain(o):                                 # the grain of every piece of wood runs along the piece, whichever way it lies, and no two are cut from the same spot
    me = o.data; kinds = {i for i, q in enumerate(me.materials) if q.name in ('Wood', 'WoodTar', 'WoodBlood')}
    if not kinds: return o
    bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active; seen = set(); R = random.Random(len(bm.verts)); T = TILE['Wood']
    for v0 in bm.verts:
        if v0 in seen: continue
        part, todo = [], [v0]; seen.add(v0)
        while todo:
            v = todo.pop(); part.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen: seen.add(w); todo.append(w)
        F = {f for v in part for f in v.link_faces if f.material_index in kinds}
        if not F: continue
        P = np.array([v.co for v in part]); P = P-P.mean(0); ax = np.linalg.svd(P, full_matrices=False)[2]; size = np.ptp(P@ax.T, axis=0)
        if size[1] > 3: continue                # a whole ceiling isn't one plank
        d = V(ax[0]); off = (R.random(), R.random())
        for f in F:
            b = d-f.normal*d.dot(f.normal)
            if b.length < .35: b = f.normal.orthogonal()        # sawn ends
            b.normalize(); a = b.cross(f.normal)
            for l in f.loops: l[uv].uv = (l.vert.co.dot(a)/T+off[0], l.vert.co.dot(b)/T+off[1])
    bm.to_mesh(me); bm.free(); return o

# ---------------------------------------------------------------- tools. Each stands on z 0 with its iron down, front to -Y
def s_shaft(m, z0, z1, r, R, bend=.012): m.tube([(bend*sin(pi*i/7)+.001*sin(i*3), 0, z0+(z1-z0)*i/7) for i in range(8)], [r*(1+.05*sin(i*2.1)) for i in range(8)], 8, 'ShovelWood')
def s_spade(m, R, kind=0):                      # kind: 0 square digging spade, 1 round shovel, 2 broken
    w, h = ((.095, .30), (.115, .31), (.095, .30))[kind]; n = 8; rows = []
    for j in range(8):
        t = j/7; z = h*(1-t); ww = w*(1 if kind != 1 else (1-.97*smooth(.45, 1.02, 1-t)**1.6) if t < .6 else 1)*(1 if t < .9 else .90); rows.append((z, ww))
    def face_(u, v): i = min(6, int(v*7)); f = v*7-i; z = rows[i][0]*(1-f)+rows[i+1][0]*f; q = rows[i][1]*(1-f)+rows[i+1][1]*f; x = (u*2-1)*q; return (x, -.012-.030*(1-(u*2-1)**2)*(.35+.65*v)+.030*v*.6+.0015*noise.noise(V((x*40, z*40, kind))), z+(.006*noise.noise(V((x*30, 3, kind))) if v < .05 else 0))
    room_skin(m, face_, n, 7, .0028, 'ShovelSteel'); m.rings([[(q*cos(2*pi*i/8), .006+q*.8*sin(2*pi*i/8)+y, z) for i in range(8)] for q, y, z in ((.012, -.012, h-.10), (.020, -.008, h-.02), (.021, 0, h+.06), (.019, 0, h+.17))], 'ShovelSteel')
    for s in (-1, 1): m.box(*sorted((s*.022, s*w*.97)), -.016, .006, h-.004, h+.006, 'ShovelSteel')
    top = h+(.74 if kind != 2 else .40); s_shaft(m, h+.02, top, .0165, R)
    if kind == 2: m.tube([(.002, 0, top-.01), (.006, .004, top+.05), (.004, -.003, top+.10)], [.015, .009, .001], 6, 'ShovelWood')
    elif kind == 0:
        for s in (-1, 1): m.tube([(0, 0, top-.03), (s*.028, 0, top+.03), (s*.050, 0, top+.085)], [.015, .012, .011], 6, 'ShovelWood')
        m.tube([(-.062, 0, top+.090), (0, 0, top+.094), (.062, 0, top+.090)], [.0135, .0150, .0135], 8, 'ShovelWood')
    else: s_shaft(m, top-.02, top+.42, .0160, R, .006)
def s_pick(m, R, mattock=False):                # head down
    z = .10; P = [(-.30, 0, z-.075), (-.20, 0, z-.022), (-.08, 0, z+.006), (0, 0, z+.010), (.08, 0, z+.006), (.20, 0, z-.022), (.29, 0, z-.070)]; W_ = [(.004, .004), (.012, .012), (.018, .018), (.030, .026), (.018, .018), (.012, .012), (.004, .004)]
    if mattock: W_[4:] = [(.016, .022), (.008, .034), (.003, .042)]
    m.rings([[(p[0], p[1]+b*y, p[2]+a*u) for y, u in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, (a, b) in zip(P, W_)], 'ShovelSteel'); s_shaft(m, z-.035, .98, .0175, R); m.lathe([(.030, z-.030), (.031, z+.034), (.022, z+.046)], 8, 'ShovelSteel')
def s_rake(m, R):
    m.box(-.20, .20, -.012, .012, .085, .110, 'ShovelSteel'); [m.tube([(-.18+i*.040, 0, .090), (-.18+i*.040+.002*sin(i*5), -.010, .045), (-.18+i*.040+.004*sin(i*3), -.030, .004+.010*(i == 6))], [.0055, .0050, .0025], 5, 'ShovelSteel') for i in range(10) if i != 3]; s_shaft(m, .09, 1.50, .0150, R, .02)
def s_sledge(m, R): m.prism([(-.035, -.10), (.035, -.10), (.045, -.08), (.045, .08), (.035, .10), (-.035, .10), (-.045, .08), (-.045, -.08)], .02, .11, 'Z', 'ShovelSteel'); s_shaft(m, .03, .92, .0165, R)

# ---------------------------------------------------------------- coffins. Foot at -Y, head at +Y, on z 0
def s_outline(L, W): return [(-.55*W, -L/2), (.55*W, -L/2), (W, L*.22), (.62*W, L/2), (-.62*W, L/2), (-W, L*.22)]
def s_grow(C, d): q = [V(p) for p in C]; n = len(q); out = []; return [tuple(q[i]+((lambda a, b: (lambda na, nb: (na+nb)/(1+na.dot(nb)))(V((a.y, -a.x)), V((b.y, -b.x))))((q[i]-q[i-1]).normalized(), (q[(i+1) % n]-q[i]).normalized()))*d) for i in range(n)]
def s_coffin(m, R, L=2.02, W=.35, H=.37, lid=True, iron=True):
    C = s_outline(L, W); I = s_grow(C, -.024); m.prism(s_grow(C, .010), 0, .026, 'Z', 'Wood'); n = len(C)
    for i in range(n):                          # two boards to a side, one a little prouder than the other
        a, b, c, d = (V(q) for q in (C[i], C[(i+1) % n], I[(i+1) % n], I[i])); nn = V(((b-a).y, -(b-a).x)).normalized()
        for k, (z0, z1) in enumerate(((.026, H*.52), (H*.525, H))): o = nn*(.0035*(k == (i % 2))+R.uniform(0, .0015)); z1 += R.uniform(-.002, .002) if k else 0; m.rings([[tuple(p)+(z,) for p in (a+o, b+o, c, d)] for z in (z0, z1)], 'Wood'); [m.sw.__setitem__(q, 1) for q in range(len(m.sw)-6, len(m.sw))]
        for e, w in ((a, (b-a).normalized()), (b, (a-b).normalized())):
            for z in (.06, H*.45, H*.60, H-.04): p = e+w*.022+nn*.0035; m.box(p.x-.0045, p.x+.0045, p.y-.0045, p.y+.0045, z-.0045, z+.0045, 'Iron')
    if iron:                                    # bail handles on plates
        for s in (-1, 1):
            for y in (-L*.27, L*.05, L*.33):
                f = (y+L/2)/(L*.72) if y < L*.22 else None; x = W*(.55+.45*f) if f is not None else W*(1-.38*(y-L*.22)/(L*.28)); c = V((s*(x+.006), y, H*.62)); m.box(c.x-.005, c.x+.005, y-.075, y+.075, c.z-.022, c.z+.022, 'Iron'); m.tube([c+V((s*.004, -.055, 0)), c+V((s*.030, -.055, -.012)), c+V((s*.034, -.035, -.050)), c+V((s*.034, .035, -.050)), c+V((s*.030, .055, -.012)), c+V((s*.004, .055, 0))], [.0065]*6, 6, 'Iron')
    if lid: o = m.xf; m.xf = o@Matrix.Translation((R.uniform(-.006, .006), R.uniform(-.008, .008), H+.002))@Matrix.Rotation(R.uniform(-.008, .008), 4, 'Z'); s_lid(m, R, L, W); m.xf = o
def s_lid(m, R, L=2.02, W=.35, plate=True, clawed=False):                # clawed: seen from below, where he tried to get out
    C = s_grow(s_outline(L, W), .022); cut = lambda a, b: [p for p in half_plane(half_plane(C, 1, 0, b), -1, 0, -a)]; xs = [-W-.03, -W*.36, W*.33, W+.03]
    for a, b in zip(xs, xs[1:]): P = cut(a+.0015, b-.0015); m.prism(P, R.uniform(0, .002), .024+R.uniform(0, .003), 'Z', 'Wood')
    for y in (-L*.33, L*.20): s_board(m, (-W*.60, y, -.012 if clawed else .034), (W*.60, y, -.012 if clawed else .034), .085, .020, R)
    if plate: m.box(-.075, .075, L*.30, L*.30+.10, .026, .0305, 'Iron'); [m.box(x-.004, x+.004, L*.30+y-.004, L*.30+y+.004, .030, .034, 'Chrome') for x in (-.065, .065) for y in (.010, .090)]; m.box(-.014, .014, -.10, .42, .026, .034, 'Iron'); m.box(-.10, .10, .24, .268, .026, .034, 'Iron')
    for p, q in zip(C, C[1:]+C[:1]):
        for f in (.15, .5, .85): x, y = p[0]+(q[0]-p[0])*f, p[1]+(q[1]-p[1])*f; x *= .965; y *= .990; m.box(x-.005, x+.005, y-.005, y+.005, .020, .0315, 'Iron'); clawed and R.random() < .6 and m.tube([(x, y, .01), (x+R.uniform(-.004, .004), y, -.020), (x+R.uniform(-.014, .014), y+R.uniform(-.01, .01), -.046)], [.0026, .0024, .0008], 4, 'Iron')      # nails torn out of the sides
    if clawed:
        for cx, cy, a0, ln in ((-.10, .52, .10, .30), (.11, .50, -.14, .34), (-.03, .36, .25, .26), (.15, .28, -.05, .30), (-.17, .24, .05, .24), (.04, .62, -.30, .20), (-.07, .08, .18, .22), (.10, .02, -.20, .18)):
            for k in range(4):                  # four nails at a time, dug in and dragged down: pale where the wood is fresh, and the splinters stand up
                x = cx+(k-1.5)*.021+R.uniform(-.004, .004); l = ln*(.75+.25*sin(k+1))*R.uniform(.8, 1.1); P = [V((x+sin(a0)*l*t+.003*sin(t*9+k), cy-l*t, -.0006)) for t in [i/7 for i in range(8)]]; wd = [.0012, .0034, .0042, .0044, .0040, .0034, .0024, .0006]; m.rings([[p+V((-q, 0, .002)), p+V((q, 0, .002)), p+V((q*.4, 0, -.0012)), p+V((-q*.4, 0, -.0012))] for p, q in zip(P, wd)], 'Rubber')
                for i in (2, 4, 6):
                    if R.random() < .6: p = P[i]; e = R.choice((-1, 1)); m.tube([p+V((e*.004, 0, 0)), p+V((e*.007, -.012, -.004)), p+V((e*.010, -.026, -.010))], [.0018, .0013, .0003], 3, 'PetalPale')

# ---------------------------------------------------------------- lanterns. The glass is an object of its own, so that it can flicker; the iron casts no shadow
def s_lantern(m, x, y, z, hook, k=1.0):         # z: the middle of the flame. -> the glass
    L_ = lambda prof, n, mat: m.lathe([(r*k, z+h*k) for r, h in prof], n, mat, (x, y)); L_([(.030, -.170), (.078, -.168), (.084, -.155), (.084, -.110), (.070, -.092), (.036, -.084), (.034, -.066), (.052, -.062), (.052, -.056), (.020, -.054)], 18, 'Iron'); L_([(.050, .088), (.056, .092), (.048, .112), (.060, .116), (.060, .122), (.036, .134), (.036, .150), (.050, .154), (.022, .176), (.010, .180)], 18, 'Iron')
    for s in (-1, 1): m.tube([(x+s*.066*k, y, z-.110*k), (x+s*.092*k, y, z-.080*k), (x+s*.096*k, y, z+.02*k), (x+s*.084*k, y, z+.110*k), (x+s*.044*k, y, z+.140*k)], [.0062*k]*5, 6, 'Iron')
    for h in (-.030, .050): hoop(m, [(x+.0665*k*cos(a), y+.0665*k*sin(a), z+h*k) for a in [2*pi*i/16 for i in range(16)]], .0022*k, 4, 'Iron')
    m.tube([(x+.066*k*cos(a), y, z+.105*k+.150*k*sin(a)) for a in [pi*i/10 for i in range(11)]], [.0036*k]*11, 5, 'Iron'); hk = z+.255*k
    if hook > hk+.05: s_chain(m, (x, y, hk+.01), (x, y, hook-.04), 0, .050, .0042); s_ring(m, x, y, hook, .026, (0, 0, -1))
    g = M(); g.lathe([(.034*k, z-.056*k), (.056*k, z-.030*k), (.062*k, z+.005*k), (.056*k, z+.045*k), (.042*k, z+.086*k)], 16, 'LampGlass', (x, y)); return g

# ---------------------------------------------------------------- the building
def s_body():
    m = M(); BR = 'StoneBrick'; R = random.Random(1874); X, Y = SX-ST, SY-ST; P1 = PX+PW; Dw, Dh = DOORS['room']
    hole = lambda c: rect(c, SLIT[0], SLIT[1], SLIT[2])      # outer walls, one piece per room so that each can have its own covering
    for sy, doors, wins in ((-1, [DOORS['front']], FRONT), (1, [], BACK)):
        a, b = sorted((sy*SY, sy*Y))
        for x0, x1 in ((-SX, -PX-PW/2), (-PX-PW/2, PX+PW/2), (PX+PW/2, SX)): m.prism(run(x0, x1, SC_, [d for d in doors if x0 < d[0] < x1]), a, b, 'Y', BR, [hole(x) for x in wins if x0 < x < x1])
        vent = [(.42*cos(2*pi*i/12), 4.75+.42*sin(2*pi*i/12)) for i in range(12)]; m.prism([(-SX, SC_), (SX, SC_), (SX, 3.66), (0, 7.09), (-SX, 3.66)], a, b, 'Y', 'BrickRed', [vent] if sy < 0 else [])
        if sy < 0:
            m.prism([(x*1.30, 4.75+(z-4.75)*1.30) for x, z in vent], -SY-.05, -SY+.06, 'Y', 'Stone', [vent]); [m.box(q-.016, q+.016, -SY+.12, -SY+.152, 4.30, 5.20, 'Iron') for q in (-.21, 0, .21)]
        for x in wins: s_window(m, x, sy)
    for sx in (-1, 1):
        a, b = sorted((sx*SX, sx*X)); dr = [DOORS['side']] if sx < 0 else []
        for y0, y1 in ((-Y, 0), (0, Y)): m.prism(run(y0, y1, SC_, [d for d in dr if y0 < d[0] < y1]), a, b, 'X', BR, [hole(y) for s, y in SLITS if s == sx and y0 < y < y1])
        for s, y in SLITS:
            if s == sx: s_window(m, y, 0, sx)
        for y in (-7.60, -.2, 7.60): m.prism([(sx*x, z) for x, z in ((SX-.05, -.3), (SX+.40, -.3), (SX+.40, 1.55), (SX+.16, 2.15), (SX+.16, 2.75), (SX-.05, 3.05))], y-.30, y+.30, 'Y', 'BrickRed'); m.prism([(sx*x, z) for x, z in ((SX-.02, 2.10), (SX+.44, 1.50), (SX+.44, 1.60), (SX-.02, 2.22))], y-.33, y+.33, 'Y', 'Stone')
        a, b = sorted((sx*PX, sx*P1)); [m.prism(run(y0, y1, SC_, [(c, Dw, Dh)]), a, b, 'X', BR) for y0, y1, c in ((-Y, 0, -4.0), (0, Y, 4.0))]                    # passage walls
        m.box(*sorted((sx*P1, sx*X)), -.18, .18, 0, SC_, BR)
        for c in (-4.0, 4.0): s_frame(m, 'X', c, Dw, Dh, a, b, R)
    # ---- stone at the foot of it, a step, and the frames of the outer doors
    for q in ((-SX-.10, -1.22, -SY-.10, -SY+.05), (1.22, SX+.10, -SY-.10, -SY+.05), (-SX-.10, SX+.10, SY-.05, SY+.10), (SX-.05, SX+.10, -SY, SY), (-SX-.10, -SX+.05, -SY, -4.86), (-SX-.10, -SX+.05, -3.14, SY)): m.box(*q, -.40, .34, 'Stone')
    m.box(-SX-.02, SX+.02, -SY-.02, SY+.02, -.40, .015, 'Stone')
    for i, (w, d, z) in enumerate(((1.55, 1.15, .035), (1.32, .55, .060))): m.box(-w, w, -SY-d, -SY+.02, -.3, z, 'Stone')
    m.box(-SX-.75, -SX+.02, -4.9, -3.1, -.3, .045, 'Stone'); s_frame(m, 'Y', 0, DOORS['front'][1], DOORS['front'][2], -SY, -Y, R, .16); s_frame(m, 'X', DOORS['side'][0], DOORS['side'][1], DOORS['side'][2], -SX, -X, R, .14)
    m.prism(rect(0, 2.70, 2.46, 2.60), -SY-.07, -SY+.04, 'Y', 'Stone'); m.prism(rect(-4.0, 1.96, 2.38, 2.54), -SX-.07, -SX+.04, 'X', 'Stone')
    # ---- roof: slates that have slipped, a ridge, boards along the gables
    k = (6.86-3.42)/SX; RT = 7.12; u = lambda x: RT-k*x; e = SX+.42
    m.prism([(-e, u(e)), (0, RT), (e, u(e)), (e, u(e)+.14), (0, RT+.18), (-e, u(e)+.14)], -SY-.42, SY+.42, 'Y', 'RoofSlate')
    for s in (-1, 1):
        sl = V((s, 0, -k)).normalized(); nn = V((s*k, 0, 1)).normalized()
        for _ in range(46):                     # single slates, lifted or slid
            t = R.uniform(.4, 9.2); y = R.uniform(-SY-.3, SY+.2); c = V((0, y, RT+.18))+sl*t+nn*.010; a = R.uniform(-.22, .22); w, h = .13, .19; d = (sl*cos(a)+V((0, 1, 0))*sin(a)).normalized(); q = nn.cross(d); lift = R.uniform(.004, .030); m.add([c-d*h-q*w, c-d*h+q*w, c+d*h+q*w+nn*lift, c+d*h-q*w+nn*lift]+[p+nn*.012 for p in (c-d*h-q*w, c-d*h+q*w, c+d*h+q*w+nn*lift, c+d*h-q*w+nn*lift)], [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'RoofSlate')
        for y in (-SY-.40, SY+.40): s_board(m, V((0, y, RT)), V((s*(e+.02), y, u(e+.02))), .24, .035, R, up=(0, 1, 0))
        m.box(*sorted((s*(e-.02), s*(e+.10))), -SY-.40, SY+.40, u(e)-.02, u(e)+.085, 'Iron'); m.tube([(s*(SX+.24), -SY+.16, u(e)), (s*(SX+.14), -SY+.16, u(e)-.35), (s*(SX+.14), -SY+.16, .25), (s*(SX+.24), -SY+.10, .10)], [.045]*4, 8, 'Iron')
    m.box(-.13, .13, -SY-.44, SY+.44, RT+.08, RT+.28, 'Stone')
    # ---- floors
    for q, k in (((-PX, PX, -Y, Y), 'FloorBoards'), ((-X, -P1, -Y, -.18), 'FloorBoards'), ((P1, X, -Y, -.18), 'FloorSlabs'), ((-X, -P1, .18, Y), 'FloorBoards'), ((P1, X, .18, Y), 'BrickRed')): m.box(*q, -.05, SF, k)
    for s in (-1, 1): [m.box(*sorted((s*PX, s*P1)), c-Dw/2, c+Dw/2, -.05, SF+.004, 'Wood') for c in (-4.0, 4.0)]
    m.box(-DOORS['front'][1]/2, DOORS['front'][1]/2, -SY, -Y, -.05, SF+.004, 'FloorSlabs'); m.box(-SX, -X, -4.67, -3.33, -.05, SF+.004, 'FloorSlabs')
    # ---- ceiling boards and the beams under them, tired of the weight
    for q, k in (((-X, P1, -Y, Y), 'Wood'), ((P1, X, -Y, .18), 'Wood'), ((P1, X, .18, Y), 'WoodTar')): m.box(*q, SC_, SC_+.08, k)
    for i, y in enumerate((-7.0, -5.05, -2.85, -1.15, 1.20, 2.75, 4.95, 6.85)):
        for x0, x1 in ((-X, -P1), (-PX, PX), (P1, X)):
            n = 8; sag = (.075 if x1-x0 > 4 else .018)*R.uniform(.5, 1.2); rs = []
            for j in range(n+1): t = j/n; z = SC_-.19-sag*sin(pi*t); w = .095+R.uniform(-.006, .006); rs.append([(x0+(x1-x0)*t, y-w, z), (x0+(x1-x0)*t, y+w, z+R.uniform(-.006, .006)), (x0+(x1-x0)*t, y+w, SC_+.01), (x0+(x1-x0)*t, y-w, SC_+.01)])
            tar = 'WoodTar' if x0 == P1 and y > 0 else 'Wood'; m.rings(rs, tar, True)
            if x1-x0 > 4:                       # a bracket at each end
                for x, s in ((x0, 1), (x1, -1)): m.prism([(x, SC_-.80), (x+s*.07, SC_-.80), (x+s*.52, SC_-.24), (x+s*.52, SC_-.16), (x, SC_-.16)], y-.055, y+.055, 'Y', tar)
    # one beam has split, and somebody has put a post under it
    s_at(m, 3.00, -5.05, SF); s_board(m, (0, 0, 0), (.03, 0, SC_-SF-.24), .15, .15, R, up=(0, 1, 0)); m.box(-.17, .17, -.12, .12, 0, .05, 'Wood'); m.box(-.24, .24, -.10, .10, SC_-SF-.31, SC_-SF-.23, 'Wood', True); m.xf = Matrix()
    # ---- the boiling room: black boards from floor to ceiling, tarred against the steam, and the chimney of its hearth
    hx, hy, hw = HEARTH; win = lambda c: (c, SLIT[0]+.03, SLIT[1]-.05, SLIT[2]+.01)
    s_clad(m, R, .18, Y, lambda u, z: (P1, u, z), (1, 0, 0), [(4.0, Dw+.13, 0, Dh+.12)], short=(3, 27)); s_clad(m, R, .18, Y, lambda u, z: (X, u, z), (-1, 0, 0), [win(y) for s, y in SLITS if s > 0 and y > 0]+[(hy, hw, 0, SC_)], short=(1,))
    s_clad(m, R, P1+.03, X-.03, lambda u, z: (u, Y, z), (0, -1, 0), [win(x) for x in BACK if x > 0]); s_clad(m, R, P1+.03, X-.03, lambda u, z: (u, .18, z), (0, 1, 0), short=(9, 10))
    m.box(hx-.36, hx+.36, hy-.36, hy+.36, SC_, 5.55, 'BrickRed'); m.box(hx-.44, hx+.44, hy-.44, hy+.44, 5.30, 5.42, 'BrickRed'); m.box(hx-.46, hx+.46, hy-.46, hy+.46, 5.55, 5.66, 'Stone'); [m.lathe([(.15, 5.64), (.13, 5.92), (.155, 5.95), (.155, 6.00), (.10, 6.00), (.09, 5.70)], 12, 'BrickRed', (hx, hy+q)) for q in (-.19, .19)]
    for s in (-1, 1):
        for y0, y1 in ((-Y, -4-Dw/2-.1), (-4+Dw/2+.1, 4-Dw/2-.1), (4+Dw/2+.1, Y)): m.box(*sorted((s*(PX-.022), s*PX)), y0, y1, SF, SF+.17, 'Wood', True)
    def room(p):
        x, y, z = p
        if not (abs(x) < X and abs(y) < Y and 0 < z < SC_+.02): return None
        if abs(x) < PX: return 'PlasterCream'
        if abs(x) < P1 or abs(y) < .18: return None
        return 'PlasterCream' if x < 0 else ('BrickRed' if y > 0 else 'Fieldstone')
    retint(m, BR, room, 'BrickRed')
    # ---- the sign, one chain longer than it was
    R2 = random.Random(4); m.xf = Matrix.Translation((0, -SY-.16, 3.06))@Matrix.Rotation(radians(-2.2), 4, 'Y')
    for z0, z1 in ((-.29, -.10), (-.095, .095), (.10, .29)): s_board(m, (-1.78, 0, (z0+z1)/2), (1.78, 0, (z0+z1)/2), z1-z0, .040, R2, up=(0, -1, 0))
    for x in (-1.5, 1.5): m.box(x-.035, x+.035, -.030, .030, -.31, .31, 'Iron'); [m.box(x-.012, x+.012, -.038, -.028, z-.012, z+.012, 'Iron') for z in (-.2, 0, .2)]
    text(m, 'STORAGE ROOM', .40, 0, -.030, -.125, .010, 'PetalPale', 'IMFeENrm28P.ttf', .006); m.xf = Matrix()
    for x, dz in ((-1.5, .055), (1.5, -.055)): s_ring(m, x, -SY, 3.62, .035); s_chain(m, (x, -SY-.045, 3.56), (x, -SY-.16, 3.37+dz*.9), 0)
    # ---- over each doorway in the passage, what is behind it
    for s, c, w in ((-1, -4.0, 'TOOLS'), (1, -4.0, 'EARTH'), (-1, 4.0, 'COFFINS'), (1, 4.0, 'PREPARATION')): m.xf = face(s*PX, c, -pi/2 if s > 0 else pi/2)@Matrix.Rotation(R2.uniform(-.03, .03), 4, 'Y'); s_board(m, (-.56, -.018, 2.78), (.56, -.018, 2.78), .21, .024, R2, up=(0, -1, 0)); text(m, w, .145, 0, -.031, 2.735, .003, 'PetalPale', 'IMFeENrm28P.ttf', .002); [m.box(x-.008, x+.008, -.038, -.028, 2.772, 2.788, 'Iron') for x in (-.51, .51)]; m.xf = Matrix()
    return m
def s_window(m, c, sy, sx=0):                   # bars, a worn sill outside and boards nailed over some
    w, z0, z1 = SLIT
    def B(u0, u1, d0, d1, a, b, mat, sw=False): (lambda s, O: m.box(*((u0, u1, *sorted((s*(O-d0), s*(O-d1)))) if sy else (*sorted((s*(O-d0), s*(O-d1))), u0, u1)), a, b, mat, sw))(sy or sx, SY if sy else SX)
    for q in (-.25, 0, .25): B(c+q-.014, c+q+.014, .15, .178, z0-.02, z1+.02, 'Iron')
    B(c-w/2, c+w/2, .155, .172, (z0+z1)/2-.012, (z0+z1)/2+.012, 'Iron'); B(c-w/2-.12, c+w/2+.12, -.07, .10, z0-.13, z0, 'Stone'); B(c-w/2-.14, c+w/2+.14, -.04, .06, z1, z1+.16, 'Stone'); B(c-w/2-.05, c+w/2+.05, ST-.06, ST+.03, z0-.045, z0+.004, 'Wood', True)
def s_frame(m, ax, c, w, h, a, b, R, d=.11):    # timber round a doorway: posts that have shifted, a heavy lintel
    Q = lambda u0, u1, z0, z1, e=0: m.box(*((u0, u1, a-.035-e, b+.035+e) if ax == 'Y' else (a-.035-e, b+.035+e, u0, u1)), z0, z1, 'Wood')
    Q(c-w/2-.06, c-w/2+d-.06, 0, h+.02); Q(c+w/2-d+.06, c+w/2+.06, 0, h+.02); Q(c-w/2-.13, c+w/2+.13, h-.04, h+.13, .012)

def s_leaf(w, h, sg, R, name):                  # a door of planks. Pivot at its hinge, on the floor; sg: which way it reaches
    m = M(); n = max(4, round(w/.19)); q = lambda a, b: sorted((sg*a, sg*b))
    for i in range(n): a, b = w*i/n+.002, w*(i+1)/n-.002; m.box(*q(a, b), -.022+R.uniform(-.002, .002), .022+R.uniform(-.002, .002), .012+R.uniform(0, .018), h-R.uniform(.004, .012), 'Wood')
    for z in (.26, h/2+.02, h-.30): m.box(*q(.03, w-.03), .020, .050, z, z+.13, 'Wood', True)
    s_ = .050; m.prism([(sg*x, z) for x, z in ((.06, .39), (.20, .39), (w-.06, h/2+.02), (w-.20, h/2+.02))], .021, .046, 'Y', 'Wood')
    for z in (.30, h-.255): m.prism([(sg*x, zz) for x, zz in ((-.01, z-.028), (w*.72, z-.018), (w*.80, z), (w*.72, z+.018), (-.01, z+.028))], -.034, -.020, 'Y', 'Iron'); m.lathe([(.017, z-.045), (.017, z+.045)], 8, 'Iron', (0, -.026)); [m.box(*q(x-.009, x+.009), -.040, -.032, z-.009, z+.009, 'Iron') for x in (.10, .30, w*.60)]
    hz = 1.06; m.box(*q(w-.155, w-.065), -.030, -.020, hz-.12, hz+.09, 'Iron'); m.box(*q(w-.155, w-.065), .020, .030, hz-.12, hz+.09, 'Iron'); m.box(*q(w-.116, w-.104), -.0335, -.029, hz-.085, hz-.045, 'Rubber')
    for y in (-.042, .042): hoop(m, [(sg*(w-.11)+.042*sin(a), y+(-.010 if y < 0 else .010)*(1-cos(a))*.5, hz-.012+.042*cos(a)) for a in [2*pi*i/14 for i in range(14)]], .0062, 6, 'Iron'); m.lathe([(.011, hz+.022), (.011, hz+.040)], 6, 'Iron', (sg*(w-.11), y*.86))
    return obj(m.mesh(name, .002))

# ---------------------------------------------------------------- the rooms
def s_tools():
    m = M(); R = random.Random(3); Y = -.18
    for z in (1.62, 1.02): s_board(m, (-7.15, Y-.020, z), (-2.75, Y-.020, z), .16, .040, R, up=(0, -1, 0))
    row = [(-6.90, 's0'), (-6.35, 'p0'), (-5.80, 's1'), (-5.28, 'r'), (-4.72, None), (-4.18, 'p1'), (-3.62, 'h'), (-3.10, 's2')]
    for x, k in row:
        for q in (-.055, .055): s_peg(m, x+q, Y-.035, 1.62 if k != 'h' and k != 's2' else 1.02)
        if not k: continue
        o = {'s0': 1.045, 's1': 1.31, 's2': .62, 'p0': .95, 'p1': .95, 'r': 1.44, 'h': .90}[k]; peg = 1.62 if k not in ('h', 's2') else 1.02; flip = k[0] == 'p'
        s_at(m, x, Y-.115, peg+.045-(o if k != 's0' else 1.10)+(.06 if k == 's0' else .02), 0, radians(-1.5), radians(R.uniform(-2.5, 2.5)))
        if flip: m.xf = Matrix.Translation((x, Y-.105, peg+.145))@Matrix.Rotation(pi, 4, 'Y')@Matrix.Rotation(R.uniform(-.04, .04), 4, 'Y')
        {'s': lambda: s_spade(m, R, int(k[1])), 'p': lambda: s_pick(m, R, k == 'p1'), 'r': lambda: s_rake(m, R), 'h': lambda: s_sledge(m, R)}[k[0]](); m.xf = Matrix()
    # ropes, and the straps a coffin is let down on, on the wall towards the passage
    xw = -PX-PW; s_board(m, (xw-.02, -2.75, 1.92), (xw-.02, -.55, 1.92), .14, .036, R, up=(-1, 0, 0))
    for y, r0, t in ((-2.45, .17, 5), (-1.95, .14, 6)): s_peg(m, xw-.035, y, 1.92, (-1, 0, 0)); s_coil(m, (xw-.045, y, 1.95), r0, t, .0125, R, (-1, 0, 0))
    for y in (-1.45, -1.28, -.90): s_peg(m, xw-.035, y, 1.92, (-1, 0, 0)); d = .050+.02*(y == -1.28); l = R.uniform(.85, 1.15); s_band(m, [(xw-d, y, 1.96-l), (xw-d, y, 1.90), (xw-d-.012, y, 1.965), (xw-d-.045, y, 1.90), (xw-d-.050, y+.01, 1.96-l*.86)], .062, .006, (0, 1, 0)); m.box(xw-d-.066, xw-d-.040, y-.040, y+.050, 1.96-l*.88, 1.96-l*.88+.012, 'Iron')
    # bench with a vice, and what was being sharpened on it
    s_at(m, -2.60, -6.35, 0, -pi/2); w = .98
    for i in range(3): s_board(m, (-w, -.30+i*.215, .90), (w, -.30+i*.215, .90), .205, .055, R)
    for x in (-w+.10, w-.10):
        for y in (-.30, .22): s_board(m, (x, y, SF), (x, y, .875), .09, .09, R, up=(0, 1, 0))
        s_board(m, (x, -.30, .30), (x, .22, .30), .09, .04, R)
    s_board(m, (-w+.05, -.04, .345), (w-.05, -.04, .345), .46, .03, R); m.box(-w, w, -.33, -.29, .74, .87, 'Wood', True)
    m.box(-.72, -.52, -.46, -.33, .80, .96, 'Iron'); m.box(-.72, -.52, -.34, -.22, .925, 1.03, 'Iron'); m.box(-.70, -.54, -.405, -.375, .955, 1.03, 'Iron'); m.tube([(-.62, -.52, .87), (-.62, -.34, .87)], [.014, .014], 8, 'Chrome'); m.tube([(-.74, -.53, .84), (-.50, -.53, .90)], [.008, .008], 6, 'Iron')
    o = m.xf; m.xf = o@Matrix.Translation((.12, -.03, .935))@Matrix.Rotation(1.35, 4, 'Z')@Matrix.Rotation(-pi/2, 4, 'X')@Matrix.Translation((0, 0, -.15)); s_spade(m, R, 2); m.xf = o; m.box(-.18, .04, .12, .18, .930, .965, 'Stone'); m.box(.52, .86, -.10, -.02, .928, .950, 'Wood', True); m.prism([(.30, .94), (.56, .935), (.56, .985), (.32, .955)], -.063, -.060, 'Y', 'ShovelSteel')
    m.lathe([(.040, .928), (.044, .945), (.036, .960), (.036, 1.03), (.014, 1.05), (.013, 1.075)], 12, 'BottleGlass', (.74, .18)); m.xf = Matrix.Identity(4); candle(m, -2.42, -5.62, .928, .07, .024); s_bucket(m, -2.62, -6.9, .36, .11, .16, .4); m.xf = Matrix()
    # the grindstone
    s_at(m, -7.75, -6.75, SF, .35)
    for s in (-1, 1): [s_board(m, (s*.13, y0, 0), (s*.13, y1, .62), .085, .055, R, up=(1, 0, 0)) for y0, y1 in ((-.36, -.05), (.36, .05))]; s_board(m, (s*.13, -.40, .60), (s*.13, .40, .60), .09, .06, R, up=(1, 0, 0))
    m.prism([(.285*cos(2*pi*i/26)*(1+.006*sin(i*3)), .66+.285*sin(2*pi*i/26)*(1+.006*sin(i*2.3))) for i in range(26)], -.045, .045, 'X', 'Stone'); m.tube([(-.22, 0, .66), (.24, 0, .66)], [.016, .016], 8, 'Iron'); m.tube([(.24, 0, .66), (.25, 0, .66), (.25, -.02, .50), (.30, -.02, .50), (.38, -.02, .50)], [.012, .012, .012, .014, .016], 7, 'Iron'); m.box(-.10, .10, -.22, .22, .30, .33, 'Wood'); m.box(-.10, .10, -.22, -.20, .33, .42, 'Wood'); m.xf = Matrix()
    # planks for shoring up a grave, leaning by the side door, and one that has slid down
    for i in range(5): s_board(m, (-8.34+.06*i, -2.62+.10*i, SF), (-8.70+.02*i, -2.55+.10*i, 2.15-.17*(i % 3)), .17, .030, R, up=(1, 0, .15))
    s_board(m, (-7.6, -1.9, SF+.02), (-6.1, -2.25, SF+.02), .17, .03, R)
    # his spade lies where he let go of it, and his lunch tin
    s_at(m, -6.95, -1.28, SF+.035, radians(-112), -pi/2); s_spade(m, R, 0); m.xf = Matrix(); s_at(m, -7.72, -.55, SF, .3); m.box(-.10, .10, -.065, .065, 0, .085, 'Iron'); m.box(-.104, .104, -.069, .069, .085, .100, 'Iron'); m.lathe([(.032, 0), (.034, .01), (.034, .15), (.018, .17), (.018, .19)], 10, 'Chrome', (.20, .02)); m.xf = Matrix()
    dust(m, R, 26, (-8.3, -3.0, -7.3, -.5), 'Stone', .010, .026); return obj(m.mesh('StorageRoom_Tools')), []
def dust(m, R, n, box, mat, a, b, z=SF):        # crumbs on the floor
    for _ in range(n): s_stone(m, (R.uniform(box[0], box[1]), R.uniform(box[2], box[3]), z+.004), R.uniform(a, b), R, mat)
HEAPS = [(7.15, -1.35, 1.05, 1.9, 1.5), (7.30, -6.85, .92, 1.75, 1.35), (5.60, -1.05, .55, 1.3, 1.0)]      # x, y, height, and how wide it lies
def s_earth_h(x, y):                            # the top of the grave soil in the earth store
    z = 0
    for cx, cy, h, a, b in HEAPS: r = math.hypot((x-cx)/a, (y-cy)/b); z = max(z, h*max(0, 1-r**1.25)) if z == 0 else max(z, h*max(0, 1-r**1.25))+.25*min(z, h*max(0, 1-r**1.25))
    n = noise.noise(V((x*2.1, y*2.1, 5)))*.14+noise.noise(V((x*5.5, y*5.5, 9)))*.055+noise.noise(V((x*13, y*13, 2)))*.022; return SF-.03+(z+n*min(1, z*3.2) if z > .004 else 0)
def s_earth():
    m = M(); R = random.Random(5); X, Y = SX-ST-.01, -.19; s_heap(m, 3.9, X, -3.0, Y, s_earth_h); s_heap(m, 5.3, X, -SY+ST+.01, -5.3, s_earth_h)
    for _ in range(120):                        # clods, stones, and roots that came up with it
        x, y = R.uniform(4.2, X-.1), R.choice((R.uniform(-3.0, Y-.1), R.uniform(-7.7, -5.5))); z = s_earth_h(x, y)
        if z > SF-.01 or R.random() < .25: s_stone(m, (x, y, max(z, SF)+.005), R.choice((.018, .026, .040, .060))*R.uniform(.8, 1.2), R, 'Dirt' if R.random() < .72 else 'Stone')
    for _ in range(26): x, y = R.uniform(5.4, X-.3), R.choice((R.uniform(-2.4, -.5), R.uniform(-7.5, -6.0))); z = s_earth_h(x, y); a = R.uniform(0, 6.3); l = R.uniform(.10, .34); m.tube([(x, y, z-.04), (x+cos(a)*l*.3, y+sin(a)*l*.3, z+.05), (x+cos(a)*l*.7, y+sin(a)*l*.7, z+R.uniform(.02, .09)), (x+cos(a+.5)*l, y+sin(a+.5)*l, z+R.uniform(-.03, .08))], [.007, .006, .004, .0015], 5, 'Bark')
    # boards that hold the first heap back, one pushed out by the weight
    for x in (5.05, 6.55, 8.10): s_board(m, (x, -3.02, SF), (x+R.uniform(-.03, .03), -3.00, .78), .09, .075, R, up=(0, 1, 0))
    for z, a, b, o in ((.17, 5.0, 8.78, 0), (.38, 5.0, 8.78, -.02), (.58, 5.6, 8.78, .01)): s_board(m, (a, -2.94+o, z), (b, -2.94, z), .19, .03, R, up=(0, 1, 0))
    # the barrow
    s_at(m, 3.95, -6.05, SF, radians(24)); T = .30
    bot, top = [(-.26, -.42), (.26, -.42), (.20, .36), (-.20, .36)], [(-.42, -.56), (.42, -.56), (.31, .50), (-.31, .50)]; zb, zt = .36, .66
    for i in range(4):                          # two boards to a side
        a, b, c, d = V((*bot[i], zb)), V((*bot[(i+1) % 4], zb)), V((*top[(i+1) % 4], zt)), V((*top[i], zt)); nn = (b-a).cross(d-a).normalized()
        for f0, f1 in ((0, .49), (.51, 1)): P = [a.lerp(d, f0), b.lerp(c, f0), b.lerp(c, f1), a.lerp(d, f1)]; m.rings([[p for p in P], [p+nn*.022 for p in P]], 'Wood', True)
    m.prism(bot, zb-.02, zb+.004, 'Z', 'Wood')
    for s in (-1, 1): s_board(m, (s*.34, -1.20, .58), (s*.10, .92, .27), .075, .055, R, up=(1, 0, 0)); m.tube([(s*.345, -1.28, .592), (s*.335, -1.08, .565)], [.019, .024], 8, 'Wood'); s_board(m, (s*.31, -.40, .02), (s*.285, -.36, .46), .07, .05, R, up=(1, 0, 0))
    wc = V((0, .80, .27)); rr = .27; tt = lambda q, x: [V((x, wc.y+q*cos(2*pi*i/24), wc.z+q*sin(2*pi*i/24))) for i in range(24)]; m.prism([(p.y, p.z) for p in tt(rr, 0)], -.026, .026, 'X', 'Wood', holes=[[(p.y, p.z) for p in tt(rr-.05, 0)]]); m.prism([(p.y, p.z) for p in tt(rr+.007, 0)], -.029, .029, 'X', 'Iron', holes=[[(p.y, p.z) for p in tt(rr-.001, 0)]]); m.prism([(wc.y+.05*cos(2*pi*i/10), wc.z+.05*sin(2*pi*i/10)) for i in range(10)], -.06, .06, 'X', 'Wood'); m.tube([(-.13, wc.y, wc.z), (.13, wc.y, wc.z)], [.014, .014], 7, 'Iron')
    for i in range(8): a = 2*pi*i/8+.2; m.tube([wc+V((0, cos(a), sin(a)))*.04, wc+V((0, cos(a), sin(a)))*(rr-.045)], [.016, .012], 6, 'Wood')
    o = m.xf; hh = lambda x, y: .50+.26*max(0, 1-math.hypot(x/.42, (y+.02)/.58)**1.6)+.05*noise.noise(V((x*9, y*9, 4))); m.xf = o; s_heap(m, -.30, .30, -.47, .42, hh, 'Dirt', .05, .40); m.xf = o@Matrix.Translation((.05, -.05, .52))@Matrix.Rotation(.5, 4, 'Z')@Matrix.Rotation(radians(28), 4, 'Y')@Matrix.Translation((0, 0, -.02)); s_spade(m, R, 1); m.xf = Matrix()
    # crosses for those who haven't got a stone yet, stones for those who have paid
    for i, (x, h) in enumerate(((2.55, 1.05), (2.78, 1.20), (3.02, .92), (3.24, 1.12))): s_at(m, x, -.36-.05*i, SF, R.uniform(-.1, .1), radians(-9-2*i), radians(R.uniform(-7, 7))); s_cross(m, h, .085, .030, R)
    s_at(m, 2.42, -2.05, SF, pi/2, radians(-10)); m.prism(roundtop(.56, .62), -.05, .05, 'Y', 'Stone'); s_at(m, 2.60, -2.00, SF, pi/2+.05, radians(-15)); m.prism([(-.25, 0), (.25, 0), (.25, .60), (.10, .78), (-.08, .70), (-.25, .74)], -.045, .045, 'Y', 'Stone'); m.xf = Matrix()
    # a sieve against the wall, buckets, bars
    s_at(m, 2.34, -6.6, SF, pi/2, radians(-14)); m.box(-.42, -.37, -.04, .04, 0, 1.05, 'Wood'); m.box(.37, .42, -.04, .04, 0, 1.05, 'Wood'); m.box(-.42, .42, -.04, .04, 0, .05, 'Wood', True); m.box(-.42, .42, -.04, .04, 1.0, 1.05, 'Wood', True); [m.box(-.37+.74*i/22-.0025, -.37+.74*i/22+.0025, -.003, .003, .04, 1.01, 'Iron') for i in range(1, 22) if i not in (9, 10)]; [m.box(-.38, .38, -.0055, .0005, .05+.95*i/26-.0022, .05+.95*i/26+.0022, 'Iron') for i in range(1, 26)]; m.xf = Matrix()
    s_bucket(m, 2.50, -5.66, SF, .165, .30, .5, 'Dirt'); s_bucket(m, 2.95, -5.66, SF+.155, .165, .30, 1.1, None, radians(88)); s_bucket(m, 5.05, -6.95, SF, .165, .30, 2.0)
    for i in range(3): m.tube([(2.30+.05*i, -2.75+.09*i, SF), (2.22+.01*i, -2.80+.09*i, 1.45-.1*i)], [.013, .013], 7, 'Iron')
    dust(m, R, 90, (2.5, 8.3, -5.3, -3.2), 'Dirt', .008, .030); o = obj(m.mesh('StorageRoom_Earth'))
    S = [s_sack(3.05, -7.30, SF, .15, 1), s_sack(3.95, -7.38, SF, -.08, 2), s_sack(4.62, -7.25, SF, 1.45, 3, .74), s_sack(3.45, -7.34, SF+.27, .05, 4), s_sack(2.58, -6.98, SF, 1.2, 6, .70, .20, up=True)]
    terrain(o); return o, S
def terrain(o):                                 # earth is shaded smooth, and its texture laid on from above in one piece
    L = o.data.uv_layers[0].data
    for p in o.data.polygons:
        if o.data.materials[p.material_index].name == 'Dirt':
            p.use_smooth = True
            for li, vi in zip(p.loop_indices, p.vertices): v = o.data.vertices[vi].co; L[li].uv = (v.x/TILE['Dirt'], v.y/TILE['Dirt'])
def s_coffins():
    m = M(); R = random.Random(7); X, Y = -SX+ST, SY-ST; P1 = -PX-PW
    # the rack along the back wall: two high, two long
    for x in (-8.62, -6.42, -4.22):
        for y in (Y-.12, Y-.98): s_board(m, (x, y, SF), (x, y, 2.28), .10, .09, R, up=(0, 1, 0))
        for z in (.34, 1.22): s_board(m, (x, Y-1.03, z), (x, Y-.06, z), .11, .05, R, up=(1, 0, 0))
    for z in (.42, 1.30):
        for y in (Y-.22, Y-.48, Y-.74, Y-.94): s_board(m, (-8.68, y, z), (-4.16, y, z), .17, .034, R)
    for x, z, k, a in ((-7.52, .44, 1, 0), (-5.32, .44, .96, .02), (-7.50, 1.32, .98, -.01), (-5.35, 1.32, 1, .015)): s_at(m, x, Y-.56, z, pi/2+a); s_coffin(m, R, 2.02*k, .35*k)
    m.xf = Matrix()
    # two that stand against the side wall. One isn't quite shut
    m.xf = Matrix.Translation((X+.13, 4.72, SF+1.00))@Matrix.Rotation(pi/2, 4, 'Z')@Matrix.Rotation(radians(83), 4, 'X'); s_coffin(m, R)
    m.xf = Matrix.Translation((X+.13, 5.66, SF+1.02))@Matrix.Rotation(pi/2, 4, 'Z')@Matrix.Rotation(radians(82), 4, 'X'); base = m.xf.copy(); s_coffin(m, R, lid=False); m.xf = base@Matrix.Translation((-.35, 0, .372))@Matrix.Rotation(radians(-17), 4, 'Y')@Matrix.Translation((.35, 0, 0)); s_lid(m, R); m.xf = Matrix()
    # the open one, on two trestles
    cx, cy = -5.30, 4.30
    for y in (-.62, .62):
        s_board(m, (cx-.44, cy+y, .355), (cx+.44, cy+y, .355), .10, .09, R)
        for sx in (-1, 1): [s_board(m, (cx+sx*.34, cy+y+sy*.17, SF), (cx+sx*.34, cy+y+sy*.02, .33), .065, .035, R, up=(1, 0, 0)) for sy in (-1, 1)]
    s_at(m, cx, cy, .405); s_coffin(m, R, 2.04, .37, .40, lid=False); m.xf = Matrix()
    # its lid leans on the wall behind, the inside out
    m.xf = Matrix.Translation((-3.10, Y-.30, SF+1.01))@Matrix.Rotation(radians(-2), 4, 'Y')@Matrix.Rotation(radians(90-12), 4, 'X')@Matrix.Rotation(pi, 4, 'Y'); s_lid(m, R, 2.04, .37, plate=False, clawed=True); m.xf = Matrix()
    # a child's, painted white once, on a box by itself. Somebody left flowers
    s_board(m, (-3.62, .62, .20), (-2.50, .62, .20), .44, .26, R); s_at(m, -3.06, .62, .335, pi/2+.04); k0 = len(m.m); s_coffin(m, R, 1.02, .19, .22); [m.m.__setitem__(i, 'PetalPale') for i in range(k0, len(m.m)) if m.m[i] == 'Wood']; m.xf = Matrix()
    for i in range(7): a = R.uniform(-.5, .5); p = V((-3.16+i*.020, .60+R.uniform(-.03, .03), .592)); d = V((cos(a), sin(a)*.6, 0)); m.tube([p-d*.13, p, p+d*.10+V((0, 0, .008))], [.0022, .0022, .0018], 4, 'StemDead'); q = p+d*.11+V((0, 0, .010)); [m.tube([q, q+V((cos(b)*.010+d.x*.008, sin(b)*.010, .006)), q+V((cos(b)*.020+d.x*.014, sin(b)*.020, .001))], [.0015, .0058, .001], 4, 'PetalDead') for b in [2*pi*j/5+i for j in range(5)]]
    candle(m, -2.58, .46, .33, .10, .026); candle(m, -2.52, .74, .33, .05, .022)
    # where they are made: boards on a horse, a saw stuck in one, shavings
    for x in (-7.55, -6.55): s_board(m, (x, 2.55, .70), (x, 3.15, .70), .09, .08, R); [s_board(m, (x+s*.20, y, SF), (x+s*.02, y, .67), .06, .035, R, up=(0, 1, 0)) for s in (-1, 1) for y in (2.66, 3.04)]
    for i, y in enumerate((2.66, 2.90, 3.12)): s_board(m, (-8.0+.1*i, y, .756), (-6.0+.13*i, y+.02, .756), .20, .026, R)
    m.xf = Matrix.Translation((-6.25, 2.72, .80))@Matrix.Rotation(radians(12), 4, 'Z')@Matrix.Rotation(radians(-24), 4, 'Y'); m.prism([(-.10, -.03), (.44, -.015), (.44, .035), (-.10, .10)], -.0012, .0012, 'Y', 'ShovelSteel'); [m.prism([(.0+i*.02-.10, -.030+i*.00055), (.010+i*.02-.10, -.038+i*.00055), (.020+i*.02-.10, -.030+i*.00055)], -.0010, .0010, 'Y', 'ShovelSteel') for i in range(27)]; m.prism([(-.24, .00), (-.10, -.035), (-.08, .10), (-.13, .13), (-.24, .09)], -.012, .012, 'Y', 'Wood', holes=[[(-.20, .025), (-.15, .015), (-.14, .075), (-.20, .065)]]); m.xf = Matrix()
    s_at(m, -7.35, 2.92, .770, .2); m.box(-.14, .14, -.030, .030, 0, .055, 'Wood', True); m.prism([(-.02, .05), (.03, .05), (.00, .12), (-.03, .12)], -.018, .018, 'Y', 'Wood'); m.tube([(.10, 0, .05), (.115, 0, .085), (.10, 0, .11)], [.012, .012, .010], 6, 'Wood'); m.box(-.005, .000, -.016, .016, .03, .135, 'ShovelSteel'); m.xf = Matrix()
    for i in range(70):                         # shavings
        x, y = R.gauss(-7.0, .45), R.gauss(2.75, .35); a = R.uniform(0, 6.3); r = R.uniform(.010, .020); t = R.uniform(.9, 1.7)*2*pi; u = V((cos(a), sin(a), 0)); w = V((-sin(a), cos(a), 0))*R.uniform(.008, .016); y = max(.3, y); P = [V((x, y, SF+r*.9))+u*(r*(1+.22*k/10)*cos(t*k/10))+V((0, 0, r*(.9+.12*k/10)*sin(t*k/10))) for k in range(11)]; m.add([p-w for p in P]+[p+w for p in P]+[p-w+V((0, 0, .0012)) for p in P]+[p+w+V((0, 0, .0012)) for p in P], [q for k in range(10) for q in ([k, k+1, k+12, k+11], [k+22, k+33, k+34, k+23])], 'PetalPale')
    dust(m, R, 20, (-8.3, -2.6, .5, 7.0), 'Wood', .008, .020); return obj(m.mesh('StorageRoom_Coffins')), []
# ---------------------------------------------------------------- the boiling room, called PREPARATION over its door. Before there was a mortuary the dead were boiled here until only their bones were left
SLAB = (5.50, 4.40)                             # the table; its top is at .915: strapped() in skeleton.py lies on it
HEARTH = (8.40, 4.80, 1.86)                     # the chimney over it, and how wide it is: it fits between the two windows
COPPER = (8.14, 4.80)                           # the cauldron
def s_prep():
    m = M(); R = random.Random(9); X, Y = SX-ST, SY-ST; P1 = PX+PW; cx, cy = SLAB
    # the table: planks as thick as a hand, dark with what has run into them, on legs that don't give
    for i in range(5): x0 = cx-.62+i*.248; d = R.uniform(0, .004); e = R.uniform(-.015, .015); m.box(x0+.003, x0+.245, cy-1.23+e, cy+1.23+e, .825-d, .915-d, 'WoodBlood')
    for y in (-1.02, 0, 1.02): m.box(cx-.58, cx+.58, cy+y-.07, cy+y+.07, .74, .826, 'WoodBlood')
    for y in (-.98, .98):
        for x in (-.47, .47): m.prism([(cx+x-.085, .745), (cx+x+.085, .745), (cx+x*1.06+.075, SF-.01), (cx+x*1.06-.075, SF-.01)], cy+y-.08, cy+y+.08, 'Y', 'WoodBlood')
        m.box(cx-.46, cx+.46, cy+y-.035, cy+y+.035, .24, .36, 'WoodBlood')
    m.box(cx-.05, cx+.05, cy-1.10, cy+1.10, .25, .35, 'WoodBlood')
    for s in (-1, 1):                           # iron round the corners
        for y in (-1.19, 1.19): m.box(cx+s*.622-.006, cx+s*.622+.006, cy+y-.045, cy+y+.045, .815, .912, 'Iron'); [m.box(cx+s*.628-.007, cx+s*.628+.007, cy+y-.011, cy+y+.011, z-.011, z+.011, 'Iron') for z in (.84, .885)]
    s_bucket(m, cx+.34, cy-1.50, SF, .17, .31, .7)
    s_hearth(m, R)
    # ---- under the masks: a nail for each, and a slip of paper with its number. One nail is still free
    for x, z, n in MASKS: m.tube([(x, Y-.03, z+.150), (x, Y-.075, z+.156)], [.0045, .006], 6, 'Iron'); a = R.uniform(-.06, .06); m.xf = Matrix.Translation((x+R.uniform(-.02, .02), Y-.0345, z-.190))@Matrix.Rotation(a, 4, 'Y'); m.box(-.036, .036, -.0015, .0015, -.018, .018, 'Paper'); m.xf = Matrix()
    # ---- the bench along the near wall, and the irons over it
    bx, by = 5.05, .50
    for i, y in enumerate((-.19, .02, .22)): s_board(m, (bx-1.15+.02*i, by+y, .875), (bx+1.15-.03*i, by+y, .875), .20, .060, R, 'WoodBlood', (0, 0, 1), .003)
    for x in (-1.0, 0, 1.0): [s_board(m, (bx+x, by+y, SF-.01), (bx+x, by+y, .846), .095, .095, R, 'WoodTar', (0, 1, 0)) for y in (-.20, .22)]; s_board(m, (bx+x, by-.22, .30), (bx+x, by+.24, .30), .09, .045, R, 'WoodTar')
    for y in (-.10, .12): s_board(m, (bx-1.05, by+y, .345), (bx+1.05, by+y, .345), .20, .028, R, 'WoodTar')
    rail = 1.86; s_board(m, (bx-1.35, .235, rail), (bx+1.35, .235, rail), .15, .040, R, 'Wood', (0, 1, 0)); Yr = .262
    def hang(x, f): s_peg(m, x, .25, rail, (0, 1, 0)); m.xf = Matrix.Translation((x, Yr+.085, rail))@Matrix.Rotation(R.uniform(-.05, .05), 4, 'Y'); f(); m.xf = Matrix()
    eye = lambda r=.020: hoop(m, [(r*sin(a), 0, -r+r*cos(a)+.012) for a in [2*pi*i/12 for i in range(12)]], .0042, 5, 'Iron')
    def ladle(l, r, holes=False):
        eye(); m.tube([(0, 0, -.03), (.002, .004, -l*.5), (0, 0, -l), (0, .010, -l-.03)], [.0060, .0068, .0075, .0075], 7, 'Iron'); c = V((0, .016+r*(.9 if not holes else .25), -l-.05)); n = 18
        prof = [(r, .0), (r*1.03, .002), (r*.90, -r*.42), (r*.52, -r*.70), (.004, -r*.78), (.004, -r*.70), (r*.48, -r*.62), (r*.84, -r*.38)] if not holes else [(r, .004), (r*1.02, .0), (r*.60, -.014), (.004, -.018), (.004, -.014), (r*.58, -.010)]
        q = m.xf; m.xf = q@Matrix.Translation(c)@Matrix.Rotation(radians(-62 if holes else -12), 4, 'X'); m.rings([[(a*cos(2*pi*i/n), a*sin(2*pi*i/n), b) for i in range(n)] for a, b in prof], 'Copper' if not holes else 'Iron')
        if holes: [m.lathe([(.0045, .0), (.0045, .0052)], 6, 'Rubber', (b*cos(a), b*sin(a))) for b in (r*.30, r*.62) for a in [2*pi*k/(5 if b < r*.5 else 9) for k in range(5 if b < r*.5 else 9)]]
        m.xf = q
    def hook(l, big=1): eye(); m.tube([(0, 0, -.03), (0, 0, -l)], [.0085*big, .0085*big], 8, 'Iron'); m.tube([(0, 0, -l+.01), (0, .004, -l-.05*big), (0, .035*big, -l-.095*big), (0, .078*big, -l-.085*big), (0, .096*big, -l-.045*big), (0, .088*big, -l+.006*big)], [.0085*big, .0092*big, .0092*big, .0080*big, .0055*big, .0010], 8, 'ShovelSteel')
    def blade(w, h, back=.004): eye(.016); m.rings([[(-.013, -.010, z), (.013, -.010, z), (.013, .010, z), (-.013, .010, z)] for z in (-.035, -.10, -.15)], 'WoodBlood'); m.prism([(-.016, -.15), (.016, -.15), (w, -.17), (w*1.04, -.15-h*.55), (w*.94, -.15-h), (-.020, -.15-h*.97)], -back/2, back/2, 'Y', 'ShovelSteel')
    def tongs(l):
        for s in (-1, 1): m.tube([(s*.030, 0, .02), (s*.026, 0, -l*.45), (0, s*.005, -l*.58), (-s*.055, 0, -l*.80), (-s*.020, 0, -l)], [.0060, .0065, .0080, .0070, .0055], 7, 'Iron')
        m.tube([(0, -.014, -l*.58), (0, .014, -l*.58)], [.010, .010], 8, 'Iron')
    for x, f in ((-1.22, lambda: ladle(.52, .075)), (-.96, lambda: ladle(.60, .085, True)), (-.68, lambda: hook(.34, 1.15)), (-.44, lambda: hook(.26)), (-.16, lambda: blade(.105, .24)), (.12, lambda: blade(.050, .36)), (.38, lambda: tongs(.56)), (.66, lambda: hook(.40, 1.3)), (.94, lambda: ladle(.44, .062)), (1.20, lambda: blade(.085, .17))): hang(bx+x, f)
    # on the bench: a saw, knives, a steel, a bowl of wet plaster gone hard, and the last face, still without its nail
    T = .906; lay_ = lambda x, y, a: Matrix.Translation((bx+x, by+y, T))@Matrix.Rotation(a, 4, 'Z')
    m.xf = lay_(-.82, .02, .25); m.prism([(-.05, -.030), (.46, -.045), (.47, .030), (-.05, .050)], .004, .0065, 'Z', 'ShovelSteel'); [m.prism([(-.03+i*.018, -.0305-i*.0005), (-.021+i*.018, -.0385-i*.0005), (-.012+i*.018, -.0308-i*.0005)], .004, .0065, 'Z', 'ShovelSteel') for i in range(27)]; m.prism([(-.19, -.040), (-.05, -.045), (-.03, .050), (-.08, .070), (-.19, .055)], -.002, .020, 'Z', 'WoodBlood', holes=[[(-.155, -.012), (-.100, -.016), (-.095, .030), (-.155, .028)]])
    for x, y, a, l, w in ((-.24, -.10, 1.50, .24, .026), (-.14, -.06, 1.62, .17, .018), (-.05, -.12, 1.44, .30, .038)): m.xf = lay_(x, y, a); m.rings([[(q, -.011, .002), (q, .011, .002), (q, .009, .020), (q, -.009, .020)] for q in (-.12, -.06, 0)], 'WoodBlood'); m.prism([(0, -.008), (l*.75, -w*.5), (l, w*.35), (l*.6, w*.55), (0, .012)], .008, .0105, 'Z', 'ShovelSteel')
    m.xf = Matrix(); m.lathe([(.075, T), (.135, T+.045), (.158, T+.095), (.164, T+.098), (.150, T+.094), (.128, T+.050)], 22, 'Enamel' if 'Enamel' in MATS else 'Porcelain', (bx+.30, by+.02)); s_heap(m, bx+.30-.14, bx+.30+.14, by+.02-.14, by+.02+.14, lambda x, y: T+.072+.020*noise.noise(V((x*22, y*22, 3))) if math.hypot(x-bx-.30, y-by-.02) < .136 else 0, 'Limestone', .025, T+.03); s_board(m, (bx+.26, by+.02, T+.07), (bx+.44, by+.16, T+.21), .030, .008, R, 'Wood')
    candle(m, bx+1.02, by-.10, T, .10, .026); candle(m, bx+.93, by-.18, T, .05, .022); candle(m, bx-1.06, by-.14, T, .07, .024)
    for x, a in ((-.55, .2), (-.30, -.3)): m.lathe([(.060, .36), (.075, .40), (.078, .50), (.060, .56), (.064, .585), (.052, .585)], 14, 'Enamel' if 'Enamel' in MATS else 'Porcelain', (bx+x, by+a*.2))
    m.box(bx+.20, bx+.85, by-.17, by+.20, .36, .42, 'Headliner')
    # ---- wood for the fire along the passage wall, a block to split it on
    rows = 7; r0 = .072; lo, hi = 5.42, 7.28
    for j in range(rows):
        y = lo+r0+(j % 2)*r0
        while y < hi-r0*.5:
            if j < rows-1-(R.random() < .30) or R.random() < .45:
                r = r0*R.uniform(.80, 1.02); z = SF+r0+j*r0*1.74; L_ = R.uniform(.38, .47); d = R.uniform(-.02, .02); n = 9; f = [R.uniform(.86, 1.06) for _ in range(n)]; cut = R.random() < .35      # some are split: flat on one side
                ring = lambda x, k: [(x, y+d*(x > P1+.2)+r*k*f[i]*cos(2*pi*i/n+j), min(z+r*k*f[i]*sin(2*pi*i/n+j), z+(r*.15 if cut else 9))) for i in range(n)]
                m.rings([ring(P1+.045, 1), ring(P1+.045+L_, 1)], 'Bark'); m.rings([ring(P1+.045+L_-.004, .95), ring(P1+.045+L_+.004, .93)], 'Wood')
            y += r0*2.02
    for y in (lo-.05, hi+.05): s_board(m, (P1+.20, y, SF-.01), (P1+.19, y, 1.10), .085, .06, R, 'WoodTar', (0, 1, 0))
    bx_, by_ = 3.02, 7.18; n = 14; f = [R.uniform(.93, 1.05) for _ in range(n)]; ring = lambda z, k: [(bx_+.23*k*f[i]*cos(2*pi*i/n), by_+.23*k*f[i]*sin(2*pi*i/n), z) for i in range(n)]; m.rings([ring(SF-.01, 1.10), ring(SF+.10, 1.0), ring(.50, .97)], 'Bark'); m.rings([ring(.495, .93), ring(.506, .91)], 'Wood')
    m.xf = Matrix.Translation((bx_+.01, by_-.03, .500))@Matrix.Rotation(.9, 4, 'Z')@Matrix.Rotation(radians(-38), 4, 'Y'); m.tube([(.02, 0, .035), (.20, 0, .050), (.40, 0, .040), (.47, 0, .030)], [.016, .014, .014, .019], 8, 'ShovelWood'); m.prism([(-.022, -.070), (.030, -.075), (.050, .020), (.045, .085), (-.005, .085), (-.012, .020)], -.012, .012, 'Y', 'ShovelSteel'); m.xf = Matrix()
    # ---- what was hung up against the smell
    for i, (x, y, l) in enumerate(((3.30, 2.75, .50), (3.72, 2.72, .42), (4.35, 2.78, .55), (6.55, 2.73, .46), (7.15, 2.77, .52), (3.35, 4.96, .46), (3.95, 4.94, .54), (6.05, 6.84, .44), (6.62, 6.86, .52), (4.70, 6.85, .48))): s_herbs(m, x, y+.10, SC_-.20, l, 40+i)
    # ---- chains from the beams: what was boiled had to be lifted in, and out again
    for x, y, z in ((6.98, 4.95, 2.02), (cx-.05, 2.75, 1.98)):
        s_ring(m, x, y, SC_-.25, .035, (0, 0, -1)); s_chain(m, (x, y, SC_-.34), (x, y, z+.12), 0, .058, .0056); m.tube([(x, y, z+.12), (x, y, z), (x+.005, y, z-.06), (x+.04, y, z-.10), (x+.085, y, z-.08), (x+.100, y, z-.03), (x+.094, y, z+.015)], [.008, .0095, .010, .010, .009, .006, .0012], 8, 'ShovelSteel')
    # a stool, pulled up close
    s_at(m, 4.52, 4.95, SF, .4); m.lathe([(.16, .50), (.17, .51), (.17, .535), (.155, .545)], 18, 'Wood'); [m.tube([(.07*cos(a), .07*sin(a), .50), (.15*cos(a), .15*sin(a), 0)], [.018, .014], 7, 'Wood') for a in (.5, 2.6, 4.7)]; m.xf = Matrix()
    # the apron he took off
    s_peg(m, P1+.03, .72, 1.98, (1, 0, 0)); s_at(m, P1+.07, .72, 0, pi/2)
    def apron(u, v): x = (u-.5)*(.16+.46*smooth(0, .42, v)); return (x*(1+.05*sin(v*7)), -.045-.030*sin(u*pi*5+v*1.5)*(.25+.75*v)-.03*v, 1.97-1.12*v-.10*(u-.5)**2*(1-v)+.010*sin(u*14)*(v > .95))
    room_skin(m, apron, 26, 20, .004, 'Leather', lambda i, j: not (j == 19 and i % 7 == 3)); m.tube([(-.08, -.04, 1.96), (-.03, -.05, 2.02), (.03, -.05, 2.02), (.08, -.04, 1.96)], [.004]*4, 5, 'Leather'); m.xf = Matrix()
    # a tub of lime in the corner
    s_bucket(m, 8.28, 7.28, SF, .36, .56, .3, 'Limestone')
    for x, y in ((4.40, 6.45), (6.60, 6.45)):
        m.lathe([(.15, SF), (.14, SF+.03), (.05, SF+.06), (.020, SF+.10), (.018, 1.16), (.030, 1.18), (.030, 1.20)], 14, 'Iron', (x, y)); m.lathe([(.05, 1.20), (.085, 1.225), (.088, 1.235), (.05, 1.222)], 14, 'Iron', (x, y)); candle(m, x, y, 1.222, .13, .024)
        for s in (-1, 1): m.tube([(x, y, 1.02), (x+s*.10, y, .98), (x+s*.20, y, 1.00), (x+s*.22, y, 1.07)], [.009]*4, 6, 'Iron'); m.lathe([(.03, 1.07), (.058, 1.085), (.060, 1.095), (.03, 1.084)], 12, 'Iron', (x+s*.22, y)); candle(m, x+s*.22, y, 1.082, R.uniform(.05, .12), .020)
    for x, y in ((4.66, 3.05), (6.28, 5.85), (7.52, 3.62)): candle(m, x, y, SF, R.uniform(.05, .13), R.uniform(.024, .034))
    dust(m, R, 40, (2.5, 8.4, .5, 7.2), 'Rubber', .006, .020); dust(m, R, 34, (7.1, 7.7, 3.9, 5.7), 'Rubber', .010, .030); o = obj(m.mesh('StorageRoom_Prep'))
    L = o.data.uv_layers[0].data; T = TILE['Copper']
    for p in o.data.polygons:                   # copper is round and beaten in one piece: its picture goes round the cauldron, not onto every facet
        k = o.data.materials[p.material_index].name
        if k == 'Limestone' and p.area > .0002:  # ash and lime: one soft sheet, laid on from above
            p.use_smooth = True
            for li, vi in zip(p.loop_indices, p.vertices): v = o.data.vertices[vi].co; L[li].uv = (v.x/TILE[k], v.y/TILE[k])
            continue
        p.use_smooth = k == 'Copper'; c = p.center-V((*COPPER, 0))
        if p.use_smooth and math.hypot(c.x, c.y) < .5:
            a0 = math.atan2(c.y, c.x)
            for li, vi in zip(p.loop_indices, p.vertices): v = o.data.vertices[vi].co-V((*COPPER, 0)); d = math.atan2(v.y, v.x)-a0 if v.xy.length > .02 else 0; d = (d+pi) % (2*pi)-pi; L[li].uv = ((a0+d)*3/(2*pi), (v.z-.5*(.44-min(.44, v.xy.length)))/T)
    return o, []
def s_hearth(m, R):                             # wide enough for a man, and built for one
    hx, hy, hw = HEARTH; X = SX-ST; y0, y1 = hy-hw/2, hy+hw/2; f = 7.86; B = 'BrickRed'
    m.box(f-.16, X, y0-.02, y1+.02, 0, .33, B); m.box(f-.20, X, y0-.05, y1+.05, .325, .395, 'Stone')
    for a, b in ((y0, y0+.27), (y1-.27, y1)): m.box(f, X, a, b, .39, 1.72, B)
    m.box(X-.16, X, y0+.26, y1-.26, .39, 1.98, B); m.box(f+.26, X, y0+.26, y1-.26, 1.90, 1.98, 'Rubber')
    s_board(m, (f+.10, y0-.06, 1.825), (f+.10, y1+.06, 1.825), .26, .27, R, 'WoodTar', (0, 0, 1)); m.box(f+.23, X, y0, y1, 1.70, 1.96, B)      # a beam carries the chimney
    w = lambda q, a, z: [(q, hy-a, z), (X, hy-a, z), (X, hy+a, z), (q, hy+a, z)]; m.rings([w(f+.01, hw/2-.01, 1.95), w(f+.03, hw/2-.02, 2.12), w(hx-.24, .44, 2.95), w(hx-.24, .44, SC_)], B)
    m.box(f-.06, f+.24, y0-.08, y1+.08, 1.955, 2.005, 'WoodTar', True)          # the shelf over the beam, and what stands on it
    for y, h in ((-.72, .11), (-.60, .06), (.66, .09)): candle(m, f+.02, hy+y, 2.004, h, .025)
    for y, r in ((.20, .05), (.33, .042)): m.lathe([(r*.8, 2.004), (r, 2.02), (r, 2.13), (r*.55, 2.16), (r*.6, 2.18)], 12, 'BottleGlass', (f+.06, hy+y))
    # the cauldron on its bar
    cx, cy = COPPER; c = M(); n = 44; c.lathe([(.004, .600), (.17, .606), (.30, .645), (.395, .735), (.438, .860), (.445, .985), (.430, 1.100), (.418, 1.160), (.440, 1.182), (.462, 1.196), (.462, 1.212), (.440, 1.216), (.410, 1.196), (.402, 1.150), (.408, 1.050)], n, 'Copper', (cx, cy))
    for i, v in enumerate(c.v):
        d = V((v.x-cx, v.y-cy, 0))
        if v.z < 1.17 and d.length > .1: v += d.normalized()*(.011*noise.noise(v*6.5)+.006*noise.noise(v*15))
    room_into(m, c); m.lathe([(.003, 1.090), (.14, 1.091), (.28, 1.088), (.409, 1.084), (.405, 1.060)], 30, 'WoodBlood', (cx, cy)); Rf = random.Random(5)
    for _ in range(11):                         # what is left of the fat, gone hard: a broken skin that has drifted to the edge
        a0, w = Rf.uniform(0, 6.28), Rf.uniform(.10, .42); r1 = .398; r0 = r1-Rf.uniform(.03, .13); n = 7; top = []
        for i in range(n): t = a0-w+2*w*i/(n-1); q = r1-.004; top.append((cx+q*cos(t), cy+q*sin(t)))
        for i in range(n)[::-1]: t = a0-w*.9+1.8*w*i/(n-1); q = r0+(r1-r0)*(abs(i/(n-1)-.5)*1.5)**2+Rf.uniform(-.016, .016); top.append((cx+min(q, r1-.008)*cos(t), cy+min(q, r1-.008)*sin(t)))
        z = 1.0925+Rf.uniform(0, .003); m.prism(top, 1.080, z, 'Z', Rf.choice(('Headliner', 'Headliner', 'Limestone')))
    hoop(m, [(cx+.437*cos(a), cy+.437*sin(a), 1.125) for a in [2*pi*i/40 for i in range(40)]], .011, 6, 'Iron')
    for i in range(20): a = 2*pi*i/20; p = V((cx+.452*cos(a), cy+.452*sin(a), 1.055)); m.xf = Matrix.Translation(p)@Matrix.Rotation(a, 4, 'Z'); m.rings([[(h, q*cos(2*pi*j/7), q*sin(2*pi*j/7)) for j in range(7)] for h, q in ((-.012, .012), (.000, .012), (.005, .006))], 'Copper'); m.xf = Matrix()
    for s in (-1, 1): m.box(cx-.030, cx+.030, *sorted((cy+s*.432, cy+s*.475)), 1.085, 1.175, 'Iron')
    m.tube([(cx, cy+.478*cos(a), 1.13+.44*sin(a)) for a in [pi*i/18 for i in range(19)]], [.0115]*19, 8, 'Iron'); m.tube([(cx, y0+.20, 1.620), (cx, y1-.20, 1.620)], [.020, .020], 9, 'Iron'); m.tube([(cx-.020, cy, 1.600), (cx-.024, cy, 1.640), (cx, cy, 1.662), (cx+.024, cy, 1.640), (cx+.026, cy, 1.565), (cx, cy, 1.535), (cx-.028, cy, 1.560)], [.010]*7, 7, 'Iron')
    m.tube([(8.36, 4.98, .84), (8.08, 4.80, 1.24), (7.805, 4.62, 1.650), (7.50, 4.42, 2.10)], [.019, .018, .018, .020], 8, 'ShovelWood')           # the pole it was stirred with
    for x in (cx-.24, cx+.24): m.tube([(x, y0+.34, .470), (x, y1-.34, .470)], [.013, .013], 7, 'Iron'); [m.box(x-.014, x+.014, hy+s*.50-.014, hy+s*.50+.014, .39, .475, 'Iron') for s in (-1, 1)]      # fire dogs
    for i, (a, b) in enumerate((((7.98, 4.42, .505), (8.38, 5.02, .520)), ((8.36, 4.46, .510), (7.94, 5.16, .515)), ((8.02, 4.70, .575), (8.44, 4.78, .560)), ((8.10, 5.18, .46), (8.50, 4.90, .52)))): m.tube([a, V(a).lerp(V(b), .5)+V((0, 0, .006)), b], [.046, .052, .044], 8, 'Bark' if i % 2 else 'Rubber')
    for _ in range(150): x, y = R.uniform(f+.02, X-.18), R.uniform(y0+.31, y1-.31); s_stone(m, (x, y, s_bed(x, y)+.010), R.choice((.018, .026, .036, .048)), R, 'Rubber')
    s_heap(m, f-.10, X-.17, y0+.30, y1-.30, lambda x, y: s_bed(x, y)+.030*smooth(f+.16, f-.06, x)+.018*noise.noise(V((x*17, y*17, 8)))-.014+.05*smooth(.36, .58, abs(y-hy)), 'Limestone', .050, .388)       # ash round it
def s_bed(x, y): return .395+.085*max(0, 1-((x-8.20)/.36)**2)*max(0, 1-((y-4.80)/.60)**2)+.022*noise.noise(V((x*9, y*9, 2)))
def s_embers():                                 # what is still burning: a mesh of its own, for it glows and the light flickers with it
    g = M(); R = random.Random(6); s_heap(g, 7.90, 8.58, 4.24, 5.36, lambda x, y: s_bed(x, y)+.012*noise.noise(V((x*23, y*23, 4)))+.004, 'Embers', .045, .392)
    for _ in range(70): x, y = R.gauss(8.20, .17), R.gauss(4.80, .26); s_stone(g, (min(8.6, max(7.9, x)), y, s_bed(x, y)+.016), R.choice((.016, .024, .034)), R, 'Embers')
    return obj(g.mesh('StorageRoom_Embers'))
def s_herbs(m, x, y, z, l, seed):               # a bunch tied at the stalks, head down, dry for years. z: where its string is nailed
    R = random.Random(seed); t = z-R.uniform(.10, .22); m.tube([(x, y-.03, z), (x, y, z-.05), (x, y, t+.02)], [.0022]*3, 4, 'StemDead'); m.lathe([(.016, t-.018), (.021, t-.008), (.021, t+.010), (.015, t+.018)], 9, 'Cloth', (x, y))
    for i in range(20):
        a = 2.4*i; q = math.sqrt((i+.5)/20); w = .115*q*(l/.5); k = l*(1-.22*q*q)*R.uniform(.86, 1.05); tip = V((x+w*cos(a), y+w*sin(a), t-k)); s0 = V((x+.012*q*cos(a), y+.012*q*sin(a), t+.05)); mid = V((x+w*.35*cos(a), y+w*.35*sin(a), t-k*.42)); m.tube([s0, mid, tip], [.0022, .0020, .0010], 3, 'StemDead')
        for j in range(5):
            f = .30+.68*j/4; p = mid.lerp(tip, (f-.30)/.70); b = R.uniform(0, 6.28); d = V((cos(b), sin(b), -R.uniform(.5, 1.6))).normalized(); e = R.uniform(.026, .046)*(1.15-f*.35); s = d.cross(V((0, 0, 1))).normalized()*e*.26; c = p+d*e*.5+V((0, 0, R.uniform(-.006, .006))); m.add([p, c+s, p+d*e, c-s, c+V((0, 0, .004))+s*.1], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]], 'PetalDead' if (i+j) % 3 else 'StemDead')
def mask_rows():                                # x, z and which face. Rows that were begun by somebody orderly
    R = random.Random(31); out = []; gone = {(5, 1), (0, 2), (2, 2), (9, 0), (11, 2)}
    for j, z in enumerate((1.28, 1.71, 2.14)):
        for i in range(12):
            n = 'Scream' if (i, j) in ((3, 1), (10, 1)) else ('Man', 'Woman', 'Old')[(i*2+j*5+(i*j) % 3) % 3]; out.append((2.92+i*.475+R.uniform(-.012, .012), z+R.uniform(-.010, .010), None if (i, j) in gone else n))
    return out
MASKS = mask_rows()
def mask_places():                              # x, y, z, three turns, face, size: on the wall, and the last one on the bench
    R = random.Random(8); Y = SY-ST; out = [(x, Y-.040, z, R.uniform(-.05, .01), R.uniform(-.055, .055), R.uniform(-.06, .06), n, R.uniform(1.10, 1.22)) for x, z, n in MASKS if n]
    return out+[(5.72, .50, .912, -pi/2, 0, .5, 'Woman', 1.14)]
def s_passage():
    m = M(); R = random.Random(11); Y = SY-ST
    for s in (-1, 1):                           # candles at his feet: somebody still comes here
        for i in range(5): candle(m, s*R.uniform(.72, 1.55), Y-R.uniform(.14, .62), SF, R.uniform(.03, .17), R.uniform(.022, .036))
    s_at(m, -1.30, 1.15, SF, .2); [s_board(m, (0, .10*i, .012+.026*i), (.30+.1*i, .10*i+1.5, .012+.026*i), .17, .024, R) for i in range(3)]; m.xf = Matrix()
    s_at(m, 1.84, -6.55, SF, -pi/2); s_board(m, (-.62, -.20, .43), (.62, -.20, .43), .30, .045, R); [s_board(m, (x, y, 0), (x*.94, y*.6-.07, .41), .06, .05, R, up=(0, 1, 0)) for x in (-.52, .52) for y in (-.32, -.06)]; m.xf = Matrix()      # a bench by the door
    dust(m, R, 46, (-1.6, 1.6, -7.4, 7.4), 'Limestone', .006, .024); return obj(m.mesh('StorageRoom_Passage')), []
def s_outside():                                # a coffin that nobody came for, and crosses, by the front door
    m = M(); R = random.Random(13); m.xf = Matrix.Translation((2.35, -SY-.20, 1.08))@Matrix.Rotation(radians(3), 4, 'Y')@Matrix.Rotation(radians(83), 4, 'X'); s_coffin(m, R)
    for i, x in enumerate((-2.15, -2.48, -2.75)): s_at(m, x, -SY-.26-.05*i, 0, R.uniform(-.12, .12), radians(-12), radians(R.uniform(-9, 9))); s_cross(m, 1.1+.08*i, .09, .032, R)
    m.xf = Matrix(); s_bucket(m, 1.62, -SY-.34, .05, .16, .29, 1.0); return obj(m.mesh('StorageRoom_Outside')), []

LAMPS = ((0, -5.70, 2.52), (-5.50, -4.0, 2.46), (5.50, -4.0, 2.46), (0, 5.90, 2.60), (-5.50, 4.0, 2.46))       # front passage, tools, earth, back passage, coffins: where each flame is. The boiling room has only its fire
def storage_room():
    R = random.Random(21); O = [obj(s_body().mesh('StorageRoom_Body'))]
    for f in (s_passage, s_tools, s_earth, s_coffins, s_prep, s_outside): o, more = f(); n = o.name; o = join([o]+more) if more else o; o.name = o.data.name = n; O.append(o)
    m = M(); glass = []
    for i, (x, y, z) in enumerate(LAMPS): g = s_lantern(m, x, y, z, SC_-.005); glass.append(obj(g.mesh(f'StorageRoom_Lamp_{i+1}')))
    g = M()
    for s in (-1, 1):                           # two by the front door, on brackets
        x, y = s*1.72, -SY-.24; h = s_lantern(m, x, y, 2.10, 0, 1.05); room_into(g, h); m.tube([(x, -SY+.01, 2.28), (x, -SY-.10, 2.44), (x, y, 2.45), (x, y-.03, 2.42), (x, y, 2.385)], [.012, .011, .010, .009, .007], 7, 'Iron'); m.box(x-.035, x+.035, -SY-.014, -SY+.01, 2.20, 2.36, 'Iron')
    glass.append(obj(g.mesh('StorageRoom_Lamp_Out'))); O.append(obj(m.mesh('StorageRoom_Lanterns')))
    w, h = DOORS['front'][1]/2-.055, DOORS['front'][2]-.05; D = [s_leaf(w, h, 1, R, 'Storage_Door_L'), s_leaf(w, h, -1, R, 'Storage_Door_R')]; IN = -SY+ST+.088; D[0].location = (-w-.005, IN, SF+.006); D[1].location = (w+.005, IN, SF+.006)      # hung on the inner face of the frame, so they open clear of its posts
    q = s_leaf(DOORS['side'][1]-.11, DOORS['side'][2]-.05, 1, R, 'Storage_SideDoor'); q.location = (-SX+ST+.088, -4.0+(DOORS['side'][1]-.11)/2, SF+.006); q.rotation_euler = (0, 0, -pi/2); D.append(q)
    for o in O+D: s_grain(o)
    glass.append(s_embers())
    for o in O: print('PART', o.name, sum(len(p.vertices)-2 for p in o.data.polygons))
    export('StorageRoom', O+glass+D)
def skeletons():                                # in a file of their own, and run in a place of their own, with the ghost's clay and paint
    own = dict(globals())
    for f in ('ghost_woman.py', 'skeleton.py'): f = os.path.join(HERE, f); exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), own)
    own['everyone']()
def masks():                                    # in a file of their own too, and run in a place of their own, with the ghost's clay and the bones' way of laying a picture flat. They hang over the back wall of the boiling room
    own = dict(globals())
    for f in ('ghost_woman.py', 'skeleton.py', 'death_masks.py'): f = os.path.join(HERE, f); exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), own)
    TILE['DeathMask'] = 1; MATS['DeathMask'] = bpy.data.materials.get('DeathMask') or bpy.data.materials.new('DeathMask'); F = own['faces'](); O = []
    for x, y, z, rx, ry, rz, n, k in mask_places(): q = F[n].copy(); q.data = F[n].data.copy(); q.data.transform(Matrix.Translation((x, y, z))@Matrix.Rotation(rz, 4, 'Z')@Matrix.Rotation(ry, 4, 'Y')@Matrix.Rotation(rx, 4, 'X')@Matrix.Scale(k, 4)); bpy.context.scene.collection.objects.link(q); O.append(q)
    for o in F.values(): bpy.data.objects.remove(o)
    o = join(O); o.name = o.data.name = 'StorageRoom_Masks'; export('Storage_Masks', [o])
