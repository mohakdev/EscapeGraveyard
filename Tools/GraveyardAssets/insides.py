# The insides of the chests and cupboards: how the furniture itself is made where nobody looks, and what people have put in it.
# Loaded by make_models.py, not run by itself. Build with ONLY=furniture,insides
# The furniture is used all over the game, the player's own home included, so nothing lies in Furn_....fbx itself. What is in a drawer is a mesh of its own, In_<set>_<part>, measured from that drawer's pivot,
# and hangs under it in Unity as `Inside`, so each chest can hold something else. Drawers face -Y; their floor is at FLOOR_, y 0 is the back of the front board.
FLOOR_ = .0245
if 'Silver' not in MATS: MATS['Silver'] = bpy.data.materials.new('Silver')
TILE.setdefault('Silver', .5)
def at_(x, y, z=FLOOR_, a=0, tilt=0, roll=0): return Matrix.Translation((x, y, z))@Matrix.Rotation(a, 4, 'Z')@Matrix.Rotation(tilt, 4, 'X')@Matrix.Rotation(roll, 4, 'Y')

# ---------------------------------------------------------------- the furniture
def in_drawer(xf, name, x0, x1, z0, z1, y, depth):       # like drawer(), but made by a joiner: boards let into each other, a bottom of three pieces, nails, the back of the lock
    m = M(); R = random.Random(int(x0*900+z0*700+depth*100)); w = (x1-x0)/2-.004; h = z1-z0-.008; m.box(-w, w, -.022, 0, 0, h, 'Wood', True); m.box(-w+.03, w-.03, -.028, -.02, .025, h-.025, 'Wood', True); grip(m, 0, -.026, h/2, min(.07, w*.5), 'Iron')
    a = w-.02; d = depth; t = h*.74
    for s in (-1, 1):
        m.prism([(0, .008), (d, .008), (d, t-.010), (d-.05, t-.002), (d*.5, t-.004-R.uniform(0, .003)), (.012, t), (0, t)], *sorted((s*a, s*(a-.013))), 'X', 'Wood')     # a side, its edge worn hollow by hands
        n = max(3, int(t/.042))                 # tails: the ends of the sides show in the front board
        for i in range(n): z = .020+(t-.035)*(i+.5)/n; m.prism([(-.0008, z-.009), (-.0008, z+.009), (.016, z+.0055), (.016, z-.0055)], *sorted((s*(a-.0127), s*(a-.0142))), 'X', 'Wood', swap=True)
        m.box(*sorted((s*(a-.014), s*(a-.026))), .004, d-.016, .022, .034, 'Wood', True)          # a strip that holds the bottom
        for q in (.10, .55, .9): m.lathe([(.0028, FLOOR_+.0095), (.0024, FLOOR_+.0108), (.0003, FLOOR_+.0110)], 6, 'Iron', (s*(a-.020), d*q))
    m.box(-a+.012, a-.012, d-.014, d-.002, .012, t-.022, 'Wood', True)
    e = [.0, .33+R.uniform(-.03, .03), .67+R.uniform(-.03, .03), 1]
    for i in range(3): dz = R.uniform(0, .0016); m.box(-a+.004, a-.004, d*e[i]+.0012, d*e[i+1]-.0012, .012, .0238-dz, 'Wood', True)
    m.box(-.030, .030, -.001, .0035, t*.62, t*.62+.052, 'Iron'); m.box(-.012, .012, .0030, .0060, t*.62+.030, t*.62+.060, 'Iron')       # the lock
    for x in (-.024, .024):
        for z in (.008, .044): m.box(x-.002, x+.002, .003, .0048, t*.62+z-.002, t*.62+z+.002, 'Iron')
    for k in (-1, 1): q = min(.07, w*.5)-.007; m.box(k*q-.007, k*q+.007, -.001, .0055, h/2-.007, h/2+.007, 'Iron')          # nuts of the handle
    part(m, 'Drawer_'+name, xf, (x0+x1)/2, y, z0+.004)
def in_shell(m, R, x0, x1, y1, z0, z1, zs, battens=True):    # inside a carcase that shell() has built: a back of upright boards that have shrunk, bearers, noses on the shelves
    x = x0+.022; n = max(3, round((x1-x0-.044)/.155)); cut = [x0+.022+(x1-x0-.044)*(i+(R.uniform(-.12, .12) if 0 < i < n else 0))/n for i in range(n+1)]
    for a, b in zip(cut, cut[1:]): q = R.uniform(0, .003); m.box(a+.0022, b-.0022, y1-.031-q, y1-.020, z0+.024, z1-.024, 'Wood')
    for z in zs:
        m.prism([(.004, z-.013), (.004, z+.006), (.008, z+.0125), (.018, z+.0125), (.018, z-.013)], x0+.0225, x1-.0225, 'X', 'Wood', swap=True)
        if battens:
            for s, xx in ((1, x0+.022), (-1, x1-.022)): m.box(*sorted((xx, xx+s*.016)), .024, y1-.034, z-.031, z-.0105, 'Wood', True); [m.box(*sorted((xx+s*.0158, xx+s*.0180)), yy-.003, yy+.003, z-.024, z-.018, 'Iron') for yy in (.07, y1*.5, y1-.07)]
        for xx in [x0+.06+(x1-x0-.12)*i/3 for i in range(4)]: m.box(xx-.0028, xx+.0028, y1-.033, y1-.0305, z+.02, z+.0256, 'Iron')
def in_door(xf, name, x0, x1, z0, z1, y, left, ledges=2):    # cdoor() with an inside: boards, ledges, hinge straps, a lock case
    R = random.Random(int(x0*500+z1*300)+7); m = M(); w = x1-x0-.008; h = z1-z0-.008; s_ = 1 if left else -1; q = lambda a, b: sorted((s_*a, s_*b)); n = max(2, round(w/.13))
    for i in range(n): m.box(*q(w*i/n+(.0012 if i else 0), w*(i+1)/n-(.0012 if i < n-1 else 0)), -.024, -R.uniform(0, .0012), 0, h, 'Wood')
    for a in ((0, w, 0, .07), (0, w, h-.07, h), (0, .06, .07, h-.07), (w-.06, w, .07, h-.07)): m.box(*q(a[0], a[1]), -.036, -.022, a[2], a[3], 'Wood', a[1]-a[0] > .1)
    L_ = (h*.14, h*.84) if ledges == 2 else (h*.5,)
    for z in L_: m.box(*q(.035, w-.035), -.002, .0075, z-.030, z+.060, 'Wood', True); [m.box(*q(x-.003, x+.003), .0070, .0088, z+dz, z+dz+.006, 'Iron') for x in (.06, w*.36, w*.64, w-.06) for dz in (-.012, .034)]
    if ledges == 2: m.prism([(s_*x, z) for x, z in ((.045, h*.14+.060), (.125, h*.14+.060), (w-.045, h*.84-.030), (w-.125, h*.84-.030))], -.0015, .0068, 'Y', 'Wood')
    for z in (h*.14, h*.84): m.box(*q(-.002, .05), -.042, -.034, z, z+.03, 'Iron')
    m.box(*q(w-.075, w-.012), -.001, .0085, h*.55-.035, h*.55+.035, 'Iron'); m.box(*q(w-.014, w-.004), -.006, .004, h*.55-.016, h*.55+.016, 'Chrome'); m.box(*q(w-.050, w-.044), .0080, .0092, h*.55-.018, h*.55-.004, 'Rubber')
    grip(m, s_*(w-.03), -.034, h*.55, .05, 'Iron', True); part(m, ('DoorL_' if left else 'DoorR_')+name, xf, x0+.004 if left else x1-.004, y, z0+.004)
def furniture():
    def out(name, body): O = take()+[obj(body)]; [s_grain(o) for o in O]; export(name, O)
    xf = Matrix(); m = M(); R = random.Random(12); zs = (.50, 1.0, 1.45); shell(m, xf, -.55, .55, 0, .5, .08, 1.98, 'Wood', (), zs); in_shell(m, R, -.55, .55, .5, .08, 1.98, zs); m.box(-.6, .6, -.05, .52, 1.98, 2.05, 'Wood', True); m.box(-.58, .58, -.03, .5, 0, .09, 'Wood', True)
    m.prism([(-.6, 2.05), (.6, 2.05), (.42, 2.14), (0, 2.24), (-.42, 2.14)], -.03, .01, 'Y', 'Wood', swap=True)
    for i, a in enumerate((-.53, .005)): in_drawer(xf, f'Cupboard_{i+1}', a, a+.525, .11, .485, 0, .44); in_door(xf, f'Cupboard_{i+1}', a, a+.525, .52, 1.955, 0, i == 0)
    out('Furn_Cupboard', m.mesh('Cupboard_Body'))
    m = M(); zs = (.385, .665); shell(m, xf, -.48, .48, 0, .48, .1, .95, 'Wood', (), zs); in_shell(m, R, -.48, .48, .48, .1, .95, zs, False); m.box(-.52, .52, -.04, .5, .95, .99, 'Wood', True)
    for x in (-.48, .42):
        for y in (0, .42): m.box(x, x+.06, y, y+.06, 0, .1, 'Wood')
    for q, (a, b) in enumerate(((.125, .372), (.398, .652))): in_drawer(xf, f'Chest_{q+1}', -.455, .455, a, b, 0, .42)
    m.box(-.011, .011, 0, .445, .676, .93, 'Wood')
    for i, a in enumerate((-.455, .015)): in_drawer(xf, f'Chest_{i+3}', a, a+.44, .678, .925, 0, .42)
    out('Furn_Chest', m.mesh('Chest_Body'))
    m = M(); zs = (.44,); shell(m, xf, -.24, .24, 0, .38, .06, .62, 'Wood', (), zs); in_shell(m, R, -.24, .24, .38, .06, .62, zs); m.box(-.27, .27, -.03, .4, .62, .65, 'Wood', True)
    for x in (-.24, .2):
        for y in (0, .34): m.box(x, x+.04, y, y+.04, 0, .06, 'Wood')
    in_drawer(xf, 'Bedside_1', -.22, .22, .455, .60, 0, .33); in_door(xf, 'Bedside_1', -.22, .22, .085, .43, 0, True, 1); out('Furn_Bedside', m.mesh('Bedside_Body'))

