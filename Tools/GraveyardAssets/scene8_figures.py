# Scene 8: the hooded devil, the palm he lays over the player's eyes, his skull, and the shovel that digs it up, with the hands that hold them.
# Not run by itself: make_models.py loads it last and shares its helpers. Build only these with ONLY=devil,devil_skull,shovel
# There is never anything in the hood. If you change it, keep it that way: his face is first seen in the car.
import numpy as np, openvdb
from mathutils import Euler, Quaternion
from mathutils.bvhtree import BVHTree
for n, t in dict(RobeBlack=.6, BoneBurnt=.3, ShovelSteel=.5, ShovelWood=.4, DevilEye=1, Void=1).items():      # their textures are made elsewhere, or they have none
    if n not in MATS: MATS[n] = bpy.data.materials.new(n); TILE[n] = t
CAMERA = Matrix(((-1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # Unity's axes (x right, y up, z forward) -> Blender's

# ---------------------------------------------------------------- sculpting: shapes that melt into each other where they meet
def blend(a, b, k): h = np.clip(1-np.abs(a-b)/k, 0, 1); return np.minimum(a, b)-h*h*k/4
class Clay:
    """A block of space in which every point knows how far it is from the surface. k is how softly a shape melts into what is already there."""
    BAND = .03
    def __init__(s, lo, hi, h): s.lo = np.array(lo, float); s.h = h; s.n = np.ceil((np.array(hi)-s.lo)/h).astype(int)+1; s.d = np.full(s.n, s.BAND, np.float32)
    def window(s, lo, hi):                      # the part of the block that a shape can reach, and where its points are
        a = np.clip(np.floor((np.array(lo)-s.lo)/s.h).astype(int), 0, s.n); b = np.clip(np.ceil((np.array(hi)-s.lo)/s.h).astype(int)+1, 0, s.n)
        return tuple(slice(i, j) for i, j in zip(a, b)), [(s.lo[i]+s.h*np.arange(a[i], b[i], dtype=np.float32)).reshape([-1 if j == i else 1 for j in range(3)]).astype(np.float32) for i in range(3)]
    def mix(s, w, d, k, cut): s.d[w] = -blend(-s.d[w], d, k) if cut else blend(s.d[w], d, k)
    def rod(s, pts, rad, k=.008, cut=False):    # a limb: a line through points, with a thickness at each
        P = [np.array(p, float) for p in pts]; rad = [rad]*len(P) if np.isscalar(rad) else rad; pad = max(rad)+max(k, .012)+2*s.h; w, (x, y, z) = s.window(np.min(P, 0)-pad, np.max(P, 0)+pad); d = None
        for a, b, r, q in zip(P, P[1:], rad, rad[1:]):
            u = b-a; l = max(u@u, 1e-12); t = np.clip(((x-a[0])*u[0]+(y-a[1])*u[1]+(z-a[2])*u[2])/l, 0, 1); e = np.sqrt((x-a[0]-t*u[0])**2+(y-a[1]-t*u[1])**2+(z-a[2]-t*u[2])**2)-(r+(q-r)*t); d = e if d is None else np.minimum(d, e)
        s.mix(w, d, k, cut)
    def ball(s, c, r, k=.01, turn=None, cut=False):      # turn: a Euler, for one that isn't upright
        c = np.array(c, float); r = np.array([r]*3 if np.isscalar(r) else r, float); m = max(r)+max(k, .012)+2*s.h; w, (x, y, z) = s.window(c-m, c+m); x, y, z = x-c[0], y-c[1], z-c[2]
        if turn: q = np.array(turn.to_matrix().transposed()); x, y, z = (q[i, 0]*x+q[i, 1]*y+q[i, 2]*z for i in range(3))
        a = np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b = np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2); s.mix(w, np.where(a < 1e-4, -min(r), a*(a-1)/np.maximum(b, 1e-6)).astype(np.float32), k, cut)
    def rough(s, size, height, seed):           # an uneven surface
        n = [max(2, int(np.ceil(q*s.h/size))+2) for q in s.n]; g = np.random.default_rng(seed).uniform(-1, 1, n).astype(np.float32)
        for ax in range(3):
            t = np.arange(s.n[ax])*s.h/size; i = np.minimum(t.astype(int), n[ax]-2); f = (t-i).astype(np.float32); f = f*f*(3-2*f); sh = [1, 1, 1]; sh[ax] = -1; g = np.take(g, i, ax)*(1-f.reshape(sh))+np.take(g, i+1, ax)*f.reshape(sh)
        s.d += height*g
    def mesh(s, tris):                          # -> points and faces, with no more than this many triangles
        g = openvdb.FloatGrid(s.BAND); g.copyFromArray(s.d, tolerance=0); p, q = g.convertToQuads(isovalue=0); me = bpy.data.meshes.new('clay'); me.from_pydata((p*s.h+s.lo).tolist(), [], q.tolist()); o = obj(me); parts = None
        a = o.modifiers.new('d', 'DECIMATE'); a.ratio = min(1, tris/(2*len(q))); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; r = [v.co.copy() for v in e.vertices], list({frozenset(f.vertices): list(f.vertices) for f in e.polygons}.values()); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return r
def closest(vs, fs): t = BVHTree.FromPolygons([tuple(v) for v in vs], [list(f) for f in fs]); return t
def shade(me, *flat):                           # smooth, except these materials
    for p in me.polygons: p.use_smooth = me.materials[p.material_index].name not in flat
    return me
def oneskin(me, *mats, slant=(.42, .50, .76)):   # texture laid on from one slanting direction, for sculpted shapes: a little drawn out where the surface runs along it, but without a single seam
    L_ = me.uv_layers[0].data; names = [q.name for q in me.materials]; n = V(slant).normalized(); a = V((1, 0, 0)); a = (a-n*a.dot(n)).normalized(); b = n.cross(a)
    for f in me.polygons:
        if names[f.material_index] in mats:
            for li, vi in zip(f.loop_indices, f.vertices): c = me.vertices[vi].co; L_[li].uv = (c.dot(a)/TILE[names[f.material_index]], c.dot(b)/TILE[names[f.material_index]])
    return me
def hoop(m, pts, r, n, mat):                    # a closed ring of wire
    P = [V(p) for p in pts]; k = len(P); c = sum(P, V())/k; rs = []
    for i, p in enumerate(P): d = (P[(i+1) % k]-P[i-1]).normalized(); u = (p-c)-d*(p-c).dot(d); u.normalize(); w = d.cross(u); rs += [p+(u*cos(2*pi*j/n)+w*sin(2*pi*j/n))*(r if np.isscalar(r) else r[i]) for j in range(n)]
    m.add(rs, [[i*n+j, i*n+(j+1) % n, ((i+1) % k)*n+(j+1) % n, ((i+1) % k)*n+j] for i in range(k) for j in range(n)], mat)
def ribbon(m, tree, pts, wide, mat, lift=.0008):       # a crack: a dark sliver that lies on the surface
    L, R_ = [], []
    for i, (p, w) in enumerate(zip(pts, wide)):
        c, n, _, _ = tree.find_nearest(V(p)); d = V(pts[min(i+1, len(pts)-1)])-V(pts[max(i-1, 0)]); s = n.cross(d).normalized()
        for a, q in ((L, -w), (R_, w)): h, k, _, _ = tree.find_nearest(c+s*q); a.append(h+k*lift)
    b = [p-tree.find_nearest(p)[1]*(lift+.0012) for p in L+R_]; k = len(L); a = L+R_; o = 2*k
    m.add(a+b, [f for i in range(k-1) for f in ([i, i+1, k+i+1, k+i], [o+i, o+k+i, o+k+i+1, o+i+1], [i, o+i, o+i+1, i+1], [k+i, k+i+1, o+k+i+1, o+k+i])]+[[0, k, o+k, o], [k-1, o+k-1, o+2*k-1, 2*k-1]], mat)

# ---------------------------------------------------------------- his skull. Faces -Y, 0.25 m high, pivot under it in the middle
GRIN = lambda a: (.0585*sin(a), -.040-.0640*cos(a))      # the row of teeth from above; a: 0 in front, and it goes round much too far
def bite(a): return .0500+.0240*min(1, abs(a)/1.9)**2    # how high the teeth meet: the corners go up
def skull_clay():
    c = Clay((-.115, -.135, -.006), (.115, .135, .262), .0014)
    c.ball((0, .022, .160), (.0710, .0900, .0770), .001); c.ball((0, -.012, .157), (.0600, .0690, .0590), .02); c.ball((0, .078, .134), (.046, .036, .040), .03); c.ball((0, .030, .098), (.050, .060, .030), .02)
    for s in (-1, 1): c.ball((s*.041, .038, .186), .034, .035)
    for s in (-1, 1): c.ball((s*.0880, -.018, .142), (.0220, .0340, .0320), .014, cut=True)                                                                      # the temples have fallen in
    for s in (-1, 1):
        c.ball((s*.0470, -.046, .132), (.0170, .0240, .0250), .010)
        c.rod([(0, -.082, .1440), (s*.020, -.0900, .1480), (s*.046, -.0820, .1575), (s*.0670, -.052, .1490)], [.0085, .0118, .0118, .0082], .008)                 # a heavy brow
        c.rod([(s*.0675, -.053, .148), (s*.0680, -.056, .126), (s*.0620, -.066, .107)], [.0070, .0060, .0090], .006)
        c.rod([(s*.030, -.080, .091), (s*.054, -.074, .099), (s*.0750, -.050, .1080), (s*.0845, -.022, .1080), (s*.0800, .012, .1090)], [.011, .0125, .0102, .0054, .0060], .008)      # cheekbone, and the arch back to the ear
        c.rod([(s*.0700, .016, .112), (s*.0660, .034, .092)], [.010, .008], .012)                                                                                # behind the ear
    c.rod([(0, -.083, .142), (0, -.0960, .129), (0, -.1050, .1190)], [.0090, .0074, .0050], .008)
    for s in (-1, 1): c.rod([(s*.0070, -.090, .136), (s*.0150, -.0935, .116), (s*.0185, -.094, .094)], [.0058, .0066, .0080], .006)
    c.ball((0, -.055, .092), (.046, .042, .026), .012); A = [radians(a) for a in range(-108, 109, 12)]
    c.rod([(*GRIN(a), bite(a)+.031) for a in A], [.0085-.0015*(abs(a) > 1.5) for a in A], .012); c.rod([(*(k*.86 for k in GRIN(a)), bite(a)+.036) for a in A[2:-2]], .012, .014)
    J = [(*GRIN(a), .0225) for a in A]; c.rod([(x*1.03, y, z) for x, y, z in J], .0092, .008); c.rod([(x*1.03, y+.002, .0135) for x, y, _ in J], .0125, .010)      # the jaw
    c.rod([(-.022, -.101, .0100), (.022, -.101, .0100)], .0105, .012)
    for s in (-1, 1): c.rod([(s*.058, -.030, .0150), (s*.0770, -.006, .0150), (s*.0870, .010, .0300), (s*.0870, .013, .062), (s*.0800, .010, .096)], [.0125, .0130, .0115, .0088, .0078], .010); c.rod([(s*.0800, -.012, .030), (s*.0830, -.010, .060), (s*.0790, -.014, .090)], [.008, .0062, .0035], .010)
    for a in [radians(q) for q in np.arange(-99, 100, 11)]:
        x, y = GRIN(a); n = V((x/.0585**2, (y+.040)/.064**2, 0)).normalized(); c.rod([(x+n.x*.0052, y+n.y*.0052, bite(a)+.016), (x+n.x*.0030, y+n.y*.0030, bite(a)+.040)], [.0044, .0026], .004); c.rod([(x+n.x*.0052, y+n.y*.0052, bite(a)-.018), (x*1.03+n.x*.0050, y+n.y*.0050, .0140)], [.0042, .0030], .004)      # roots under the bone
    for s in (-1, 1):
        c.ball((s*.0325, -.090, .1290), (.0212, .0360, .0165), .005, Euler((0, radians(-s*11), radians(s*12))), True); c.ball((s*.0290, -.052, .1280), SOCKET, .008, cut=True)      # sockets
        c.ball((s*.0078, -.112, .0945), (.0086, .0280, .0100), .002, Euler((0, radians(s*14), 0)), True)
    c.ball((0, -.112, .1075), (.0088, .0270, .0150), .003, cut=True); c.rod([(0, -.099, .088), (0, -.086, .115)], [.0020, .0014], .002)
    for s in (-1, 1): c.ball((s*.0560, .000, .070), (.0150, .0450, .0260), .008, cut=True)                                                                         # hollow behind the teeth
    c.ball((0, -.020, .034), (.040, .052, .034), .010, cut=True)
    for p, r, t in (((-.0560, .060, .196), (.020, .030, .010), (0, -48, 20)), ((.050, -.012, .2030), (.020, .017, .0060), (0, 42, -15)), ((.020, .100, .165), (.024, .010, .020), (18, 0, 0))): c.ball(p, r, .0012, Euler([radians(q) for q in t]), True)      # the fire has flaked it
    c.rough(.020, .0011, 5); c.rough(.0065, .00065, 6); return c
SOCKET = (.0150, .0300, .0120)
def orb(m, c, r, mat, n=12, k=6): m.rings([[(c[0]+r[0]*sin(q)*cos(2*pi*i/n), c[1]-r[1]*cos(q), c[2]+r[2]*sin(q)*sin(2*pi*i/n)) for i in range(n)] for j in range(k) for q in [max(.02, pi*j/(k-1)-.02)]], mat)
def crack(tree, a, b, seed, n=9, wild=.10):     # a jagged way over the bone from a to b
    R = random.Random(seed); a, b = V(a), V(b); l = (b-a).length; s = (b-a).cross((a+b)/2-V((0, .02, .14))).normalized(); return [tree.find_nearest(a.lerp(b, i/(n-1))+s*(0 if i in (0, n-1) else R.uniform(-1, 1)*l*wild))[0] for i in range(n)]
def skull_parts():
    R = random.Random(1666); c = skull_clay(); holes = [radians(q) for q in (-94, -72, -50, -29, -9, 11, 31, 52, 74, 95)]
    def hole(a, up): x, y = GRIN(a); n = V((x/.0585**2, (y+.040)/.064**2, 0)).normalized(); return V((x*(1 if up else 1.03), y, bite(a)+.0325 if up else .0170)), n
    for a in holes:
        for up in (1, 0): p, n = hole(a, up); c.rod([p+n*.03, p-n*.004], .0030, .001, True)
    vs, fs = c.mesh(3900); m = M(); tree = closest(vs, fs); m.add(vs, fs, 'BoneBurnt')
    A = [radians(a) for a in range(-105, 106, 15)]; m.rings([[(x*k, -.040+(y+.040)*k, z) for k, z in ((.90, bite(a)+.028), (.84, bite(a)+.028), (.84, .018), (.90, .018))] for a in A for x, y in [GRIN(a)]], 'Void')      # it is dark behind the teeth
    for q in (-1, 1): orb(m, (q*.0300, -.0460, .1280), (.0180, .0270, .0150), 'Void')      # and in the sockets
    # teeth: long, uneven and too many. The fire took the colour of some
    for up in (1, -1):
        a = -1.80+(.03 if up < 0 else 0)
        while a < 1.80:
            wide = (.0078 if abs(a) < .22 else .0068 if abs(a) < .8 else .0088)*R.uniform(.88, 1.1); x, y = GRIN(a); rr = math.hypot(.0585*cos(a), .064*sin(a)); a1 = a+wide/rr; mid = (a+a1)/2; a = a1+.0006/rr
            x, y = GRIN(mid); n = V((x/.0585**2, (y+.040)/.064**2, 0)).normalized(); t = V((-n.y, n.x, 0)); z0 = bite(mid)+up*.0205; tip = bite(mid)-up*R.uniform(-.0012, .0030); lean = R.uniform(-.0010, .0010); out = .0022+R.uniform(-.0008, .0010); rs = []; gone = R.random() < .09; mat = 'BoneBurnt' if R.random() < .30 else 'Bone'
            if gone: tip = z0-(z0-tip)*R.uniform(.35, .6)
            fang = abs(abs(mid)-.42) < .07
            for k, w, d in ((0, .60, .75), (.35, .82, 1.0), (.78, .98, .95), (1, .52 if fang and not gone else .84, .45)):
                z = z0+(tip-up*(.0022 if fang and not gone else 0)-z0)*k; o = V((x, y, z))+n*(out+.0012*sin(pi*k))+t*lean*(k-.5)*2; hw, hd = wide*.49*w, .0040*d; rs.append([o+t*(p*hw)+n*(q*hd) for p, q in ((-1, -.7), (-.92, .45), (-.4, 1), (.4, 1), (.92, .45), (1, -.7))])
            m.rings(rs, mat)
    # wire: laced through the bone from hole to hole, up and down past the teeth, and twisted shut at one end
    way = [(a, (i+j) % 2) for j in (0, 1) for i, a in enumerate(holes if j == 0 else holes[::-1])]; W = .0019
    front = lambda a, z, q: (lambda x, y: V((x, y, z))+V((x/.0585**2, (y+.040)/.064**2, 0)).normalized()*q)(*GRIN(a))
    for j in (0, 1):
        path = []
        for i, a in enumerate(holes):
            up = (i+j) % 2; p, n = hole(a, up); q = tree.ray_cast(p+n*.03, -n)[0] or p; q = p+n*(q-p).dot(n); path += [q-n*.004, q+n*(.0034+.0018*j)] if i % 1 == 0 else []
            if i+1 < len(holes):
                b = holes[i+1]; p2, n2 = hole(b, 1-up); q2 = tree.ray_cast(p2+n2*.03, -n2)[0] or p2; q2 = p2+n2*(q2-p2).dot(n2); mid = (a+b)/2; path += [q+n*(.0036+.0018*j)+(q2-q)*.12, front(mid, (q.z+q2.z)/2+R.uniform(-.002, .002), .0104+.0034*j), q2+n2*(.0036+.0018*j)-(q2-q)*.12]
        m.tube(path, [W*R.uniform(.94, 1.08) for _ in path], 4, 'Iron')
    p, n = hole(holes[-1], 1); q = tree.ray_cast(p+n*.03, -n)[0] or p; ax = (n+V((0, .5, -.75))).normalized(); u = ax.cross(V((0, 0, 1))).normalized(); w = ax.cross(u)
    for ph in (0, pi): m.tube([q+n*.002+ax*(.0022*i)+(u*cos(ph+i*.95)+w*sin(ph+i*.95))*(.0018 if i < 12 else .0018+.0016*(i-11)) for i in range(15 if ph else 17)], [W*.92]*(15 if ph else 17), 5, 'Iron')      # the twist
    # two nails, driven in crooked, and the cracks they made
    for at, d, ln in (((-.024, -.022, .2475), (-.16, -.20, 1), .030), ((.030, .016, .2440), (.30, .10, 1), .020)):
        h = tree.ray_cast(V(at)+V((0, 0, .04)), V((0, 0, -1)))[0]; d = V(d).normalized(); u = d.cross(V((.3, 1, 0))).normalized(); w = d.cross(u); sq = lambda z, r, tw=0, q=4: [h+d*z+(u*cos(2*pi*i/q+tw)+w*sin(2*pi*i/q+tw))*r for i in range(q)]
        m.rings([sq(-.012, .0030), sq(ln*.5, .0036, .06), sq(ln, .0040, .1)], 'Iron'); m.rings([[p+u*R.uniform(-.0007, .0007) for p in sq(ln+z, r, .3, 8)] for z, r in ((-.0008, .0082), (.0010, .0090), (.0032, .0072), (.0042, .0030))], 'Iron')
        c0 = h
        for k in range(5): a = 2*pi*k/5+R.uniform(-.4, .4); l = R.uniform(.020, .060); way_ = crack(tree, c0, c0+V((cos(a)*l, sin(a)*l, -l*.35)), 40+k+int(at[0]*1000), 7, .13); ribbon(m, tree, way_, [.0015*(1-i/7)**.8+.00018 for i in range(7)], 'Rubber')
    for a, b, s, w in (((.012, -.082, .172), (.040, -.052, .226), 3, .0013), ((-.066, -.058, .150), (-.058, .010, .222), 7, .0012), ((-.040, -.088, .083), (-.056, -.066, .098), 9, .0009), ((.074, .040, .125), (.050, .070, .205), 12, .0014), ((-.020, -.108, .008), (-.030, -.100, .030), 14, .0010), ((-.052, .060, .205), (.030, .098, .160), 21, .0012)):
        way_ = crack(tree, a, b, s, 11, .09); ribbon(m, tree, way_, [w*(.35+sin(pi*i/10)) for i in range(11)], 'Rubber')
    return m, tree
def sack(R):                                    # what it lay in: rough cloth, slit open and pushed back
    n, k = 56, 12; vs, uvs = [], []; edge = [1+.09*cos(4*(2*pi*i/n)+.5)+R.uniform(-.045, .045)-(.13 if i % 19 == 5 else 0) for i in range(n)]; ridge = lambda q: 1-abs(noise.noise(V(q)))*2.4
    for j in range(k):
        t = (j/(k-1))**.85
        for i in range(n):
            a = 2*pi*i/n; r = .202*t*edge[i]; x, y = r*cos(a), r*sin(a); f = smooth(.52, .74, t)*(1-.70*smooth(.82, 1, t)); z = .0030+f*(.005+.024*max(0, ridge((cos(a)*1.9+t*.5, sin(a)*1.9, 4)))**2+.012*max(0, ridge((x*17, y*17, 7))))+.0012*noise.noise(V((x*60, y*60, 9)))
            vs.append(V((x*(1+.03*sin(a*5+t*6)), y*(1+.03*cos(a*4-t*5)), max(.0022, z)))); uvs.append((x/TILE['Cloth'], y/TILE['Cloth']))
    fs = [q for j in range(k-1) for i in range(n) for a, b, c, d in [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i)] for q in ([a, c, b], [a, d, c])]; o = len(vs); low = [V((v.x, v.y, max(.0002, v.z-.0045))) for v in vs]
    fs += [[p+o for p in q[::-1]] for q in fs]+[q for i in range(n) for a, b in [((k-1)*n+i, (k-1)*n+(i+1) % n)] for q in ([a, b, b+o], [a, b+o, a+o])]; me = sheet('sack', vs+low, fs, uvs+uvs, 'Cloth'); m = M(); top = closest(vs, fs[:2*n*(k-1)])
    for i in range(0, n):                       # threads coming out of the edge
        if R.random() < .45: continue
        p = vs[(k-1)*n+i]; d = V((p.x, p.y, 0)).normalized(); d = (d+V((R.uniform(-.7, .7), R.uniform(-.7, .7), 0))).normalized(); l = R.uniform(.005, .016); m.tube([p-d*.004-V((0, 0, .001)), p+d*l*.5+V((0, 0, .0010)), V((p.x+d.x*l, p.y+d.y*l, .0010))], [.0007, .0006, .0003], 3, 'Cloth')
    way = [V((.110+.050*sin(q*.55), -.150+.020*q, 0)) for q in range(15)]; m.tube([V((p.x, p.y, (top.ray_cast(p+V((0, 0, .2)), V((0, 0, -1)))[0] or p).z+.0022)) for p in way], [.0026]*15, 5, 'Leather')      # its string
    return shade(merge('Devil_Skull_Sack', me, m.mesh('t')))
def devil_skull():
    m, tree = skull_parts(); me = oneskin(shade(m.mesh('Devil_Skull'), 'Iron', 'Rubber'), 'BoneBurnt')
    export('Devil_Skull', [obj(me), obj(sack(random.Random(8)))]); skull_hand(tree)

# ---------------------------------------------------------------- hands
# A hand is made lying in axes of its own: x from the wrist towards the fingers, y towards the thumb, z out of its back. A Matrix then puts it in place; a mirrored one makes it the other hand.
# Bends are in degrees at the three joints of a finger. The first number of a finger is how far it leans towards the thumb.
def rot(axis, deg): return Matrix.Rotation(radians(deg), 3, axis)
class Limb:                                     # one finger: where its joints are, and which way each bone points (columns: along it, its hinge, its back)
    def __init__(s, root, frame, long, bend): s.long = long; s.J = [V(root)]; s.F = []; f = frame; [s.turn(f, q) or (f := s.F[-1]) for q in bend]
    def turn(s, f, q): s.F.append(rot(f.col[1], q)@f); s.J.append(s.J[-1]+s.F[-1].col[0]*s.long[len(s.F)-1])
def axes(along, back): a = V(along).normalized(); c = V(back); c = (c-a*c.dot(a)).normalized(); return Matrix((a, c.cross(a), c)).transposed()
class Build:                                    # the measures of a hand: knuckles, lengths of the bones, thickness at joints and between them
    def __init__(s, K, L, R_, W, T, TL, TR, bony): s.K, s.L, s.R, s.W, s.T, s.TL, s.TR, s.bony = K, L, R_, W, T, TL, TR, bony
HIS = Build([(.106, .031, .000), (.112, .009, .0035), (.106, -.013, .002), (.095, -.033, -.004)], [(.064, .045, .034), (.072, .051, .037), (.068, .048, .035), (.052, .036, .029)], [1.0, 1.04, 1.0, .88],
            [(.004, .013, .001), (.003, .005, .003), (.003, -.005, .002), (.005, -.013, -.001)], (.016, .020, -.008), (.056, .046, .037), (.0125, .0098, .0108, .0074, .0092, .0070, .0058), True)
MAN = Build([(.090, .027, .000), (.094, .0055, .003), (.088, -.0155, .001), (.078, -.0350, -.004)], [(.043, .026, .021), (.048, .030, .022), (.045, .028, .022), (.034, .021, .019)], [1.0, 1.04, .98, .88],
            [(.004, .011, .000), (.002, .004, .001), (.002, -.005, .001), (.004, -.012, -.001)], (.014, .018, -.010), (.044, .034, .027), (.0165, .0150, .0128, .0116, .0118, .0112, .0088), False)
def pose(b, fingers, thumb):                    # fingers: (lean, bend, bend, bend) each. thumb: (where its first bone points, where its back faces, bend, bend)
    return [Limb(k, axes((cos(radians(q[0])), sin(radians(q[0])), 0), (0, 0, 1)), l, q[1:]) for k, l, q in zip(b.K, b.L, fingers)]+[Limb(b.T, axes(thumb[0], thumb[1]), b.TL, (0, *thumb[2:]))]
BENDS = ((-20, 88), (0, 112), (0, 72))         # how far each joint of a finger goes
def close(b, lean, dist, stop=BENDS, press=.0008):      # shut the fingers one joint at a time until each bone touches something. dist: how far a point is from the thing held
    out = []
    for i, (k, l, a) in enumerate(zip(b.K, b.L, lean)):
        f = axes((cos(radians(a)), sin(radians(a)), 0), (0, 0, 1)); J = V(k); q = []
        for n in range(3):
            r = [x*b.R[i] for x in thick(b)[2*n:2*n+3]]; lo, hi = stop[n]; got = lo
            for d in np.arange(lo, hi+.1, 1.0):
                u = (rot(f.col[1], d)@f).col[0]
                if d > lo and min(dist(J+u*l[n]*t)-(r[0]+(r[1]-r[0])*min(1, t*2) if t < .5 else r[1]+(r[2]-r[1])*(t*2-1)) for t in (.3, .5, .7, .85, 1)) < -press: break
                got = d
            q.append(float(got)); f = rot(f.col[1], got)@f; J = J+f.col[0]*l[n]
        out.append((a, *q))
    return out
def thick(b): return (.0116, .0074, .0100, .0064, .0082, .0060, .0050) if b.bony else (.0124, .0108, .0112, .0100, .0102, .0096, .0076)      # knuckle, bone, joint, bone, joint, bone, tip
def rods(b, H):                                 # the fingers as (points, thicknesses)
    r = []
    for i, f in enumerate(H): q = [x*b.R[i] for x in thick(b)] if i < 4 else b.TR; r.append(([p for j in range(3) for p in (f.J[j], f.J[j].lerp(f.J[j+1], .5))]+[f.J[3]], list(q)))
    return r
def flesh(b, H, h, tris, fore=.05, fine=False, rough=0, seed=1):       # the skin over all of it. fore: how much of the forearm comes with it
    P = [p for f in H for p in f.J]+[V((-fore, .03, .03)), V((-fore, -.03, -.03)), V((.05, .05, .02)), V((.05, -.05, -.03))]; c = Clay([min(p[i] for p in P)-.022 for i in range(3)], [max(p[i] for p in P)+.022 for i in range(3)], h); k = b.bony; R = random.Random(seed)
    for i, (K, W) in enumerate(zip(b.K, b.W)):  # the bones of the hand
        K, W = V(K), V(W); c.rod([W, W.lerp(K, .5)+V((0, 0, .001)), K-V((.010, 0, 0)), K], [.0135, .0092, .0098, .0114] if k else [.0145, .0140, .0140, .0126], .011 if k else .014)
        if not k: c.rod([W+V((.02, 0, -.006)), K-V((.006, 0, .006))], [.0130, .0112], .012)
        else: c.rod([W+V((.02, 0, -.007)), K-V((.008, 0, .0065))], [.0095, .0085], .010)
    for a, z in zip(b.K, b.K[1:]): m = V(a).lerp(V(z), .5); c.rod([V((.030, m.y*.6, -.004)), m-V((.012, 0, .003))], [.0085, .0060] if k else [.0125, .0105], .010)            # what is between them
    T0, T1 = H[4].J[0], H[4].J[1]
    c.rod([V((.012, .010, -.008)), T0, T0.lerp(T1, .55), T1], [.0130, .0135, .0118, .0105] if k else [.0165, .0185, .0175, .0140], .014); c.rod([T0.lerp(T1, .3)+V((.010, -.010, -.003)), T1.lerp(V(b.K[0]), .45)-V((.010, 0, .004))], [.0100, .0055] if k else [.0140, .0095], .016)      # ball of the thumb, and the web
    c.rod([(.014, -.016, -.010), (.045, -.030, -.012), (.070, -.034, -.010)], [.0110, .0112, .0095] if k else [.0145, .0155, .0130], .014)        # heel of the hand
    c.rod([(-fore-.01, 0, -.001), (-.014 if k else -.006, 0, 0), (.010, 0, 0)], [.0205, .0188, .0170] if k else [.0235, .0240, .0230], .012)
    if k: c.ball((-.010, -.0165, .0080), .0078, .008); c.ball((-.004, .0150, .0030), .0075, .008); [c.rod([(-fore-.01, y*1.25, z), (-.012, y, z*.95), (.018, y*1.0, z*.75)], [.0050, .0042, .0030], .007) for y, z in ((.006, -.0165), (-.003, -.0180), (.009, .0165), (-.004, .0170))]     # ends of the arm bones, sinews
    for j, (P, r) in enumerate(rods(b, H)):
        c.rod(P, r, .0045 if k else .005); f = H[j]
        for q in range(3):                      # pads under the bones, and knobs of bone on the joints
            u, v = f.J[q], f.J[q+1]; m = -f.F[q].col[2]; a = r[2*q+1]; c.rod([u.lerp(v, .30)+m*a*.42, u.lerp(v, .72)+m*a*.45], a*(.80 if k else .88), .005)
            if q and k: c.ball(u+f.F[q].col[2]*r[2*q]*.42+f.F[q-1].col[2]*r[2*q]*.12, r[2*q]*.78, .004)
        if j < 4 and k:                         # cords on the back of the hand
            K = V(b.K[j]); c.ball(K+V((0, 0, .0042)), .0088, .006); W = V((.012, b.K[j][1]*.30, .0135)); c.rod([W, W.lerp(K+V((0, 0, .0120)), .5)+V((0, 0, .0012)), K+V((-.006, 0, .0118)), K+V((.010, 0, .0085))], [.0019, .0027, .0028, .0016], .0035)
    if k:                                       # veins, and hollows where the flesh has gone
        for a, z in zip(b.K, b.K[1:]): m = V(a).lerp(V(z), .5); c.ball((.066, m.y*.86, .0150), (.0300, .0058, .0060), .006, cut=True); c.ball((.064, m.y*.86, -.0205), (.024, .0050, .0036), .006, cut=True)
        for q in ((( .020, .012, .0145), (.045, .020, .0125), (.066, .0170, .0118), (.088, .0205, .0100)), ((.022, -.010, .0150), (.040, -.020, .0118), (.062, -.0225, .0100), (.080, -.0235, .0075)), ((-.04, .010, .0195), (-.01, .013, .0165), (.022, .010, .0150))): c.rod(q, .0014, .0025)
    if fine:                                    # creases: across the palm, and at every joint
        S = lambda x, y: V((x, y, -.030)); g = c.d; up = V((0, 0, 1)); vs, fs = c.mesh(60000); t = closest(vs, fs)
        def furrow(pts, r, sink=.0002, d=up):
            q = [t.ray_cast(V(p)-d*.03, d)[0] for p in pts]; q = [x+d*sink for x in q if x is not None]; len(q) > 1 and c.rod(q, [r*(.35+.65*sin(pi*(i+.5)/len(q))) for i in range(len(q))], .0015, True)
        way = lambda *P_: [V((float(np.interp(u, np.linspace(0, 1, len(P_)), [p[0] for p in P_])), float(np.interp(u, np.linspace(0, 1, len(P_)), [p[1] for p in P_])), 0))+V((R.uniform(-.0007, .0007), R.uniform(-.0007, .0007), 0)) for u in np.linspace(0, 1, 16)]
        furrow(way((.094, .036), (.080, .020), (.062, .010), (.040, .006), (.020, .004)), .0021); furrow(way((.091, .037), (.080, .018), (.070, -.006), (.058, -.032)), .0020); furrow(way((.087, -.042), (.090, -.022), (.096, -.002), (.108, .016)), .0019); furrow(way((.030, -.010), (.055, .000), (.085, .004)), .0011); furrow(way((.070, .024), (.054, .030), (.040, .034)), .0010); furrow(way((.075, -.020), (.050, -.012), (.032, -.014)), .0010); furrow(way((.004, .017), (.002, 0), (.004, -.017)), .0013); furrow(way((-.006, .017), (-.008, 0), (-.006, -.017)), .0010)
        for f in H:
            for q in (0, 1, 2):
                for o, w in ((0, .0013), (.0050, .0009)) if q else ((.013, .0013),):
                    m = f.F[q].col[2]; m = (m+f.F[max(0, q-1)].col[2]).normalized(); C = f.J[q]+f.F[q].col[0]*o; h_ = f.F[q].col[1]; furrow([C+h_*x*.0095 for x in np.linspace(-1, 1, 7)], w, d=m); q and furrow([C+h_*x*.0085-f.F[q].col[0]*.002 for x in np.linspace(-1, 1, 6)], .0010, d=-m)
    if rough: c.rough(.0060, rough, seed); c.rough(.0022, rough*.6, seed+1)
    return c.mesh(tris)
def claw(m, f, r, R, long=1.0, mat='BoneBurnt'):       # a long nail, thick, ridged and broken off. Returns which points are its own
    o = len(m.v); a, s, c = f.F[2].col; L_ = f.long[2]; base = f.J[2]+a*L_*.34+c*r*.72; n = 6; w = r*1.02; ln = (L_*.66+.0140*long*R.uniform(.7, 1.25)); edge = [R.uniform(-.0032, .0012) for _ in range(5)]; rs = []
    for i in range(n):
        t = i/(n-1); p = base+a*ln*t-c*(.0050*t*t*(1+long*.5)-.0010*sin(pi*t)); k = (.80, 1, 1.02, .96, .78, .46)[i]; row = []
        for q in range(5): x = -1+q*.5; row.append(p+s*(x*w*k)-c*(abs(x)**2.2*r*.46*k)+a*(edge[q] if i == n-1 else 0))
        rs.append(row+[q_-c*(.0012-.0004*t)-(q_-p).normalized()*.0004 for q_ in row[::-1]])
    m.rings(rs, mat); return range(o, len(m.v))
def manicure(m, f, r):                          # a clean short nail, as on the hands in reach()
    a, s, c = f.F[2].col; p = f.J[2]+a*f.long[2]*.62; k = r*.62; ring = lambda q, h: [p+c*h+s*k*q*cos(2*pi*i/8)+a*k*1.25*q*sin(2*pi*i/8) for i in range(8)]; m.rings([ring(1, r*.45), ring(1, r*.95), ring(.6, r*1.03)], 'Bone')
class Skinned:
    """Bends a finished hand: every point turns with the bones it lies on, so a shape made this way keeps the same points."""
    def __init__(s, b, H, vs, own):             # own: {points: finger} for nails, which don't bend
        s.b, s.H = b, H; P = np.array([tuple(v) for v in vs]); s.P = P; D = []; s.W = []; q = rods(b, H)
        for i, f in enumerate(H):
            d = np.full(len(P), 9.)
            for a, z, r in zip(q[i][0], q[i][0][1:], q[i][1]): a, u = np.array(a), np.array(z-a); t = np.clip((P-a)@u/(u@u), 0, 1); d = np.minimum(d, np.linalg.norm(P-a-t[:, None]*u, axis=1)-r)
            if i < 4: a, u = np.array(b.W[i], float), np.array(b.K[i])-np.array(b.W[i]); t = np.clip((P-a)@u/(u@u), 0, 1); d = np.minimum(d, np.linalg.norm(P-a-t[:, None]*u, axis=1)-.011)      # the bone in the palm belongs to it too, and stays
            D.append(d); w = []
            for j in range(3):                  # how far past each joint
                x = np.array((f.F[j].col[0]+(f.F[j-1].col[0] if j else f.F[0].col[0])).normalized()); r = (.030 if j == 0 else .010) if i == 4 else (.0125 if j == 0 else .0085); e = ((P-np.array(f.J[j]))@x)/r; k = np.clip(e*.5+(.5 if j or i < 4 else .15), 0, 1); w.append(k*k*(3-2*k))
            s.W.append(w)
        D = np.array(D); o = np.exp(-(D-D.min(0))/np.array([.0016]*4+[.0040])[:, None]); s.O = o/o.sum(0)
        for pts, i in own.items():
            pts = list(pts); s.O[:, pts] = 0; s.O[i, pts] = 1
            for j in range(3): s.W[i][j][pts] = 1
    def bent(s, G):                             # G: the hand in its new pose
        out = np.zeros_like(s.P)
        for i, (f, g) in enumerate(zip(s.H, G)):
            p = s.P.copy(); T_ = []; C = Matrix.Identity(3)
            for j in range(3): r = C.inverted()@(g.F[j]@f.F[j].inverted()); T_.append(r); C = C@r
            for j in (2, 1, 0):
                ax, an = T_[j].to_quaternion().to_axis_angle(); an = an if an < pi else an-2*pi; ax = np.array(ax); v = p-np.array(f.J[j]); t = (an*s.W[i][j])[:, None]; p = np.array(f.J[j])+v*np.cos(t)+np.cross(ax, v)*np.sin(t)+ax*(v@ax)[:, None]*(1-np.cos(t))
            out += p*s.O[i][:, None]
        return out
def keyed(me, shapes):                          # an object with these shapes. shapes: {name: points}
    o = obj(me); o.shape_key_add(name='Basis', from_mix=False)
    for n, P in shapes.items(): k = o.shape_key_add(name=n, from_mix=False); k.data.foreach_set('co', np.asarray(P, np.float32).ravel()); k.value = 0
    return o
def shackle(m, mat='Iron'):                     # a band of iron round the wrist, hinged on one side, bolted on the other, with a ring for the chain on the back
    A = lambda x, r, n=20: [(x, r*cos(2*pi*i/n), r*sin(2*pi*i/n)*.94) for i in range(n)]; prof = [(-.019, .0290), (-.0195, .0325), (-.0165, .0342), (0, .0336), (.0165, .0342), (.0195, .0325), (.019, .0290), (0, .0300)]
    k = 20; rs = [p for x, r in prof for p in A(x, r)]; e = len(prof); m.add(rs, [[j*k+i, j*k+(i+1) % k, ((j+1) % e)*k+(i+1) % k, ((j+1) % e)*k+i] for j in range(e) for i in range(k)], mat)
    for sy in (-1, 1):
        for x in (-.0105, .0105): m.tube([(x-.0062, sy*.0385, 0), (x+.0062, sy*.0385, 0)], [.0062]*2, 8, mat)
        m.tube([(-.0225, sy*.0385, 0), (.0225, sy*.0385, 0)], [.0030]*2, 6, mat); m.box(-.0165, .0165, *sorted((sy*.0300, sy*.0385)), -.0070, .0070, mat)
    m.tube([(.0225, .0385, 0), (.0245, .0385, 0)], [.0062, .0050], 6, mat)
    for x in (-.011, .011): m.lathe([(.0036, .0310), (.0036, .0335), (.0020, .0348)], 6, mat, (x, 0))
    m.box(-.0060, .0060, -.0050, .0050, .0300, .0350, mat); hoop(m, [(.0085*cos(2*pi*i/12), 0, .0400+.0085*sin(2*pi*i/12)) for i in range(12)], .0026, 5, mat)
REST = ([(3, 14, 20, 12), (0, 16, 24, 14), (-3, 20, 28, 16), (-7, 24, 30, 18)], ((.80, .56, -.34), (-.10, .62, .78), 14, 16))
WIDE = ([(15, -14, 34, 40), (4, -20, 38, 42), (-8, -18, 36, 40), (-22, -12, 32, 36)], ((.46, .86, -.24), (-.40, .40, .82), 6, 30))
BAR = V((.088, 0, -.0325))                      # the middle of a bar in his fist, in the hand's own axes. The bar runs along y, 2 cm thick each way
def his_hand(tris, fore, fine, seed, h=.0013, nails=1.0):         # -> mesh builder in the hand's axes, and its shapes
    b = HIS; H = pose(b, *REST); vs, fs = flesh(b, H, h, tris, fore, fine, .0005, seed); m = M(); m.add(vs, fs, 'SkinDead'); R = random.Random(seed*7+1); own = {}
    for i, f in enumerate(H): own[claw(m, f, (thick(b)[5]*b.R[i] if i < 4 else b.TR[5]), R, nails)] = i
    return m, Skinned(b, H, m.v, own), len(m.v)
def oppose(b, F_, d, back, aim=(.012, .13), swing=(-30, 60), dip=(-85, -20)):       # find a place for the thumb: against the thing, shut over the fingers, through neither. d: how far a point is from the thing
    r = rods(b, F_); r9 = b.TR[5]*1.28; seg = [(a, z-a, (z-a).length_squared, q) for P, th in r for a, z, q in zip(P, P[1:], th)]; fingers = lambda p: min((p-a-u*max(0, min(1, (p-a).dot(u)/l))).length-q for a, u, l, q in seg); best = None
    for ya in range(swing[0], swing[1], 6):
        for pi_ in range(dip[0], dip[1], 5):
            a = V((cos(radians(ya))*cos(radians(pi_)), sin(radians(ya))*cos(radians(pi_)), sin(radians(pi_))))
            for q1 in range(0, 60, 10):
                for q2 in range(0, 70, 14):
                    T = Limb(b.T, axes(a, back), b.TL, (0, q1, q2)); pts = [T.J[j].lerp(T.J[j+1], t) for j in range(3) for t in (.5, 1)][1:]; w = [min(d(p), fingers(p))-r9 for p in pts]; e = sum(max(0, -x-.0006)*30 for x in w)+sum(abs(x) for x in w[1:])+.10*abs(T.J[3].y-aim[0])+.05*max(0, T.J[3].x-aim[1])
                    if best is None or e < best[0]: best = (e, T, a, (q1, q2), min(w))
    print('GRIP', [tuple(round(q) for q in f) for f in F_ and [(math.degrees(f.F[0].col[0].angle(V((1, 0, 0)))), *(math.degrees(f.F[j].col[0].angle(f.F[j-1].col[0])) for j in (1, 2))) for f in F_]], 'thumb', round(best[0], 4), 'deepest', round(best[4], 4)); return F_+[best[1]]
def fist():                                     # his hand shut round a bar
    d = lambda p: math.hypot(p.x-BAR.x, p.z-BAR.z)-.020; return oppose(HIS, pose(HIS, close(HIS, (2, 0, -2, -4), d), REST[1])[:4], d, (-.6, .75, .1))

# ---------------------------------------------------------------- the hooded devil
# Standing. Straight arms, so that code can bend them. What is above the belt never bends: kneeling, it comes down by KNEEL in one piece, and so must the hood and the arms.
NECK, SHOULDER_, UPPER, FORE = V((0, -.095, 1.925)), V((.205, .000, 1.845)), .50, .53; KNEEL = V((0, -.06, -.80)); COAT_BELT = 1.215
TORSO = [(1.950, .070, .075, -.090, 40), (1.922, .105, .092, -.072, 33), (1.890, .160, .110, -.042, 27), (1.850, .192, .124, -.012, 24), (1.790, .197, .134, .012, 22), (1.700, .186, .138, .030, 21), (1.580, .173, .133, .038, 20), (1.460, .161, .122, .038, 18), (1.340, .149, .111, .034, 15), (1.255, .139, .105, .030, 12), (COAT_BELT, .134, .101, .030, 11)]       # height, half width, half depth, middle, how far open (degrees)
around = lambda a, w, d, cy, z: V((w*sin(a), cy-d*cos(a), z))           # a: 0 in front, on to his left
STAND = [(1.05, .122, .112, .030, 0), (.80, .116, .126, .022, 0), (.55, .120, .140, .016, 0), (.30, .156, .162, .014, 0), (-.05, .196, .196, .010, 0)]      # what is under the cloth from the belt down, and nobody sees: height, half width, half depth, middle, how far the knees stand apart
SPOTS = dict(stand=STAND, sway=STAND, kneel=[(.375, .165, .170, .000, 0), (.300, .185, .250, -.065, .10), (.200, .195, .315, -.075, .30), (.110, .192, .345, -.055, .30), (-.05, .185, .360, -.040, .25)], stream=[(1.05, .138, .110, .044, 0), (.80, .130, .112, .100, 0), (.55, .112, .106, .200, 0), (.30, .092, .100, .340, 0), (-.05, .070, .090, .520, 0)])
def under_cloth(P, kind, s, off):               # push points out of the body, which is s of the way from standing to `kind`. off: how far off it they stay
    k = KNEEL if kind == 'kneel' else V((0, 0, 0)); top = [(1.40, .132, .096, .030, 0), (COAT_BELT, .118, .086, .030, 0)]; A = np.array(top+STAND); B = np.array([(z+k.z, w, d, cy+k.y, q) for z, w, d, cy, q in top]+SPOTS[kind]); C = (A+(B-A)*s)[::-1]
    def f(p): w, d, cy, q = (np.interp(p[:, 2], C[:, 0], C[:, i]) for i in (1, 2, 3, 4)); w, d = w+off, d+off; x, y = p[:, 0]/w, (p[:, 1]-cy)/d; r = np.sqrt(x*x+y*y)+1e-9; return (r/(1-np.where(y < 0, q*np.exp(-(x/r/.30)**2), 0))-1)*np.minimum(w, d)
    for _ in range(2):
        e = f(P); i = np.where((e < 0) & (P[:, 2] < C[-1, 0]))[0]
        if not len(i): break
        p = P[i]; h = .004; g = np.stack([(f(p+np.eye(3)[j]*h)-e[i])/h for j in range(3)], 1); l = (g*g).sum(1)+1e-6; P[i] = p-g*(e[i]/np.maximum(l, .5))[:, None]
class Skirt:
    """A cloth that hangs from the belt, cut in rags at the bottom. cols and rows of points; col: angles from a0 to a1 (degrees); long, wide: length and how much it widens; rags: how many points wide they are."""
    def __init__(s, seed, a0, a1, cols, rows, start, long, wide, rags, torn, slit, closed=False, folds=(0, 0), train=0):
        R = random.Random(seed); s.cols, s.rows, s.closed = cols, rows, closed; w0, d0, cy = start; A = [radians(a0+(a1-a0)*i/(cols if closed else cols-1)) for i in range(cols)]; own = []; k = 0; s.cut = {}
        while len(own) < cols: n = R.randint(*rags); own += [k]*n; k += 1; s.cut[len(own)-1] = R.uniform(*slit)      # after this column a slit goes up to here
        own = own[:cols]; s.cut.pop(cols-1, None) if not closed else None; ends = {}; P = []; U_ = []
        for g in set(own): I = [i for i in range(cols) if own[i] == g]; tip = R.uniform(0, len(I)-1); base = R.uniform(0, 1)**1.6*torn; slope = R.uniform(.004, .022); ends.update({i: base+abs(i-I[0]-tip)*slope+R.uniform(0, .012) for i in I}); m_ = (I[0]+I[-1])/2; s.cut.update({(g, 'c'): m_})
        for j in range(rows):
            t = j/(rows-1)
            for i, a in enumerate(A):
                long_ = long+train*float(st_ss(.05, .95, (1-cos(A[i]))/2)); l = long_-ends[i]; q = t*long_ if t < .6 else long_*.6+(t-.6)/.4*(l-long_*.6); g = own[i]; c = s.cut[g, 'c']; slit_ = min([s.cut.get(e, 1) for e in range(cols) if own[e] == g and e in s.cut] or [1]); pull = (.10+.35*(t-slit_)/(1-slit_+1e-6)) if t > slit_ else 0; b = radians(a0+(a1-a0)*(i+(c-i)*pull)/(cols if closed else cols-1)); f = wide*(q/long)**.78; ripple = (folds[1]*(1+1.6*q/long))*sin(b*folds[0]+.7*sin(b*3+seed))+.05*f*sin(b*7+1.3*seed)
                P.append(around(b, w0+f+ripple, d0+f*1.05+ripple, cy, COAT_BELT-q*.97)); U_.append((i*(a1-a0)/360*(2*pi*(w0+wide*.62))/cols*360/(a1-a0), -q))
        s.P, s.uv = P, U_; s.F = []
        for j in range(rows-1):
            for i in range(cols if closed else cols-1):
                if i in s.cut and (j+.5)/(rows-1) > s.cut[i]: continue
                k = (i+1) % cols; s.F.append([j*cols+i, (j+1)*cols+i, (j+1)*cols+k, j*cols+k])
class Falling:
    """One cloth in the simulation: springs between its points, which never stretch much, and what it touches."""
    def __init__(s, c, off):
        s.c = c; n, k = c.cols, c.rows; s.x = np.array([tuple(p) for p in c.P]); s.top = s.x[:n].copy(); s.v = np.zeros_like(s.x); s.w = np.ones(len(s.x)); s.w[:n] = 0; s.off = off; s.F = np.array(c.F); real = {frozenset(e) for f in c.F for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[3]), (f[3], f[0]), (f[0], f[2]), (f[1], f[3]))}; at = lambda i, j: j*n+i % n; s.sets = []
        def group(edges, soft):                 # points that share no spring can be solved together
            for colour in range(max(q for _, _, q in edges)+1):
                e = np.array([(a, b) for a, b, q in edges if q == colour])
                if len(e): s.sets.append((e[:, 0], e[:, 1], np.linalg.norm(s.x[e[:, 0]]-s.x[e[:, 1]], axis=1), soft))
        I = range(n if c.closed else n-1); I2 = range(n if c.closed else n-2); ok = lambda *q: all(frozenset(p) in real for p in q)
        group([(at(i, j), at(i+1, j), i % 2) for j in range(k) for i in I if ok((at(i, j), at(i+1, j)))], 0); group([(at(i, j), at(i, j+1), j % 2) for j in range(k-1) for i in range(n)], 0)
        group([(at(i, j), at(i+1, j+1), i % 2) for j in range(k-1) for i in I if ok((at(i, j), at(i+1, j+1)))], .35); group([(at(i+1, j), at(i, j+1), i % 2) for j in range(k-1) for i in I if ok((at(i+1, j), at(i, j+1)))], .35)
        group([(at(i, j), at(i+2, j), (i//2) % 2) for j in range(k) for i in I2 if ok((at(i, j), at(i+1, j)), (at(i+1, j), at(i+2, j)))], .94); group([(at(i, j), at(i, j+2), (j//2) % 2) for j in range(k-2) for i in range(n)], .90)
        g = np.arange(len(s.x)); i, j = g % n, g//n; di = np.abs(i[:, None]-i[None]); di = np.minimum(di, n-di) if c.closed else di; s.near = np.triu(~((di <= 2) & (np.abs(j[:, None]-j[None]) <= 2)), 1)
    def step(s, h, kind, body_, field, wind, inner, contact):
        old = s.x.copy(); s.v += np.array(field)*h
        if wind is not None: f = s.F; q = np.cross(s.x[f[:, 2]]-s.x[f[:, 0]], s.x[f[:, 3]]-s.x[f[:, 1]]); N = np.zeros_like(s.x); [np.add.at(N, f[:, i], q) for i in range(4)]; N /= np.linalg.norm(N, axis=1)[:, None]+1e-9; s.v += N*(((np.array(wind)-s.v)*N).sum(1)*5*h)[:, None]
        s.x = s.x+s.v*h*(s.w > 0)[:, None]; s.x[:s.c.cols] = s.top
        for a, b, l, soft in s.sets: d = s.x[b]-s.x[a]; q = np.linalg.norm(d, axis=1)+1e-9; w = s.w[a]+s.w[b]+1e-9; e = (d.T*((q-l)/q/w*(1-soft))).T; s.x[a] += e*s.w[a][:, None]; s.x[b] -= e*s.w[b][:, None]
        if contact:                             # with itself, and with the cloth beneath
            q = (s.x*s.x).sum(1); d2 = q[:, None]+q[None]-2*s.x@s.x.T; a, b = np.where((d2 < .015**2) & s.near)
            if len(a): d = s.x[b]-s.x[a]; l = np.linalg.norm(d, axis=1)+1e-6; e = d/l[:, None]*((l-.015)*.4)[:, None]; k = np.bincount(np.concatenate([a, b]), minlength=len(s.x))[:, None]+1e-9; m = np.zeros_like(s.x); np.add.at(m, a, e); np.add.at(m, b, -e); s.x += m/np.maximum(k, 1)*(s.w > 0)[:, None]
            for t in inner:
                for i in range(s.c.cols, len(s.x)):
                    c_, n_, _, d = t.find_nearest(V(s.x[i]), .02)
                    if c_ is not None and -.018 < (V(s.x[i])-c_).dot(n_) < .008: s.x[i] = c_+n_*.008
        under_cloth(s.x, kind, body_, s.off)
        if kind != 'kneel': side = np.interp(s.x[:, 2], [.12, .20, .42, .52, .95, 1.05], [.40, .222, .222, .150, .150, .20])+np.clip(np.abs(s.x[:, 1]+.01)-.10, 0, 1)*2.5+.003*s.off*100-.007; s.x[:, 0] = np.clip(s.x[:, 0], -side, side)      # his hands and chains hang there
        mid = s.top.mean(0); out = np.hypot(s.x[s.c.cols:, 0]-mid[0], s.x[s.c.cols:, 1]-mid[1]); s.x[s.c.cols:, 2] = np.minimum(s.x[s.c.cols:, 2], s.top[:, 2].min()-.006-(.72*body_*np.maximum(0, out-.150) if kind == 'kneel' else 0)); low = s.x[:, 2] < .004+s.off*.4; s.x[low, 2] = .004+s.off*.4; s.x[:s.c.cols] = s.top; s.v = (s.x-old)/h*.992; s.v[low, :2] *= .55; m = np.linalg.norm(s.v, axis=1); fast = m > 5; s.v[fast] *= (5/m[fast])[:, None]
def settle(skirts, moves, rest=80, sub=10):     # let the cloths fall on him as he stands; then, each time from there, do the moves. moves: {name: (kind of body, frames to move, frames in all, field, wind)}. Returns {name: a list of points for every cloth}
    C = [Falling(c, .003+.010*i) for i, c in enumerate(skirts)]; h = 1/30/sub
    def go(frames, kind, take, field, wind):
        T0 = [c.top.copy() for c in C]
        for t in range(frames):
            for q in range(sub):
                k = smooth(0, 1, min(1, (t+(q+1)/sub)/max(1, take))) if kind != 'stand' else 0; touch = q in (3, 8); trees = []
                for c, top in zip(C, T0):
                    c.top = top+np.array(KNEEL)*k if kind == 'kneel' else top; c.step(h, kind, k, field if kind != 'stand' or name else (0, 0, -9.81), wind, trees if touch else (), touch)
                    if touch: trees.append(closest(c.x, c.c.F))
    name = ''; go(rest, 'stand', 1, (0, 0, -9.81), None); keep = [(c.x.copy(), c.v*0, c.top.copy()) for c in C]; out = {'Basis': [k[0] for k in keep]}
    for name, (kind, take, frames, field, wind) in moves.items():
        for c, (x, v, top) in zip(C, keep): c.x, c.v, c.top = x.copy(), v.copy(), top.copy()
        go(frames, kind, take, field, wind); out[name] = [c.x.copy() for c in C]
    return out

# ---- hood, arms, chains
def fuse(name, parts, keys=()):                 # several meshes into one object with shapes. parts: (mesh, {shape: points}); a part without a shape stays as it is in it
    vs, fs, mi, sm, uv, mats = [], [], [], [], [], []; K = {k: [] for k in keys}
    for me, sh in parts:
        o = len(vs); own = [tuple(v.co) for v in me.vertices]; vs += own; ix = []
        for q in me.materials: q.name in mats or mats.append(q.name); ix.append(mats.index(q.name))
        L_ = me.uv_layers[0].data
        for f in me.polygons: fs.append([i+o for i in f.vertices]); mi.append(ix[f.material_index]); sm.append(f.use_smooth); uv += [tuple(L_[i].uv) for i in f.loop_indices]
        for k in keys: q = sh.get(k); K[k].append(np.array(own) if q is None else np.asarray(q)); assert len(K[k][-1]) == len(own), (name, k, len(K[k][-1]), len(own))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); [me.materials.append(MATS[q]) for q in mats]; me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', sm); me.uv_layers.new(name='UVMap').data.foreach_set('uv', [c for q in uv for c in q]); me.update(); return keyed(me, {k: np.vstack(q) for k, q in K.items()}) if keys else obj(me)
def spline(rows, t): k = np.arange(len(rows)); return [float(st_curve(t*(len(rows)-1), k, np.array([r[i] for r in rows], float))) for i in range(len(rows[0]))]
def fabric(name, rows, uvs, mat, thick=.006, closed=False, lining=None, holes=()):       # rows of points -> a cloth with two sides. holes: (row, column) of patches that are torn out
    n = len(rows[0]); P = [V(p) for r in rows for p in r]; F = [[j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i] for j in range(len(rows)-1) for i in range(n if closed else n-1) if (j, i) not in holes]; return twosided(name, P, F, uvs, mat, thick, lining)
def normals(P, F):
    N = [V((0, 0, 0)) for _ in P]
    for f in F:
        c = (P[f[2]]-P[f[0]]).cross(P[f[3 % len(f)]]-P[f[1]])
        for i in f: N[i] += c
    return [q.normalized() if q.length > 1e-12 else V((0, 0, 1)) for q in N]
def twosided(name, P, F, uvs, mat, thick, lining=None):         # the faces' own side is the outside; the inside lies `thick` below it
    N = normals(P, F); o = len(P); low = [p-n*thick for p, n in zip(P, N)]; E = {}
    for f in F:
        for a, b in zip(f, f[1:]+f[:1]): E[a, b] = E.get((a, b), 0)+1
    rim = [[b, a, a+o, b+o] for a, b in E if (b, a) not in E]; q = lambda k: (uvs[k % o][0]/TILE[mat], uvs[k % o][1]/TILE[mat]); me = sheet(name, P+low, F+[[i+o for i in f[::-1]] for f in F]+rim, [q(k) for k in range(2*o)], mat)
    if lining: me.materials.append(MATS[lining]); [setattr(me.polygons[i], 'material_index', 1) for i in range(len(F), 2*len(F))]
    return shade(me)
HOOD = [(-.090, .198, .070, -.118, .030, .190, -.050, -.030), (-.050, .168, .058, -.126, .028, .180, -.030, -.016), (-.012, .130, .046, -.134, .022, .160, -.014, -.004), (.030, .110, .042, -.146, .014, .142, 0, 0), (.085, .111, .062, -.164, .006, .142, 0, .004), (.145, .119, .084, -.184, .002, .152, 0, .006), (.205, .124, .095, -.200, .000, .162, -.002, .008), (.262, .120, .094, -.212, -.004, .166, -.006, .008), (.314, .106, .080, -.219, -.010, .160, -.012, .008), (.356, .083, .057, -.220, -.018, .146, -.018, .006), (.388, .054, .032, -.217, -.026, .124, -.022, .000), (.408, .026, .013, -.212, -.034, .098, -.024, -.008), (.418, .000, .000, -.208, -.040, .080, -.026, -.014)]      # height, half width, half width of the opening, how far the edge, the middle and the back are, and how much the edge and the back are higher
def hood_point(t, u, out=0):                    # t: 0 at the hem to 1 at the ridge. u: -1 at one edge of the opening, round the back, to 1 at the other. out: how far off the cloth
    z, w, g, yf, yc, yb, zf, zb = spline(HOOD, t); s = 1 if u > 0 else -1; k = abs(u); m = .46                     # u .46: the widest place
    if k > m: q = (k-m)/(1-m)*pi/2; x, y, dz = g+(w-g)*cos(q)**.85, yc+(yf-yc)*sin(q), zf*sin(q)**2
    else: q = (1-k/m)*pi/2; x, y, dz = w*cos(q)**.92, yc+(yb-yc)*sin(q), zb*sin(q)**2
    a = u*3.0; low = float(st_ss(.40, .05, t)); high = float(st_ss(.55, .95, t)); f = .0110*sin(a*4.2+t*9.0+.7*sin(a+2))*(1-high)*(1-.4*low)+.0070*sin(a*8.5-t*14+1)*(1-high*.6)+.0050*sin(t*24+a*1.2+2.2*abs(a))*float(st_ss(.12, .30, t))*float(st_ss(.72, .40, t))+.0150*low*sin(a*5.3+.8)*(1-abs(1-2*abs(k-.5))*.0)+.0050*sin(t*31+3*abs(a))*max(0, 1-abs(t-.27)/.16)-.0070*max(0, 1-((k-.80)/.13)**2)*float(st_ss(.25, .5, t))+.0060*noise.noise(V((a*1.7, t*7, 5)))
    n = V((x/max(w, .02)**2, (y-yc)/.17**2, 0)); n = n.normalized() if n.length > 1e-6 else V((0, 0, 1)); n = (n*(1-high*.7)+V((0, 0, high*.9))).normalized(); fade = min(1, w/.05); return V((s*x, y, z+dz))+V((s*n.x, n.y, n.z))*(f*fade+out)
def hood():
    R = random.Random(13); nu, nt = 46, 27; us = [-1+2*i/nu for i in range(nu+1)]; ts = [(j/nt) for j in range(nt+1)]; rag = [R.choice((0, .012, .03, .055))*R.uniform(.4, 1)+.012*(i % 2) for i in range(nu+1)]; rows, uvs = [], []
    for t in ts:
        r = []
        for i, u in enumerate(us): p = hood_point(t, u); p.z -= rag[i]*max(0, 1-t/.09); r.append(p); uvs.append((u*.42, t*.62))
        rows.append(r)
    out = fabric('Devil_Hood', rows, uvs, 'RobeBlack', .010); m = M()
    edge = [hood_point(t, -1) for t in np.linspace(.20, .985, 20)]+[hood_point(t, 1) for t in np.linspace(.985, .20, 20)]; m.tube([p+V((0, .002, 0)) for p in edge], [.0095+.0022*sin(i*1.7)+.0012*sin(i*3.1)+.004*(abs(i-19.5) < 2) for i in range(len(edge))], 6, 'RobeBlack')      # the hem of the opening, rolled
    # the dark: it starts a finger's width inside the opening, and there is no way past it
    ins = []
    for d, k in ((.018, -.0135), (.050, -.016), (.105, -.020)):       # along the inside of the cloth, back from the edge
        ring_ = []
        for t in list(np.linspace(.155, .975, 20)): ring_.append(hood_point(t, -(1-d/.36), k))
        for t in list(np.linspace(.975, .155, 20)): ring_.append(hood_point(t, 1-d/.36, k))
        ins.append(ring_)
    n = len(ins[0]); v = M(); vs = [p for r in ins for p in r]; mid = len(vs); vs.append(sum(ins[-1], V())/n+V((0, .02, 0))); fs = [[j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n] for j in range(2) for i in range(n)]+[[2*n+i, mid, 2*n+(i+1) % n] for i in range(n)]
    dark = sheet('dark', vs, fs, [(0, 0)]*len(vs), 'Void'); bm = bmesh.new(); bm.from_mesh(dark); bm.normal_update()
    if sum(f.normal.y*f.calc_area() for f in bm.faces) > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)      # it faces the opening
    bm.to_mesh(dark); bm.free()
    # the point of the hood, fallen down his back
    way = [(0, .030, .372, .070, .052), (0, .110, .345, .068, .050), (.002, .172, .282, .058, .040), (.006, .206, .195, .046, .030), (.008, .216, .100, .037, .023), (.006, .218, .010, .030, .017), (.012, .226, -.080, .022, .012), (.024, .230, -.165, .010, .006)]; rs = []; u_ = []
    for j in range(22):
        x, y, z, w, d = spline(way, j/21); a, b = V(spline(way, max(0, j-.5)/21)[:3]), V(spline(way, min(21, j+.5)/21)[:3]); e = (b-a).normalized(); back = V((1, 0, 0)).cross(e).normalized(); back = back if back.y > 0 else -back
        rs.append([V((x, y, z))+V((1, 0, 0))*w*cos(q)*(1+.10*sin(3*q+j*.8))+back*d*sin(q)*(1+.18*sin(2*q-j*.9)) for q in [2*pi*i/14 for i in range(14)]])
    m.rings(rs, 'RobeBlack'); me = m.mesh('fall'); shade(me); return merge('Devil_Hood', out, me, dark)
def eyes():                                     # two points of light, and nothing round them
    m = M()
    for sx in (-1, 1): m.rings([[(sx*.0300+r*cos(2*pi*i/8), -.112+y, .206+r*sin(2*pi*i/8)*.85) for i in range(8)] for y, r in ((-.0042, .0008), (-.0034, .0028), (0, .0042), (.0034, .0028), (.0042, .0008))], 'DevilEye')
    return shade(m.mesh('Devil_Eyes'))
def sleeve(path, n, seed, folds, crease=0, uv=.45):             # path: (z, half width, half depth, middle y). A tube of cloth that hangs along -Z. Returns rows of points and texture coordinates
    R = random.Random(seed); k0 = [R.uniform(0, 6.28) for _ in range(4)]; rows, uvs = [], []
    for j, (z, w, d, cy) in enumerate(path):
        for i in range(n): uvs.append((uv*i/n, z))
        rows.append([V((w*(1+f)*cos(a), cy+d*(1+f)*sin(a), z+crease*.010*sin(2*a+j*1.9))) for i in range(n) for a in [2*pi*i/n] for f in [folds(a, z)+crease*(.055*sin(3*a+j*2.1+k0[0])+.035*sin(5*a-j*1.3+k0[1]))]])
    return rows, uvs
def dense(path, n): return [tuple(spline(path, i/(n-1))) for i in range(n)]
def upper_arm(sx):                              # a tight sleeve that ends in a ball at the elbow, and over it a loose one, torn off above it
    R = random.Random(50+sx); wild = lambda a, z: (.085*sin(3*a+z*15+sx)+.055*sin(5*a-z*24))*float(st_ss(.02, -.10, z)); path = dense([(.066, .010, .010, 0), (.054, .040, .038, 0), (.022, .064, .060, 0), (-.030, .069, .064, 0), (-.120, .062, .059, .002), (-.260, .054, .053, .002), (-.400, .051, .051, 0), (-.480, .053, .053, 0), (-.515, .050, .050, 0), (-.540, .034, .034, 0), (-.551, .008, .008, 0)], 22); rows, uvs = sleeve(path, 16, 30+sx, wild)
    m = M(); m.rings(rows, 'RobeBlack'); tight = m.mesh('t'); o = obj(tight); wrap(o, ('RobeBlack',), 0, 0, .06, 'Z'); bpy.data.objects.remove(o); n = 24; rag = [R.uniform(0, .05) for _ in range(n)]
    rows, uvs = sleeve(dense([(-.060, .066, .061, 0), (-.140, .070, .066, .002), (-.260, .069, .068, .006), (-.360, .071, .074, .012), (-.430, .076, .082, .018), (-.480, .080, .088, .022)], 13), n, 40+sx, lambda a, z: wild(a, z)+(.10*sin(6*a+z*5)+.05*sin(9*a))*float(st_ss(-.12, -.44, z)), 0, .5); rows[-1] = [p-V((0, 0, rag[i])) for i, p in enumerate(rows[-1])]; rows[-2] = [p-V((0, 0, rag[i]*.4)) for i, p in enumerate(rows[-2])]
    return merge('Devil_Upper_'+('L' if sx > 0 else 'R'), shade(tight), fabric('l', rows, uvs, 'RobeBlack', .005, True))
def forearm(sx):                                # a wide sleeve, torn and longest underneath, and a thin arm in it. Underneath is +Y, where the elbow points
    R = random.Random(60+sx); n = 30; N_ = 19; path = dense([(.060, .010, .010, 0), (.048, .036, .036, 0), (.014, .058, .058, 0), (-.040, .059, .060, .002), (-.120, .056, .061, .006), (-.210, .060, .074, .016), (-.300, .069, .095, .032), (-.380, .080, .122, .054), (-.450, .092, .150, .078)], N_); out = {}
    rag = [R.uniform(0, .018) for _ in range(n)]; i = 0
    while i < n:                                # rags of different lengths
        w = R.randint(2, 5); l = R.uniform(0, .075); t = R.uniform(0, w)
        for k in range(i, min(n, i+w)): rag[k] += max(0, l-abs(k-i-t)*.012)
        i += w
    for name, hang in (('Basis', 0), ('Hang', 1)):
        fold = lambda a, z: (.16*sin(5*a+.6*sx+z*3)+.08*sin(8*a+z*8))*float(st_ss(-.10, -.40, z))+(.075*sin(3*a+z*26)+.050*sin(5*a-z*35))*float(st_ss(-.02, -.09, z))*float(st_ss(-.46, -.26, z)); rows, uvs = sleeve(path, n, 70+sx, fold, .25, .55)
        for q, k in ((1, .33), (2, .66), (3, 1)):              # past the end of the path: the hem, shorter in front, so that the wrist shows
            r = []
            for i in range(n): a = 2*pi*i/n; b = rows[N_-1][i]; low = max(0, sin(a)); r.append(b+V((.10*(b.x)*k, .022*low*k, -k*(.012+.150*low**1.5+rag[i]))))
            rows.append(r); uvs += [(.55*i/n, r[i].z) for i in range(n)]
        if hang:                                # for an arm held out level: the wide end falls away from it, straight down
            for r in rows:
                for i, p in enumerate(r): d = float(st_ss(-.10, -.50, p.z)); low = max(0, p.y+.02)/.20; r[i] = V((p.x*(1-.45*min(1, low)*d), p.y+d*.95*low*.20, p.z+d*low*.055))
        out[name] = rows, uvs
    me = fabric('s', *out['Basis'], 'RobeBlack', .006, True); hung = fabric('h', *out['Hang'], 'RobeBlack', .006, True); shapes = np.array([v.co[:] for v in hung.vertices]); bpy.data.meshes.remove(hung); a = M()
    for P, r in (([(0, 0, -.20), (0, .002, -.30), (0, 0, -.42), (0, 0, -.500), (0, 0, -.545)], (.027, .0255, .0215, .0195, .0170)), *(([(x*.8, y*.8, -.22), (x*1.25, y*1.25, -.34), (x, y, -.53)], (.0085, .0075, .0050)) for x, y in ((.016, .006), (-.015, .008), (.004, -.017), (-.006, .016)))): a.tube(P, r, 11 if len(P) == 5 else 6, 'SkinDead')
    arm = shade(a.mesh('a')); return fuse('Devil_Fore_'+('L' if sx > 0 else 'R'), [(me, {'Hang': shapes}), (arm, {})], ('Hang',))
def chain_down(sx):                             # 0.6 m of heavy chain, and the last link torn open
    R = random.Random(80+sx); m = M(); z = -.004; k = 0; x0 = sx*.0400; tilt = 0
    while z > -.572:
        tilt = R.uniform(-9, 9); turn = Matrix.Rotation(radians((90 if k % 2 else 0)+tilt), 3, 'Z')@Matrix.Rotation(radians(R.uniform(-4, 4)), 3, 'X'); L_, W_ = .0215, .0150; c = V((x0+R.uniform(-.0012, .0012), R.uniform(-.0012, .0012), z-L_)); last = z-.043 <= -.572
        oval = [V((0, W_*(abs(sin(q))**.8)*(1 if sin(q) > 0 else -1), L_*1.16*cos(q)*(1 if abs(cos(q)) < .99 else 1))) for q in [2*pi*(i+.5)/12 for i in range(12)]]
        if last: m.tube([c+turn@(p+V((0, .010*max(0, (i-7)/4)**1.5, -.006*max(0, (i-7)/4)))) for i, p in enumerate(oval[1:])], [.0050]*9+[.0042, .0028], 5, 'Iron')
        else: hoop(m, [c+turn@p for p in oval], [.0050*R.uniform(.92, 1.06) for _ in oval], 5, 'Iron')
        z -= .0400; k += 1
    return shade(m.mesh('Devil_Chain_'+('L' if sx > 0 else 'R')))

# ---- the robe
SHAPES = ('Kneel', 'Stream', 'Sway_L', 'Sway_R', 'Breathe'); LIFT = .014       # LIFT: how far the shoulders, and so the hood and arms, rise with Breathe at 1
MANTLE = [(1.950, .078, .084, -.092, 34), (1.928, .122, .104, -.074, 30), (1.914, .184, .122, -.046, 27), (1.894, .244, .138, -.018, 25), (1.858, .284, .152, .002, 24), (1.800, .300, .162, .014, 24), (1.725, .305, .170, .024, 25), (1.645, .307, .176, .030, 26), (1.560, .309, .180, .036, 27)]
CHEST = [(1.910, .080, .074, -.082, .50), (1.882, .125, .092, -.056, .40), (1.850, .165, .108, -.026, .33), (1.790, .182, .118, .004, .25), (1.700, .174, .124, .024, .17), (1.600, .163, .120, .033, .09), (1.520, .155, .114, .035, .02), (1.420, .147, .108, .034, -.03), (1.320, .139, .101, .032, -.05), (COAT_BELT-.01, .127, .092, .030, -.05)]
def breath(p): k = float(st_ss(COAT_BELT, 1.66, p[2])); return (p[0]*(1+.030*k*(1-st_ss(1.80, 1.93, p[2]))), .02+(p[1]-.02)*(1+.050*k*(1-st_ss(1.80, 1.93, p[2]))), p[2]+LIFT*k)
def stiff(P, loose=0):                          # what every shape does to something above the belt. loose: how much of it swings
    P = np.array([tuple(p) for p in P]); z = P[:, 2]; low = np.clip((1.90-z)/.40, 0, 1)*loose; out = {'Kneel': P+np.array(KNEEL), 'Breathe': np.array([breath(p) for p in P])}
    back = np.clip((P[:, 1]+.02)/.15, 0, 1); q = P.copy(); q[:, 1] += low**1.5*(.10+.12*back)+.012*low*np.sin(z*60+P[:, 0]*25); q[:, 2] += low**1.5*.10*back; out['Stream'] = q
    for n, d in (('Sway_L', 1), ('Sway_R', -1)): q = P.copy(); q[:, 0] += d*.022*low**1.3; out[n] = q
    return out
def rope(m, pts, r, turns, strands=3, n=9):     # laid rope
    P = [V(p) for p in pts]; ln = [0]; rs = []; u = None
    for a, b in zip(P, P[1:]): ln.append(ln[-1]+(b-a).length)
    for j, p in enumerate(P):
        d = (P[min(j+1, len(P)-1)]-P[max(j-1, 0)]).normalized(); u = (u-d*u.dot(d)).normalized() if u else d.cross(V((.2, .9, .3))).normalized(); w = d.cross(u); rs.append([p+(u*cos(q)+w*sin(q))*r*(1+.20*cos(strands*(q-ln[j]*turns))) for q in [2*pi*i/n for i in range(n)]])
    m.rings(rs, 'Leather')
def robe():                                     # everything from his shoulders to the floor, and its shapes
    R = random.Random(1888); parts = []; G = (0, 0, -9.81)
    def cloth(name, rows, uvs, mat, thick, loose, closed=False, cut=()): me = fabric(name, rows, uvs, mat, thick, closed, None, cut); parts.append((me, stiff([v.co for v in me.vertices], loose)))
    # above the belt: the robe, open in front, and a short torn cape over it
    n = 64; rows, uvs = [], []
    for t in np.linspace(0, 1, 17):
        z, w, d, cy, gap = spline(TORSO, t); r = []
        for i in range(n+1):
            a = radians(gap+(360-2*gap)*i/n); k = 1+(.050*sin(a*8+z*7+1.5*sin(z*5))+.028*sin(a*15-z*19))*float(st_ss(1.90, 1.72, z))+.045*cos(20*a)*float(st_ss(1.50, COAT_BELT, z)); r.append(around(a, w*k, d*k, cy, z)); uvs.append((a*.17, z))
        rows.append(r)
    cloth('t', rows[::-1], [uvs[j*(n+1)+i] for j in range(16, -1, -1) for i in range(n+1)], 'RobeBlack', .007, 0)
    n = 84; rows, uvs = [], []; rag = [R.uniform(0, .012) for _ in range(n+1)]; cut = set(); i = 0
    while i <= n:
        w = R.randint(4, 8); l = R.uniform(0, .10); t0 = R.uniform(0, w)
        for k in range(i, min(n+1, i+w)): rag[k] += max(0, l-abs(k-i-t0)*.014)
        i += w; [cut.add((j, i-1)) for j in range(R.randint(9, 13), 16)]
    for j, t in enumerate(np.linspace(0, 1, 17)):
        z, w, d, cy, gap = spline(MANTLE, t); r = []
        for i in range(n+1):
            a = radians(gap+(360-2*gap)*i/n); back = (1-cos(a))/2; low = float(st_ss(.25, 1, t)); k = 1+low*(.062*sin(a*13+.8*sin(a*2))+.036*sin(a*7+2)+.020*sin(a*25))+.014*sin(a*5+z*20); r.append(around(a, w*k, d*k, cy+.035*low*back, z-float(st_ss(.35, 1, t))*(.140*back**2-.075*(1-back)**2+rag[i]))); uvs.append((a*.24, z))
        rows.append(r)
    cloth('m', rows[::-1], [uvs[j*(n+1)+i] for j in range(16, -1, -1) for i in range(n+1)], 'RobeBlack', .007, 1, False, {(15-j, i) for j, i in cut})
    # the coat they buried him in, buttoned, with a black cravat and its pin
    m = M(); B = 'BurialSuit'; fold = lambda a, z: .012*sin(a*5+z*23)+.010*sin(a*11-z*31); st_wrap(m, CHEST, B, .005, 34, fold)
    m.rings([st_oval(w-.010, d-.009, cy, z, 22, None) for z, w, d, cy, _ in CHEST[1:8]][::-1], 'CoatWool')
    for sx in (-1, 1): st_slab(m, [(sx*x, z) for x, z in ((.034, 1.905), (.078, 1.880), (.104, 1.842), (.082, 1.822), (.112, 1.800), (.100, 1.735), (.066, 1.62), (.018, 1.515), (.010, 1.53), (.030, 1.66), (.045, 1.78), (.044, 1.86))], CHEST, B, .006, .005)
    for i, z in enumerate((1.488, 1.424, 1.360, 1.296)):
        if i == 2: m.tube([(.010, st_chest(CHEST, .010, z)-.004, z), (.013, st_chest(CHEST, .010, z)-.010, z-.010), (.012, st_chest(CHEST, .010, z)-.009, z-.026)], [.0010, .0009, .0004], 4, 'Feather'); continue       # one has come off
        m.rings([[(.010+r*cos(2*pi*k/10), y_+st_chest(CHEST, .010, z)-.002, z+r*sin(2*pi*k/10)) for k in range(10)] for y_, r in ((.002, .0100), (-.004, .0100), (-.0065, .0060))], 'Iron')
    P_ = lambda a, z: .055*sin(a*9+z*60)*max(0, cos(a)); m.rings([st_oval(w, d, cy, z, 24, P_, .9) for z, w, d, cy in ((1.896, .012, .006, -.140), (1.892, .024, .014, -.148), (1.882, .030, .018, -.156), (1.872, .027, .016, -.155), (1.862, .032, .018, -.153), (1.835, .046, .024, -.144), (1.790, .052, .024, -.130), (1.740, .050, .018, -.115), (1.700, .044, .012, -.102))], 'Rubber')
    z = 1.850; y0 = -.170; m.rings([[(r*cos(2*pi*i/10)+.002, y, z+r*sin(2*pi*i/10)) for i in range(10)] for y, r in ((y0+.006, .0060), (y0-.0025, .0060), (y0-.0045, .0042), (y0-.0065, .0034), (y0-.0088, .0010))], 'Gold')
    st_split(m, [(.060, -.10, 1.70), (.064, -.10, 1.66), (.060, -.10, 1.60), (.066, -.10, 1.55)], (.35, -1, 0), .0065, R, 9); me = shade(m.mesh('coat'), 'Iron', 'Gold'); parts.append((me, stiff([v.co for v in me.vertices])))
    # below it: three skirts, one over the other, that have fallen into place
    under = Skirt(3, 0, 360, 48, 18, (.120, .088, .030), 1.26, .16, (5, 9), .09, (.80, .92), True, (11, .004)); coat = Skirt(5, -118, 118, 52, 16, (.126, .093, .030), .74, .13, (6, 10), .17, (.66, .90), False, (9, .004)); coat.cut[25] = .05; over = Skirt(7, 21, 339, 116, 32, (.144, .111, .030), 1.27, .33, (5, 9), .26, (.56, .86), False, (16, .013), .36)
    got = settle([under, coat, over], dict(Kneel=('kneel', 75, 125, G, None), Stream=('stream', 14, 46, (0, 9, -8.4), (0, 4, 0)), Sway_L=('sway', 1, 34, (2.5, 0, -9.4), None), Sway_R=('sway', 1, 34, (-2.5, 0, -9.4), None)))
    for i, (c, mat, thick) in enumerate(((under, 'RobeBlack', .004), (coat, 'BurialSuit', .005), (over, 'RobeBlack', .006))):
        side = lambda P: twosided('s', [V(p) for p in P], c.F, c.uv, mat, thick) if thick else shade(sheet('s', P, c.F, [(u/TILE[mat], v/TILE[mat]) for u, v in c.uv], mat)); me = side(got['Basis'][i]); sh = {}
        for k in SHAPES[:4]: q = side(got[k][i]); sh[k] = np.array([v.co[:] for v in q.vertices]); bpy.data.meshes.remove(q)
        parts.append((me, sh))
    # the rope round his waist: twice about, a knot, two ends that hang
    m = M(); ring_ = lambda z, o: [around(radians(q), .141+o+.003*cos(q*.38), .108+o+.003*cos(q*.38), .030, z+.0035*sin(radians(q*2+z*900))) for q in np.linspace(0, 360, 61)]
    rope(m, ring_(COAT_BELT+.012, .008), .0120, 95); rope(m, ring_(COAT_BELT-.012, .015), .0125, 95); knot = V((.022, -.100, COAT_BELT-.004)); rope(m, [knot+V(q) for q in ((-.030, .004, .014), (-.016, -.012, .018), (.006, -.018, .012), (.018, -.012, -.004), (.008, -.012, -.020), (-.012, -.016, -.016), (-.020, -.014, .002), (-.004, -.024, .010), (.014, -.018, .016), (.030, .004, .010))], .0120, 80); me = shade(m.mesh('belt')); parts.append((me, stiff([v.co for v in me.vertices])))
    def tail(shape, long, x, seed):             # an end of the rope, lying on whatever is under it
        top = knot+V((x, -.018, -.012))+(KNEEL if shape == 'Kneel' else V((0, 0, 0))); trees = [closest(got[shape][i], c.F) for i, c in enumerate((under, coat, over))]; pull = V(dict(Stream=(0, 9, -8.4), Sway_L=(2.5, 0, -9.4), Sway_R=(-2.5, 0, -9.4)).get(shape, (0, 0, -1))).normalized(); P = [top]; ds = long/22
        for i in range(22):
            q = P[-1]+(pull+V((.10*sin(i*.9+seed), 0, 0))).normalized()*ds
            for _ in range(3):
                for t in trees:
                    c_, n_, _, d = t.find_nearest(q, .10)
                    if c_ is not None and (q-c_).dot(n_) < .0125: q = c_+n_*.0125
                q.z = max(q.z, .012); q = P[-1]+(q-P[-1]).normalized()*ds
            P.append(q)
        k = M(); rope(k, P, .0098, 95); e = P[-1]; d = (P[-1]-P[-3]).normalized(); u = d.cross(V((.9, .2, .1))).normalized(); w = d.cross(u); k.rings([[e+d*a+(u*cos(2*pi*i/8)+w*sin(2*pi*i/8))*r for i in range(8)] for a, r in ((-.014, .010), (-.006, .0165), (.006, .0170), (.014, .011), (.030, .0125), (.055, .0060))], 'Leather'); return shade(k.mesh('tail'))
    for long, x, seed in ((.46, -.008, 1), (.58, .016, 4)):
        me = tail('Basis', long, x, seed); parts.append((me, {k: np.array([v.co[:] for v in tail(k, long, x, seed).vertices]) for k in SHAPES[:4]}))
    return fuse('Devil_Robe', parts, SHAPES)
def devil():
    b = [robe(), obj(hood(), None, NECK), obj(eyes(), None, NECK)]; grip_, wide = fist(), pose(HIS, *WIDE)
    print('BAR in his fist, Unity, from the wrist: L', (-round(-BAR.z, 4)+0., -BAR.x, 0), 'R', (round(-BAR.z, 4), -BAR.x, 0), 'along z')
    for sx, n in ((1, 'L'), (-1, 'R')):
        at = V((sx*SHOULDER_.x, SHOULDER_.y, SHOULDER_.z)); o = forearm(sx); o.location = at-V((0, 0, UPPER)); m, sk, k = his_hand(4600, .045, False, 3 if sx > 0 else 5); turn = Matrix(((0, 0, sx, 0), (0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))       # fingers down, thumb in front, its back outwards
        sh = {q: [turn@V(p) for p in sk.bent(h)] for q, h in (('Grip', grip_), ('Spread', wide))}; m.v = [turn@V(p) for p in m.v]; me = oneskin(shade(m.mesh('hand'), 'BoneBurnt'), 'SkinDead'); i = M(); i.xf = turn@Matrix.Translation((-.026, 0, 0))@Matrix.Rotation(radians(5), 4, 'Y'); shackle(i)
        h = fuse('Devil_Hand_'+n, [(me, sh), (shade(i.mesh('i'), 'Iron'), {})], ('Grip', 'Spread')); h.location = at-V((0, 0, UPPER+FORE)); b += [obj(upper_arm(sx), None, at), o, h, obj(chain_down(sx), None, at-V((0, 0, UPPER+FORE)))]
    export('Devil_Hooded', b); palm()

# ---- the palm
FLAT = ([(5, 4, 8, 6), (1, 5, 10, 7), (-4, 6, 11, 7), (-10, 8, 13, 9)], ((.72, .66, -.20), (-.22, .50, .84), 8, 10))
OVER = ([(4, 38, 42, 30), (0, 42, 44, 30), (-3, 44, 46, 32), (-7, 48, 46, 34)], ((.74, .30, -.60), (-.30, .90, .30), 16, 26))
def palm():                                     # his right hand as you see it last. Unity's axes: the palm looks back along -z, fingers up, thumb on the right
    b = HIS; H = pose(b, *FLAT); vs, fs = flesh(b, H, .0011, 9600, .13, True, .0005, 9); m = M(); m.add(vs, fs, 'SkinDead'); R = random.Random(77); own = {i: claw(m, f, thick(b)[5]*b.R[i] if i < 4 else b.TR[5], R) for i, f in enumerate(H)}; own = {v: k for k, v in own.items()}
    sk = Skinned(b, H, m.v, own); turn = CAMERA@Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))@Matrix.Translation((-.060, 0, .0125)); sh = {n: [turn@V(p) for p in sk.bent(pose(b, *q))] for n, q in (('Close', OVER), ('Spread', WIDE))}; m.v = [turn@V(p) for p in m.v]; me = oneskin(shade(m.mesh('palm'), 'BoneBurnt'), 'SkinDead'); i = M(); i.xf = turn@Matrix.Translation((-.026, 0, 0))@Matrix.Rotation(radians(4), 4, 'Y'); shackle(i)
    n = 30; rag = [R.uniform(0, .030)+(.030 if k % 7 in (2, 3) else 0) for k in range(n)]; rows, uvs = sleeve(dense([(.052, .056, .050, 0), (.090, .060, .056, .003), (.150, .067, .066, .008), (.230, .076, .080, .014), (.330, .082, .092, .020), (.440, .084, .100, .024)], 16), n, 91, lambda a, z: (.13*sin(5*a+z*4)+.07*sin(8*a-z*9))*(1.25-z*1.6)+.03*sin(3*a+z*40), 0, .6)
    rows = [[V((-p.z-(.030-rag[k])*max(0, 1-j/3)*-1, p.x, -p.y)) for k, p in enumerate(r)] for j, r in enumerate(rows)]; rows = [[turn@p for p in r] for r in rows]; s_ = fabric('s', rows, uvs, 'RobeBlack', .005, True)
    export('Devil_Palm', [fuse('Devil_Palm', [(me, sh), (shade(i.mesh('i'), 'Iron'), {}), (s_, {})], ('Close', 'Spread'))])

# ---------------------------------------------------------------- the shovel, and the player's hands
EDGE, BAR_Z = .600, -.503                       # how far the blade's edge and the middle of the handle's bar are from where the lower hand holds the shaft
def lie(z): return .055*z*z*(1 if z < 0 else .4), .020*z*z*(1 if z < 0 else -.5)       # the shaft has bent a little: (up, right) at this place. Nothing at 0, where the hand is
def blade(u, v):                                # u: -1..1 across, v: 0 at the treads to 1 at the edge. Its hollow side
    w = .1200*(1-.030*(1-v)**2) if v < .60 else .1200*(1-((v-.60)/.42)**2.7)**.5; nick = .0035*max(0, noise.noise(V((u*9, 3, v*2))))*float(st_ss(.9, 1, v)); x = u*w; z = .310+.290*v-nick
    y = -.0070+.0360*v+.0260*(x/.12)**2*(1-.35*v)+.0085*math.exp(-(x/.0135)**2)*(1-float(st_ss(.30, .66, v)))-.0030*math.exp(-((x-.055)/.03)**2-((v-.7)/.12)**2); return V((x, y, z))
def shovel_dist(p):                             # how far a point is from the wood the hands hold, in Unity's axes
    y, x = lie(max(-.42, min(.12, p.z))); d = math.hypot(p.x-x, p.y-y)-.0166 if p.z > -.405 else 9.; Y, X = lie(-.42); q = p-V((X, Y, 0)); bar = math.hypot(q.y, q.z-BAR_Z)-.0150 if abs(q.x) < .066 else math.hypot(math.hypot(q.y, q.z-BAR_Z), abs(q.x)-.066); d = min(d, bar)
    for sx in (-1, 1):
        for a, b_ in zip(YOKE, YOKE[1:]): a, b_ = V((sx*a[0], 0, a[1])), V((sx*b_[0], 0, b_[1])); u = b_-a; t = max(0, min(1, (q-a).dot(u)/u.length_squared)); d = min(d, (q-a-u*t).length-.0085)
    return d
YOKE = [(.006, -.392), (.018, -.414), (.044, -.438), (.0590, -.462), (.0605, -.503)]
def shovel():
    R = random.Random(1921); earth = []; m = M(); m.xf = CAMERA; W_ = 'ShovelWood'; S_ = 'ShovelSteel'; nu, nv = 28, 20
    # the blade: two sides and a rim, the last of it worn bright
    us = [-1+2*i/nu for i in range(nu+1)]; vs_ = [1-(1-j/nv)**1.25 for j in range(nv+1)]; top = [[blade(u, v) for u in us] for v in vs_]; P = [p for r in top for p in r]; k = nu+1; F = [[j*k+i, (j+1)*k+i, (j+1)*k+i+1, j*k+i+1] for j in range(nv) for i in range(nu)]; N = normals(P, F); N = [n if n.y > 0 else -n for n in N]; low = [p-n*.0024 for p, n in zip(P, N)]; o = len(P)
    rim = [i for i in range(k)]+[j*k+nu for j in range(1, nv+1)]+[nv*k+i for i in range(nu-1, -1, -1)]+[j*k for j in range(nv-1, 0, -1)]; worn = lambda f: (lambda v, u: v > .952+.030*noise.noise(V((u*7, 2, 1))) or (v > .70 and abs(u) > .945+.03*noise.noise(V((v*13, u, 1)))))(sum(vs_[i//k] for i in f)/4, sum(us[i % k] for i in f)/4)
    for mat, sel in ((S_, False), ('Chrome', True)): fs = [f for f in F if worn(f) == sel]; m.add(P+low, fs+[[i+o for i in f[::-1]] for f in fs]+[[a, b_, b_+o, a+o] for a, b_ in zip(rim, rim[1:]+rim[:1]) if (vs_[a//k] > .70 and vs_[b_//k] > .70) == sel], mat)
    for sx in (-1, 1):                          # foot treads: the top edge rolled back on itself
        rs = []
        for i in range(9): x = sx*(.030+.0855*i/8); q = blade(x/.1164, 0); e = min(1, i/1.5, (8-i)/1.2+.35); rs.append([q+V((0, -.0024, 0))+V((0, sin(a)*r*e, -cos(a)*r*e))+V((0, .0050*e, .0010)) for a, r in [(radians(-100+30*j), .0062) for j in range(10)]]+[q+V((0, -.0024, 0))+V((0, sin(a)*r*e, -cos(a)*r*e))+V((0, .0050*e, .0010)) for a, r in [(radians(170-30*j), .0042) for j in range(10)]])
        m.rings(rs, S_)
    # the socket: pressed out of the same sheet, folded round the wood, split underneath
    rs = []
    for z, w, h, y, wrap_ in ((.100, .0196, .0196, 0, 162), (.106, .0204, .0204, 0, 162), (.150, .0207, .0207, 0, 160), (.220, .0216, .0214, 0, 158), (.275, .0245, .0200, -.0015, 152), (.312, .0300, .0150, -.0030, 140), (.345, .0310, .0100, -.0030, 118), (.385, .0230, .0070, .0000, 100), (.430, .0100, .0040, .0045, 90)):
        Y, X = lie(z) if z < .30 else lie(.30); c_ = V((X*(1 if z < .3 else .5), Y*(1 if z < .3 else .5)+y+(.0360*(z-.31)/.29 if z > .31 else 0), z)); A = [radians(-wrap_+2*wrap_*i/18) for i in range(19)]; rs.append([c_+V((w*sin(a), h*cos(a), 0)) for a in A]+[c_+V(((w-.0024)*sin(a), (h-.0024)*cos(a), 0)) for a in A[::-1]])
    m.rings(rs, S_)
    for z in (.128, .184):                      # rivets, right through
        for s_ in (-1, 1): Y, X = lie(z); m.rings([[(X+r*cos(2*pi*i/9), Y+s_*(.0196+h), z+r*sin(2*pi*i/9)) for i in range(9)] for h, r in ((-.002, .0052), (.0012, .0054), (.0030, .0040), (.0038, .0016))], 'Iron')
    # the shaft: ash, a little bent, and wound with leather where the lower hand goes, black with use
    def along(me, ax):                          # texture along an axis, wrapped once round it. ax: 0 across, 1 along the shaft
        L_ = me.uv_layers[0].data; o = sum((v.co for v in me.vertices), V())/len(me.vertices)
        for f in me.polygons:
            c = [me.vertices[v].co for v in f.vertices]; a = [math.atan2(q.z-o.z, (q.x if ax else q.y)-(o.x if ax else o.y)) for q in c]; a = [q+2*pi if max(a)-min(a) > pi and q < 0 else q for q in a]; t = TILE[me.materials[f.material_index].name]
            if abs(f.normal[ax]) < .8:
                for li, q, w in zip(f.loop_indices, c, a): L_[li].uv = (w*.0170/t, q[ax]/t)
        return me
    def pole(mat, z0, z1, n, out, k_=14):       # a round length of it, with the grain running along. out: how thick at (height, angle)
        g = M(); g.xf = CAMERA; rs = [[V((X+out(z, a)*cos(a), Y+out(z, a)*1.03*sin(a), z)) for a in [2*pi*i/k_ for i in range(k_)]] for z in np.linspace(z0, z1, n).tolist() for Y, X in [lie(z)]]
        g.rings(rs, mat); return along(g.mesh('p'), 1), [p for r in rs for p in r], [[j*k_+i, j*k_+(i+1) % k_, (j+1)*k_+(i+1) % k_, (j+1)*k_+i] for j in range(n-1) for i in range(k_)]
    shaft, P, fs = pole(W_, .268, -.400, 38, lambda z, a: (.0166+.0010*float(st_ss(.05, .16, abs(z)))+.0003*sin(z*70)-.0026*float(st_ss(.085, .070, abs(z+.002))))*(1+.02*sin(3*a+z*9)))
    grip_, _, _ = pole('Leather', .082, -.086, 57, lambda z, a: .0160+.0011*((z/.0150+a/(2*pi)) % 1)-.0006*float(st_ss(.070, .084, abs(z+.002)))+.0003*noise.noise(V((z*60, cos(a), sin(a)))))
    # a crack in it, bound with wire and cord
    tree = closest([CAMERA@p for p in P], fs); way = [CAMERA@V((lie(z)[1]+.02*cos(a), lie(z)[0]+.02*sin(a), z)) for z, a in ((-.128, 1.10), (-.146, 1.22), (-.160, 1.16), (-.178, 1.36), (-.205, 1.30), (-.235, 1.50), (-.262, 1.42), (-.285, 1.62), (-.310, 1.56), (-.330, 1.72))]; m.xf = Matrix(); ribbon(m, tree, way, [.0003, .0010, .0014, .0018, .0021, .0021, .0019, .0014, .0010, .0003], 'Rubber', .0004); m.xf = CAMERA
    def bind(z0, z1, turns, r, mat, n, k_, out): m.tube([V((lie(z)[1], lie(z)[0], z))+V((cos(a), 1.04*sin(a), 0))*(.0176+out+.0003*sin(a*3.3)) for i in range(turns*k_+1) for z, a in [(z0+(z1-z0)*i/(turns*k_)+.0006*sin(i*.7), 2*pi*i/k_+.4)]], [r]*(turns*k_+1), n, mat)
    bind(-.180, -.206, 9, .0013, 'Iron', 4, 12, .0010); bind(-.246, -.284, 10, .0019, 'Leather', 4, 12, .0014); Y, X = lie(-.206); m.tube([(X+.017, Y+.008, -.206), (X+.0215, Y+.012, -.211), (X+.0235, Y+.019, -.209), (X+.021, Y+.024, -.213)], [.0013, .0013, .0012, .0011], 4, 'Iron'); Y, X = lie(-.246); m.tube([(X+.010, Y+.0165, -.246), (X+.013, Y+.022, -.240), (X+.021, Y+.020, -.232), (X+.026, Y+.011, -.228), (X+.027, Y+.002, -.230)], [.0019, .0019, .0018, .0018, .0011], 4, 'Leather')
    # the handle: the wood split and bent apart, a bar across, and two iron straps riveted over the fork
    Y, X = lie(-.42); C_ = V((X, Y, 0))
    for sx in (-1, 1):
        rs = []
        for i in range(13): x, z = (float(np.interp(i/12*4, range(5), [q[j] for q in YOKE])) for j in (0, 1)); x2, z2 = (float(np.interp(min(4, i/12*4+.25), range(5), [q[j] for q in YOKE])) for j in (0, 1)); x1, z1 = (float(np.interp(max(0, i/12*4-.25), range(5), [q[j] for q in YOKE])) for j in (0, 1)); d = V((x2-x1, 0, z2-z1)).normalized(); s_ = V((d.z, 0, -d.x)); t = i/12; hw = .0088-.0006*t; hy = .0165-.0045*float(st_ss(.1, .6, t))+.0025*float(st_ss(.75, 1, t)); rs.append([C_+V((sx*(V((x, 0, z))+s_*(hw*abs(cos(a))**.8*(1 if cos(a) > 0 else -1))).x, hy*abs(sin(a))**.8*(1 if sin(a) > 0 else -1), (V((x, 0, z))+s_*(hw*abs(cos(a))**.8*(1 if cos(a) > 0 else -1))).z)) for a in [2*pi*(j+.5)/12 for j in range(12)]])
        x, z = YOKE[-1]; rs += [[C_+V((sx*(x-h*cos(2*pi*(j+.5)/12)), y*sin(2*pi*(j+.5)/12), z-q)) for j in range(12)] for q, h, y in ((.009, .0080, .0142), (.0145, .0062, .0112), (.0170, .0030, .0060))]; m.rings(rs, W_)
        for sy in (-1, 1):                      # straps on both sides, over the fork
            st = [(.0040, -.350), (.0040, -.392), (.0170, -.416), (.0400, -.4365)]; pts = [C_*(1 if q[1] < -.40 else abs(lie(q[1])[0])/max(1e-6, abs(Y)))+V((sx*q[0], sy*(.0182-(.0035 if i > 1 else 0)-(.0020 if i > 2 else 0)), q[1])) for i, q in enumerate(st)]; rs = []
            for i, q in enumerate(pts): d = (pts[min(3, i+1)]-pts[max(0, i-1)]).normalized(); w = d.cross(V((0, 1, 0))).normalized()*(.0042 if i in (1, 2) else .0036); rs.append([q+w, q+w+V((0, sy*.0018, 0)), q-w+V((0, sy*.0018, 0)), q-w])
            m.rings(rs, S_)
            for x, z, h in ((.0040, -.366, .0190), (.0300, -.4285, .0140)): c_ = C_*(1 if z < -.4 else abs(lie(z)[0])/max(1e-6, abs(Y))); m.rings([[c_+V((sx*x+r*cos(2*pi*i/8), sy*(h+e), z+r*sin(2*pi*i/8))) for i in range(8)] for e, r in ((-.001, .0036), (.0016, .0036), (.0028, .0018))], 'Iron')
        m.rings([[C_+V((sx*(.0600+e), r*cos(2*pi*i/9), BAR_Z+r*sin(2*pi*i/9))) for i in range(9)] for e, r in ((.004, .0066), (.0100, .0066), (.0116, .0045), (.0122, .0012))], 'Iron')      # the pin through the bar
    g = M(); g.xf = CAMERA; n = 13; g.rings([[C_+V((x, r*cos(2*pi*i/14), BAR_Z+r*sin(2*pi*i/14))) for i in range(14)] for j in range(n) for x, r in [(-.058+.116*j/(n-1), .0148+.0012*(1-abs(1-2*j/(n-1)))**.8-.0005*sin(j*2.1))]], 'Wood'); bar = along(g.mesh('bar'), 0)
    # earth that has dried on it, thickest beside the ridge and under the treads, cracked off elsewhere
    for side, thr, ku, kv, tall in ((1, .20, 58, 46, .0085), (-1, .36, 40, 30, .0060)):
        def crust(u, v): return noise.noise(V((u*2.3, v*3.1, 3*side)))+.55*noise.noise(V((u*6, v*7, 5)))+.30*noise.noise(V((u*15, v*18, 9)))-thr+.62*math.exp(-(u/.34)**2-(v/.42)**2)+.42*math.exp(-(v/.10)**2)-.75*float(st_ss(.45, .95, v))-.5*float(st_ss(.86, .99, abs(u)))
        A = [-.985+1.97*i/ku for i in range(ku+1)]; B_ = [.012+.93*j/kv for j in range(kv+1)]; hs = [[crust(u, v) for u in A] for v in B_]; ix = {}; vs, fs = [], []
        def at(j, i):
            if (j, i) not in ix: u, v = A[i], B_[j]; e = .004; n_ = (blade(u+e, v)-blade(u-e, v)).cross(blade(u, v+e)-blade(u, v-e)).normalized(); n_ = n_ if n_.y > 0 else -n_; h = max(-.0008, min(1, hs[j][i]*2.2)*tall*(.75+.25*noise.noise(V((i*.9, j*.9, 2))))+.0004); ix[j, i] = len(vs); vs.append(blade(u, v)-n_*(.0024 if side < 0 else 0)+n_*side*h)
            return ix[j, i]
        for j in range(kv):
            for i in range(ku):
                if max(hs[j][i], hs[j][i+1], hs[j+1][i], hs[j+1][i+1]) > 0: fs.append([at(j, i), at(j+1, i), at(j+1, i+1), at(j, i+1)])
        soil = M(); soil.xf = CAMERA; soil.add(vs, fs, 'Dirt'); me = soil.mesh('soil', recalc=False)
        if sum(f.normal.z*f.area for f in me.polygons)*side < 0: me.flip_normals()
        earth.append(me)
    for i in range(44):                         # crumbs, on the treads and in the corner of the ridge
        u = R.choice((-1, 1))*R.uniform(.25, .95) if i < 16 else R.gauss(0, .30); v = 0 if i < 16 else R.uniform(.05, .6); q = blade(max(-.9, min(.9, u)), v)+V((0, .0045 if i < 16 else .0035, -.003 if i < 16 else 0)); r = R.uniform(.0018, .0050); e = Euler((R.uniform(0, 3), R.uniform(0, 3), 0)).to_matrix(); m.rings([[q+e@V((r*k_*cos(2*pi*j/5+h), r*h, r*k_*sin(2*pi*j/5+h))) for j in range(5)] for h, k_ in ((-.8, .5), (-.2, 1), (.5, .8), (.9, .3))], 'Dirt')
    me = shade(m.mesh('rest'), 'Iron', 'Rubber', 'Dirt'); export('Shovel', [fuse('Shovel', [(q, {}) for q in (me, shade(shaft), shade(grip_), shade(bar), *(shade(q) for q in earth))])]); shovel_hands()
def man_hand(name, F, H, extra=()):             # the player's hand. F: from the hand's axes to Unity's. Same skin, size and nails as in reach()
    vs, fs = flesh(MAN, H, .0013, 3000, .002, False, .00025, 2); m = M(); m.xf = CAMERA@F; m.add(vs, fs, 'Skin'); [manicure(m, f, thick(MAN)[5]*MAN.R[i] if i < 4 else MAN.TR[5]) for i, f in enumerate(H)]; me = oneskin(shade(m.mesh(name), 'Bone'), 'Skin'); w = F@V((-.004, 0, 0)); print('WRIST', name, [round(q, 4) for q in w]); return fuse(name, [(me, {}), *extra])
def seat(F, d, way, far=.10):                   # move a hand along `way` until its palm rests on the thing. F: a guess, d: distance in Unity's axes
    pts = [(V(k).lerp(V(w), t)-V((0, 0, .001)), .0142) for k, w in zip(MAN.K, MAN.W) for t in (0, .25, .5, .75)]; F = Matrix.Translation(-V(way)*far)@F
    for _ in range(400):
        if min(d(F@p)-r for p, r in pts) < 0: break
        F = Matrix.Translation(V(way)*.0005)@F
    return F
def frame(a, b, c, at): return Matrix.Translation(at)@Matrix((V(a), V(b), V(c))).transposed().to_4x4()       # where a hand's own axes point in Unity
def grasp(F, d, lean, back, stop=BENDS, **k):               # shut the fingers and the thumb of a hand at F
    q = lambda p: d(F@p); return oppose(MAN, pose(MAN, close(MAN, lean, q, stop), REST[1])[:4], q, back, **k)
def cuff(R, long=1.1, slim=1.0):                # the end of his sleeve, creased. Along -z from the wrist
    m = M(); m.xf = CAMERA; Z = [.012, .002, -.02]; K = [.034, .040, .0385]
    while Z[-1] > -long+.04: Z.append(Z[-1]-R.uniform(.018, .034)); K.append((.040+.012*min(1, -Z[-1]/.3))*(1.035 if len(Z) % 2 else .965)+R.uniform(-.0008, .0008))
    m.tube([(R.uniform(-.0015, .0015), R.uniform(-.0015, .0015), z) for z in Z+[-long]], [k*slim for k in K+[K[-1]*1.01]], 14, 'Leather'); m.tube([(0, 0, -.026), (0, 0, -.034)], [.0418*slim]*2, 14, 'Leather'); return shade(m.mesh('FP_Sleeve'))
def shovel_hands():
    q = radians(28); a, c = V((cos(q), 0, sin(q))), V((0, -1, 0)); b = -(a.cross(c)); F = frame(a, b, c, (0, 0, 0)); F = Matrix.Translation(-(F@V((.072, 0, 0))))@F; F = seat(F, shovel_dist, (0, 1, 0)); low = man_hand('FP_Grip_Low', F, grasp(F, shovel_dist, (3, 1, -1, -3), (-.6, .75, .1), aim=(.030, .12)))
    q = radians(42); a, c = V((0, sin(q), cos(q))), V((0, cos(q), -sin(q))); b = a.cross(c); Y, X = lie(-.42); F = frame(a, b, c, (0, 0, 0)); F = Matrix.Translation(V((X, Y, BAR_Z))-(F@V((.076, -.004, 0))))@F; F = seat(F, shovel_dist, -c); top = man_hand('FP_Grip_Top', F, grasp(F, shovel_dist, (0, 0, -1, -2), (-.6, .75, .1), aim=(.018, .12)))
    export('FirstPerson_Shovel', [low, top, obj(cuff(random.Random(21)))])
def skull_hand(tree):                           # his left hand round the back of the skull from below, fingers along its side. Everything stays on the left half, so that a mirrored one can hold the other side, and above the ground, so that it can be set down
    def d(p): q = CAMERA@p; c, n, _, l = tree.find_nearest(q); return l if (q-c).dot(n) > 0 else -l
    n = V((.72, .62, .30)).normalized(); a = V((-.12, .16, 1)); a = (a-n*a.dot(n)).normalized(); c = -n; b = -(a.cross(c)); F = frame(a, b, c, (0, 0, 0)); F = Matrix.Translation(V((-.062, .088, -.058))-(F@V((.066, 0, 0))))@F; F = seat(F, d, n, .09)
    H = grasp(F, d, (7, 2, -3, -9), (-.45, .85, .15), ((-24, 60), (0, 42), (0, 34)), aim=(.080, .10), swing=(10, 100), dip=(-75, 20)); w = F@V((-.004, 0, 0)); print('SKULL hand: lowest', round(min((F@p).y for f in H for p in f.J), 3), 'nearest the middle', round(max((F@p).x for f in H for p in f.J), 3))
    turn = CAMERA@Matrix.Translation(w)@V((0, 0, 1)).rotation_difference(w-V((-.34, -.42, -.47))).to_matrix().to_4x4()@CAMERA.inverted(); e = cuff(random.Random(33), .17, .975); e.transform(turn); e.update()
    export('FirstPerson_Skull', [man_hand('FP_Skull_Hand', F, H, [(e, {})])])