# ---------------------------------------------------------------- what is in it
class Things:
    """Everything in one drawer or on one set of shelves. s.m takes flat things, where s.m.xf says they are; round and soft ones become objects of their own first, for their texture goes round them."""
    def __init__(s, seed): s.m = M(); s.o = []; s.R = random.Random(seed)
    def round(s, T, parts, crease=35):          # parts: (profile, sides, material), turned about z
        for prof, n, mat in parts:
            m = M(); m.lathe(prof, n, mat); o = obj(m.mesh('r')); L = o.data.uv_layers[0].data; t = TILE[mat]; r = max(p[0] for p in prof); k = max(1, round(2*pi*r/t*2))/2 if r > .02 else 2*pi*r/t; off = s.R.random()
            for f in o.data.polygons:
                f.use_smooth = True
                if abs(f.normal.z) > .93: continue
                co = [o.data.vertices[i].co for i in f.vertices]; a = [math.atan2(c.y, c.x) for c in co]
                if max(a)-min(a) > pi: a = [q+2*pi if q < 0 else q for q in a]
                for li, q, c in zip(f.loop_indices, a, co): L[li].uv = (q/(2*pi)*k+off, c.z/t+off)
            o.data.set_sharp_from_angle(angle=radians(crease)); o.data.transform(T); s.o.append(o)
    def soft(s, T, make, mat, size=1): m = M(); make(m); o = room_cloth(obj(m.mesh('s')), mat, size=size); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; o.data.transform(T); s.o.append(o)
    def tube(s, T, pts, r, n, mat): s.m.xf = T; s.m.tube(pts, [r]*len(pts) if np.isscalar(r) else r, n, mat); s.m.xf = Matrix()
    def box(s, T, *a): s.m.xf = T; s.m.box(*a); s.m.xf = Matrix()
    def prism(s, T, *a, **k): s.m.xf = T; s.m.prism(*a, **k); s.m.xf = Matrix()
    def done(s, name):
        O = s.o+([obj(s.m.mesh('flat'))] if s.m.f else []); o = join(O); o.name = o.data.name = name
        cup, top = 'Cupboard_' in name, name.endswith(('Chest_3', 'Chest_4'))       # seen over the front board: what lies close behind it is hidden, so things lie far back, and in high drawers on a tray that lifts out
        if 'Chest_' in name or cup:
            far = max(v.co.y for v in o.data.vertices); up, end, w = (.125, .420, .2240) if cup else (.078, .398, .1810) if top else (0, .405, 0); o.data.transform(Matrix.Translation((0, max(-.02, min(.055, end-far-.012)), up+(.0022 if up else 0))))
            if up: m = M(); R = random.Random(4); z = FLOOR_+up-.012; d = (end+.006)/3; [m.box(-w, w, .008+(d-.003)*i, .008+(d-.003)*(i+1)-.0015, z, z+.0115-R.uniform(0, .001), 'Wood', True) for i in range(3)]; [m.box(*q, z+.011, z+.034, 'Wood', q[1]-q[0] > .1) for q in ((-w, -w+.007, .004, end+.006), (w-.007, w, .004, end+.006), (-w+.007, w-.007, end-.001, end+.006), (-w+.007, w-.007, .004, .011))]; [m.box(*sorted((e*w, e*(w-.0125))), .02, end-.01, z-.014, z-.0005, 'Wood', True) for e in (-1, 1)]; o = join([o, obj(m.mesh('tray'))]); o.name = o.data.name = name
        s_grain(o); return o
    # ---- paper
    def sheet(s, T, w, h, curl=.006, text=True, n=(5, 7), fold=0):     # one sheet, written on or not. It never lies quite flat
        R = s.R; a, b, c = R.uniform(0, 9), R.uniform(-1, 1), R.uniform(.5, 1); nx, ny = n; P = []
        for j in range(ny+1):
            for i in range(nx+1):
                u, v = 2*i/nx-1, 2*j/ny-1; z = curl*c*(max(0, u*.7+v*.7*b)**3+.5*max(0, -u*.8-v*.6*b)**3)+.0012*noise.noise(V((u*1.7+a, v*1.7, a))); z += fold*abs(v) if fold else 0; P.append((u*w/2+.0006*sin(v*9+a), v*h/2+.0006*sin(u*8+a), max(0, z)+.0004))
        q = nx+1; F = [[j*q+i, j*q+i+1, (j+1)*q+i+1, (j+1)*q+i] for j in range(ny) for i in range(nx)]; me = bpy.data.meshes.new('p'); k = len(P); me.from_pydata(P+[(x, y, z-.0004) for x, y, z in P], [], F+[[i+k for i in f[::-1]] for f in F]); me.materials.append(MATS['PageText' if text else 'Paper']); me.materials.append(MATS['Paper']); uv = me.uv_layers.new(name='UVMap').data; ou, ov = R.random(), R.random()
        for f in me.polygons:
            f.material_index = int(f.index >= len(F)); f.use_smooth = True; t = TILE['PageText' if f.index < len(F) else 'Paper']
            for li, vi in zip(f.loop_indices, f.vertices): x, y, _ = me.vertices[vi].co; uv[li].uv = (x/t+ou, y/t+ov)
        o = obj(me); o.data.transform(T); s.o.append(o)
    def papers(s, x, y, n, w=.15, h=.20, spread=.02, a=0, z=FLOOR_, turn=.25):
        for i in range(n): s.sheet(at_(x+s.R.uniform(-spread, spread), y+s.R.uniform(-spread, spread), z+.0016*i, a+s.R.uniform(-turn, turn)), w*s.R.uniform(.9, 1.05), h*s.R.uniform(.9, 1.05), s.R.uniform(.003, .016), s.R.random() < .8, (5, 7) if i == n-1 else (3, 4))
        return z+.0016*n
    def envelope(s, T, w=.125, h=.082, seal=True):
        s.prism(T, [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)], 0, .0022, 'Z', 'Paper'); s.prism(T, [(-w/2+.001, h/2-.0005), (0, -h*.10), (w/2-.001, h/2-.0005)], .0022, .0030, 'Z', 'Paper')
        if seal: n = 11; s.round(T@Matrix.Translation((0, -h*.06, .0028)), [([(.0105, 0), (.0115, .0012), (.0100, .0026), (.0070, .0020), (.0062, .0015), (.0005, .0017)], n, 'ToyRed')])
    def bundle(s, x, y, a, n=9, w=.115, h=.165, z=FLOOR_, tag=False):         # letters, kept together with string
        R = s.R; T = at_(x, y, z, a); zz = 0
        for i in range(n): t = R.uniform(.0016, .0040); ww, hh = w*R.uniform(.93, 1.02), h*R.uniform(.93, 1.02); q = T@at_(R.uniform(-.003, .003), R.uniform(-.004, .004), zz, R.uniform(-.045, .045)); s.prism(q, [(-ww/2, -hh/2), (ww/2, -hh/2), (ww/2, hh/2), (-ww/2, hh/2)], 0, t*.86, 'Z', 'Paper'); zz += t
        s.sheet(T@at_(0, 0, zz, R.uniform(-.03, .03)), w*.98, h*.98, .002, True, (3, 4)); zz += .0022; e = .0014
        for p in ([(-w/2-.003, .012, .002), (-w/2-.002, .010, zz), (0, .006, zz+e), (w/2+.002, .004, zz), (w/2+.003, .004, .002)], [(.010, -h/2-.003, .002), (.008, -h/2-.002, zz), (.004, 0, zz+e*1.6), (.002, h/2+.002, zz), (.002, h/2+.003, .002)]): s.tube(T, p, .0011, 5, 'Cloth')
        for d in (1, -1): s.tube(T, [(.004, .006, zz+.002), (.004+.016*d, .016, zz+.006), (.004+.030*d, .010, zz+.002), (.004+.018*d, .002, zz+.002), (.004, .006, zz+.003)], .0010, 4, 'Cloth'); s.tube(T, [(.004, .006, zz+.002), (.010*d, -.014, zz+.0015), (.018*d, -.034, zz+.001)], .0010, 4, 'Cloth')
        if tag: s.tag(T@at_(.02, -.045, zz+.001, .5))
    def tag(s, T, l=.056, w=.027): s.prism(T, [(-l/2, -w/2), (l/2-.009, -w/2), (l/2, -w/4), (l/2, w/4), (l/2-.009, w/2), (-l/2, w/2)], 0, .0009, 'Z', 'PageText', holes=[[(l/2-.009+.0025*cos(a), .0025*sin(a)) for a in [2*pi*i/8 for i in range(8)]]]); x = l/2-.008; s.tube(T, [(x, 0, .001), (x+.014, .006, .003), (x+.030, .002, .001), (x+.046, .012, .001)], .0007, 4, 'Cloth')
    # ---- cloth
    def folded(s, x, y, w, d, mats, a=0, z=FLOOR_, t=.019):       # a pile of folded things, each a little off the one below. -> its top
        for mat in mats:
            R = s.R; tt = t*R.uniform(.8, 1.25); ww, dd = w*R.uniform(.93, 1.03), d*R.uniform(.93, 1.03); seed = R.randint(0, 999); T = at_(x+R.uniform(-.005, .005), y+R.uniform(-.005, .005), z, a+R.uniform(-.045, .045))
            def one(m):
                k = 2 if tt < .017 else 3           # each was folded over this often: that many rolls show at its front edge
                for i in range(k): cushion(m, -ww/2+R.uniform(0, .004), ww/2-R.uniform(0, .004), -dd/2+R.uniform(0, .003), dd/2-R.uniform(0, .006), tt*i/k-.0008, tt*(i+1)/k+.0008, mat, min(.0085, tt/k*.9), seed+i, .002)
            s.soft(T, one, mat); z += tt
        return z
    def worn(s, x, y, z, w, d, a=0, mat='Ticking', button='Bone', coat=False):       # what makes the top of a folded pile a shirt or a jacket: collar, placket, buttons
        T = at_(x, y, z-.0012, a); e = d/2; s.soft(T, lambda m: cushion(m, -.014, .014, -e+.004, e-.045, 0, .0046, mat, .003, 3), mat)
        for q in (-1, 1):                       # the collar, or the lapels
            P = [(q*.002, e-.050), (q*.036, e-.078 if not coat else e-.115), (q*.062, e-.040), (q*.046, e-.010), (q*.014, e-.018)]; s.soft(T, lambda m: m.prism(P if q > 0 else P[::-1], .0020, .0100, 'Z', mat), mat)
        s.round(T@Matrix.Translation((0, e-.022, 0)), [([(.030, .001), (.034, .008), (.031, .0135), (.027, .0110), (.0265, .002)], 20, mat)]); s.round(T@Matrix.Translation((0, e-.022, 0)), [([(.0270, .0102), (.0005, .0108)], 20, 'Rubber')])
        for i in range(3 if coat else 4): s.round(T@Matrix.Translation((.006 if coat else 0, e-.085-(.045 if coat else .034)*i-(.03 if coat else 0), .0044)), [([(.0056, 0), (.0064, .0010), (.0060, .0022), (.0042, .0017), (.0005, .0016)], 11, button)])
    def stole(s, x, y, z, l, a=0):               # a priest's: a long red band with a cross at each end, folded over once
        T = at_(x, y, z, a)
        for dx, dz, k in ((-.034, .0, 1), (.030, .0025, .93)):
            q = T@Matrix.Translation((dx, 0, dz)); s.soft(q, lambda m: cushion(m, -.031, .031, -l/2*k, l/2*k, 0, .0050, 'BookRed', .002, 5), 'BookRed'); y0 = -l/2*k
            for b in (.010, .016): s.box(q, -.031, .031, y0+b, y0+b+.0025, .0040, .0060, 'Gold')
            s.box(q, -.0035, .0035, y0+.030, y0+.082, .0040, .0062, 'Gold'); s.box(q, -.0170, .0170, y0+.056, y0+.063, .0040, .0062, 'Gold')
            for i in range(13): xx = -.029+.058*i/12; s.tube(q, [(xx, y0+.002, .003), (xx+s.R.uniform(-.002, .002), y0-.010, .002), (xx+s.R.uniform(-.004, .004), y0-.020, .001)], .0010, 3, 'Gold')
    def roll(s, x, y, z, r, l, mat, a=0):       # a bolt of cloth, lying. Its end shows how it was wound
        s.round(at_(x, y, z+r, a, 0, pi/2)@Matrix.Translation((0, 0, -l/2)), [([(.001, .004), (r*.45, .002), (r*.9, .0), (r, .006), (r*1.01, l*.5), (r, l-.006), (r*.9, l), (r*.45, l-.002), (.001, l-.004)], 20, mat)]); T = at_(x, y, z+r, a)
        for e in (-1, 1): s.tube(T, [(e*(l/2+.0005), r*(.12+.80*i/40)*cos(i*.62), r*(.12+.80*i/40)*sin(i*.62)) for i in range(41)], .0010, 3, 'Rubber')
    def rag(s, x, y, z, w, d, mat, a=0, h=.030):      # thrown in, not folded
        k = s.R.uniform(0, 50); s.soft(at_(x, y, z, a), lambda m: room_skin(m, lambda u, v: ((u-.5)*w*(1-.25*noise.noise(V((v*2, k, 1)))), (v-.5)*d*(1-.25*noise.noise(V((u*2, k, 5)))), .004+h*max(0, .55+noise.noise(V((u*3.1+k, v*3.1, 2)))+.45*noise.noise(V((u*7+k, v*7, 3))))*min(1, 6*u*(1-u))*min(1, 6*v*(1-v))), 18, 16, .003, mat), mat)
    # ---- glass, tin and wax
    def bottle(s, x, y, z, kind, k=1, a=None, lie=False, cork=True, label=True):
        R = s.R; F = dict(med=(.027, [(.0, 0), (.022, 0), (.0265, .0025), (.027, .007), (.027, .082), (.0255, .090), (.019, .0985), (.0115, .103), (.0105, .107), (.0105, .118), (.0135, .120), (.0140, .1245), (.0120, .1285), (.0085, .1285)]), tall=(.034, [(0, .006), (.022, .002), (.031, 0), (.034, .005), (.034, .150), (.0315, .166), (.022, .184), (.0145, .198), (.0130, .215), (.0128, .252), (.0155, .254), (.0160, .262), (.0140, .266), (.010, .266)]), jar=(.045, [(0, .002), (.038, 0), (.0435, .003), (.045, .010), (.045, .108), (.043, .117), (.037, .123), (.0365, .127), (.040, .129), (.041, .134), (.039, .138), (.034, .138)]), ink=(.024, [(0, 0), (.020, 0), (.0235, .003), (.024, .009), (.024, .028), (.021, .034), (.013, .038), (.0125, .046), (.0155, .048), (.0150, .052), (.010, .052)]), stone=(.040, [(0, 0), (.035, 0), (.039, .004), (.040, .012), (.040, .125), (.037, .142), (.027, .158), (.016, .168), (.0145, .180), (.019, .184), (.0195, .194), (.016, .198), (.011, .198)]))
        r, prof = F[kind]; prof = [(max(.0006, p*k), q*k) for p, q in prof]; r *= k; H = prof[-1][1]; mat = 'Porcelain' if kind == 'stone' else 'BottleGlass'; T = at_(x, y, z+(r if lie else 0), R.uniform(0, 6.28) if a is None else a, pi/2 if lie else 0)
        L = [(prof, 22, mat)]; rn = prof[-1][0]
        if kind == 'jar' and cork: L.append(([(r*.94, H-.006), (r*.97, H-.004), (r*.97, H+.010), (r*.90, H+.014), (.001, H+.0145)], 22, 'Iron'))
        elif cork: L.append(([(rn*.92, H-.004), (rn*1.02, H+.008), (rn*.98, H+.013), (.0006, H+.0135)], 12, 'Bark'))
        s.round(T, L)
        if kind == 'stone': s.round(T, [([(r*.999, H*.60), (r*1.012, H*.605), (r*1.012, H*.625), (r*.999, H*.63)], 22, 'Iron')])
        elif kind == 'med' and R.random() < .5:            # ribbed, so that a hand knows in the dark that it's poison
            for i in range(16): b = 2*pi*i/16; s.tube(T, [(r*cos(b), r*sin(b), .012*k), (r*1.03*cos(b), r*1.03*sin(b), .018*k), (r*1.03*cos(b), r*1.03*sin(b), .072*k), (r*cos(b), r*sin(b), .078*k)], .0022*k, 4, mat)
            return H
        if label and kind != 'ink':
            z0, z1 = (.30*H, .52*H) if kind != 'tall' else (.22*H, .44*H); w = R.uniform(.75, 1.15); e = R.uniform(-.0015, .0015); g = [(w*(i/7*2-1)) for i in range(8)]; P = [((r+.0007)*sin(b), -(r+.0007)*cos(b), zz+e*b) for zz in (z0, z1) for b in g]; me = bpy.data.meshes.new('l'); me.from_pydata(P, [], [[i, i+1, i+9, i+8] for i in range(7)]); me.materials.append(MATS['PageText' if R.random() < .7 else 'Paper']); uv = me.uv_layers.new(name='UVMap').data; u0 = R.random()
            for f in me.polygons:
                f.use_smooth = True
                for li, vi in zip(f.loop_indices, f.vertices): uv[li].uv = (u0+(vi % 8)/7*r*2*w/.15, u0+(0 if vi < 8 else (z1-z0)/.15))
            o = obj(me); o.data.transform(T); s.o.append(o)
        return H
    def candle(s, T, l=.17, r=.0105, burnt=False): s.round(T, [([(r*.55, 0), (r*.95, .002), (r, .006), (r*.985, l*.5), (r*.97, l-.010), (r*.75, l-.003), (.0008, l)], 12, 'Porcelain')]); s.tube(T, [(0, 0, l-.002), (.0006, 0, l+.006), (.002, 0, l+.012)], .0009, 4, 'Rubber' if burnt else 'Cloth')
    def candles(s, x, y, n, a=0, z=FLOOR_, l=.17, string=True):      # lying side by side, and some on top
        r = .0105; T = at_(x, y, z, a); rows = [n, max(0, n-2)] if n > 3 else [n]
        for j, k in enumerate(rows):
            for i in range(k): s.candle(T@Matrix.Translation(((i-(k-1)/2)*r*2.05, -l/2+s.R.uniform(-.006, .006), r+j*r*1.75))@Matrix.Rotation(-pi/2, 4, 'X')@Matrix.Rotation(s.R.uniform(0, 6), 4, 'Z'), l*s.R.uniform(.95, 1.03))
        if string and n > 3: w = n*r*1.03; h = r*2+r*1.75; s.tube(T, [(-w, .004, .002), (-w-.001, .004, r*1.5), (-w+r*2, .003, h+.001), (w-r*2, .001, h+.001), (w+.001, 0, r*1.5), (w, 0, .002)], .0014, 5, 'Cloth')
    def tin(s, x, y, z, w, d, h, a=0, mat='Iron', lid=True, fill=None):       # lid: on, or leaning against it
        T = at_(x, y, z, a); loop = lambda g, zz: loop0(-w/2+g, w/2-g, -d/2+g, d/2-g, zz, .008, 3); m = s.m; m.xf = T
        if lid: m.rings([loop(.001, 0), loop(0, .002), loop(0, h*.70), loop(-.0015, h*.70), loop(-.0015, h-.003), loop(.0015, h), loop(.008, h+.0008), loop(.012, h-.0006), loop(w*.3, h-.0006)], mat); m.xf = Matrix(); return
        m.rings([loop(.001, 0), loop(0, .002), loop(0, h), loop(.0016, h), loop(.0016, .003), loop(.004, .002)], mat); m.xf = Matrix()
        if fill: fill(T, w/2-.006, d/2-.006)
        L = T@Matrix.Translation((0, d/2+.006, 0))@Matrix.Rotation(radians(76), 4, 'X'); m.xf = L; l2 = lambda g, zz: loop0(-w/2+g, w/2-g, g, d-g, zz, .008, 3); m.rings([l2(0, 0), l2(-.001, .001), l2(-.001, .010), l2(.0012, .010), l2(.0014, .0015)], mat); m.xf = Matrix()
    def nails(s, T, hx, hy, n, l=.055, z=.003):
        for i in range(n):
            q = T@at_(s.R.uniform(-hx, hx)*.72, s.R.uniform(-hy, hy)*.72, z+.0016*(i//5), s.R.uniform(0, 6.28)); ll = l*s.R.uniform(.8, 1.1); s.prism(q, [(-ll/2, -.0016), (ll/2-.008, -.0014), (ll/2, 0), (ll/2-.008, .0014), (-ll/2, .0016)], .0004, .0032, 'Z', 'Iron'); s.box(q, -ll/2-.0018, -ll/2, -.0040, .0040, 0, .0070, 'Iron')
    # ---- tools and small things
    def hammer(s, T): s.tube(T, [(-.15, 0, .014), (-.08, 0, .0155), (.0, .0005, .0145), (.09, 0, .0140), (.118, 0, .014)], [.0125, .0135, .0110, .0095, .0085], 10, 'ShovelWood'); s.prism(T@Matrix.Translation((.112, 0, .014)), [(-.012, -.040), (.012, -.040), (.0135, -.034), (.0115, -.018), (.0115, .016), (.0060, .050), (.0010, .062), (-.0035, .061), (-.0115, .016), (-.0115, -.018), (-.0135, -.034)], -.0115, .0115, 'Z', 'ShovelSteel')
    def chisel(s, T, w=.018): s.round(T@Matrix.Translation((-.075, 0, .012))@Matrix.Rotation(pi/2, 4, 'Y'), [([(.006, -.055), (.0115, -.052), (.0125, -.02), (.0105, .010), (.0120, .040), (.0080, .048), (.0055, .052)], 12, 'ShovelWood')]); s.prism(T@Matrix.Translation((0, 0, .010)), [(-.030, -.0045), (.0, -.0045), (.014, -w/2), (.110, -w/2), (.110, w/2), (.014, w/2), (0, .0045), (-.030, .0045)], 0, .0038, 'Z', 'ShovelSteel')
    def screw(s, T): s.tube(T, [(0, 0, .004), (.030, 0, .003), (.042, 0, .0025)], [.0028, .0026, .0006], 7, 'Silver'); s.box(T, -.004, 0, -.006, .006, .0, .009, 'Silver')
    def handle(s, T, w=.10):                    # for the side of a coffin
        for e in (-1, 1): q = T@Matrix.Translation((e*w/2, 0, 0)); s.prism(q, [(.018*cos(a)*(1+.16*cos(4*a)), .026*sin(a)*(1+.16*cos(4*a))) for a in [2*pi*i/24 for i in range(24)]], 0, .0035, 'Z', 'Silver'); s.round(q, [([(.010, .003), (.0085, .007), (.0085, .013), (.0060, .016), (.0006, .017)], 12, 'Silver')]); [s.round(q@Matrix.Translation((0, y, .0032)), [([(.0035, 0), (.0028, .0016), (.0004, .0020)], 7, 'Iron')]) for y in (-.019, .019)]
        s.tube(T, [(-w/2, 0, .012), (-w/2-.002, -.018, .012), (-w*.40, -.036, .012), (-w*.2, -.043, .013), (0, -.045, .0135), (w*.2, -.043, .013), (w*.40, -.036, .012), (w/2+.002, -.018, .012), (w/2, 0, .012)], [.0048, .0050, .0054, .0064, .0074, .0064, .0054, .0050, .0048], 9, 'Silver')
    def plate(s, T, k=1):                       # a coffin plate. The name isn't on it yet
        P = [(0, -.085), (.030, -.066), (.050, -.030), (.056, .010), (.050, .045), (.060, .060), (.036, .066), (.018, .082), (0, .074), (-.018, .082), (-.036, .066), (-.060, .060), (-.050, .045), (-.056, .010), (-.050, -.030), (-.030, -.066)]; P = [(x*k, y*k) for x, y in P]; m = M(); m.rings([[(x*f, y*f, z) for x, y in P] for f, z in ((1, 0), (1, .0014), (.95, .0052), (.90, .0054), (.86, .0024), (.80, .0020), (.78, .0032), (.74, .0032), (.72, .0022), (.45, .0040), (.15, .0048))], 'Silver'); o = obj(m.mesh('plate'))
        for f in o.data.polygons: f.use_smooth = True
        o.data.set_sharp_from_angle(angle=radians(38)); o.data.transform(T); s.o.append(o)          # pressed from thin sheet: a raised rim, a line, and a swelling where the name would go
        for x, y in ((0, .060), (0, -.066), (.044, .006), (-.044, .006)): s.round(T@Matrix.Translation((x*k, y*k, .0018)), [([(.0028, 0), (.0022, .0015), (.0003, .0018)], 7, 'Iron')])
    def ring(s, T, r=.0095, t=.0013, stone=None):
        s.m.xf = T; hoop(s.m, [(r*cos(a), r*sin(a), t) for a in [2*pi*i/18 for i in range(18)]], t, 6, 'Gold')
        s.m.xf = Matrix()
        if stone: s.round(T@Matrix.Translation((r, 0, t))@Matrix.Rotation(pi/2, 4, 'Y'), [([(.0012, 0), (.0030, .0016), (.0026, .0030), (.0004, .0042)], 8, stone)], 20)
    def dish(s, x, y, z, r, mat='Porcelain'): s.round(at_(x, y, z), [([(.001, .0015), (r*.50, 0), (r*.56, .002), (r*.62, .006), (r*.88, .013), (r, .020), (r*1.01, .0215), (r*.99, .0220), (r*.86, .0150), (r*.60, .0080), (.001, .0070)], 28, mat)])
    def links(s, P, L=.0074, mat='Silver'):       # a fine chain along points
        Q = [V(p) for p in P]; D = [0]
        for a, b in zip(Q, Q[1:]): D.append(D[-1]+(b-a).length)
        def at(d):
            for i in range(len(D)-1):
                if d <= D[i+1]: return Q[i].lerp(Q[i+1], (d-D[i])/max(1e-9, D[i+1]-D[i]))
            return Q[-1]
        n = int(D[-1]/(L*.74))
        for i in range(n): p, q = at(D[-1]*i/n), at(D[-1]*(i+1)/n); u = (q-p).normalized(); f = V((0, 0, 1)) if i % 2 else V((.3, .9, .1)); f = (f-u*f.dot(u)).normalized(); hoop(s.m, [(p+q)/2+u*L*.5*cos(a)+f*L*.27*sin(a) for a in [2*pi*k/8 for k in range(8)]], L*.10, 4, mat)
    def watch(s, T, open_=True, stop=(3, 40)):    # a pocket watch on its chain. All of them have stopped
        r = .0225; s.round(T, [([(.001, 0), (r*.7, .0006), (r*.95, .003), (r, .0055), (r*.96, .008), (r*.90, .0095), (r*.86, .0092), (r*.85, .0060)], 26, 'Gold'), ([(r*.855, .0078), (.0004, .0079)], 26, 'Porcelain')])
        for i in range(12): a = pi/6*i; s.m.xf = T@Matrix.Rotation(-a, 4, 'Z'); s.m.box(-.0005 if i % 3 else -.0009, .0005 if i % 3 else .0009, r*.62, r*.78, .0078, .0083, 'Rubber')
        for a, l, w in ((-(stop[0]+stop[1]/60)*pi/6, r*.45, .0010), (-stop[1]*pi/30, r*.68, .0007)): s.m.xf = T@Matrix.Rotation(a, 4, 'Z'); s.m.prism([(-w, -.003), (w, -.003), (w*.4, l), (-w*.4, l)], .0084, .0089, 'Z', 'Rubber')
        s.m.xf = Matrix(); s.round(T@Matrix.Translation((0, r, .005))@Matrix.Rotation(-pi/2, 4, 'X'), [([(.0022, 0), (.0022, .003), (.0038, .004), (.0038, .0075), (.0010, .0085)], 10, 'Gold')]); s.m.xf = T; hoop(s.m, [(.0055*sin(a), r+.0075+.0062*cos(a), .005) for a in [2*pi*i/14 for i in range(14)]], .0008, 5, 'Gold'); s.m.xf = Matrix()
    def specs(s, T, r=.0195):                   # spectacles, folded
        s.m.xf = T
        for e in (-1, 1): hoop(s.m, [(e*.031+r*cos(a), 0, r+.001+r*.92*sin(a)) for a in [2*pi*i/22 for i in range(22)]], .0011, 6, 'Gold'); s.m.tube([(e*.0505, 0, r+.004), (e*.054, .003, r+.004), (e*.050, .007, r+.002), (e*.015, .009+.003*(e > 0), r-.004), (-e*.030, .010+.003*(e > 0), r-.010), (-e*.044, .010+.003*(e > 0), r-.018)], [.0011]*6, 5, 'Gold')
        s.m.tube([(-.0125, 0, r+.005), (-.006, -.003, r+.010), (.006, -.003, r+.010), (.0125, 0, r+.005)], [.0011]*4, 5, 'Gold'); s.m.xf = Matrix()
    def braid(s, P, r=.0125, mat='RatFur'):     # hair, cut off in one piece, tied at both ends
        Q = [V(p) for p in P]; n = 64; C = [V(tuple(spl_([q[k] for q in Q], i/n) for k in range(3))) for i in range(n+1)]; L = sum((b-a).length for a, b in zip(C, C[1:])); turns = L/(r*4.6)
        for k in range(3):
            pts, rad = [], []
            for i, c in enumerate(C):
                d = (C[min(n, i+1)]-C[max(0, i-1)]).normalized(); u = d.cross(V((0, 0, 1))).normalized(); w = 2*pi*(turns*i/n+k/3); e = min(1, 5*i/n+.35, 5*(1-i/n)+.35); pts.append(c+u*(r*.72*sin(w)*e)+V((0, 0, r*(.62+.34*sin(2*w)*e)))); rad.append(r*.56*e)
            m = M(); m.tube(pts, rad, 8, mat); o = obj(m.mesh('b')); [setattr(f, 'use_smooth', True) for f in o.data.polygons]; s.o.append(o)
        for end, nxt in ((C[0], C[3]), (C[-1], C[-4])):
            d = (end-nxt).normalized(); u = d.cross(V((0, 0, 1))).normalized()
            for i in range(26): a, q = s.R.uniform(0, 6.28), s.R.uniform(0, 1); o_ = u*cos(a)*r*.45*q+V((0, 0, r*.5+sin(a)*r*.4*q)); l = s.R.uniform(.012, .034); s.m.tube([end-d*.006+o_*.9, end+d*l*.5+o_*1.5, end+d*l+u*s.R.uniform(-.008, .008)+V((0, 0, max(.001, o_.z*.6)))], [.0011, .0009, .0002], 3, mat)
            t = end-d*.012; fr = [t+u*r*.62*cos(a)+V((0, 0, r*.58+r*.55*sin(a))) for a in [2*pi*i/12 for i in range(12)]]; [hoop(s.m, [p+d*j for p in fr], .0014, 5, 'ToyRed') for j in (-.002, .0005, .003)]
    def beads(s, x, y, z, a=0, mat='WoodBlood'):      # a rosary, let go of
        T = at_(x, y, z, a); n = 54; P = [V((.058*cos(t)*(1+.18*sin(2*t+1)), .046*sin(t)*(1+.22*cos(3*t)), .0036)) for t in [2*pi*i/n for i in range(n)]]
        for i, p in enumerate(P): big = i % 11 == 0; r = .0046 if big else .0034; s.round(T@Matrix.Translation(p-V((0, 0, .0036-r))), [([(r*sin(pi*j/6)+.0002, r-r*cos(pi*j/6)-r) for j in range(7)], 8, mat)], 80)
        e = P[40]; tail = [e+V((-.002*i, -.011*i, 0)) for i in range(1, 5)]
        for p in tail: s.round(T@Matrix.Translation(p), [([(.0036*sin(pi*j/6)+.0002, -.0036*cos(pi*j/6)) for j in range(7)], 8, mat)], 80)
        s.tube(T, [*P, P[0]], .0007, 4, 'Silver'); s.tube(T, [e, *tail, tail[-1]+V((-.002, -.010, 0))], .0007, 4, 'Silver'); c = tail[-1]+V((-.003, -.030, -.003)); q = T@Matrix.Translation(c)@Matrix.Rotation(-.15, 4, 'Z'); s.box(q, -.0025, .0025, -.021, .021, 0, .0032, 'Silver'); s.box(q, -.0125, .0125, .004, .009, .0002, .0032, 'Silver'); s.tube(q, [(0, -.013, .0042), (0, .0, .0048), (0, .008, .0046)], [.0009, .0017, .0013], 5, 'Gold'); [s.tube(q, [(0, .0045, .0044), (e_*.009, .0072, .0042)], [.0011, .0007], 4, 'Gold') for e_ in (-1, 1)]
    def keys(s, T, n=5):
        s.m.xf = T; hoop(s.m, [(.026*cos(a), .026*sin(a), .004) for a in [2*pi*i/24 for i in range(24)]], .0018, 6, 'Iron')
        for i in range(n):
            a = -2.3+i*.55+s.R.uniform(-.1, .1); l = s.R.uniform(.045, .075); s.m.xf = T@Matrix.Rotation(a, 4, 'Z')@Matrix.Translation((.032, 0, .0012*i)); hoop(s.m, [(.006+.010*cos(t), .0085*sin(t), .003) for t in [2*pi*j/14 for j in range(14)]], .0018, 6, 'Iron'); s.m.tube([(.015, 0, .003), (.018+l, 0, .003)], [.0022, .0020], 7, 'Iron'); x = .018+l
            for b, c, h in ((-.016, -.011, .010), (-.009, -.006, .007), (-.004, .0, .010)): s.m.box(x+b, x+c, .001, h, .0018, .0042, 'Iron')
        s.m.xf = Matrix()
    def comb(s, T, l=.13, mat='Bone'): s.prism(T, [(-l/2, 0), (l/2, 0), (l/2, .010), (l*.40, .0145), (-l*.40, .0145), (-l/2, .010)], 0, .0034, 'Z', mat); [s.prism(T, [(x-.0011, .0005), (x+.0011, .0005), (x+.0004, -.026), (x-.0004, -.026)], .0006, .0028, 'Z', mat) for x in [-l/2+.003+(l-.006)*i/33 for i in range(34)] if s.R.random() > .07]
    def scissors(s, T, k=1):
        for e in (-1, 1): q = T@Matrix.Rotation(e*.16, 4, 'Z'); s.prism(q, [(-.005*k, -.01*k), (.005*k, -.01*k), (.0045*k, .03*k), (e*.0006*k, .105*k), (-.004*k, .03*k)], .002+.0016*(e > 0), .0034+.0016*(e > 0), 'Z', 'ShovelSteel'); s.tube(q, [(0, -.008*k, .0035), (-e*.004*k, -.04*k, .0035), (-e*.008*k, -.052*k, .0035)], .0030*k, 6, 'Iron'); s.m.xf = q; hoop(s.m, [(-e*.012*k+.0125*k*cos(a), -.070*k+.019*k*sin(a), .0035) for a in [2*pi*i/18 for i in range(18)]], .0028*k, 6, 'Iron'); s.m.xf = Matrix()
        s.round(T@Matrix.Translation((0, 0, .004)), [([(.0040, 0), (.0036, .0022), (.0004, .0028)], 9, 'Iron')])
    def spool(s, T, mat='Rubber'): s.round(T, [([(.004, 0), (.0135, 0), (.0140, .0025), (.0100, .0055), (.0100, .032), (.0140, .0350), (.0135, .0375), (.004, .0375)], 14, 'Wood'), ([(.0101, .0060), (.0126, .0080), (.0130, .019), (.0126, .0295), (.0101, .0315)], 14, mat)]); s.tube(T, [(.0128, 0, .02), (.022, .010, .003), (.040, .004, .001), (.058, .018, .001)], .0005, 3, mat)
    def coil(s, x, y, z, r, turns=4, layers=2, t=.0068, mat='Cloth'):
        P = []
        for j in range(layers): P += [(x+(r-t*2.1*q+r*.018*sin(2*a+j))*cos(a), y+(r-t*2.1*q+r*.018*sin(2*a+j))*sin(a), z+t+j*t*1.75) for q, a in (((i/26 if j % 2 == 0 else turns-i/26), 2*pi*i/26) for i in range(turns*26+1))]
        P += [(P[-1][0]+.02, P[-1][1]-.03, P[-1][2]+.002), (x+r*.9, y-r*1.05, z+t)]; k = len(s.m.m); s_rope(s.m, P, t, mat); [s.m.m.__setitem__(i, mat) for i in range(k, len(s.m.m))]
    def shoe(s, T, L=.25, mat='Leather', side=1):       # a laced shoe, worn for years
        k = L/.25; S = ((-.118, .020, .030, .052), (-.108, .029, .012, .068), (-.085, .033, .006, .078), (-.055, .032, .004, .080), (-.025, .030, .004, .074), (.005, .032, .003, .060), (.035, .037, .002, .048), (.065, .040, .002, .041), (.092, .036, .004, .037), (.112, .025, .007, .030), (.122, .010, .012, .022)); rs = []
        for y, w, z0, z1 in S:
            cx = side*.008*smooth(0, .10, y)-side*.004; ring = []
            for i in range(16): a = 2*pi*i/16; c_, s_ = cos(a), sin(a); ring.append(((cx+w*abs(c_)**.75*(1 if c_ > 0 else -1)*(1-.22*max(0, s_)**2))*k, y*k, (.012+z0*.3+(z1-z0*.3)*(.5+.5*abs(s_)**.8*(1 if s_ > 0 else -1)))*k))
            rs.append(ring)
        s.soft(T, lambda m: m.rings(rs, mat), mat); out_ = lambda g: [((side*.008*smooth(0, .10, y)-side*.004+e*(w+g))*k, y*k) for e, O_ in ((1, S), (-1, S[::-1])) for y, w, _, _ in O_]; s.prism(T, out_(.0035), 0, .0085*k, 'Z', 'Rubber'); s.prism(T, [(x*k, y*k) for x, y in ((-.028, -.118), (.028, -.118), (.033, -.060), (-.033, -.060))], -.0005, .020*k, 'Z', 'Rubber')
        s.prism(T@Matrix.Translation((-side*.003*k, 0, 0)), [(.019*k*cos(a), (-.066+.036*sin(a))*k) for a in [2*pi*i/14 for i in range(14)]], .0905*k, .0925*k, 'Z', 'Rubber')      # the dark inside
        s.m.xf = T@Matrix.Translation((-side*.003*k, 0, 0)); hoop(s.m, [(.0215*k*cos(a), (-.066+.039*sin(a))*k, (.0905-.006*sin(a))*k) for a in [2*pi*i/18 for i in range(18)]], .0028*k, 6, mat)
        for i in range(4): y = (-.020+i*.014)*k; z = (.0865-.0085*i-.0015*i*i)*k; s.m.tube([(-.013*k, y, z-.003*k), (0, y+.004*k, z+.0018), (.013*k, y+.008*k, z-.003*k)], [.0014]*3, 4, 'Cloth')
        s.m.xf = Matrix()
    def crumbs(s, x0, x1, y0, y1, n, mat='Dirt', z=FLOOR_):
        for _ in range(n): s_stone(s.m, (s.R.uniform(x0, x1), s.R.uniform(y0, y1), z+.0008), s.R.uniform(.0012, .0034), s.R, mat)
    def cup(s, x, y, z, h, mat='Silver'): s.round(at_(x, y, z), [([(.001, .003), (.030*h/.2, 0), (.042*h/.2, .003), (.043*h/.2, .008), (.030*h/.2, .014), (.012*h/.2, .028), (.008*h/.2, .050), (.014*h/.2, .060), (.015*h/.2, .066), (.008*h/.2, .076), (.010*h/.2, .096), (.026*h/.2, .112), (.038*h/.2, .135), (.042*h/.2, .165), (.044*h/.2, h), (.042*h/.2, h), (.039*h/.2, .165), (.034*h/.2, .135), (.018*h/.2, .116), (.001, .112)], 26, mat)], 50)
def spl_(Y, t):                                 # a smooth line through evenly spaced values
    n = len(Y)-1; x = min(n-1e-6, max(0, t*n)); i = int(x); f = x-i; p = lambda k: Y[min(n, max(0, k))]; a, b, c, d = p(i-1), p(i), p(i+1), p(i+2); return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)

SETS = {}
def holds(name, seed):                          # says what is in In_<name>
    def keep(f): SETS[name] = (seed, f); return f
    return keep
# ---- the chest in the boiling room: what was taken off the dead before they went into the cauldron
@holds('Dead_Chest_1', 1)
def _(t):
    z = t.folded(-.30, .15, .21, .25, ['Headliner', 'CoatWool', 'Headliner', 'CoatWool'], .05); t.worn(-.30, .15, z, .21, .25, .05, 'CoatWool', 'Gold', True); z = t.folded(-.06, .14, .20, .24, ['Cloth', 'Headliner', 'Cloth', 'Ticking'], -.06); t.worn(-.06, .14, z, .20, .24, -.06)
    t.shoe(at_(.125, .15, FLOOR_, pi+.06), .235, 'Leather', 1); t.shoe(at_(.205, .145, FLOOR_, pi-.10), .235, 'Leather', -1); t.shoe(at_(.300, .10, FLOOR_, pi+.10), .145, 'Leather', 1); t.shoe(at_(.355, .105, FLOOR_, pi-.20), .145, 'Leather', -1)
    t.tag(at_(.165, .035, FLOOR_+.001, .3)); t.tag(at_(.335, .025, FLOOR_+.001, -.3)); t.tag(at_(-.235, .065, FLOOR_+.088, .5)); t.papers(.31, .27, 2, .12, .15); t.crumbs(-.38, .38, .02, .36, 40)
@holds('Dead_Chest_2', 2)
def _(t):
    t.bundle(-.33, .13, .12, 11, tag=True); t.bundle(-.19, .14, -.10, 7); t.bundle(-.20, .27, 1.4, 5, .10, .145); R = t.R
    for i in range(7): t.envelope(at_(-.035+R.uniform(-.03, .03), .12+R.uniform(-.045, .045), FLOOR_+.0032*i, R.uniform(-.7, .7)), seal=i > 3)
    for i, (x, y, a) in enumerate(((.12, .07, .3), (.17, .125, -.5), (.105, .17, 1.2), (.21, .065, 1.9), (.235, .165, .2), (.165, .215, -1.0))): t.specs(at_(x, y, FLOOR_+.001, a, radians(-82) if i % 3 else 0))
    for i in range(16): t.tag(at_(.335+R.uniform(-.045, .035), .12+R.uniform(-.07, .07), FLOOR_+.0012*i, R.uniform(0, 6.28)))
    t.papers(.05, .29, 3); t.crumbs(-.38, .38, .02, .36, 24, 'Limestone')
@holds('Dead_Chest_3', 3)
def _(t):
    R = t.R; t.rag(-.02, .13, FLOOR_, .30, .22, 'BurialSuit', .1, .010); t.dish(-.085, .105, FLOOR_+.010, .060)
    for i in range(24): a, q = R.uniform(0, 6.28), .030*math.sqrt(R.random()); t.ring(at_(-.085+q*cos(a), .105+q*sin(a), FLOOR_+.0185+.0016*(i//5), R.uniform(0, 6.28), R.uniform(-.5, .5), R.uniform(-.5, .5)), R.uniform(.0080, .0105), R.uniform(.0009, .0016), R.choice((None, None, None, 'ToyRed', 'BottleGlass', 'Porcelain')))
    for (x, y, a, st) in ((.045, .070, .5, (3, 40)), (.115, .125, -.7, (11, 5)), (.040, .165, 2.2, (6, 52))): t.watch(at_(x, y, FLOOR_+.012, a, .06, -.05), True, st)
    t.links([(.033, .098, .046), (.005, .115, .045), (.000, .150, .046), (-.030, .165, .046), (-.050, .190, .045), (-.030, .215, .042), (.0, .220, .040)]); t.links([(.134, .148, .046), (.145, .170, .044), (.125, .195, .045), (.095, .205, .045), (.080, .230, .040)], .0074, 'Gold'); t.beads(-.105, .235, FLOOR_+.006, .4); t.crumbs(-.16, .16, .02, .36, 14)
@holds('Dead_Chest_4', 4)
def _(t):
    t.sheet(at_(.0, .17, FLOOR_, .03), .33, .30, .004, False, (6, 6))
    for i, (x, a, mat) in enumerate(((-.125, .05, 'RatFur'), (-.070, -.06, 'CoatWool'), (-.015, .08, 'PetalDead'), (.045, -.03, 'Leather'))): z = FLOOR_+.003; t.braid([(x, .030+.008*i, z), (x+.014*sin(a*20), .10, z), (x-.010, .18, z), (x+.012*cos(i*2), .26, z)], (.0135, .0120, .0140, .0095)[i], mat); t.tag(at_(x+.014, .058+.012*(i % 2), FLOOR_+.030 if i != 3 else FLOOR_+.022, 1.2+a))
    t.comb(at_(.120, .10, FLOOR_+.002, 1.45)); t.comb(at_(.145, .215, FLOOR_+.002, 1.9), .10, 'Leather'); t.crumbs(-.16, .16, .02, .34, 12)
# ---- the cupboard in the coffin store: an undertaker's
@holds('Undertaker_Body', 5)
def _(t):
    R = t.R; z = 1.4630
    for x, y, k, q in ((-.46, .30, 'med', 1.05), (-.385, .22, 'med', .9), (-.40, .37, 'tall', .95), (-.30, .31, 'jar', 1), (-.20, .23, 'med', 1.1), (-.165, .35, 'stone', .95), (-.09, .27, 'ink', 1.1), (-.03, .36, 'tall', 1.0), (.055, .25, 'med', .85), (.10, .36, 'jar', .9), (.19, .30, 'med', 1.0), (.27, .36, 'stone', 1.05), (.315, .24, 'ink', 1), (.40, .33, 'jar', 1.08), (.47, .22, 'med', .95)): t.bottle(x, y, z, k, q, R.uniform(-.5, .5))
    t.bottle(.20, .15, z, 'med', .9, 1.9, True, False); t.round(at_(-.28, .14, z), [([(.004, 0), (.0045, .030), (.0065, .034), (.038, .070), (.040, .074), (.0385, .074), (.005, .036), (.003, .030)], 20, 'Silver')])
    z = 1.0130; top = t.folded(-.225, .285, .34, .25, ['Cloth', 'Cloth', 'Headliner', 'Cloth'], 0, z); t.rag(-.25, .24, top-.002, .20, .15, 'BurialSuit', .4, .014)
    t.dish(.10, .22, z, .075, 'Enamel' if 'Enamel' in MATS else 'Porcelain'); t.scissors(at_(.095, .225, z+.010, .9)); t.tin(.33, .33, z, .19, .12, .085, .08); t.tin(.335, .325, z+.086, .13, .09, .05, -.2); t.bottle(.20, .36, z, 'tall', .95, .2); t.candle(at_(.43, .17, z), .11, .014, True); t.round(at_(.43, .17, z), [([(.030, 0), (.034, .003), (.034, .006), (.016, .007), (.016, .018), (.0142, .018), (.0142, .006)], 18, 'Iron')]); t.papers(.24, .14, 2, .12, .15, .01, .4, z)
    z = .5130                                   # black cloth for the lining, and a jug
    for x, y, zz, mat in ((-.24, .20, z, 'BurialSuit'), (-.23, .33, z, 'CoatWool'), (-.245, .265, z+.103, 'Cloth')): t.roll(x, y, zz, .060, .46, mat, R.uniform(-.03, .03))
    t.bottle(.15, .33, z, 'stone', 1.5, .3); t.bottle(.27, .35, z, 'stone', 1.35, -.2, label=False); t.coil(.33, .17, z, .095, 3, 2, .0062); t.tin(.44, .34, z, .12, .16, .13, .05); t.crumbs(-.5, .5, .05, .44, 40, 'Wood', z)
@holds('Undertaker_Cupboard_1', 6)
def _(t):
    for x, y, a in ((-.13, .085, .1), (-.12, .170, -.15), (.0, .090, .5), (-.10, .255, .2)): t.handle(at_(x, y, FLOOR_, a))
    t.plate(at_(.125, .115, FLOOR_, .2)); t.plate(at_(.105, .135, FLOOR_+.004, -.35), .95); t.plate(at_(.14, .25, FLOOR_, 1.4), .9)
    for i in range(18): t.screw(at_(t.R.uniform(-.03, .07), t.R.uniform(.19, .30), FLOOR_+.001*(i//6), t.R.uniform(0, 6.28)))
    t.crumbs(-.2, .2, .02, .36, 18, 'Wood')
@holds('Undertaker_Cupboard_2', 7)
def _(t):
    t.scissors(at_(-.13, .15, FLOOR_, .25), 1.25)
    for i, (x, y) in enumerate(((-.05, .06), (-.015, .075), (.02, .055), (-.035, .10), (.005, .115))): t.spool(at_(x, y, FLOOR_, i*1.3), ('Rubber', 'Rubber', 'Cloth', 'Rubber', 'ToyRed')[i])
    t.spool(at_(.065, .14, FLOOR_+.013, .8, pi/2), 'Rubber'); t.folded(.14, .12, .12, .17, ['Cloth', 'BurialSuit', 'Cloth'], .1); t.papers(-.04, .26, 4, .14, .19, .02, .8)
    t.tube(at_(0, 0), [(.07+.030*cos(a)*(1-.03*i), .225+.030*sin(a)*(1-.03*i), .004+.0006*i) for i, a in enumerate([.7*j for j in range(28)])]+[(.11, .25, .002), (.15, .29, .001), (.19, .26, .001)], .0034, 4, 'PetalPale')
    [t.tube(at_(t.R.uniform(-.17, -.09), t.R.uniform(.22, .30), FLOOR_, t.R.uniform(0, 3)), [(0, 0, .001), (.034, 0, .001)], [.0007, .0002], 4, 'Silver') for _ in range(12)]; t.crumbs(-.2, .2, .02, .36, 10, 'Cloth')
# ---- the cupboard by the front wall: the gravedigger's
@holds('Digger_Body', 8)
def _(t):
    R = t.R; z = 1.4630; t.tin(-.42, .30, z, .17, .13, .10, .1); t.tin(-.405, .305, z+.101, .12, .10, .055, -.15); t.bottle(-.27, .33, z, 'tall', 1, .2); t.bottle(-.20, .25, z, 'stone', 1.0, -.3); t.bottle(-.12, .35, z, 'tall', .92, 0, False, False); t.candle(at_(-.12, .35, z+.240), .07, .0105, True); t.candles(.03, .25, 7, 1.45, z, .18); t.tin(.20, .28, z, .15, .11, .05, -.2, 'Iron', False, lambda T, a, b: t.nails(T, a, b, 34)); t.bottle(.35, .33, z, 'jar', 1.1, .3, label=False); t.bottle(.44, .25, z, 'jar', .95, -.2)
    z = 1.0130; t.coil(-.31, .25, z, .155, 5, 3, .0085); t.rag(-.02, .25, z, .26, .22, 'Headliner', .3, .045); t.bottle(.15, .34, z, 'stone', 1.15, .2); t.hammer(at_(.20, .14, z, .12)); t.folded(.37, .30, .20, .22, ['Headliner', 'Headliner', 'CoatWool'], .08, z, .022)
    z = .5130; t.shoe(at_(-.37, .22, z, pi+.05), .30, 'Leather', 1); t.shoe(at_(-.25, .23, z, pi-.12), .30, 'Leather', -1); t.tin(.02, .30, z, .22, .17, .16, -.05); t.coil(.33, .24, z, .14, 4, 3, .0085); t.crumbs(-.48, -.12, .05, .40, 90, 'Dirt', z); t.crumbs(-.1, .5, .05, .44, 40, 'Dirt', z); t.papers(.02, .28, 2, .15, .2, .01, .2, z+.162)
@holds('Digger_Cupboard_1', 9)
def _(t): t.hammer(at_(-.06, .055, FLOOR_, .05)); t.nails(at_(.06, .20), .16, .13, 46, .065, .0); t.nails(at_(-.12, .22), .08, .10, 26, .05, .0); t.chisel(at_(-.07, .125, FLOOR_, -.12)); t.chisel(at_(-.06, .165, FLOOR_, .07), .028); t.rag(.11, .31, FLOOR_, .16, .12, 'Headliner', .2, .025); t.crumbs(-.2, .2, .02, .36, 40, 'Dirt')
@holds('Digger_Cupboard_2', 10)
def _(t): t.candles(-.10, .14, 6, .08); t.candles(.06, .13, 2, 1.1, string=False); t.coil(.12, .20, FLOOR_, .065, 3, 2, .0045); t.tin(-.10, .29, FLOOR_, .11, .07, .035, .3); t.keys(at_(.11, .075, FLOOR_, .6), 4); t.papers(.05, .27, 2, .13, .18, .02, -.6); t.crumbs(-.2, .2, .02, .36, 30, 'Dirt')
# ---- the church
@holds('Church_Body', 11)
def _(t):
    R = t.R; z = 1.4630; t.cup(-.40, .28, z, .20); t.cup(-.28, .33, z, .175, 'Gold'); t.dish(-.33, .17, z, .070, 'Silver')
    for i, (x, y) in enumerate(((-.12, .34), (-.03, .36), (.06, .33), (-.07, .25))): t.bottle(x, y, z, 'tall', 1.03, R.uniform(-.4, .4))
    for x, y, l in ((.20, .33, .30), (.27, .36, .27), (.34, .32, .33), (.41, .35, .22), (.30, .25, .15)): t.candle(at_(x, y, z), l, .019, l < .28)
    z = 1.0130; t.folded(-.225, .285, .35, .26, ['Cloth', 'Cloth', 'Headliner', 'Cloth'], 0, z, .0205)     # the Hymn Book lies on these: their top is at 1.10
    o = t.m; x = .04; RR = random.Random(5)
    for i in range(9): w, h = RR.uniform(.022, .034), RR.uniform(.17, .20); o.xf = Matrix.Translation((x, .20+RR.uniform(0, .015), z)); book(o, w, h, h*.72, RR.choice(('Leather', 'BookRed', 'Leather', 'BookBlue')), RR); x += w+.0015
    o.xf = Matrix.Translation((x+.200*sin(.30), .21, z))@Matrix.Rotation(-.30, 4, 'Y'); book(o, .026, .19, .137, 'Leather', RR); o.xf = Matrix()
    z = .5130; lay(o, -.34, .26, z, .1, .050, .30, 'Leather', RR); lay(o, -.335, .26, z+.050, -.12, .042, .27, 'BookRed', RR); lay(o, -.35, .25, z+.092, .25, .036, .24, 'Leather', RR); t.tin(-.02, .30, z, .24, .15, .11, .04); t.candles(.28, .25, 8, 1.5, z, .24); t.bottle(.44, .35, z, 'stone', 1.3, .3); t.crumbs(-.5, .5, .05, .44, 30, 'Limestone', z)
@holds('Church_Cupboard_1', 12)
def _(t): t.candles(-.11, .14, 7, .05); t.candles(.06, .15, 5, -.08); t.candles(.155, .13, 2, .2, string=False); t.papers(.05, .30, 2, .13, .16, .01, .5); t.crumbs(-.2, .2, .02, .36, 16, 'Porcelain')
@holds('Church_Cupboard_2', 13)
def _(t): t.papers(-.09, .16, 6, .15, .20, .015, .1); t.beads(.10, .11, FLOOR_, .3); t.beads(.09, .24, FLOOR_, 2.2, 'Bone'); t.tin(-.10, .31, FLOOR_, .10, .07, .04, .1); t.keys(at_(.13, .32, FLOOR_, 2), 3); t.crumbs(-.2, .2, .02, .36, 14, 'Limestone')
@holds('Vestry_Chest_1', 14)
def _(t): t.folded(-.23, .17, .36, .28, ['Cloth', 'Cloth', 'Headliner', 'Cloth', 'Headliner'], .02); z = t.folded(.20, .17, .34, .27, ['BookRed', 'Cloth', 'BookRed', 'Cloth'], -.03); t.stole(.17, .165, z-.0015, .25, .10); t.crumbs(-.38, .38, .02, .36, 20, 'Limestone')
@holds('Vestry_Chest_2', 15)
def _(t): t.folded(-.24, .17, .33, .27, ['CoatWool', 'CoatWool', 'CoatWool'], -.03, FLOOR_, .026); z = t.folded(.13, .16, .24, .24, ['Headliner', 'Cloth', 'CoatWool'], .05); t.worn(.13, .16, z, .24, .24, .05, 'CoatWool', 'Rubber'); t.beads(.335, .12, FLOOR_, .2); t.papers(.33, .27, 2, .11, .15); t.crumbs(-.38, .38, .02, .36, 16, 'Limestone')
@holds('Vestry_Chest_3', 16)
def _(t): t.bundle(-.085, .12, .1, 9); t.bundle(.055, .13, -.15, 6); t.papers(.02, .28, 4); t.crumbs(-.16, .16, .02, .34, 10, 'Limestone')
@holds('Vestry_Chest_4', 17)
def _(t): t.candles(-.08, .13, 6, .06); t.keys(at_(.085, .09, FLOOR_, 1.3), 5); t.specs(at_(.07, .20, FLOOR_+.001, .4)); t.papers(-.02, .29, 2, .13, .17, .01, 1.2); t.crumbs(-.16, .16, .02, .34, 10, 'Limestone')
# ---- somebody's home: nothing wrong with any of it
@holds('Home_Chest_1', 18)
def _(t): t.folded(-.23, .17, .34, .28, ['CoatWool', 'Ticking', 'CoatWool', 'Ticking'], .03, FLOOR_, .026); z = t.folded(.20, .17, .33, .27, ['Cloth', 'BookBlue', 'CoatWool', 'Cloth'], -.03, FLOOR_, .024); t.worn(.20, .17, z, .33, .27, -.03, 'Cloth')
@holds('Home_Chest_2', 19)
def _(t): z = t.folded(-.27, .16, .24, .25, ['Cloth', 'Cloth', 'Ticking'], -.02); t.worn(-.27, .16, z, .24, .25, -.02); t.folded(.0, .16, .24, .25, ['BookBlue', 'Cloth', 'BookGreen'], .03); t.folded(.27, .16, .23, .25, ['CoatWool', 'Headliner', 'CoatWool'], -.04)
@holds('Home_Chest_3', 20)
def _(t): t.papers(-.05, .15, 5, .15, .20, .02); t.bundle(.10, .12, -.1, 6, .10, .14); t.keys(at_(.08, .25, FLOOR_, .4), 3)
@holds('Home_Chest_4', 21)
def _(t): t.comb(at_(-.10, .09, FLOOR_+.001, .2)); t.specs(at_(.03, .07, FLOOR_+.001, -.3)); t.tin(.10, .12, FLOOR_, .09, .07, .04, .2); t.spool(at_(-.03, .15, FLOOR_)); t.spool(at_(.005, .165, FLOOR_, 2), 'BookBlue'); t.scissors(at_(-.10, .22, FLOOR_, .7)); t.folded(.07, .25, .14, .12, ['Cloth', 'Cloth'], .1)
@holds('Guard_Bedside_1', 22)
def _(t): t.papers(-.07, .14, 4, .13, .18, .015, .1); t.tin(.10, .09, FLOOR_, .10, .07, .030, .15); t.keys(at_(.09, .19, FLOOR_, .8), 3); t.specs(at_(-.02, .05, FLOOR_+.004, .2)); t.crumbs(-.16, .16, .02, .28, 12, 'Bark')
@holds('Guard_Body', 23)
def _(t): z = .0840; t.folded(-.07, .21, .22, .20, ['CoatWool', 'Ticking', 'CoatWool'], .04, z, .028); t.bottle(.10, .25, z, 'tall', 1, .2); t.bottle(.16, .17, z, 'tall', .96, -.3); t.bottle(.08, .13, z, 'med', 1.05, .2, True, False); t.crumbs(-.2, .2, .04, .32, 16, 'Dirt', z)
def insides():                                  # two metres apart: in one place, unflush() would take them for one thing and push their surfaces through each other. Only the meshes are used
    O = []
    for name, (seed, f) in SETS.items(): t = Things(seed); f(t); o = t.done('In_'+name); o.location.x = 2*len(O); O.append(o); print('INSIDE', name, sum(len(p.vertices)-2 for p in o.data.polygons))
    export('Furn_Insides', O)
