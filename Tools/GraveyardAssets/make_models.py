"""Graveyard model set -> FBX. Run: Blender -b -P make_models.py -- OUTDIR   (OUTDIR/Textures must exist)
ONLY=getaway_car,stranger builds just those functions. The ending's models are in ending_models.py, ending_stranger.py and ending_road.py, those of the devil's skull in scene8_rooms.py and scene8_figures.py, the house of Scene 0 in scene0_house.py, the chalices of Scene 3 in scene3_things.py, the last tomb of Scene 4 in scene4_things.py.
Blender: Z up, fronts face -Y (becomes +Z / forward in Unity). 1 unit = 1 m."""
import bpy, bmesh, sys, os, math, random
from math import sin, cos, pi, radians
from mathutils import Vector as V, Matrix, noise
from mathutils.geometry import tessellate_polygon
OUT = sys.argv[sys.argv.index('--')+1]; TEX = OUT+'/Textures'; HERE = os.path.dirname(os.path.abspath(__file__))
ONLY = [n for n in os.environ.get('ONLY', '').split(',') if n]
TILE = dict(Stone=2, StoneBrick=2, RoofSlate=2, Wood=1.5, Iron=1, Gold=1, Bark=1, Grass=5, Gravel=1.5, Pavement=2, StainedGlass=1, Asphalt=4, CarPaintRed=2, CarPaintBlue=2, CarPaintGreen=2, CarPaintCream=2, CarGlass=1.5, Rubber=.5, Needles=1.2, Feather=.4, LinePaint=1.5, LampGlass=1, CarPaintCleanRed=2, CarPaintCleanBlue=2, CarPaintCleanSilver=2, CarPaintCleanBlack=2, CarGlassClean=1.5, Chrome=1, Cloth=1.2,
            PetalDead=.2, PetalPale=.2, StemDead=.2, Plush=.4, ToyRed=.4, ToyBlue=.4, ToyYellow=.4, Porcelain=.4, Paper=.3, Leather=.3, BottleGlass=.4, ChurchBrick=4, Bone=.4, Embers=.45, Eyes=1, Dirt=2, Skin=.25, Leaf=.3, BrickRed=2, Fieldstone=3, Limestone=2, PlasterGreen=5, PlasterCream=4, Wallpaper=2.4, FloorTiles=2, WallTiles=1.2, FloorBoards=2.4, FloorSlabs=3, SkinDead=1.1, PageText=.3, PageEdge=.12, BookRed=.3, BookBlue=.3, BookGreen=.3, CoatWool=.35, Ticking=.3, RatFur=.12,
            SeatVinyl=.42, DashPlastic=.32, Headliner=.5, Carpet=.4, BurialSuit=.35, SkinDried=.5, CarWindow=1.2)  # metres per repeat
bpy.ops.wm.read_factory_settings(use_empty=True)
MATS = {}
for n in TILE:
    m = MATS[n] = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = {'Iron': .55, 'StainedGlass': .25, 'CarGlass': .3}.get(n, .9)
    c = t.nodes.new('ShaderNodeTexImage'); c.image = bpy.data.images.load(f'{TEX}/{n}_BaseColor.png'); t.links.new(c.outputs[0], b.inputs['Base Color'])
    i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{TEX}/{n}_Normal.png'); i.image.colorspace_settings.name = 'Non-Color'
    k = t.nodes.new('ShaderNodeNormalMap'); t.links.new(i.outputs[0], k.inputs['Color']); t.links.new(k.outputs[0], b.inputs['Normal'])

SC = (1, 1, 1)   # default model scale; applied before UVs so brick and stone keep their real-world size
class M:
    """Mesh builder: every call adds one closed solid; UVs are world-scale box projections."""
    def __init__(s): s.v = []; s.f = []; s.m = []; s.sw = []; s.xf = Matrix()
    def add(s, vs, fs, mat, swap=False):
        o = len(s.v); s.v += [s.xf@V(p) for p in vs]; s.f += [[o+i for i in f] for f in fs]; s.m += [mat]*len(fs); s.sw += [int(swap)]*len(fs)
    def prism(s, poly, a, b, ax, mat, holes=(), swap=False):
        P = {'X': lambda p, t: (t, p[0], p[1]), 'Y': lambda p, t: (p[0], t, p[1]), 'Z': lambda p, t: (p[0], p[1], t)}[ax]
        loops = [list(poly)]+[list(h) for h in holes]; pts = [p for l in loops for p in l]; n = len(pts)
        vs = [P(p, a) for p in pts]+[P(p, b) for p in pts]
        if holes: caps = [list(t) for t in tessellate_polygon([[V((p[0], p[1], 0)) for p in l] for l in loops])]
        else: caps = [list(range(n))]
        fs = caps+[[i+n for i in reversed(c)] for c in caps]; o = 0
        for l in loops:
            k = len(l); fs += [[o+i, o+(i+1) % k, o+(i+1) % k+n, o+i+n] for i in range(k)]; o += k
        s.add(vs, fs, mat, swap)
    def box(s, x0, x1, y0, y1, z0, z1, mat, swap=False): s.prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, 'Z', mat, swap=swap)
    def rings(s, rs, mat, swap=False):          # loft equal-length rings, cap both ends
        k = len(rs[0]); vs = [p for r in rs for p in r]; e = len(rs)-1
        fs = [[j*k+i, j*k+(i+1) % k, (j+1)*k+(i+1) % k, (j+1)*k+i] for j in range(e) for i in range(k)]
        s.add(vs, fs+[list(range(k))[::-1], [e*k+i for i in range(k)]], mat, swap)
    def lathe(s, prof, n, mat, c=(0, 0), rot=0): # prof: (radius, z)
        s.rings([[(c[0]+r*cos(rot+2*pi*i/n), c[1]+r*sin(rot+2*pi*i/n), z) for i in range(n)] for r, z in prof], mat)
    def tube(s, pts, rad, n, mat):
        rs = []; pts = [V(p) for p in pts]
        for j, p in enumerate(pts):
            d = (pts[min(j+1, len(pts)-1)]-pts[max(j-1, 0)]).normalized(); u = d.cross(V((.31, .95, .05))).normalized(); w = d.cross(u)
            rs.append([p+rad[j]*(cos(2*pi*i/n)*u+sin(2*pi*i/n)*w) for i in range(n)])
        s.rings(rs, mat)
    def mesh(s, name, bevel=0, recalc=True, flat_uv=False, sc=None):
        sc = sc or SC
        bm = bmesh.new(); L = bm.faces.layers.int.new('swap'); names = list(dict.fromkeys(s.m)); vs = [bm.verts.new((p[0]*sc[0], p[1]*sc[1], p[2]*sc[2])) for p in s.v]
        for f, m, w in zip(s.f, s.m, s.sw): q = bm.faces.new([vs[i] for i in f]); q.material_index = names.index(m); q[L] = w
        if recalc: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        if bevel:
            es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle() > radians(35)]
            bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=1, affect='EDGES', clamp_overlap=True, material=-1)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update()
        uv = bm.loops.layers.uv.new('UVMap')
        for f in bm.faces:
            n = f.normal; T = TILE[names[f.material_index]]
            if flat_uv or abs(n.z) > .92: a, b = V((1, 0, 0)), V((0, 1, 0))
            else: a = V((0, 0, 1)).cross(n).normalized(); b = n.cross(a)
            if f[L]: a, b = b, a
            for l in f.loops: l[uv].uv = (l.vert.co.dot(a)/T, l.vert.co.dot(b)/T)
        bm.faces.layers.int.remove(L)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        for m in names: me.materials.append(MATS[m])
        return me

def arch(w, z0, zs, cx=0, n=4):                 # pointed gothic arch, CCW from bottom-left
    h = w/2; R = [(cx-h+w*cos(a), zs+w*sin(a)) for a in [pi/3*i/n for i in range(n+1)]]
    return [(cx-h, z0), (cx+h, z0)]+R+[(2*cx-x, z) for x, z in R[-2::-1]]
def obj(me, name=None, loc=(0, 0, 0), rz=0, rot=None):
    o = bpy.data.objects.new(name or me.name, me); o.location = loc; o.rotation_euler = rot or (0, 0, rz); bpy.context.scene.collection.objects.link(o); return o
exec(compile(open(os.path.join(HERE, 'flush.py'), encoding='utf-8').read(), os.path.join(HERE, 'flush.py'), 'exec'))
def export(fname, objs):
    unflush(objs)                               # no two surfaces in one plane, or they flicker: see flush.py
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=f'{OUT}/{fname}.fbx', use_selection=True, object_types={'MESH'}, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y',
        bake_space_transform=True, mesh_smooth_type='FACE', path_mode='RELATIVE', bake_anim=False)
    t = sum(len(p.vertices)-2 for o in objs for p in o.data.polygons); print(f'MODEL {fname}: {len(objs)} obj, {t} tris')
    for o in objs: bpy.data.objects.remove(o)
def text(m, s, size, x, y, z, depth, mat='Iron', font=None, fat=0):      # raised lettering on a front (-Y) face. font: a file in Assets/Fonts; fat: how much bolder
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.resolution_u = 1; c.extrude = depth; c.offset = fat
    if font: c.font = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'Assets', 'Fonts', font), check_existing=True)
    o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.verts.index_update()
    m.add([(x+v.co.x, y-v.co.z, z+v.co.y) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], mat); bm.free(); bpy.data.objects.remove(o)

G = {}  # reusable meshes
# ---------------------------------------------------------------- tombstones (pivot: ground centre; 0.2 m buried)
def plinth(m, w, d, h=.16): m.box(-w/2, w/2, -d/2, d/2, -.2, h, 'Stone')
def roundtop(w, zs, z0=0, n=8): return [(-w/2, z0), (w/2, z0)]+[(w/2*cos(pi*i/n), zs+w/2*sin(pi*i/n)) for i in range(n+1)]
def stones():
    m = M(); plinth(m, 1.0, .46); m.prism(roundtop(.76, .82, .1), -.11, .11, 'Y', 'Stone')
    m.prism(roundtop(.60, .80, .3), -.135, -.09, 'Y', 'Stone'); a = m.mesh('Tombstone_Rounded', .022); G['Rounded'] = (a, 'R.I.P.', .2, .80, .137)
    m = M(); plinth(m, 1.1, .5); m.box(-.43, .43, -.12, .12, .1, 1.0, 'Stone')
    m.prism([(-.5, .98), (.5, .98), (.5, 1.07), (0, 1.27), (-.5, 1.07)], -.16, .16, 'Y', 'Stone'); m.box(-.33, .33, -.145, -.1, .3, .88, 'Stone')
    a = m.mesh('Tombstone_Square', .022); G['Square'] = (a, 'R.I.P.', .2, .62, .147)
    m = M(); plinth(m, .95, .6, .14); m.box(-.32, .32, -.2, .2, .1, .36, 'Stone')
    b, t, c, L = .105, 1.62, 1.18, .42
    m.prism([(-b*1.25, .3), (b*1.25, .3), (b, c-b), (L, c-b*1.15), (L, c+b*1.15), (b, c+b), (b*1.2, t), (-b*1.2, t), (-b, c+b), (-L, c+b*1.15), (-L, c-b*1.15), (-b, c-b)], -.09, .09, 'Y', 'Stone')
    k = 12; ring = lambda r: [(r*cos(2*pi*i/k+.26), c+r*sin(2*pi*i/k+.26)) for i in range(k)]
    m.prism(ring(.33), -.055, .055, 'Y', 'Stone', holes=[ring(.25)]); G['Cross'] = (m.mesh('Tombstone_Cross', .018), None)
    m = M(); plinth(m, 1.15, 1.15, .18); m.box(-.42, .42, -.42, .42, .15, .42, 'Stone'); q = pi/4; r2 = 2**.5
    m.lathe([(.3*r2, .4), (.3*r2, .85), (.34*r2, .87), (.34*r2, .95), (.24*r2, .98), (.165*r2, 2.2), (.002, 2.48)], 4, 'Stone', rot=q)
    G['Obelisk'] = (m.mesh('Tombstone_Obelisk', .02), 'R.I.P.', .16, .58, .302)
    m = M(); plinth(m, 1.0, .46); m.prism([(-.38, .1), (.38, .1), (.38, .42), (.27, .50), (.16, .46), (.02, .63), (-.1, .60), (-.24, .78), (-.38, .74)], -.11, .11, 'Y', 'Stone')
    m.xf = Matrix.Translation((.22, -.62, .1))@Matrix.Rotation(radians(24), 4, 'Z')@Matrix.Rotation(radians(-84), 4, 'X')
    m.prism([(-.3, -.22), (-.14, -.2), (.0, -.32), (.14, -.28), (.36, -.38), (.38, .02), (.27, .25), (.1, .36), (-.12, .34), (-.31, .16)], -.1, .1, 'Y', 'Stone'); m.xf = Matrix()
    m.lathe([(.09, -.08), (.1, .03), (.04, .09)], 5, 'Stone', (-.33, -.45)); m.lathe([(.06, -.08), (.07, .02), (.02, .06)], 5, 'Stone', (-.12, -.36), .5)
    G['Broken'] = (m.mesh('Tombstone_Broken', .02), None)
    m = M(); m.xf = Matrix.Translation((0, 0, -.06))@Matrix.Rotation(radians(9), 4, 'Y')@Matrix.Rotation(radians(-11), 4, 'X')
    m.prism([(-.4, -.3), (.4, -.3), (.4, .84), (.3, .88), (.26, 1.0), (.14, 1.1), (0, 1.14), (-.14, 1.1), (-.26, 1.0), (-.3, .88), (-.4, .84)], -.1, .1, 'Y', 'Stone')
    m.prism([(-.045, .42), (.045, .42), (.045, .68), (.15, .68), (.15, .77), (.045, .77), (.045, .92), (-.045, .92), (-.045, .77), (-.15, .77), (-.15, .68), (-.045, .68)], -.13, -.08, 'Y', 'Stone')
    m.xf = Matrix(); m.lathe([(.62, -.1), (.52, .05), (.3, .11)], 9, 'Gravel'); G['Leaning'] = (m.mesh('Tombstone_Leaning', .02), None)
    for k, g in list(G.items()):
        a = g[0]
        if g[1]:            # join lettering after bevelling so glyphs stay crisp
            t = M(); text(t, g[1], g[2], 0, -g[4], g[3], .008); tm = t.mesh('t'); bm = bmesh.new(); bm.from_mesh(a); nf = len(bm.faces); bm.from_mesh(tm); bm.faces.ensure_lookup_table()
            for f in bm.faces[nf:]: f.material_index = 1
            bm.to_mesh(a); bm.free(); a.materials.append(MATS['Iron'])
        G[k] = a; export('Tombstone_'+k, [obj(a)])

# ---------------------------------------------------------------- pavement (2x2 m, pivot centre, top ~0.08)
def pave(name, open_, seed):                    # open_: subset of 'NESW'; S = -Y
    R = random.Random(seed); m = M(); m.box(-1, 1, -1, 1, -.06, .035, 'Gravel'); c = .2
    x0, x1 = (-1 if 'W' in open_ else -1+c), (1 if 'E' in open_ else 1-c); y0, y1 = (-1 if 'S' in open_ else -1+c), (1 if 'N' in open_ else 1-c)
    corner = {(sx, sy) for sx in (-1, 1) for sy in (-1, 1)}; keep = 1-c
    def slab(p, h):
        q = sum((V(a) for a in p), V((0, 0)))/len(p); p = [q+(V(a)-q)*(1-.018/max((V(a)-q).length, .02)) for a in p]
        t = [R.uniform(-.006, .006) for _ in p]; n = len(p)
        m.add([(a.x, a.y, 0) for a in p]+[(a.x, a.y, h+d) for a, d in zip(p, t)], [list(range(n)), list(range(n, 2*n))]+[[i, (i+1) % n, (i+1) % n+n, i+n] for i in range(n)], 'Pavement')
    def split(a, b, c_, d):
        w, h = b-a, d-c_
        if max(w, h) > .75 or (max(w, h) > .5 and R.random() < .45):
            t = R.uniform(.38, .62)
            if w > h: split(a, a+w*t, c_, d); split(a+w*t, b, c_, d)
            else: split(a, b, c_, c_+h*t); split(a, b, c_+h*t, d)
            return
        p = [(a, c_), (b, c_), (b, d), (a, d)]; z = R.uniform(.065, .09)
        if min(w, h) > .42 and R.random() < .4:                     # cracked in two
            s, t = R.uniform(.3, .7), R.uniform(.3, .7); e, f = (a+w*s, c_), (a+w*t, d); slab([p[0], e, f, p[3]], z); slab([e, p[1], p[2], f], z-.012)
        else: slab(p, z)
    # centre block plus arms that stop at the corner curbs, so slabs never overlap a curb
    split(-keep, keep, -keep, keep)
    for d, r in dict(N=(-keep, keep, keep, 1), S=(-keep, keep, -1, -keep), E=(keep, 1, -keep, keep), W=(-1, -keep, -keep, keep)).items():
        if d in open_:
            hor = d in 'NS'; k = 3; e = [-keep, -keep+R.uniform(.4, .65), keep-R.uniform(.4, .65), keep]
            for i in range(k): slab([(e[i], r[2]), (e[i+1], r[2]), (e[i+1], r[3]), (e[i], r[3])] if hor else [(r[0], e[i]), (r[1], e[i]), (r[1], e[i+1]), (r[0], e[i+1])], R.uniform(.065, .085))
    for sx, sy in corner: a, b = sorted((sx*keep, sx)); e, f = sorted((sy*keep, sy)); m.box(a+.008, b-.008, e+.008, f-.008, 0, .14, 'Stone')
    for d in 'NESW':
        if d not in open_:
            for i in range(3):
                a, b = -keep+i*2*keep/3+.008, -keep+(i+1)*2*keep/3-.008; z = .13+R.uniform(-.012, .012); lo, hi = keep+.008, .992
                {'N': lambda: m.box(a, b, lo, hi, 0, z, 'Stone'), 'S': lambda: m.box(a, b, -hi, -lo, 0, z, 'Stone'), 'E': lambda: m.box(lo, hi, a, b, 0, z, 'Stone'), 'W': lambda: m.box(-hi, -lo, a, b, 0, z, 'Stone')}[d]()
    me = m.mesh('Pavement_'+name, .012); G['P_'+name] = me; ONLY or export('Pavement_'+name, [obj(me)])

# ---------------------------------------------------------------- ground
def smooth(a, b, x): t = max(0, min(1, (x-a)/(b-a))); return t*t*(3-2*t)
def grid(name, size, n, h, mat='Grass'):
    m = M(); k = n+1; s = size/n; P = [(-size/2+i*s, -size/2+j*s) for j in range(k) for i in range(k)]; Q = []
    for j in range(n):
        for i in range(n):
            a = j*k+i; Q += [[a, a+1, a+k+1], [a, a+k+1, a+k]] if (i+j) % 2 else [[a, a+1, a+k], [a+1, a+k+1, a+k]]
    m.add([(x, y, h(x, y)) for x, y in P], Q, mat); return m.mesh(name, recalc=False, flat_uv=True)
def bumps(x, y, s=0): return .16*noise.noise(V((x*.33+s, y*.33, 3.1)))+.07*noise.noise(V((x*.9, y*.9+s, 7.7)))
def grounds():
    export('Ground_Uneven', [obj(grid('Ground_Uneven', 10, 16, lambda x, y: 1.5*bumps(x, y)*smooth(0, 1.8, 5-max(abs(x), abs(y)))))])
    export('Ground_Flat', [obj(grid('Ground_Flat', 10, 2, lambda x, y: 0))])

# Paths falling apart, on the same 2 m grid. Broken joins the path at S (-Y) and comes to pieces towards N; Worn joins at both ends; Island at neither; Loose is what lies in the grass beyond, thinning out towards N.
def broken_paths():
    def piece(name, seed, wear, bed=True, kerbs=True, fill=1):      # wear(y): 0 = sound, 1 = gone
        R = random.Random(seed); m = M()
        def stone(x, y, z, poly, h, turn, tip, roll, mat):          # one stone, its top at z
            m.xf = Matrix.Translation((x, y, z))@Matrix.Rotation(turn, 4, 'Z')@Matrix.Rotation(tip, 4, 'X')@Matrix.Rotation(roll, 4, 'Y'); m.prism(poly, -h, 0, 'Z', mat); m.xf = Matrix()
        if bed:                                                     # gravel that narrows, sinks and frays
            ys = [y for y in [-1+i*.16 for i in range(13)]+[1] if wear(y) < .93]; top = []; low = []
            for i, y in enumerate(ys):
                w = wear(y); half = (1-.5*w*w)
                a, b = -half+R.uniform(0, .22)*w, half-R.uniform(0, .22)*w; z = .035-.05*w*w; ya = y+R.uniform(-.06, .06)*(w > .05); top.append([(a, ya, z-.03*w), (a*.4, ya+R.uniform(-.08, .08)*w, z), (b*.4, ya+R.uniform(-.08, .08)*w, z), (b, ya, z-.03*w)])
            rs = [r+[(r[3][0], r[3][1], -.1), (r[0][0], r[0][1], -.1)] for r in top]; m.rings(rs, 'Gravel')
        e = [-.8, -.27, .27, .8]; rows = [-1, -.6, -.2, .2, .6, 1]
        for c in range(3):
            y0 = -1
            while y0 < .98:
                L = R.uniform(.34, .62); y1 = 1 if y0+L > .8 else y0+L; y, x = (y0+y1)/2, (e[c]+e[c+1])/2; w = wear(y); hx, hy = (e[c+1]-e[c])/2-.014, (y1-y0)/2-.014; y0 = y1
                if R.random() > (1-w**2.2*.95)*fill: continue
                P = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]; parts = [P]
                if R.random() < .25+.6*w:                           # cracked across, the halves drifting apart
                    s, t = R.uniform(-.35, .35)*hx, R.uniform(-.35, .35)*hx; parts = [[P[0], (s-.008, -hy), (t-.008, hy), P[3]], [(s+.008, -hy), P[1], P[2], (t+.008, hy)]]
                    if w > .3 and R.random() < .5: k = R.randrange(2); q = parts[k]; parts[k] = [q[0], q[1], (q[2][0], q[2][1]-hy*R.uniform(.3, .8)), (q[3][0]+(q[2][0]-q[3][0])*R.uniform(.2, .5), q[3][1]), q[3]]
                for p in parts:
                    cx, cy = sum(a for a, _ in p)/len(p), sum(b for _, b in p)/len(p); p = [(a-cx, b-cy) for a, b in p]; j = w*.16
                    stone(x+cx+R.uniform(-j, j), y+cy+R.uniform(-j, j), .078+R.uniform(-.008, .008)-.035*w+R.uniform(-.02, .012)*w, p, .1, R.uniform(-.5, .5)*w, R.uniform(-.15, .15)*w, R.uniform(-.15, .15)*w, 'Pavement')
        if kerbs:
            for sx in (-1, 1):
                for i in range(4):
                    y = -.75+i*.5; w = wear(y)
                    if R.random() < w*w*.75: continue
                    s = 1-.35*w*R.random(); hx, hy = .092, .242*s; out = R.random() < .5*w      # heaved over, or only sunk
                    stone(sx*(.9+(R.uniform(.05, .16) if out else 0)), y+R.uniform(-.05, .05)*w, .133-.05*w+R.uniform(-.012, .012), [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)], .2, R.uniform(-.35, .35)*w, R.uniform(-.14, .14)*w, sx*(R.uniform(.25, .5) if out else R.uniform(-.12, .2)*w), 'Stone')
        for _ in range(int(3+9*sum(wear(-1+i*.25) for i in range(9))/9)):                       # chips
            y = R.uniform(-1, 1)
            if R.random() < .25+wear(y): q = R.uniform(.03, .085); stone(R.uniform(-.95, .95), y, R.uniform(.02, .05), [(q*R.uniform(.6, 1.1)*cos(a), q*R.uniform(.6, 1.1)*sin(a)) for a in [2*pi*k/5 for k in range(5)]], .08, 0, R.uniform(-.3, .3), R.uniform(-.3, .3), R.choice(('Pavement', 'Pavement', 'Stone')))
        export('Pavement_'+name, [obj(m.mesh('Pavement_'+name, .01))])
    end = lambda a, b: (lambda y: smooth(a, b, y))
    piece('Broken_A', 51, end(-.95, .8)); piece('Broken_B', 52, end(-.8, .95)); piece('Broken_C', 53, end(-1.0, .55))
    piece('Island', 54, lambda y: smooth(.05, .95, abs(y)))
    piece('Worn_A', 55, lambda y: .5*smooth(1, .3, abs(y))); piece('Worn_B', 56, lambda y: .72*smooth(1, .25, abs(y-.1)))
    piece('Loose_A', 57, lambda y: .5+.45*smooth(-1, .9, y), False, False, .9); piece('Loose_B', 58, lambda y: .55+.4*smooth(-1, .7, y), False, False, .85); piece('Loose_Both', 59, lambda y: .82-.32*abs(y), False, False, .9)

# ---------------------------------------------------------------- fence, gate, mound, trees
def spear(m, x, z, r=.035): m.lathe([(.012, z), (r, z+.05), (.001, z+.17)], 4, 'Iron', (x, 0))
TALL = 1.5   # trees are stretched upwards only: taller, with every branch higher and no wider than before, so paths stay clear
def yard():
    R = random.Random(4)
    m = M(); m.box(0, 4, -.2, .2, -.3, .5, 'StoneBrick'); m.box(0, 4, -.25, .25, .5, .6, 'Stone'); s = m.mesh('s')
    for z in (.78, 1.72): m.box(0, 4, -.022, .022, z, z+.05, 'Iron')
    for i in range(14):
        x = .28+i*3.44/13; d = R.uniform(-.018, .018); h = 1.98+(.07 if i % 2 else 0)
        m.prism([(x-.016, .58), (x+.016, .58), (x+d+.016, h), (x+d-.016, h)], -.016, .016, 'Y', 'Iron'); spear(m, x+d, h-.01)
    G['Fence'] = m.mesh('Fence_Panel', sc=(1, 1.3, 1.75))
    def pillar(m, x, w, h):
        a = w/2; m.box(x-a, x+a, -a, a, -.3, h, 'StoneBrick'); m.box(x-a-.06, x+a+.06, -a-.06, a+.06, -.3, .22, 'Stone'); m.box(x-a-.08, x+a+.08, -a-.08, a+.08, h, h+.13, 'Stone')
        m.lathe([((a+.02)*2**.5, h+.12), (.001, h+.12+w*.55)], 4, 'Stone', (x, 0), pi/4)
    m = M(); pillar(m, 0, .56, 2.05); G['Pillar'] = m.mesh('Fence_Pillar', .015, sc=(1.4, 1.4, 1.8))
    m = M(); pillar(m, -2, .8, 2.9); pillar(m, 2, .8, 2.9); G['Gate'] = m.mesh('Gate_Frame', .018, sc=(1, 1.3, 1.75))
    m = M(); n = 14                             # iron arch between the pillars
    for r0, r1 in ((1.62, 1.68), (1.28, 1.33)):
        A = [(r1*cos(pi*i/n), 2.62+r1*.62*sin(pi*i/n)) for i in range(n+1)]; B_ = [(r0*cos(pi*i/n), 2.62+r0*.62*sin(pi*i/n)) for i in range(n+1)]
        m.prism(A+B_[::-1], -.03, .03, 'Y', 'Iron')
    for i in range(1, n):
        a = pi*i/n; p, q = [V((r*cos(a), 0, 2.62+r*.62*sin(a))) for r in (1.3, 1.65)]; m.tube([p, q], [.014, .014], 4, 'Iron')
    m.box(-1.64, 1.64, -.03, .03, 2.58, 2.64, 'Iron'); z = 2.62+1.68*.62; m.box(-.03, .03, -.025, .025, z-.05, z+.5, 'Iron'); m.box(-.15, .15, -.025, .025, z+.26, z+.32, 'Iron'); G['Arch'] = m.mesh('Gate_Arch', sc=(1, 1.4, 1.75))
    def leaf(sg):                               # pivot on the hinge line, leaf extends to the centre
        m = M(); W = 1.555; X = lambda a, b: sorted((sg*a, sg*b)); top = lambda x: 1.85+.5*(x/W)**2
        for a, b in ((0, .05), (W-.05, W)): m.box(*X(a, b), -.025, .025, .08, top(b), 'Iron')
        for z in (.12, .8, 1.62): m.box(*X(0, W), -.02, .02, z, z+.05, 'Iron')
        for i in range(1, 9): x = W*i/9; m.box(*X(x-.014, x+.014), -.014, .014, .12, top(x), 'Iron'); spear(m, sg*x, top(x)-.01)
        m.box(*X(.05, W-.05), -.01, .01, .16, .5, 'Iron'); m.box(*X(W-.17, W-.03), -.045, .045, .92, 1.12, 'Iron'); return m.mesh('Gate_Leaf_'+('L' if sg > 0 else 'R'), sc=(1, 1.2, 1.75))
    G['LL'], G['LR'] = leaf(1), leaf(-1)
    m = M(); w, l = .56, 1.06                    # kerbed plot filled with gravel: 1.1 x 2.1, lies along Y
    for sx in (-1, 1):
        for a, b in ((-l, -.02), (.02, l)): m.box(*sorted((sx*w, sx*(w-.12))), a, b, -.2, .17+R.uniform(-.02, .02), 'Stone')
        m.box(-w+.13, w-.13, *sorted((sx*l, sx*(l-.12))), -.2, .18+R.uniform(-.02, .02), 'Stone')
    nx, ny = 5, 9; P = [(-w+.1+(2*w-.2)*i/nx, -l+.1+(2*l-.2)*j/ny) for j in range(ny+1) for i in range(nx+1)]; k = len(P); e = [i for i in range(k) if i % (nx+1) in (0, nx) or i//(nx+1) in (0, ny)]
    top = [(x, y, .08 if q in e else .1+R.uniform(-.02, .035)) for q, (x, y) in enumerate(P)]
    F_ = [[j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i] for j in range(ny) for i in range(nx)]; o = len(m.v); m.add(top, F_, 'Gravel')
    G['Mound'] = m.mesh('Grave_Plot', .014)
    m = M(); m.box(-.62, .62, -1.15, 1.15, -.2, .13, 'Stone'); m.box(-.47, .47, -1.0, 1.0, .1, .74, 'Stone')   # chest tomb
    for sy in (-1, 1): m.box(-.36, .36, *sorted((sy*.98, sy*1.03)), .2, .64, 'Stone')
    for sx in (-1, 1):
        for a in (-.92, .04): m.box(*sorted((sx*.45, sx*.5)), a, a+.88, .2, .64, 'Stone')
        for y in (-1.0, 1.0): m.box(*sorted((sx*.40, sx*.53)), y-.07, y+.07, .1, .74, 'Stone')
    r = lambda a, b, z: [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]
    m.rings([r(.54, 1.08, .73), r(.62, 1.16, .79), r(.62, 1.16, .86), r(.50, 1.04, .93)], 'Stone'); G['Chest'] = m.mesh('Tomb_Chest', .016, sc=(1.05, 1.05, 1.3))
    def tree(name, seed, H):
        R = random.Random(seed); m = M()
        def limb(p, d, L, r, dep):
            n = 5 if dep == 0 else 4 if dep < 3 else 3; pts = [p]; rad = [r*(1.5 if dep == 0 else 1)]; q = p; d = d.normalized()
            for i in range(n):
                d = (d+V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.5, .75)))*(.2 if dep == 0 else .36)).normalized(); q = q+d*(L/n); pts.append(q); rad.append(max(r*(1-.72*(i+1)/n), .006))
            rad[-1] = .004 if dep else rad[-1]; m.tube(pts, rad, 7 if dep == 0 else 5 if dep == 1 else 4 if dep == 2 else 3, 'Bark')
            if dep < 3:
                for i in range(2 if dep == 0 else 1, n+1):
                    for _ in range(2 if (dep == 0 and i > 2) or (dep == 1 and i == n) else 1):
                        a = R.uniform(0, 6.28); s = V((cos(a), sin(a), R.uniform(.15, .8))); limb(pts[i]-d*.02, s+d*.45, L*R.uniform(.42, .62), rad[i]*.72 if rad[i] > .02 else r*.3, dep+1)
        limb(V((0, 0, -.25)), V((R.uniform(-.15, .15), 0, 1)), H, .27, 0)
        for i in range(5): a = 2*pi*i/5+R.uniform(-.3, .3); u = V((cos(a), sin(a), 0)); m.tube([u*.1+V((0, 0, .45)), u*.38+V((0, 0, .12)), u*.85+V((0, 0, -.12))], [.13, .1, .03], 5, 'Bark')
        G[name] = m.mesh(name, sc=(1, 1, TALL))
    tree('DeadTree_A', 12, 3.6); tree('DeadTree_B', 31, 3.0)
    export('Fence_Panel', [obj(G['Fence'])]); export('Fence_Pillar', [obj(G['Pillar'])]); export('Gate', gate()); export('Grave_Plot', [obj(G['Mound'])]); export('Tomb_Chest', [obj(G['Chest'])])
    export('DeadTree_A', [obj(G['DeadTree_A'])]); export('DeadTree_B', [obj(G['DeadTree_B'])])
def gate(y=0, open_=0): return [obj(G['Gate'], loc=(0, y, 0)), obj(G['Arch'], loc=(0, y, 0)), obj(G['LL'], loc=(-1.57, y, 0), rz=open_), obj(G['LR'], loc=(1.57, y, 0), rz=-open_)]

# ---------------------------------------------------------------- church (pivot: ground, centre of footprint)
CH = (1.2, 1.2, 1.65)
def church():
    W, T, Y0, Y1, FL = 4., .4, -4., 8., .3; m = M(); BR = 'ChurchBrick'
    door = arch(1.6, FL, 2.3); wins = [-2.2, .4, 3.0, 5.6]; wy = lambda y: arch(.9, 1.7, 3.2, y)
    trim = lambda w, z0, zs, c=0, g=.13: arch(w+2*g, z0-g, zs, c)
    for sx in (-1, 1):                          # nave side walls
        a, b = sorted((sx*W, sx*(W-T))); m.prism([(Y0, 0), (Y1, 0), (Y1, 5), (Y0, 5)], a, b, 'X', BR, [wy(y) for y in wins])
        for y in wins:
            a, b = sorted((sx*(W-.12), sx*(W+.09))); m.prism(trim(.9, 1.7, 3.2, y), a, b, 'X', 'Stone', [arch(.9, 1.7, 3.2, y)])
            a, b = sorted((sx*(W-.18), sx*(W-.23))); m.prism(arch(.92, 1.69, 3.2, y), a, b, 'X', 'StainedGlass'); a, b = sorted((sx*(W-.05), sx*(W+.2))); m.box(a, b, y-.62, y+.62, 1.45, 1.58, 'Stone')
        for y in (-3.55, -.9, 1.7, 4.3, 7.55): # buttresses
            m.prism([(sx*(W-.05), 0), (sx*(W+.75), 0), (sx*(W+.75), 2.1), (sx*(W+.45), 2.5), (sx*(W+.45), 3.6), (sx*(W-.05), 4.2)], y-.27, y+.27, 'Y', BR)
    gable = [(-W, 0), (W, 0), (W, 5), (0, 8.6), (-W, 5)]; big = arch(1.9, 2.0, 4.1)
    sw, sh = .65/CH[0], 2.75/CH[2]              # secret doorway in the back wall, 1.3 x 2.25 m, filled by Church_SecretDoor
    m.prism(gable[:1]+[(-sw, 0), (-sw, sh), (sw, sh), (sw, 0)]+gable[1:], Y1-T, Y1, 'Y', BR, [big]); m.prism(trim(1.9, 2, 4.1), Y1-.12, Y1+.09, 'Y', 'Stone', [big]); m.prism(arch(1.92, 1.99, 4.1), Y1-.23, Y1-.18, 'Y', 'StainedGlass')
    m.box(-.05, .05, Y1-.28, Y1-.13, 1.99, 5.7, 'Stone')
    cut = [door[0]]+door[:1:-1]+[door[1]]       # doorway from floor level, traversed left->right over the arch
    def doorwall(hw, top): return [(-hw, 0), (-.8, 0)]+cut[1:-1]+[(.8, 0), (hw, 0)]+top
    m.prism(doorwall(W, [(W, 5), (0, 8.6), (-W, 5)]), Y0, Y0+T, 'Y', BR)
    # tower
    t, F, H = 2.2, -8.4, 9.2; bel = lambda c=0: arch(1.1, 6.7, 7.6, c); cy = (F+Y0)/2; sl = arch(.45, 3.6, 4.5, cy)
    m.prism(doorwall(t, [(t, H), (-t, H)]), F, F+T, 'Y', BR, [bel()]); m.prism(doorwall(t, [(t, H), (-t, H)]), Y0-T, Y0, 'Y', BR, [bel()])
    for sx in (-1, 1):
        a, b = sorted((sx*t, sx*(t-T))); m.prism([(F+T, 0), (Y0-T, 0), (Y0-T, H), (F+T, H)], a, b, 'X', BR, [bel(cy), sl])
        a, b = sorted((sx*(t-.1), sx*(t+.08))); m.prism(trim(1.1, 6.7, 7.6, cy), a, b, 'X', 'Stone', [bel(cy)]); m.prism(trim(.45, 3.6, 4.5, cy, .1), a, b, 'X', 'Stone', [sl])
        a, b = sorted((sx*(t-.18), sx*(t-.22))); m.prism(arch(.46, 3.59, 4.5, cy), a, b, 'X', 'StainedGlass')
        for y0, y1 in ((F-.2, F+.35),):        # clasping corner buttresses
            m.box(*sorted((sx*(t-.35), sx*(t+.2))), y0, y1, 0, 5.4, BR); m.lathe([(.275*2**.5, 5.38), (.001, 5.95)], 4, 'Stone', (sx*(t-.075), F+.075), pi/4)
    m.prism(trim(1.1, 6.7, 7.6), F-.08, F+.1, 'Y', 'Stone', [bel()])
    D = [(-1.0, FL), (-.8, FL)]+cut[1:-1]+[(.8, FL), (1.0, FL)]+[(x*1.25, 2.3+(z-2.3)*1.16) for x, z in door[2:]]
    m.prism(D, F-.1, F+.12, 'Y', 'Stone')
    k = 12; ring = lambda r: [(r*cos(2*pi*i/k), 5.1+r*sin(2*pi*i/k)) for i in range(k)]   # rose window (applied to wall)
    m.prism(ring(.72), F-.12, F+.05, 'Y', 'Stone', [ring(.55)]); m.prism(ring(.56), F-.05, F+.05, 'Y', 'StainedGlass')
    for i in range(3): m.xf = Matrix.Translation((0, 0, 5.1))@Matrix.Rotation(pi*i/3, 4, 'Y')@Matrix.Translation((0, 0, -5.1)); m.box(-.56, .56, F-.09, F-.02, 5.075, 5.125, 'Stone')
    m.xf = Matrix()
    m.box(-t+T, t-T, F+T, Y0-T, 6.2, 6.4, 'Wood')
    for z in (6.1, H-.12): 
        o = .1 if z < 7 else .16; m.prism([(-t-o, F-o), (t+o, F-o), (t+o, Y0+o), (-t-o, Y0+o)], z, z+.2, 'Z', 'Stone', [[(-t+.1, F+.1), (t-.1, F+.1), (t-.1, Y0-.1), (-t+.1, Y0-.1)]])
    s = lambda h, z, dx=0, dy=0: [(dx+sx*h, cy+dy+sy*h, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.rings([s(2.48, H+.06), s(2.5, H+.14), s(1.72, H+.95), s(.95, H+2.5, .05), s(.04, H+4.0, .16, .05)], 'RoofSlate')
    m.box(.13, .19, cy+.02, cy+.08, H+3.8, H+4.85, 'Iron'); m.box(-.08, .4, cy+.025, cy+.075, H+4.42, H+4.49, 'Iron')
    m.lathe([(.46, 6.85), (.42, 6.95), (.3, 7.2), (.26, 7.5), (.12, 7.62)], 10, 'Iron', (0, cy)); m.box(-t+T-.05, t-T+.05, cy-.09, cy+.09, 7.6, 7.78, 'Wood', True)
    # nave roof
    e, sl_ = W+.55, .9; u = lambda x: 8.6-sl_*x
    m.prism([(-e, u(e)), (0, 8.6), (e, u(e)), (e, u(e)+.26), (0, 8.95), (-e, u(e)+.26)], Y0-.1, Y1+.35, 'Y', 'RoofSlate'); m.box(-.1, .1, Y0-.02, Y1+.38, 8.84, 9.0, 'Stone')
    for y in (Y0+1.8, 2, Y1-1.8):               # open trusses
        m.box(-W+.2, W-.2, y-.1, y+.1, 5.0, 5.22, 'Wood', True); m.box(-.09, .09, y-.08, y+.08, 5.2, 8.55, 'Wood')
        for sx in (-1, 1): m.prism([(sx*(W-.35), 5.2), (sx*(W-.62), 5.2), (0, 8.3), (0, 8.58)], y-.08, y+.08, 'Y', 'Wood')
    # floors, plinth, steps
    m.box(-W+T, W-T, Y0+T, Y1-T, 0, FL, 'FloorSlabs'); m.box(-.8, .8, Y0-T, Y0+T, 0, FL, 'FloorSlabs'); m.box(-t+T, t-T, F+T, Y0-T, 0, FL, 'FloorSlabs'); m.box(-.8, .8, F, F+T, 0, FL, 'FloorSlabs')
    for sx in (-1, 1): m.box(*sorted((sx*(W-.02), sx*(W+.12))), Y0, Y1+.12, -.3, .4, 'Stone')
    m.box(-sw, sw, Y1-T, Y1, 0, FL, 'FloorSlabs')
    for sx in (-1, 1): m.box(*sorted((sx*sw, sx*W)), Y1-.02, Y1+.12, -.3, .4, 'Stone')
    m.box(-W, W, Y1-.02, Y1, -.3, .02, 'Stone'); m.box(-1.5, 1.5, F-.55, F, -.3, FL, 'Stone'); m.box(-1.8, 1.8, F-.95, F-.5, -.3, .15, 'Stone')
    body = m.mesh('Church_Body', sc=CH)
    d = M(); w = 1.56; p = [(x*.975+.8, z) for x, z in arch(1.6, FL+.02, 2.28)]; d.prism(p, -.05, .05, 'Y', 'Wood')   # door: pivot on hinge
    p0 = .02
    for z in (.75, 1.55, 2.3): d.box(p0, 1.35, -.07, .07, z, z+.09, 'Iron'); d.lathe([(.035, z-.05), (.035, z+.14)], 6, 'Iron', (.02, 0))
    for y in (-.09, .09): d.tube([(1.32+.09*cos(a), y, 1.32+.09*sin(a)) for a in [2*pi*i/8 for i in range(9)]], [.014]*9, 4, 'Iron'); d.box(1.26, 1.38, min(y, 0), max(y, 0), 1.38, 1.46, 'Iron')
    q = M(); q.box(-sw+.008, sw-.008, Y1-T+.004, Y1-.12, FL+.004, sh-.006, BR); G['Secret'] = q.mesh('Church_SecretDoor', sc=CH)   # same origin as the church, so its bricks line up
    G['Church'] = body; G['Door'] = d.mesh('Church_Door', sc=CH); G['doorloc'] = (-.8*CH[0], (F+.2)*CH[1], 0); export('Church', churchobjs())
def churchobjs(y=0, a=0): l = G['doorloc']; return [obj(G['Church'], loc=(0, y, 0)), obj(G['Door'], loc=(l[0], l[1]+y, 0), rz=a), obj(G['Secret'], loc=(0, y, 0))]

# ---------------------------------------------------------------- assembled graveyard
def graveyard():
    R = random.Random(7); O = []; cy = 7.4; paths = {}
    def path(x, y, k, q=0): paths[(x, y)] = 1; O.append(obj(G['P_'+k], f'Path_{len(paths):02}', (x, y, 0), q*pi/2))
    for y in range(-17, -4, 2):
        if y != -9: path(0, y, 'Straight')
    path(0, -9, 'Crossing')
    for s in (-1, 1):
        for x in (2, 4, 6, 10, 12): path(s*x, -9, 'Straight', 1)
        path(s*8, -9, 'TJunction', 1)           # base T is closed to W; q=1 closes S
        for y in range(-7, 8, 2): path(s*8, y, 'Straight')
        path(s*8, 9, 'End', 0)
        path(s*14, -9, 'Corner', 0 if s < 0 else 3); path(s*14, -11, 'Straight'); path(s*14, -13, 'End', 2)
    B_ = 18; P = [-18, -14, -10, -6, -2, 2, 6, 10, 14, 18]
    for i, a in enumerate(P):
        if a < 18:
            for nm, l, r in ((f'N{i}', (a, B_, 0), 0), (f'E{i}', (B_, a, 0), pi/2), (f'W{i}', (-B_, a, 0), pi/2)): O.append(obj(G['Fence'], 'Fence_'+nm, l, r))
            if a != -2: O.append(obj(G['Fence'], f'Fence_S{i}', (a, -B_, 0)))
        for nm, l in ((f'N{i}', (a, B_, 0)), (f'S{i}', (a, -B_, 0)))+(((f'E{i}', (B_, a, 0)), (f'W{i}', (-B_, a, 0))) if abs(a) < 18 else ()):
            if not (nm[0] == 'S' and abs(a) == 2): O.append(obj(G['Pillar'], 'Pillar_'+nm, l))
    O += gate(-B_, radians(62)); O += churchobjs(cy, radians(35))
    kinds = ['Rounded']*4+['Square']*3+['Cross']*4+['Leaning']*3+['Broken']*2+['Obelisk']; graves = []
    spots = [(s*x, y) for s in (-1, 1) for x in (3.1, 5.4, 7.7, 10, 12.1) for y in (-11.2, -14.6)]+[(s*x, y) for s in (-1, 1) for x in (10.8, 13.3, 15.8) for y in (-4.6, -.8, 3, 6.8, 10.6, 14.4)]
    for x, y in spots:
        if R.random() < .12 or (abs(x) > 15 and y > 14) : continue
        k = R.choice(kinds); x += R.uniform(-.12, .12); y += R.uniform(-.15, .15); graves.append((x, y)); n = len(graves)
        O.append(obj(G[k], f'Tomb_{n:02}_{k}', (x, y, 0), rot=(radians(R.uniform(-3, 3)), radians(R.uniform(-3, 3)), radians(R.uniform(-7, 7)))))
        if k not in ('Broken', 'Obelisk'): O.append(obj(G['Chest' if R.random() < .25 else 'Mound'], f'Plot_{n:02}', (x, y-1.45, 0), R.uniform(-.04, .04)+pi*R.randrange(2)))
    trees = [(16.1, -15.9, 'A'), (-16, -16, 'B'), (-3.6, -5.2, 'B'), (6.2, 15.9, 'A'), (-16.2, 15.8, 'A'), (16, 16, 'B'), (-6.3, 14.6, 'B')]
    for i, (x, y, k) in enumerate(trees): O.append(obj(G['DeadTree_'+k], f'DeadTree_{i+1}', (x, y, 0), R.uniform(0, 6.28)))
    def clear(x, y):                            # distance to anything needing level ground
        d = min(max(abs(x-a), abs(y-b))-1 for a, b in paths); d = min(d, max(abs(x)-6, abs(y-cy+.5)-11), abs(max(abs(x), abs(y))-18)-.3)
        return min([d]+[max(abs(x-a)-.6, abs(y-b+.8)-1.6)+.25 for a, b in graves])
    h = lambda x, y: 1.6*bumps(x, y, 5)*smooth(.1, 2.2, clear(x, y)); O.append(obj(grid('Graveyard_Ground', 40, 64, h)))
    m = M(); c = 0                              # grass tufts, both sides modelled so they show without a two-sided shader
    while c < 420:
        x, y = R.uniform(-17.5, 17.5), R.uniform(-17.5, 17.5)
        if clear(x, y) < .12: continue
        c += 1; z = h(x, y)-.03
        for _ in range(4):
            a = R.uniform(0, 6.28); u = V((cos(a), sin(a), 0)); w = V((-u.y, u.x, 0))*.028; p = V((x, y, z))+V((R.uniform(-.09, .09), R.uniform(-.09, .09), 0)); q = p+u*R.uniform(.04, .14)+V((0, 0, R.uniform(.16, .36)))
            m.add([p-w, p+w, q], [[0, 1, 2]], 'Grass'); m.add([p-w, p+w, q], [[2, 1, 0]], 'Grass')
    O.append(obj(m.mesh('Graveyard_Grass', recalc=False))); export('Graveyard', O)

# ---------------------------------------------------------------- horror expansion: crow, conifers, cars, lamp, parking lot
def crow():                                     # beak faces -Y; feet at z 0
    e = lambda y, z, a, b, n=8: [(a*cos(2*pi*i/n), y, z+b*sin(2*pi*i/n)) for i in range(n)]
    m = M(); m.rings([e(.17, .185, .012, .012), e(.12, .185, .05, .045), e(.03, .175, .075, .07), e(-.06, .19, .07, .068), e(-.115, .235, .045, .05), e(-.15, .27, .043, .042), e(-.19, .278, .032, .03), e(-.205, .276, .014, .014)], 'Feather')
    m.rings([[(-.014, -.195, .262), (.014, -.195, .262), (.014, -.195, .288), (-.014, -.195, .288)], [(-.008, -.245, .262), (.008, -.245, .262), (.008, -.245, .277), (-.008, -.245, .277)], [(-.001, -.275, .254), (.001, -.275, .254), (.001, -.275, .257), (-.001, -.275, .257)]], 'Iron')
    m.prism([(-.03, .1), (.03, .1), (.05, .30), (.025, .315), (0, .325), (-.025, .315), (-.05, .30)], .172, .186, 'Z', 'Feather')
    for sx in (-1, 1):
        m.tube([(sx*.03, .0, .13), (sx*.032, -.005, .06), (sx*.032, .01, .006)], [.011, .006, .005], 4, 'Iron')
        for a in (-.5, 0, .5): m.tube([(sx*.032, .01, .006), (sx*.032+.045*sin(a), .01-.045*cos(a), .004)], [.005, .002], 3, 'Iron')
        m.lathe([(.001, -.006), (.007, 0), (.001, .006)], 5, 'LampGlass', (0, 0)); k = len(m.v)-15
        for q in range(k, len(m.v)): m.v[q] = V((sx*.039, -.168, .283))+m.v[q]
    body = m.mesh('Crow_Body')
    m = M()
    for sx in (-1, 1): m.rings([[(sx*x, y, z) for x, y, z in r] for r in ([(.05, -.09, .22), (.085, -.07, .19), (.06, -.07, .15)], [(.055, .05, .235), (.095, .05, .185), (.075, .05, .135)], [(.02, .22, .197), (.045, .22, .185), (.03, .22, .172)])], 'Feather')
    fold = m.mesh('Crow_WingsFolded')
    def wing(sx):
        m = M(); P = [(0, -.055), (.16, -.085), (.33, -.05), (.44, .02), (.40, .035), (.40, .075), (.34, .06), (.33, .11), (.26, .085), (.24, .13), (.17, .10), (.14, .135), (.07, .11), (0, .10)]
        m.prism([(sx*x, y) for x, y in P], -.004, .005, 'Z', 'Feather'); return m.mesh('Crow_Wing_'+('L' if sx > 0 else 'R'))
    export('Crow', [obj(body), obj(fold), obj(wing(1), loc=(.045, -.03, .22)), obj(wing(-1), loc=(-.045, -.03, .22))])
def pine(name, seed, H, bare=0):                # bare: height of trunk below the lowest branches
    R = random.Random(seed); m = M(); m.lathe([(.26, -.3), (.2, .5), (.12, H*.5), (.02, H*.93)], 6, 'Bark'); n = 14; T = 9; z = bare+.6 if bare else H*.10
    for t in range(T):
        f = t/T; r = (1-f)**.85*H*.235+.22; h = H*.27*(1-f*.45); a0 = R.uniform(0, 6.28); ox, oy = R.uniform(-.08, .08), R.uniform(-.08, .08); lo = []; mid = []
        for i in range(n):
            a = a0+2*pi*i/n; k = r*(R.uniform(.92, 1.15) if i % 2 else R.uniform(.55, .7)); lo.append((ox+k*cos(a), oy+k*sin(a), z-(.28 if i % 2 else 0)*r*.5+R.uniform(-.08, .08))); mid.append((ox+k*.42*cos(a), oy+k*.42*sin(a), z+h*.5))
        m.rings([[(ox+.1*cos(a0+2*pi*i/n), oy+.1*sin(a0+2*pi*i/n), z+.18*r) for i in range(n)], lo, mid, [(ox+.02*cos(a0+2*pi*i/n), oy+.02*sin(a0+2*pi*i/n), z+h) for i in range(n)]], 'Needles'); z += (H-z)*.2 if t < T-2 else (H*.97-z)*.35
    for i in range(int(bare*2.5)): a = R.uniform(0, 6.28); y = R.uniform(2.2, bare); l = R.uniform(.25, .6); m.tube([(.1*cos(a), .1*sin(a), y), (l*cos(a), l*sin(a), y+R.uniform(-.05, .2))], [.035, .006], 4, 'Bark')     # snapped-off twigs
    export(name, [obj(m.mesh(name, sc=(1, 1, TALL)))])
def wheel(m, x, y, r, flat=0):
    s = 1 if x > 0 else -1; n = 12; w = .2; ring = lambda k, xx: [(xx, y+k*cos(2*pi*i/n), max(r+k*sin(2*pi*i/n)-flat, .0)) for i in range(n)]
    m.rings([ring(r*.9, x-s*w/2), ring(r, x-s*w*.35), ring(r, x+s*w*.35), ring(r*.9, x+s*w/2)], 'Rubber'); m.rings([ring(r*.6, x+s*w*.4), ring(r*.56, x+s*(w/2+.012)), ring(r*.2, x+s*(w/2+.03))], 'Iron')
def car(name, paint, prof, ax, W, cab=None, r=.33, flats=(0, 0, 0, 0), extra=None, bev=.03, clean=False):
    m = M(); h = W/2; arch_ = lambda c: [(c+(r+.07)*cos(a), r+(r+.07)*sin(a)) for a in [pi*(1-i/8) for i in range(9)]]
    fb, rb = prof[0], prof[-1]; body = [fb]+[(c, max(z, .27)) for a in ax for c, z in arch_(a)]+[rb]+prof[1:-1][::-1]
    m.prism(body, -h, h, 'X', paint); b = m.mesh(name, bev); m = M()
    m.box(-h+.24, h-.24, fb[0]+.25, rb[0]-.25, .22, .72, 'Rubber')
    if cab:
        zb, zt, b0, b1, t0, t1 = cab; q = h-.05; k = h-.2; B_ = [(-q, b0, zb), (q, b0, zb), (q, b1, zb), (-q, b1, zb)]; T_ = [(-k, t0, zt), (k, t0, zt), (k, t1, zt), (-k, t1, zt)]
        m.rings([B_, T_], 'CarGlass')
        for p, u in zip(B_, T_): m.tube([V(p)+V((0, 0, -.05)), u], [.05, .045], 4, paint)
        ym = (b0+b1)/2; tm = (t0+t1)/2
        for s in (-1, 1): m.tube([(s*q, ym, zb-.05), (s*k, tm, zt)], [.045, .04], 4, paint)
        m.rings([[(-k-.05, t0-.05, zt-.02), (k+.05, t0-.05, zt-.02), (k+.05, t1+.05, zt-.02), (-k-.05, t1+.05, zt-.02)], [(-k-.03, t0-.02, zt+.04), (k+.03, t0-.02, zt+.04), (k+.03, t1+.02, zt+.04), (-k-.03, t1+.02, zt+.04)], [(-k+.1, t0+.15, zt+.075), (k-.1, t0+.15, zt+.075), (k-.1, t1-.15, zt+.075), (-k+.1, t1-.15, zt+.075)]], paint)
        for s in (-1, 1):
            for y in (b0+.12, ym, b1-.05): m.box(*sorted((s*(h-.01), s*(h+.004))), y-.008, y+.008, .36, zb-.04, 'Rubber')
            for y in (ym-.16, b1-.22): m.box(*sorted((s*(h-.01), s*(h+.03))), y-.07, y+.07, zb-.16, zb-.13, 'Iron')
            m.box(*sorted((s*(h-.02), s*(h+.15))), b0+.18, b0+.26, zb+.02, zb+.15, paint)
    y0, y1 = fb[0], rb[0]; m.box(-h+.02, h-.02, y0-.09, y0+.04, .34, .47, 'Iron'); m.box(-h+.02, h-.02, y1-.04, y1+.09, .38, .51, 'Iron')
    m.box(-h*.5, h*.5, y0-.03, y0+.05, .52, .68, 'Rubber'); m.box(-.24, .24, y1-.02, y1+.03, .56, .67, 'LinePaint')
    for s in (-1, 1): m.box(*sorted((s*h*.58, s*h*.92)), y0-.035, y0+.05, .52, .68, 'CarGlass'); m.box(*sorted((s*h*.62, s*h*.94)), y1-.05, y1+.03, .6, .74, 'CarPaintRed')
    for i, (x, y) in enumerate([(s*(h-.09), a) for a in ax for s in (-1, 1)]):
        if flats[i] is not None: wheel(m, x, y, r, flats[i])
        else: m.box(x-.12, x+.12, y-.15, y+.15, 0, .27, 'StoneBrick')
    if extra: extra(m, h)
    d = m.mesh('d'); bm = bmesh.new(); bm.from_mesh(b); nf = len(bm.faces); bm.from_mesh(d); bm.faces.ensure_lookup_table(); ms = [x.name for x in b.materials]; dn = [x.name for x in d.materials]
    for x in dn:
        if x not in ms: ms.append(x); b.materials.append(MATS[x])
    for f in bm.faces[nf:]: f.material_index = ms.index(dn[f.material_index])
    bm.to_mesh(b); bm.free()
    if clean:
        for i, x in enumerate(ms): b.materials[i] = MATS[{'Iron': 'Chrome', 'CarGlass': 'CarGlassClean', 'CarPaintRed': 'CarPaintCleanRed'}.get(x, x)]
    export(name, [obj(b)])
def cars():
    sed = [(-2.2, .3), (-2.24, .72), (-2.1, .84), (-.85, .96), (1.35, .97), (2.15, .92), (2.24, .75), (2.2, .32)]; cab = (.93, 1.4, -.95, 1.5, -.3, .95)
    car('Car_Sedan', 'CarPaintBlue', sed, (-1.38, 1.36), 1.76, cab, flats=(0, .05, 0, 0))
    def hood(m, h):                             # popped bonnet, exposed engine
        m.xf = Matrix.Translation((0, -.9, .97))@Matrix.Rotation(radians(-52), 4, 'X'); m.box(-h+.1, h-.1, -1.2, 0, -.02, .025, 'CarPaintRed'); m.xf = Matrix()
        m.box(-h+.2, h-.2, -1.98, -1.0, .8, .925, 'Rubber'); m.box(-.3, .3, -1.75, -1.15, .85, 1.03, 'Iron'); m.tube([(.4, -1.8, .95), (.1, -1.6, 1.08), (-.4, -1.3, .97)], [.03]*3, 5, 'Rubber')
    car('Car_Sedan_Wreck', 'CarPaintRed', sed, (-1.38, 1.36), 1.76, cab, flats=(.06, None, .06, .02), extra=hood)
    car('Car_Hatchback', 'CarPaintCream', [(-1.85, .3), (-1.88, .72), (-1.75, .86), (-.85, .98), (1.6, 1.0), (1.8, .95), (1.86, .7), (1.82, .32)], (-1.15, 1.15), 1.66, (.95, 1.45, -.98, 1.72, -.35, 1.35), flats=(0, 0, .06, 0))
    def bed(m, h):
        for s in (-1, 1): m.box(*sorted((s*h, s*(h-.08))), .55, 2.42, .8, 1.06, 'CarPaintGreen')
        m.box(-h, h, 2.36, 2.44, .8, 1.06, 'CarPaintGreen'); m.box(-h+.1, h-.1, .5, .56, .85, 1.35, 'CarPaintGreen'); m.box(-h+.08, h-.08, .55, 2.36, .8, .83, 'Iron'); wheel(m, .3, 1.5, .3)
        for q in range(len(m.v)-1, len(m.v)-84-1, -1): v = m.v[q]; m.v[q] = V((v.z-.1, v.y, .83+.2+(v.x-.3)))
    car('Car_Pickup', 'CarPaintGreen', [(-2.35, .34), (-2.4, .85), (-2.25, .98), (-1.0, 1.05), (.5, 1.05), (.52, .82), (2.4, .82), (2.42, .38)], (-1.55, 1.5), 1.84, (1.02, 1.62, -1.05, .5, -.55, .38), r=.37, flats=(0, .06, 0, 0), extra=bed)
    def van(m, h):
        d = V((0, .55, .75)).normalized(); m.add([(-h+.12, -1.98, 1.13), (h-.12, -1.98, 1.13), (h-.2, -1.52, 1.76), (-h+.2, -1.52, 1.76), (-h+.12, -1.9, 1.13), (h-.12, -1.9, 1.13), (h-.2, -1.44, 1.76), (-h+.2, -1.44, 1.76)], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], 'CarGlass')
        for s in (-1, 1):
            m.prism([(-1.55, 1.15), (-.75, 1.15), (-.75, 1.7), (-1.25, 1.7)], *sorted((s*(h-.01), s*(h+.012))), 'X', 'CarGlass'); m.box(*sorted((s*(h-.01), s*(h+.006))), -.68, -.66, .4, 1.9, 'Rubber'); m.box(*sorted((s*(h-.01), s*(h+.006))), .55, .57, .4, 1.9, 'Rubber'); m.box(*sorted((s*(h-.02), s*(h+.03))), -.68, 2.1, 1.02, 1.06, 'Iron')
            m.box(*sorted((s*.08, s*.78)), 2.3, 2.42, 1.3, 1.75, 'CarGlass'); m.box(*sorted((s*h, s*(h+.2))), -1.62, -1.5, 1.15, 1.4, 'Rubber')
        m.box(-.008, .008, 2.38, 2.412, .5, 2.0, 'Rubber')
    car('Car_Van', 'CarPaintCream', [(-2.3, .32), (-2.34, .8), (-2.2, 1.02), (-1.98, 1.1), (-1.42, 1.88), (-1.2, 2.0), (2.2, 2.02), (2.38, 1.9), (2.4, .36)], (-1.5, 1.45), 1.9, r=.35, flats=(.06, 0, 0, .06), extra=van)
def clean_cars():                                # well-kept versions: no rust, cracks or flat tyres
    sed = [(-2.2, .3), (-2.24, .72), (-2.1, .84), (-.85, .96), (1.35, .97), (2.15, .92), (2.24, .75), (2.2, .32)]
    car('Car_Sedan_Clean', 'CarPaintCleanBlue', sed, (-1.38, 1.36), 1.76, (.93, 1.4, -.95, 1.5, -.3, .95), clean=True)
    car('Car_Hatchback_Clean', 'CarPaintCleanSilver', [(-1.85, .3), (-1.88, .72), (-1.75, .86), (-.85, .98), (1.6, 1.0), (1.8, .95), (1.86, .7), (1.82, .32)], (-1.15, 1.15), 1.66, (.95, 1.45, -.98, 1.72, -.35, 1.35), clean=True)
    car('Car_Estate_Clean', 'CarPaintCleanRed', [(-2.25, .32), (-2.3, .76), (-2.15, .9), (-.95, 1.03), (2.1, 1.05), (2.26, 1.0), (2.3, .75), (2.26, .34)], (-1.42, 1.4), 1.8, (1.0, 1.55, -1.05, 2.15, -.45, 1.95), r=.35, clean=True)
    def rails(m, h):
        for s in (-1, 1): m.box(*sorted((s*(h-.24), s*(h-.28))), -.2, 2.1, 1.74, 1.78, 'Iron')
    car('Car_Hearse', 'CarPaintCleanBlack', [(-2.65, .33), (-2.7, .8), (-2.52, .93), (-1.2, 1.05), (2.55, 1.07), (2.7, 1.0), (2.74, .75), (2.7, .35)], (-1.75, 1.6), 1.86, (1.02, 1.66, -1.3, 2.6, -.65, 2.42), r=.36, extra=rails, clean=True)
def lamp():
    m = M(); m.lathe([(.2, -.2), (.2, .12), (.12, .2), (.1, .9), (.065, 1.0), (.05, 5.2)], 8, 'Iron'); m.tube([(0, 0, 5.1), (0, -.25, 5.5), (0, -.8, 5.68), (0, -1.35, 5.62)], [.045, .04, .035, .035], 6, 'Iron')
    q = lambda a, b, z: [(-a, -1.4-b, z), (a, -1.4-b, z), (a, -1.4+b, z), (-a, -1.4+b, z)]; m.rings([q(.17, .3, 5.52), q(.15, .28, 5.62), q(.06, .15, 5.7)], 'Iron'); m.rings([q(.1, .2, 5.46), q(.14, .26, 5.525)], 'LampGlass'); export('Street_Lamp', [obj(m.mesh('Street_Lamp'))])
def lot():                                      # 48 x 28 m, near edge (gate side) is +Y in Blender = -Z in Unity
    m = M(); m.box(-24, 24, -14, 14, -.25, .02, 'Asphalt'); m.box(-3.6, 3.6, -40, -14, -.25, .02, 'Asphalt'); L = lambda *a: m.box(*a, .015, .028, 'LinePaint')
    for i in range(17):
        x = -22.4+2.8*i
        if abs(x) > 2.7: L(x-.05, x+.05, 8.9, 13.7)
        L(x-.05, x+.05, -7.8, 2.6)
        if i < 16:
            for y in (-2.45, -2.75): m.box(x+.5, x+2.3, y-.07, y+.07, 0, .14, 'Stone')
            if abs(x+1.4) > 4: m.box(x+.5, x+2.3, 13.35, 13.5, 0, .14, 'Stone')
    L(-22.4, 22.4, -2.65, -2.55)
    for y in range(-39, -14, 4): L(-.06, .06, y, y+2)
    for a, b in ((-24, -2.2), (2.2, 24)): m.box(a, b, 14, 14.22, -.25, .15, 'Stone')
    for a, b in ((-24, -3.6), (3.6, 24)): m.box(a, b, -14.22, -14, -.25, .15, 'Stone')
    for s in (-1, 1): m.box(*sorted((s*24, s*24.22)), -14.22, 14.22, -.25, .15, 'Stone')
    export('Parking_Lot', [obj(m.mesh('Parking_Lot'))])

# ---------------------------------------------------------------- buildings
def arcdoor(w, z0, zs, rise, n=6): return [(-w, z0), (-w, zs)]+[(-w*cos(pi*i/n), zs+rise*sin(pi*i/n)) for i in range(1, n)]+[(w, zs), (w, z0)]
def run(a, b, h, doors=()):                     # wall outline from a to b, h high; doors: (centre, width, height)
    p = [(a, 0)]
    for c, w, z in sorted(doors): p += [(c-w/2, 0), (c-w/2, z), (c+w/2, z), (c+w/2, 0)]
    return p+[(b, 0), (b, h), (a, h)]
def rect(c, w, z0, z1): return [(c-w/2, z0), (c+w/2, z0), (c+w/2, z1), (c-w/2, z1)]
# ---- furniture that opens. The body is a hollow shell; every drawer and door is its own object whose front faces -Y in its own space.
# Unity reads how it moves from the name: Drawer_ and Tray_ slide out, DoorL_ and DoorR_ swing on the left or right edge as you face them, Hatch_ swings on its left edge before its Tray_ comes out.
PARTS = []
def part(m, name, xf, x, y, z): PARTS.append(obj(m.mesh(name), loc=xf@V((x, y, z)), rz=xf.to_euler().z))
def take(): o = PARTS[:]; PARTS.clear(); return o
def face(x, y, a): return Matrix.Translation((x, y, 0))@Matrix.Rotation(a, 4, 'Z')      # a: 0 faces -Y, pi/2 faces +X, pi faces +Y, -pi/2 faces -X
def shell(m, xf, x0, x1, y0, y1, z0, z1, mat, xs=(), zs=(), t=.022, top=True):       # open at the front; xs: upright dividers, zs: shelves
    o = m.xf; m.xf = xf; B = lambda *a: m.box(*a, mat, True)
    B(x0, x1, y1-t, y1, z0, z1); B(x0, x1, y0, y1, z0, z0+t)
    if top: B(x0, x1, y0, y1, z1-t, z1)
    for x in (x0, x1-t)+tuple(x-t/2 for x in xs): m.box(x, x+t, y0, y1, z0, z1, mat)
    for z in zs: B(x0+t, x1-t, y0+.01, y1, z-t/2, z+t/2)
    m.xf = o
def grip(m, x, y, z, w, mat, up=False):
    b = (lambda a, c: m.box(x-.009, x+.009, y-.045, y-.03, z+a, z+c, mat)) if up else (lambda a, c: m.box(x+a, x+c, y-.045, y-.03, z-.009, z+.009, mat)); b(-w, w)
    for k in (-w, w-.014): m.box(*((x-.007, x+.007, y-.035, y, z+k, z+k+.014) if up else (x+k, x+k+.014, y-.035, y, z-.007, z+.007)), mat)
def drawer(xf, name, x0, x1, z0, z1, y, depth, mat='Wood', knob='Iron', inner='Wood', fill=None):
    m = M(); w = (x1-x0)/2-.004; h = z1-z0-.008; m.box(-w, w, -.022, 0, 0, h, mat, mat == 'Wood'); m.box(-w+.03, w-.03, -.028, -.02, .025, h-.025, mat, mat == 'Wood'); grip(m, 0, -.026, h/2, min(.07, w*.5), knob)
    a = w-.02; d = depth; m.box(-a, -a+.012, 0, d, .012, h*.74, inner); m.box(a-.012, a, 0, d, .012, h*.74, inner); m.box(-a, a, d-.012, d, .012, h*.74, inner); m.box(-a, a, 0, d, .012, .024, inner)
    if fill: fill(m, a-.015, d-.02, h)
    part(m, 'Drawer_'+name, xf, (x0+x1)/2, y, z0+.004)
def cdoor(xf, name, x0, x1, z0, z1, y, left, mat='Wood', knob='Iron', deco=None):    # left: hinged on the left as you face it
    m = M(); w = x1-x0-.008; h = z1-z0-.008; s_ = 1 if left else -1; q = lambda a, b: sorted((s_*a, s_*b)); m.box(*q(0, w), -.024, 0, 0, h, mat)
    if deco: deco(m, q, w, h)
    else:
        for a in ((0, w, 0, .07), (0, w, h-.07, h), (0, .06, .07, h-.07), (w-.06, w, .07, h-.07)): m.box(*q(a[0], a[1]), -.036, -.022, a[2], a[3], mat, a[1]-a[0] > .1)
    for z in (h*.14, h*.84): m.box(*q(-.002, .05), -.042, -.034, z, z+.03, knob)
    grip(m, s_*(w-.03), -.034, h*.55, .05, knob, True); part(m, ('DoorL_' if left else 'DoorR_')+name, xf, x0+.004 if left else x1-.004, y, z0+.004)
def files(m, w, d, h):                          # hanging folders
    R = random.Random(int(w*1000+d*100+h*10)); y = .03
    while y < d-.05: m.box(-w+.02, w-.02, y, y+.006, .03, h*.74+R.uniform(-.01, .05), R.choice(('Paper', 'Paper', 'Leather'))); y += R.uniform(.012, .05)
def loose(m, w, d, h):                          # a few papers lying in the bottom
    R = random.Random(int(w*999+d*777+h*555)); o = m.xf
    for i in range(3): m.xf = o@Matrix.Translation((R.uniform(-w*.3, w*.3), d*R.uniform(.35, .6), .025+.002*i))@Matrix.Rotation(R.uniform(-.7, .7), 4, 'Z'); m.box(-.07, .07, -.1, .1, 0, .002, 'Paper')
    m.xf = o
BOOKS = ('Leather', 'Leather', 'BookRed', 'BookBlue', 'BookGreen', 'PetalDead')
def book(m, w, h, d, k, R, flat=False):         # closed book standing on z 0 with its spine at y 0 facing -Y, w thick, h tall, d deep. flat: turn the lines of the page edges for a book lying down
    t = min(.0035, w*.12); bow = min(.009, w*.22); arc = lambda o, n=5: [(w/2-(w/2+o)*cos(pi*i/n), .007-(bow+.007+o)*sin(pi*i/n)**.8) for i in range(n+1)]
    for x in (0, w-t): m.box(x, x+t, .006, d, 0, h, k)                                                      # boards, standing proud of the pages
    m.prism(arc(0)+[(w-t, .010), (t, .010)], 0, h, 'Z', k); m.box(t, w-t, .008, d-.005, .004, h-.005, 'PageEdge', flat)
    if w > .022:                                # raised bands and a label on the thicker ones
        for z in R.choice(((.14, .32, .62, .82), (.18, .80), (.12, .30, .48, .66, .84))): m.prism(arc(.0018)+[(w-t, .009), (t, .009)], h*z, h*z+.005, 'Z', k)
        if R.random() < .75: z = h*R.choice((.67, .5)); m.prism(arc(.0010)[1:-1], z, z+h*.11, 'Z', R.choice(('Paper', 'PetalPale', 'Leather', 'PetalPale', 'ToyYellow')))
    elif R.random() < .6: m.prism(arc(.0008)[1:-1], h*.72, h*.735, 'Z', 'PetalPale'); m.prism(arc(.0008)[1:-1], h*.2, h*.215, 'Z', 'PetalPale')
def shelf_of_books(m, x0, x1, y, z, hmax, R):   # fill a shelf from x0 to x1, spines at y facing -Y: standing, leaning, lying in piles, with gaps
    o = m.xf; at = lambda *p: o@Matrix.Translation(p); x = x0; gap = False
    while x < x1-.03:
        w = R.uniform(.018, .062); h = min(hmax, R.uniform(.19, .33)); d = R.uniform(.62, .78)*h; k = R.choice(BOOKS); q = R.random()
        if q < .07: x += R.uniform(.03, .09); gap = True; continue
        if gap and R.random() < .75:            # leans back on the book before the gap
            a = R.uniform(.16, .30)
            if x+h*sin(a)+w*cos(a) > x1: break
            m.xf = at(x+h*sin(a), y+R.uniform(0, .02), z)@Matrix.Rotation(-a, 4, 'Y'); book(m, w, h, d, k, R); x += h*sin(a)+w*cos(a)+.002; gap = False; continue
        gap = False
        if q > .93 and x+.30 < x1:              # a pile lying flat, spines out
            zz = z
            for _ in range(R.randint(2, 4)):
                w, h = R.uniform(.025, .055), R.uniform(.22, .28)
                if zz+w > z+hmax: break
                m.xf = at(x+R.uniform(0, .015), y+R.uniform(0, .02), zz+w)@Matrix.Rotation(R.uniform(-.05, .05), 4, 'Z')@Matrix.Rotation(pi/2, 4, 'Y'); book(m, w, h, h*.7, R.choice(BOOKS), R); zz += w+.001
            x += .30; continue
        if x+w > x1: break
        m.xf = at(x, y+R.uniform(0, .022), z)@Matrix.Rotation(R.uniform(-.015, .015), 4, 'Z'); book(m, w, h, d, k, R); x += w+R.uniform(.001, .004)
    m.xf = o
def lay(m, x, y, z, a, w, h, k, R): o = m.xf; m.xf = o@Matrix.Translation((x, y, z+w))@Matrix.Rotation(a, 4, 'Z')@Matrix.Rotation(pi/2, 4, 'Y')@Matrix.Translation((0, -h*.36, -h/2)); book(m, w, h, h*.72, k, R); m.xf = o       # one book lying flat, centred on x, y
def basin(m, x0, x1, y0, y1, zt, depth):        # sink let into a worktop whose top is at zt: rolled rim, sloping sides, waste
    def loop(g, z, r=.05): return [(cx+(r-g*.3)*cos(a), cy+(r-g*.3)*sin(a), z) for cx, cy, s_ in ((x1-r-g, y1-r-g, 0), (x0+r+g, y1-r-g, 1), (x0+r+g, y0+r+g, 2), (x1-r-g, y0+r+g, 3)) for a in [pi/2*(s_+i/4) for i in range(5)]]
    b = zt-depth; m.rings([loop(.05, b-.02), loop(.012, b+.02), loop(0, zt-.03), loop(-.018, zt-.004), loop(-.022, zt+.002), loop(-.016, zt+.009), loop(-.004, zt+.009), loop(.006, zt+.001), loop(.012, zt-.03), loop(.026, b+.035), loop(.040, b+.010), loop(.062, b+.002)], 'Porcelain')
    cx, cy = (x0+x1)/2, (y0+y1)/2; m.lathe([(.032, b), (.032, b+.005), (.026, b+.007), (.022, b+.003)], 14, 'Iron', (cx, cy)); m.lathe([(.022, b), (.022, b+.0045)], 14, 'Rubber', (cx, cy))
    for i in range(3): m.box(cx-.021, cx+.021, cy-.011+i*.009, cy-.007+i*.009, b, b+.006, 'Iron')
def wrap(o, mats, cx=0, cy=0, r=.2, axis='Z'):  # texture wrapped once round an upright (Z) or lying (Y) shape, instead of a new patch on every facet. Also shades it smooth
    L_ = o.data.uv_layers[0].data
    for f in o.data.polygons:
        k = o.data.materials[f.material_index].name
        if k not in mats: continue
        f.use_smooth = True; co = [o.data.vertices[i].co for i in f.vertices]; a = [math.atan2(c.y-cy, c.x-cx) if axis == 'Z' else math.atan2(c.x-cx, c.z-cy) for c in co]
        if max(a)-min(a) > pi: a = [q+2*pi if q < 0 else q for q in a]                                      # the facet that crosses the seam
        for li, q, c in zip(f.loop_indices, a, co): L_[li].uv = (q*r/TILE[k], (c.z if axis == 'Z' else c.y)/TILE[k])
def join(objs):
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); return objs[0]
def morgue(m, xf, X0, cw, cols, FL):            # refrigerated cabinet, 3 high and 2.2 m deep so a whole body fits; front at y 1.3
    X1 = X0+cw*cols; shell(m, xf, X0, X1, 1.3, 3.5, FL, FL+3.3, 'Iron', [X0+cw*c for c in range(1, cols)], [FL+.16+1.02*q for q in range(1, 3)], .05); o = m.xf; m.xf = xf
    m.box(X0, X1, 1.29, 1.36, FL, FL+.17, 'Iron'); m.box(X0, X1, 1.29, 1.36, FL+3.18, FL+3.3, 'Iron'); m.xf = o
    for c in range(cols):
        for q in range(3):
            w = cw/2-.045; h = .93; d = M(); d.box(0, 2*w, -.07, 0, 0, h, 'Chrome'); d.box(.05, 2*w-.05, -.08, -.065, .05, h-.05, 'Chrome')      # hatch: pivot on its left edge as you face it
            for z in (.12, h-.24): d.box(-.03, .14, -.092, -.06, z, z+.12, 'Iron'); d.lathe([(.018, z-.015), (.018, z+.135)], 8, 'Iron', (-.012, -.085))
            d.box(2*w-.2, 2*w-.1, -.1, -.06, .36, .56, 'Iron'); d.box(2*w-.17, 2*w-.13, -.13, -.09, .4, .44, 'Iron'); d.box(2*w-.17, 2*w-.13, -.135, -.115, .2, .44, 'Iron'); d.box(2*w-.06, 2*w+.02, -.1, -.06, .38, .5, 'Iron')      # lever latch
            d.box(w-.15, w+.15, -.09, -.075, .68, .82, 'Iron'); d.box(w-.135, w+.135, -.094, -.088, .695, .805, 'Paper')
            text(d, str((2-q)*cols+c+1), .120, w, -.0943, .714, .0004, 'Rubber', 'IMFeENrm28P.ttf', .0018)      # its number in printer's ink: 1 is top left, as in the Mortuary Register
            part(d, f'Hatch_{c+1}_{q+1}', xf, X0+cw*(c+.5)-w, 1.3, FL+.18+q*1.02); t = M()
            a = .41; t.box(-a, a, .03, 2.08, .10, .125, 'Chrome'); t.box(-a, -a+.02, .03, 2.08, .12, .17, 'Chrome'); t.box(a-.02, a, .03, 2.08, .12, .17, 'Chrome')
            for y in (.03, 2.06): t.box(-a, a, y, y+.02, .12, .17, 'Chrome')
            t.box(-.2, .2, .005, .02, .13, .155, 'Iron'); [t.box(x, x+.025, .01, .035, .13, .155, 'Iron') for x in (-.2, .175)]
            for x in (-a-.03, a): t.box(x, x+.03, .03, 2.0, .085, .115, 'Iron')
            part(t, f'Tray_{c+1}_{q+1}', xf, X0+cw*(c+.5), 1.3, FL+.18+q*1.02)
def retint(m, mat, room, other):                # give each wall face the material of the room it looks into; `other` for the outside
    for i, f in enumerate(m.f):
        if m.m[i] != mat: continue
        P = [m.v[k] for k in f]; c = sum(P, V())/len(P); n = V((0, 0, 0))
        for k in range(1, len(P)-1): n = n+(P[k]-P[0]).cross(P[k+1]-P[0])
        n = n.normalized() if n.length > 1e-9 else V((0, 0, 1)); m.m[i] = room(c+n*.12) or room(c-n*.12) or other
def mortuary():                                 # the dead house, 9.6 x 29 m: gabled front (door at x 0, facing -Y), rooms run back along +Y
    W, H, T, F, K, FL = 4.8, 5.2, .5, -9., 20., .24; m = M(); BR = 'StoneBrick'; door = arcdoor(1.2, 0, 3.0, .7)
    CG, CW, P, R0 = 5.0, 4.0, .25, .95                                       # ceiling heights (big rooms, side rooms), partition thickness, half corridor
    Y1, Y2, Y3, Y4 = -3.6, 1.6, 7.45, 14.0                                   # hall | office + chapel | autopsy + coffins | cold storage | crematorium
    B = lambda x0, x1, y0, y1, z0, z1, k, sw=False: m.box(*sorted((x0, x1)), *sorted((y0, y1)), z0, z1, k, sw)
    turn = lambda x, y, a: Matrix.Translation((x, y, 0))@Matrix.Rotation(a, 4, 'Z')
    # ---- shell
    gab = lambda mid: [(-W, 0)]+mid+[(W, 0), (W, H), (0, H+3.6), (-W, H)]; rnd = [(.55*cos(2*pi*i/10), H+1.35+.55*sin(2*pi*i/10)) for i in range(10)]
    m.prism(gab(door), F, F+T, 'Y', BR, [rnd]); m.prism(gab([]), K-T, K, 'Y', BR)
    m.prism([(x*1.32, H+1.35+(z-H-1.35)*1.32) for x, z in rnd], F-.1, F+.1, 'Y', 'Stone', [rnd])
    for q in (-.25, 0, .25): m.box(q-.025, q+.025, F+.2, F+.25, H+.8, H+1.9, 'Iron')
    D = door+[(x*1.3, max(z, 0) if z < 3 else 3+(z-3)*1.5) for x, z in door[::-1]]; m.prism(D, F-.14, F+.1, 'Y', 'Stone')
    CY = -1.0; glass = arch(1.5, 1.3, 2.2, CY); slits = [(-7, 3.6), (-5, 3.6), (3.0, 2.9), (6.0, 2.9), (9.2, 3.7), (12.4, 3.7), (17, 3.6)]
    for sx in (-1, 1):                          # side walls: high barred slits, plus the office window (-X) or the chapel's coloured glass (+X)
        big = glass if sx > 0 else rect(CY, 1.3, 1.4, 2.8)
        cuts = [F+T, Y1-P/2, Y2+P/2, Y3+P/2, Y4+P/2, K-T]                  # one piece per room, so each can have its own wall covering
        for a, b in zip(cuts, cuts[1:]): m.prism(run(a, b, H), *sorted((sx*W, sx*(W-T))), 'X', BR, [rect(y, .8, z, z+.7) for y, z in slits if a < y < b]+([big] if a < CY < b else []))
        for y, z in slits:
            for q in (-.2, 0, .2): B(sx*(W-.2), sx*(W-.24), y+q-.02, y+q+.02, z-.05, z+.75, 'Iron')
            B(sx*(W-.1), sx*(W+.12), y-.55, y+.55, z-.15, z, 'Stone')
        for y in (F+.3, -6, -3.7, 1.55, 4.5, 7.6, 10.8, 14.1, K-.3): m.prism([(sx*x, z) for x, z in ((W-.05, -.2), (W+.55, -.2), (W+.55, 2.6), (W+.2, 3.2), (W+.2, 4.0), (W-.05, 4.3))], y-.28, y+.28, 'Y', BR)
        B(sx*(W-.7), sx*(W+.18), F-.25, F+.4, -.2, H+.1, BR); B(sx*(W-.78), sx*(W+.26), F-.33, F+.48, H+.1, H+.35, 'Stone')
    m.prism(glass, W-.27, W-.2, 'X', 'StainedGlass'); m.prism(arch(1.86, 1.12, 2.2, CY), W-.1, W+.08, 'X', 'Stone', [glass])
    for q in (-.25, .25): m.box(W-.3, W-.17, CY+q-.02, CY+q+.02, 1.3, 3.2, 'Iron')
    for z in (1.8, 2.3): m.box(W-.3, W-.17, CY-.75, CY+.75, z-.02, z+.02, 'Iron')
    for q in range(-2, 3): m.box(-W+.18, -W+.22, CY+q*.24-.02, CY+q*.24+.02, 1.35, 2.85, 'Iron')
    m.box(-W-.12, -W+.12, CY-.8, CY+.8, 1.25, 1.4, 'Stone'); m.box(-W-.08, -W+.1, CY-.8, CY+.8, 2.8, 3.02, 'Stone')
    e = W+.5; k = 3.6/W; u = lambda x: H+3.6-k*x
    m.prism([(-e, u(e)), (0, H+3.6), (e, u(e)), (e, u(e)+.3), (0, H+4.0), (-e, u(e)+.3)], F-.15, K+.35, 'Y', 'RoofSlate'); m.box(-.12, .12, F-.2, K+.4, H+3.88, H+4.1, 'Stone')
    m.box(-1.5, 1.5, F-1.35, F, -.2, FL-.1, 'Stone'); m.box(-2.2, 2.2, F-.2, F+.05, 4.35, 5.0, 'Stone'); text(m, 'MORTUARY', .52, 0, F-.2, 4.5, .02)
    # ---- floors, ceilings, inner walls
    m.box(-1.2, 1.2, F, F+T, 0, FL, 'FloorSlabs')
    for a in ((-W+T, W-T, F+T, Y1, 'FloorBoards'), (-W+T, -R0, Y1, Y2, 'FloorBoards'), (R0, W-T, Y1, Y3, 'FloorBoards'), (-R0, R0, Y1, Y3, 'FloorTiles'), (-W+T, -R0, Y2, Y3, 'FloorTiles'), (-W+T, W-T, Y3, Y4, 'FloorTiles'), (-W+T, W-T, Y4, K-T, 'FloorSlabs')): m.box(*a[:4], 0, FL, a[4])
    m.box(-W+T, W-T, F+T, Y1, CG, CG+.1, 'Wood'); m.box(-W+T, W-T, Y1, Y3, CW, CW+.1, 'Wood'); m.box(-W+T, W-T, Y3, K-T, CG, CG+.1, 'Wood')
    for y in (-7.3, -5.4, 8.9, 10.9, 12.7, 15.6): m.box(-W+T, W-T, y-.12, y+.12, CG-.25, CG+.02, 'Wood', True)
    for y in (-2.6, .6, 2.6, 4.6, 6.6): m.box(-W+T, W-T, y-.09, y+.09, CW-.18, CW+.02, 'Wood', True)
    def frame(ax, c, w, h, a, b):               # timber door frame, open doorway
        def Q(u0, u1, z0, z1): m.box(*((u0, u1, a-.04, b+.04) if ax == 'Y' else (a-.04, b+.04, u0, u1)), z0, z1, 'Wood')
        Q(c-w/2-.05, c-w/2+.06, FL, h+.05); Q(c+w/2-.06, c+w/2+.05, FL, h+.05); Q(c-w/2-.05, c+w/2+.05, h-.05, h+.1)
    for y, w, h in ((Y1, 1.7, 3.0), (Y3+P, 1.7, 2.9), (Y4+P, 1.9, 3.0)): m.prism(run(-W+T, W-T, CG, [(0, w, h)]), y-P, y, 'Y', BR); frame('Y', 0, w, h, y-P, y)
    for sx in (-1, 1):
        a, b = sorted((sx*R0, sx*(R0+P))); ds = [(CY, 1.35, 2.7), (2.9, 1.45, 2.7)]; [m.prism(run(*q, CW, [d for d in ds if q[0] < d[0] < q[1]]), a, b, 'X', BR) for q in ((Y1, Y2+P/2), (Y2+P/2, Y3))]
        for c, w, h in ds: frame('X', c, w, h, a, b)
        B(sx*(R0+P), sx*(W-T), Y2, Y2+P, 0, CW, BR)
    bulbs = []
    def pend(n, x, y, zc, z, r=.34):            # the bulb is its own object so its glow can flicker with that room's light
        m.tube([(x, y, zc), (x, y, z+.2)], [.012, .012], 4, 'Iron'); m.lathe([(.05, z+.25), (r, z+.02), (r-.02, z), (.04, z+.2)], 10, 'Iron', (x, y))
        g = M(); g.lathe([(.03, .1), (.09, 0), (.07, -.1), (.01, -.13)], 7, 'LampGlass'); bulbs.append(obj(g.mesh('Mortuary_Bulb_'+n), loc=(x, y, z+.08)))
    pend('Hall', 0, -6.2, CG, 3.8); pend('Cold', 0, 10.8, CG, 3.7); pend('Corridor', 0, 1.1, CW, 3.2, .26); pend('Autopsy', -2.6, 3.9, CW, 2.75, .5); pend('Office', -2.7, CY, CW, 3.0); pend('Coffins', 2.6, 4.3, CW, 3.0)
    # ---- entrance hall
    m.box(-.85, .85, -8.2, -4.1, FL, FL+.015, 'Cloth')
    m.box(1.92, 2.75, -7.0, -4.6, 1.2, 1.27, 'Wood'); xf = face(2.62, -5.8, pi/2); shell(m, xf, -1.1, 1.1, 0, .62, FL, 1.2, 'Wood', (-.367, .367), (.95,))
    for i in range(3): a = -1.09+i*.733; drawer(xf, f'Reception_{i+1}', a, a+.715, .965, 1.175, 0, .5, fill=loose); cdoor(xf, f'Reception_{i+1}', a, a+.715, FL+.03, .94, 0, i != 1)
    m.xf = Matrix(); m.lathe([(.07, 1.27), (.06, 1.31), (.015, 1.34), (.01, 1.36)], 8, 'Chrome', (2.2, -5.1))
    for i in range(4): B(4.02, 4.3, -6.9+i*.56, -6.42+i*.56, .9, 1.0, 'Wood'); m.xf = Matrix.Translation((3.2, -4.68, 0))@Matrix.Rotation(-pi/2, 4, 'Z'); shelf_of_books(m, .02+i*.56, (.44, .30, .46, .36)[i]+i*.56, .87, 1.0, .27, random.Random(70+i)); m.xf = Matrix()
    def bench(x0, x1, y0, y1, back):            # back: which side carries the backrest
        m.box(x0, x1, y0, y1, FL+.42, FL+.48, 'Wood', x1-x0 < y1-y0)
        ln = x1-x0 > y1-y0
        for t in (0, 1): m.box(*((x0+.05 if not t else x1-.13, x0+.13 if not t else x1-.05, y0+.04, y1-.04) if ln else (x0+.04, x1-.04, y0+.05 if not t else y1-.13, y0+.13 if not t else y1-.05)), FL, FL+.42, 'Wood')
        m.box(*{'-x': (x0, x0+.05, y0, y1), '+y': (x0, x1, y1-.05, y1)}[back], FL+.48, FL+.98, 'Wood')
    bench(-4.22, -3.75, -7.9, -5.7, '-x')
    m.box(-4.25, -3.75, -4.5, -3.9, FL, 2.5, 'Wood', True); m.box(-3.76, -3.72, -4.42, -3.98, 1.85, 2.35, 'Porcelain'); m.box(-4.3, -3.7, -4.55, -3.87, 2.5, 2.6, 'Wood')
    def hand(hour, r0, r1, w):                  # clock mark or hand pointing at that hour; seen from the hall, +Y is to the right
        a = hour*pi/6; u = V((sin(a), cos(a))); n = V((u.y, -u.x))*w; c = V((-4.2, 2.1)); m.prism([tuple(c+u*r0-n), tuple(c+u*r0+n), tuple(c+u*r1+n*.6), tuple(c+u*r1-n*.6)], -3.725, -3.71, 'X', 'Iron')
    for i in range(12): hand(i, .175 if i % 3 else .16, .2, .004 if i % 3 else .007)
    hand(2, -.02, .10, .010); hand(0, -.03, .155, .007)     # stopped at 2 o'clock
    m.box(-3.2, -1.7, Y1-P-.05, Y1-P, 1.5, 2.5, 'Wood', True)
    for a in ((-3.24, -1.66, 1.46, 1.51), (-3.24, -1.66, 2.49, 2.54), (-3.24, -3.19, 1.51, 2.49), (-1.71, -1.66, 1.51, 2.49)): m.box(a[0], a[1], Y1-P-.075, Y1-P, a[2], a[3], 'Wood', a[1]-a[0] > 1)      # frame; the posters on it are scene objects
    # ---- office and records (-X side): each group is drawn facing its wall, then turned into place
    m.xf = turn(3.2, 5.5, -pi/2)                # desk under the window
    m.box(5.6, 7.4, -6.55, -5.85, .96, 1.03, 'Wood'); d_ = m.xf
    for n_, a in (('L', 5.65), ('R', 6.85)):
        shell(m, d_, a, a+.5, -6.5, -5.9, FL, .96, 'Wood', (), (FL+.33, FL+.54))
        for q, (z0, z1) in enumerate(((FL+.02, FL+.32), (FL+.34, FL+.53), (FL+.55, .945))): drawer(d_, f'Desk_{n_}{q+1}', a+.01, a+.49, z0, z1, -6.5, .5, fill=files if q == 0 else loose)
    m.box(6.25, 6.7, -6.4, -6.08, 1.03, 1.045, 'Paper'); R = random.Random(21); lay(m, 7.0, -6.2, 1.03, .08, .055, .33, 'Leather', R); lay(m, 7.02, -6.2, 1.086, -.12, .042, .29, 'BookBlue', R); lay(m, 6.99, -6.19, 1.129, .3, .026, .23, 'BookRed', R); m.lathe([(.05, 1.03), (.05, 1.1), (.02, 1.12)], 7, 'BottleGlass', (6.0, -6.2))
    m.xf = m.xf@Matrix.Translation((6.6, -6.95, FL))@Matrix.Rotation(pi-.25, 4, 'Z'); m.box(-.23, .23, -.23, .23, .46, .51, 'Wood'); m.box(-.2, .2, .165, .2, .72, 1.0, 'Wood', True)
    for x in (-.2, .16):
        for y in (-.2, .16): m.box(x, x+.045, y, y+.045, 0, .46 if y < 0 else 1.05, 'Wood')
    m.xf = turn(3.2, 4.7, -pi/2)
    for i in range(3):                          # filing cabinets, one drawer hanging open
        y = -6.6+i*.72; xf = turn(3.2, 4.7, -pi/2)@face(7.7, y+.34, -pi/2); shell(m, xf, -.34, .34, 0, .6, FL, 1.75, 'Iron', (), (FL+.525, FL+1.005))
        for q in range(3): z = FL+.04+q*.485; drawer(xf, f'Files_{i+1}{q+1}', -.32, .32, z, z+.46, 0, .54, 'Chrome', 'Iron', 'Iron', files)
    m.xf = turn(3.2, 6.4, -pi/2); R = random.Random(11); m.box(4.8, 4.86, -7.1, -4.45, FL, 2.5, 'Wood')
    for y in (-7.1, -5.78, -4.51): m.box(4.8, 5.18, y, y+.06, FL, 2.5, 'Wood')
    for q in range(5):
        z = FL+.06+q*.53; m.box(4.8, 5.18, -7.1, -4.45, z, z+.05, 'Wood', True)
        if q == 4: continue
        o_ = m.xf; m.xf = o_@Matrix.Rotation(pi/2, 4, 'Z')                                                  # spines towards the room (+X)
        for y0 in (-7.02, -5.7): shelf_of_books(m, y0, y0+1.17, -5.15, z+.05, .42, R)
        m.xf = o_
    # ---- viewing chapel (+X side): bier under the coloured window (coffin is a separate model), candles
    m.xf = turn(-3.2, CY, pi/2)
    m.box(-1.0, 1.0, -6.85, -6.25, FL, .8, 'Wood', True); m.box(-1.15, 1.15, -6.98, -6.12, .8, .88, 'Wood'); m.box(-1.18, 1.18, -7.0, -6.1, .5, .82, 'Cloth')
    for x in (-1.45, 1.48):
        m.lathe([(.16, FL), (.14, FL+.05), (.025, FL+.1), (.025, 1.45), (.1, 1.5), (.1, 1.53)], 8, 'Iron', (x, -6.7)); m.lathe([(.035, 1.53), (.032, 1.78), (.005, 1.8)], 7, 'Porcelain', (x, -6.7))
    m.xf = Matrix(); m.box(2.45, 2.57, Y2-.06, Y2, 1.55, 2.95, 'Wood'); m.box(2.15, 2.87, Y2-.06, Y2, 1.95, 2.07, 'Wood')      # cross hung upside down
    # ---- autopsy room (-X side): tiled walls, drain table, sink counter, instruments
    x0, x1, y0, y1 = -W+T, -R0-P, Y2+P, Y3
    for a in ((x0, x0+.03, y0, y1), (x1-.03, x1, y0, 2.12), (x1-.03, x1, 3.68, y1), (x0, x1, y1-.03, y1), (x0, x1, y0, y0+.03)): m.box(*a, FL, 1.75, 'WallTiles')
    AX = -2.6; m.box(AX-.2, AX+.2, 3.4, 4.4, FL, .84, 'WallTiles'); m.box(AX-.45, AX+.45, 2.8, 5.0, .84, .92, 'Chrome')
    for a in ((AX-.45, AX-.4, 2.8, 5.0), (AX+.4, AX+.45, 2.8, 5.0), (AX-.45, AX+.45, 2.8, 2.85), (AX-.45, AX+.45, 4.95, 5.0)): m.box(*a, .9, .98, 'Chrome')
    m.xf = Matrix.Translation((-9.1, Y3-3.5, 0))
    xf = m.xf.copy(); shell(m, xf, 4.85, 7.8, 2.92, 3.47, FL, 1.08, 'Wood', (5.587, 6.325, 7.062), (.64,), top=False)
    for i in range(4): cdoor(xf, f'Sink_{i+1}', 4.87+i*.732, 4.87+i*.732+.715, FL+.03, 1.055, 2.92, i % 2 == 0)
    m.prism(rect(6.34, 3.02, 2.86, 3.47), 1.08, 1.14, 'Z', 'Chrome', [rect(5.955, .64, 2.955, 3.345)]); basin(m, 5.628, 6.282, 2.945, 3.355, 1.14, .21)                 # hangs between two of the cupboard's dividers
    m.box(4.83, 7.85, 3.44, 3.47, 1.14, 1.20, 'Chrome'); m.box(5.80, 6.11, 3.385, 3.435, 1.14, 1.165, 'Chrome')
    m.tube([(5.955, 3.41, 1.16)]+[(5.955, 3.41-.10*(1-cos(a)), 1.40+.10*sin(a)) for a in [pi*i/8 for i in range(9)]]+[(5.955, 3.21, 1.355)], [.016]*10+[.018], 10, 'Chrome')
    for x in (5.83, 6.08): m.lathe([(.016, 1.16), (.014, 1.20), (.022, 1.205), (.022, 1.22), (.008, 1.226)], 10, 'Chrome', (x, 3.41)); m.box(x-.038, x+.038, 3.404, 3.416, 1.208, 1.219, 'Chrome'); m.box(x-.006, x+.006, 3.372, 3.448, 1.208, 1.219, 'Chrome')      # cross-head taps
    m.box(6.2, 7.8, 3.22, 3.47, 1.9, 1.95, 'Wood')
    for i in range(6): x = 6.33+i*.26; r = (.07, .09, .06, .08)[i % 4]; h = (.24, .2, .3)[i % 3]; m.lathe([(r, 1.95), (r, 1.95+h*.75), (r*.5, 1.95+h*.85), (r*.5, 1.95+h)], 8, 'BottleGlass', (x, 3.34)); m.lathe([(r*.55, 1.95+h), (r*.5, 1.98+h)], 8, 'Leather', (x, 3.34))
    m.xf = Matrix.Translation((-9.75, 4.4, 0))
    m.box(8.0, 8.5, .3, 1.1, 1.0, 1.03, 'Chrome'); m.box(8.02, 8.48, .32, 1.08, .55, .57, 'Chrome'); m.box(8.04, 8.44, .36, 1.04, 1.03, 1.036, 'Cloth')
    for x in (8.0, 8.47):
        for y in (.3, 1.07): m.box(x, x+.03, y, y+.03, FL, 1.03, 'Chrome')
    for i in range(6): m.box(8.1, 8.3+.03*(i % 3), .42+i*.1, .435+i*.1, 1.036, 1.048, 'Iron' if i % 2 else 'Chrome')
    # ---- coffin store (+X side): rack on the outer wall (coffins are separate models), workbench, planks
    m.xf = Matrix.Translation((-8, Y3-3.5, 0))
    for y in (.85, 3.35):
        for x in (11.32, 12.2): m.box(x, x+.09, y, y+.09, FL, 2.65, 'Wood')
    for z in (1.0, 1.85): m.box(11.32, 12.29, .85, 3.44, z, z+.07, 'Wood', True)
    m.box(9.2, 9.85, .4, 2.6, 1.02, 1.1, 'Wood', True); m.box(9.25, 9.8, .5, 2.5, .5, .54, 'Wood', True)
    for x in (9.22, 9.75):
        for y in (.45, 2.47): m.box(x, x+.08, y, y+.08, FL, 1.02, 'Wood')
    m.box(9.4, 9.5, .54, .98, 1.1, 1.13, 'Chrome'); m.box(9.38, 9.52, .42, .56, 1.1, 1.15, 'Wood'); m.box(9.45, 9.49, 1.62, 1.97, 1.1, 1.14, 'Wood'); m.box(9.38, 9.56, 1.94, 2.02, 1.1, 1.17, 'Iron')      # tools, with room for the Handbook between them
    for i in range(4): m.prism([(2.92+i*.02, FL), (2.96+i*.02, FL), (3.49, 2.5-.12*i), (3.45, 2.5-.12*i)], 9.95+i*.2, 10.12+i*.2, 'X', 'Wood', swap=True)
    # ---- gurney left in the corridor
    m.xf = turn(2.85, 14.4, -pi/2); C1 = -1.9
    m.box(8.0, 9.8, C1-.68, C1-.06, .92, .98, 'Chrome'); m.box(8.05, 9.75, C1-.64, C1-.1, .98, 1.06, 'Cloth'); m.box(8.1, 9.7, C1-.6, C1-.14, .5, .53, 'Chrome')
    for x in (8.08, 9.68):
        for y in (C1-.64, C1-.14): m.box(x, x+.04, y, y+.04, FL+.1, .92, 'Chrome'); m.box(x-.03, x+.07, y+.005, y+.035, FL, FL+.1, 'Rubber')
    # ---- cold storage: 5 x 3 drawers along the +X wall, one left open
    m.xf = turn(W-T-3.5, 10.85, -pi/2); morgue(m, m.xf.copy(), -3.05, 1.22, 5, FL); m.xf = Matrix()
    for i in range(7): m.box(-.3+i*.09, -.26+i*.09, 10.5, 11.1, FL, FL+.012, 'Iron')                         # floor drain
    # ---- crematorium: brick furnace under the chimney, loading tray, urns
    f0, f1 = 17.7, K-T; mouth = arcdoor(.55, 1.0, 1.65, .4)
    m.prism([(-1.5, FL), (1.5, FL), (1.5, 2.7), (-1.5, 2.7)], f0, f0+.3, 'Y', 'BrickRed', [mouth]); B(-1.5, -.7, f0+.3, f1, FL, 2.7, 'BrickRed'); B(.7, 1.5, f0+.3, f1, FL, 2.7, 'BrickRed'); B(-.7, .7, f0+.3, f1, FL, .95, 'BrickRed'); B(-.7, .7, f0+.3, f1, 2.1, 2.7, 'BrickRed')
    m.prism([(x*1.22, 1+(z-1)*1.13) for x, z in mouth], f0-.05, f0+.02, 'Y', 'Iron', [mouth]); B(-1.6, 1.6, f0-.08, f1, 2.7, 2.82, 'Stone'); B(-.6, .6, 18.1, 19.3, 2.8, 12.4, 'BrickRed'); B(-.72, .72, 17.98, 19.42, 12.4, 12.65, 'Stone'); B(-.35, .35, 18.35, 19.05, 12.6, 13.1, 'Iron')
    m.xf = turn(-.62, f0-.06, -2.1); m.box(0, 1.1, -.04, .04, 1.0, 2.05, 'Iron'); m.box(.1, 1.0, -.07, .07, 1.2, 1.28, 'Chrome'); m.box(.1, 1.0, -.07, .07, 1.75, 1.83, 'Chrome'); m.xf = Matrix()
    for x in (-.3, .27): m.box(x, x+.05, f0-1.9, f0+.7, .98, 1.03, 'Chrome')
    m.box(-.33, .33, f0-1.9, f0+.6, 1.03, 1.06, 'Chrome')
    for x in (-.28, .24): m.box(x, x+.04, f0-1.8, f0-1.76, FL, .98, 'Chrome'); m.box(x, x+.04, f0-.3, f0-.26, FL, .98, 'Chrome')
    R = random.Random(9)
    for z in (1.0, 1.55, 2.1):                  # shelves of urns
        B(-W+T, -W+T+.34, 14.7, 17.3, z, z+.05, 'Wood', True)
        for i in range(6):
            if R.random() > .16: r = R.uniform(.075, .1); m.lathe([(r*.6, z+.05), (r, z+.17), (r*.95, z+.24), (r*.45, z+.29), (r*.55, z+.31), (.01, z+.36)], 8, R.choice(('Porcelain', 'Iron', 'Leather')), (-W+T+.18, 14.95+i*.42))
    for x in (3.2, 3.9): m.tube([(x, 14.45, 1.75), (x+.05, 14.4, FL)], [.018, .018], 5, 'Wood'); m.box(x-.12, x+.14, 14.36, 14.42, FL, FL+.34, 'Iron')
    # the fire bed: hot ash heaped against the back and the sides, broken charcoal lying on it, burnt low where the tray goes in
    g = M(); R = random.Random(3); y0, y1 = f0+.04, f1; tray = lambda x, y: (1-smooth(.34, .52, abs(x)))*(1-smooth(f0+.60, f0+.85, y))
    bed = lambda x, y: .945+(.05+.20*smooth(f0+.55, y1, y)+.09*smooth(.30, .68, abs(x))*smooth(f0+.1, f0+.4, y)+.05*noise.noise(V((x*5, y*5, 1.7))))*(1-.85*tray(x, y))
    nx, ny = 18, 26; at = [(-.7+1.4*i/nx, y0+(y1-y0)*j/ny) for j in range(ny+1) for i in range(nx+1)]; g.add([(x, y, bed(x, y)) for x, y in at], [[j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i] for j in range(ny) for i in range(nx)], 'Embers')
    def coal(x, y, r, mat):                     # one broken lump: the hull of a few points on a squashed ball
        t = Matrix.Rotation(R.uniform(0, 2*pi), 3, 'Z')@Matrix.Rotation(R.uniform(-.5, .5), 3, 'X'); q = (R.uniform(.9, 1.35), R.uniform(.65, .95), R.uniform(.5, .75)); bm = bmesh.new()
        for _ in range(15): n = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); bm.verts.new(t@V([n[k]*q[k]*r*R.uniform(.82, 1) for k in range(3)])+V((x, y, bed(x, y)+r*.28)))
        h = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({v for v in h['geom_interior']+h['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS'); bm.verts.index_update()
        g.add([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], mat); bm.free()
    n = 0
    while n < 430:
        x, y = R.uniform(-.64, .64), R.uniform(y0+.05, y1-.05); near = tray(x, y)
        if near > .3 and R.random() < .75: continue
        coal(x, y, R.uniform(.022, .034) if near > .3 else R.choice((.035, .045, .055, .065, .08, .095))*R.uniform(.85, 1.15), 'Embers' if R.random() < .10 else 'Rubber'); n += 1
    bulbs.append(obj(g.mesh('Mortuary_Embers')))
    def room(p):                                # wall covering by room; None inside the walls and outdoors
        x, y, z = p
        if not (abs(x) < W-T and F+T < y < K-T and 0 < z): return None
        if y < Y1-P: return 'PlasterCream' if z < CG else None
        if y > Y4+P or Y3+P < y < Y4: return ('BrickRed' if y > Y4 else 'PlasterGreen') if z < CG else None
        if abs(x) < R0: return 'PlasterGreen'
        if abs(x) > R0+P: return 'Wallpaper' if Y1 < y < Y2 else ('PlasterGreen' if x < 0 else 'PlasterCream') if Y2+P < y < Y3 else None
    retint(m, BR, room, 'BrickRed')
    body = m.mesh('Mortuary_Body')
    def leaf(sg):
        m = M(); w = 1.17; P = [(0, FL+.02), (0, 2.98)]+[(1.2-1.2*cos(pi*i/6), 2.98+.7*sin(pi*i/6)) for i in range(1, 4)]+[(w, 3.67), (w, FL+.02)]
        P = [(min(x, w), z) for x, z in P[:-2]]+[(w, FL+.02)]; m.prism([(sg*x, z) for x, z in P], -.05, .05, 'Y', 'Iron')
        for z in (.55, 1.6, 2.65): m.box(*sorted((0, sg*w)), -.075, .075, z, z+.12, 'Chrome')
        for x in (.12, 1.05): m.box(*sorted((sg*(x-.05), sg*(x+.05))), -.07, .07, .3, 2.95, 'Iron')
        m.box(*sorted((sg*.92, sg*1.0)), -.14, .14, 1.25, 1.55, 'Chrome')
        if sg > 0:                              # lock case with a keyhole right through its plate, on both faces; the hole's middle is at (.955, z 1.05)
            hole = [(.955+.0135*cos(a), 1.056+.0135*sin(a)) for a in [radians(-62+i*(304/11)) for i in range(12)]]+[(.9455, 1.012), (.9645, 1.012)]
            for sy in (-1, 1): m.prism([(.905, .93), (1.005, .93), (1.005, 1.17), (.955, 1.2), (.905, 1.17)], *sorted((sy*.05, sy*.078)), 'Y', 'Chrome', [hole]); m.box(.93, .98, *sorted((sy*.049, sy*.052)), 1.0, 1.08, 'Rubber'); [m.box(x-.006, x+.006, *sorted((sy*.078, sy*.083)), z-.006, z+.006, 'Iron') for x in (.918, .992) for z in (.945, 1.155)]
        return m.mesh('Mortuary_Door_'+('L' if sg > 0 else 'R'))
    export('Mortuary', bulbs+take()+[obj(body), obj(leaf(1), loc=(-1.19, F+.25, 0)), obj(leaf(-1), loc=(1.19, F+.25, 0))])
    m = M(); m.box(-.3, .3, -.75, .75, -.02, .12, 'Stone'); m.box(-.22, .22, -.65, .65, .1, .82, 'StoneBrick'); m.box(-.5, .5, -1.1, 1.1, .8, .93, 'Stone')
    for sx in (-1, 1): m.box(*sorted((sx*.5, sx*.44)), -1.1, 1.1, .92, .97, 'Stone'); m.box(-.44, .44, *sorted((sx*1.1, sx*1.04)), .92, .97, 'Stone')
    export('Mortuary_Slab', [obj(m.mesh('Mortuary_Slab', .012))])
    R = random.Random(5); m = M(); n = 10; rs = []  # shrouded body, head at +Y, lies on z 0
    for y, w, h in ((-.93, .10, .12), (-.90, .13, .25), (-.80, .15, .23), (-.45, .17, .15), (-.1, .22, .18), (.2, .25, .23), (.45, .27, .24), (.58, .20, .19), (.66, .12, .17), (.76, .125, .24), (.87, .11, .22), (.94, .05, .1)):
        rs.append([(w*1.12*cos(a)+R.uniform(-.008, .008), y+R.uniform(-.012, .012), max(0, h*sin(a))+(R.uniform(0, .012) if sin(a) > .1 else 0)) for a in [pi*i/(n-1) for i in range(n)]])
    m.rings(rs, 'Cloth')
    for y, w, h in ((-.72, .165, .215), (-.12, .23, .19), (.62, .175, .185)): m.tube([(w*1.12*cos(a), y, h*sin(a)+.004) for a in [pi*i/8 for i in range(9)]], [.012]*9, 4, 'Leather')
    export('Body_Shrouded', [obj(m.mesh('Body_Shrouded'))])
    m = M(); C = [(-.2, -1.0), (.2, -1.0), (.36, .45), (.24, 1.0), (-.24, 1.0), (-.36, .45)]; g = lambda k: [(x*k, y*(1+(k-1)*.4)) for x, y in C]
    m.prism(C, 0, .36, 'Z', 'Wood'); m.prism(g(1.1), .36, .41, 'Z', 'Wood'); m.prism(g(.85), .40, .45, 'Z', 'Wood'); m.box(-.02, .02, -.35, .55, .445, .465, 'Iron'); m.box(-.14, .14, .22, .26, .445, .465, 'Iron')
    for sx in (-1, 1):
        for y in (-.55, .15): m.box(*sorted((sx*(.27+.07*(y > 0)), sx*(.34+.05*(y > 0)))), y-.1, y+.1, .17, .2, 'Iron')
    export('Coffin', [obj(m.mesh('Coffin', .01))])
def place(o, x, y, z, a): o.location = (x, y, z); o.rotation_euler = (0, 0, a); return o
def curve(P, t):                                # smooth value at t from (t, value) pairs
    for (a, p), (b, q) in zip(P, P[1:]):
        if t <= b: k = max(0, (t-a)/(b-a)); return p+(q-p)*k*k*(3-2*k)
    return P[-1][1]
def coat(name, seed, L, wide=1):                # heavy overcoat hung up by its collar. Pivot at the hook, front faces -Y, back flat against y 0
    R = random.Random(seed); ph = [R.uniform(0, 6) for _ in range(6)]; WOOL = 'CoatWool'; pw = lambda c, k: abs(c)**k*(1 if c > 0 else -1)
    HW = ((0, .050), (.04, .075), (.10, .150), (.17, .196), (.24, .200), (.5, .196), (1, .262)); DP = ((0, .055), (.05, .080), (.15, .100), (.35, .118), (1, .165))
    def S(a, t, off=0):                         # the coat's surface: a goes round (-pi/2 is the front), t runs from the collar (0) to the hem (1)
        hw, d = curve(HW, t)*wide, curve(DP, t); x, y = hw*pw(cos(a), .75), -d/2-.012+d/2*pw(sin(a), .75)
        f = (.0015+.017*t**1.4)*(sin(7*a+ph[0]+1.6*t)+.65*sin(12*a+ph[1]-2.4*t)+.35*sin(19*a+ph[2]))+.0045*math.exp(-((t-.16)/.09)**2)*sin(t*95+abs(x)*30+ph[3])+.010*(noise.noise(V((x*9+seed, y*9, t*7)))) *(.3+t)
        c = max(0, -sin(a))**6*(t > .05)        # the front edge: one side laps over the other
        f += c*(.007 if x > .012 else 0)+off; return V((x+f*cos(a), min(-.006, y+f*sin(a)), -t*L))
    N_, K = 84, 46; m = M(); rs = [[S(-pi/2+2*pi*i/N_+1e-4, (k/K)**.85) for i in range(N_)] for k in range(K+1)]
    c = V((0, -.09, -L+.05)); rs.append([c+(p-c)*.93+V((0, 0, .03)) for p in rs[-1]]); rs.append([c+(p-c)*.86+V((0, 0, .10)) for p in rs[-2]]); m.rings(rs, WOOL); O = [obj(m.mesh(name))]; wrap(O[0], (WOOL,), 0, -.07, .19)
    def patch(a0, a1, edge, t0, t1, off, th, nu=8, nv=14):  # cloth laid on the coat: edge(u, v) returns how far to pull each point in
        P = M(); g = [[(lambda e: (a0+(a1-a0)*e[0], t0+(t1-t0)*e[1]))(edge(u/nu, v/nv)) for u in range(nu+1)] for v in range(nv+1)]; top = [S(a, t, off+th) for r_ in g for a, t in r_]; low = [S(a, t, off-.004) for r_ in g for a, t in r_]; n = len(top); q = nu+1
        F = [[v*q+u, v*q+u+1, (v+1)*q+u+1, (v+1)*q+u] for v in range(nv) for u in range(nu)]; F += [[i+n for i in f[::-1]] for f in F]; B_ = [u for u in range(q)]+[v*q+nu for v in range(1, nv+1)]+[nv*q+u for u in range(nu-1, -1, -1)]+[v*q for v in range(nv-1, 0, -1)]
        F += [[B_[(i+1) % len(B_)], B_[i], B_[i]+n, B_[(i+1) % len(B_)]+n] for i in range(len(B_))]; P.add(top+low, F, WOOL); o = obj(P.mesh('p')); wrap(o, (WOOL,), 0, -.07, .19); O.append(o)
    g_ = lambda t: math.exp(-((t-.52)/.05)**2)     # the crook of the elbow
    for s_ in (-1, 1):
        mid = -pi/2+s_*.03; patch(mid, -pi/2+s_*1.02, lambda u, v: (u*max(.04, (1-v)**.8*(1 if v > .24 else .72+v*1.17)), v), .055, .42, .006 if s_ < 0 else .009, .005)                   # lapels
        patch(-pi/2+s_*.50, -pi/2+s_*1.08, lambda u, v: (u, v+(.10*u if s_ > 0 else .10*u)), .60, .66, .003, .005, 8, 4)                      # pocket flaps
        x0, x1 = s_*.165*wide, s_*.232*wide; z0, z1 = -.17*L-.01, -.70*L; J, Q = 26, 16; m = M(); rs = []      # sleeve, hanging empty
        for j in range(J+1):
            t = j/J; b = sin(pi*t); cx, cy, cz = x0+(x1-x0)*t**.7+s_*.012*b, -.075-.022*b-.01*t, z0+(z1-z0)*t; r = .066-.016*t+(.004 if t > .93 else 0); ring = []
            for i in range(Q*2): a = 2*pi*i/(Q*2); w_ = 1+.26*(noise.noise(V((cos(a)*1.3+seed, sin(a)*1.3+s_*4, t*7.5+a*.25)))+.45*noise.noise(V((cos(a)*2.4, sin(a)*2.4+seed, t*17+s_*3))))+.05*sin(a*3+ph[5]+t*3)-.09*g_(t); ring.append((cx+r*.80*w_*cos(a), min(-.004, cy+r*1.02*w_*sin(a)), cz))
            rs.append(ring)
        e = V((x1, -.085, z1)); rs = [[(e.x*0+x0*.72+(p[0]-x0)*.55, p[1], p[2]+.07) for p in rs[0]]]+rs+[[tuple(e+(V(p)-e)*.80+V((0, 0, .004))) for p in rs[-1]], [tuple(e+(V(p)-e)*.70+V((0, 0, .06))) for p in rs[-1]]]
        m.rings(rs, WOOL); o = obj(m.mesh('sl')); wrap(o, (WOOL,), (x0+x1)/2, -.08, .062); O.append(o)
    patch(-pi/2-2.5, -pi/2+2.5, lambda u, v: (u, v-.012*sin(u*pi)), .018, .115, .004, .006, 30, 6)                                            # collar, folded down
    m = M()
    for i in range(4): p = S(-pi/2+.16, .36+i*.115, .010); o_ = m.xf; m.xf = Matrix.Translation(p)@Matrix.Rotation(pi/2, 4, 'X'); m.lathe([(.013, -.004), (.014, .002), (.011, .0045), (.009, .003), (.001, .003)], 12, 'Rubber'); m.xf = o_      # horn buttons
    m.tube([(-.022, -.030, -.012), (-.012, -.022, .012), (0, -.018, .016), (.012, -.022, .012), (.022, -.030, -.012)], [.0035]*5, 6, 'Leather')                     # hanging loop
    O.append(obj(m.mesh('trim'))); return join(O)
def pillow(name, mass=.02, press=4, grow=-.04):                               # old striped pillow, blown up with Blender's cloth simulation, with a dent where a head has been. Pivot underneath, long side along X
    nx, ny, w, d = 44, 26, .39, .225; vs = []; id_ = {}; fs = []
    for s_ in (1, -1):
        for j in range(ny+1):
            for i in range(nx+1):
                if s_ < 0 and (i in (0, nx) or j in (0, ny)): id_[s_, i, j] = id_[1, i, j]; continue
                id_[s_, i, j] = len(vs); vs.append((w*(2*i/nx-1), d*(2*j/ny-1), .02+s_*.006*(i not in (0, nx) and j not in (0, ny))))
        for j in range(ny):
            for i in range(nx): q = [id_[s_, i, j], id_[s_, i+1, j], id_[s_, i+1, j+1], id_[s_, i, j+1]]; fs.append(q if s_ > 0 else q[::-1])
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = obj(me); c = o.modifiers.new('c', 'CLOTH'); q = c.settings; q.quality = 8; q.mass = mass; q.effector_weights.gravity = .05; q.air_damping = 5; q.tension_stiffness = q.compression_stiffness = 18; q.shear_stiffness = 8; q.bending_stiffness = .06; q.use_pressure = True; q.uniform_pressure_force = press; q.shrink_min = grow
    tm = M(); tm.box(-.6, .6, -.5, .5, -.05, 0, 'Chrome'); tb = obj(tm.mesh('bed')); tb.modifiers.new('c', 'COLLISION'); tb.collision.thickness_outer = .004; c.collision_settings.distance_min = .004
    sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = 60; c.point_cache.frame_start = 1; c.point_cache.frame_end = 60
    for f in range(1, 61): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; P = [v.co.copy() for v in e.vertices]; F = [list(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o); bpy.data.objects.remove(tb); sc.frame_set(1); hi = max(p.z for p in P); lo = min(p.z for p in P); print('PILLOW height', hi-lo)
    for p in P:
        p.z = (p.z-lo)*.56; k = math.exp(-(p.x/.13)**2-((p.y+.01)/.105)**2); p.z -= p.z*.34*k; p.z += p.z*.10*k*sin(p.x*70+p.y*25)*.5
    m = M(); m.add(P, F, 'Ticking'); E = [id_[1, i, 0] for i in range(nx)]+[id_[1, nx, j] for j in range(ny)]+[id_[1, i, ny] for i in range(nx, 0, -1)]+[id_[1, 0, j] for j in range(ny, 0, -1)]
    m.tube([P[i] for i in E+E[:1]], [.0042]*(len(E)+1), 6, 'Paper'); o = obj(m.mesh(name), name); L_ = o.data.uv_layers[0].data      # corded seam
    for f in o.data.polygons:
        f.use_smooth = True
        if f.material_index == 0:
            for li, vi in zip(f.loop_indices, f.vertices): i = o.data.vertices[vi].co; L_[li].uv = (i.x/TILE['Ticking'], i.y/TILE['Ticking'])
    return o
def guardroom():                                # 5.5 x 7.7 m, door and serving window face -Y
    W, L, H, T, FL = 2.75, 3.85, 3.7, .32, .16; m = M(); BR = 'StoneBrick'; win = lambda a, b: [(a, 1.25), (b, 1.25), (b, 2.65), (a, 2.65)]; dx = -W+.6
    m.prism(run(-W, W, H, [(dx+.55, 1.1, 2.75)]), -L, -L+T, 'Y', BR, [win(.2, 2.1)]); m.prism(run(-W, W, H), L-T, L, 'Y', BR)
    sw = ((-2.45, -.95), (.75, 2.25))
    for sx in (-1, 1): m.prism(run(-L+T, L-T, H), *sorted((sx*W, sx*(W-T))), 'X', BR, [win(*q) for q in sw])
    def frame(a, b, P):                         # timber frame with cross bars, no glass left in it
        for x in (a, (a+b)/2-.03, b-.06): P(x, x+.06, 1.25, 2.65)
        for z in (1.25, 1.95, 2.59): P(a, b, z, z+.06)
    frame(.2, 2.1, lambda a, b, c, d: m.box(a, b, -L+.1, -L+.18, c, d, 'Wood'))
    for sx in (-1, 1):
        for q in sw: frame(*q, lambda a, b, c, d: m.box(*sorted((sx*(W-.1), sx*(W-.18))), a, b, c, d, 'Wood')); m.box(*sorted((sx*(W-.1), sx*(W+.1))), q[0]-.15, q[1]+.15, 1.12, 1.25, 'Stone')
        for sy in (-1, 1): m.box(*sorted((sx*(W-.35), sx*(W+.1))), *sorted((sy*(L-.35), sy*(L+.1))), -.2, H, 'StoneBrick')
    m.box(.05, 2.25, -L-.3, -L+.1, 1.12, 1.25, 'Stone'); m.box(dx-.2, dx+1.3, -L-.08, -L+.1, 2.75, 3.0, 'Stone')
    s = lambda x, y, z, d=0: [(d+a*x, b*y, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.rings([s(W+.14, L+.14, H-.02), s(W+.14, L+.14, H+.16)], 'Stone'); m.rings([s(W+.2, L+.35, H+.12), s(W+.21, L+.36, H+.22), s(W-.55, L-.6, H+1.25), s(.12, .7, H+3.6, .1)], 'RoofSlate')
    for y in (-.6, .6): m.lathe([(.05, H+3.5), (.03, H+4.0), (.08, H+4.08), (.001, H+4.5)], 5, 'Iron', (.1, y))
    m.box(-W+T, W-T, -L+T, L-T, -.1, FL, 'Wood'); m.box(dx, dx+1.1, -L, -L+T, -.1, FL, 'Stone'); m.box(dx-.2, dx+1.3, -L-.6, -L, -.2, FL-.06, 'Stone')
    m.box(-W+T, W-T, -L+T, L-T, H-.12, H-.04, 'Wood')
    for y in (-2.0, 0, 2.0): m.box(-W+T, W-T, y-.09, y+.09, H-.32, H-.1, 'Wood', True)
    m.box(.2, 2.15, -L-.12, -L-.02, 2.95, 3.4, 'Wood', True); text(m, 'GUARD', .36, 1.18, -L-.12, 3.05, .015, 'Porcelain')
    y0 = -L+.4; m.box(.15, 2.15, y0, y0+.75, .98, 1.05, 'Wood', True)                                       # desk
    for x in (.22, 2.0): m.box(x, x+.08, y0+.05, y0+.7, FL, .98, 'Wood')
    xf = face(1.75, y0+.7, pi); shell(m, xf, -.25, .25, 0, .6, FL+.06, .98, 'Wood', (), (.52, .75))
    for q, (a, b) in enumerate(((FL+.08, .51), (.53, .74), (.76, .96))): drawer(xf, f'GuardDesk_{q+1}', -.24, .24, a, b, 0, .5, fill=loose)
    def chair(x, y, a):
        m.xf = Matrix.Translation((x, y, FL))@Matrix.Rotation(a, 4, 'Z'); m.box(-.23, .23, -.23, .23, .46, .51, 'Wood')
        for i in (-.2, .16):
            for j in (-.2, .16): m.box(i, i+.045, j, j+.045, 0, .46 if j < 0 else 1.05, 'Wood')
        m.box(-.2, .2, .165, .2, .72, 1.0, 'Wood', True); m.xf = Matrix()
    chair(1.0, -2.25, .4)
    m.box(-.9, .9, .0, 2.4, FL, FL+.012, 'Cloth'); m.box(-.45, .45, .75, 1.65, .86, .92, 'Wood', True)       # table, cards
    for x in (-.42, .36):
        for y in (.78, 1.56): m.box(x, x+.06, y, y+.06, FL, .86, 'Wood')
    for i, (x, y) in enumerate(((-.3, .9), (-.18, .98), (-.05, .88), (.2, 1.4), (.1, 1.48))): m.box(x, x+.07, y, y+.1, .92, .924+.001*i, 'Paper')
    m.lathe([(.04, .92), (.04, 1.1), (.015, 1.16), (.015, 1.24)], 8, 'BottleGlass', (.32, .88)); chair(-.05, 2.0, .15); chair(.1, .35, pi+.3)
    m.box(-.8, .8, L-T-.05, L-T, 1.55, 2.25, 'Wood', True)                                                  # key board
    for i in range(6): x = -.62+i*.24; m.box(x, x+.02, L-T-.1, L-T-.04, 2.05, 2.07, 'Iron'); (i != 3) and m.box(x-.02, x+.04, L-T-.085, L-T-.07, 1.85-.03*(i % 2), 2.06, 'Chrome')
    px, py = 1.95, 3.0; m.lathe([(.24, FL), (.26, FL+.1), (.26, .85), (.2, .95), (.07, .98), (.07, H+2.6), (.12, H+2.62), (.1, H+2.8)], 8, 'Iron', (px, py)); m.box(px-.1, px+.1, py-.28, py-.23, .4, .65, 'Rubber')  # stove
    for i in range(5): m.box(1.05+.13*(i % 3), 1.16+.13*(i % 3), 2.85, 3.4, FL+.12*(i//3), FL+.11+.12*(i//3), 'Bark')   # firewood
    x0, c0 = -W+T+.03, 1.2; m.box(x0, x0+.95, c0, c0+2.1, .5, .58, 'Wood'); m.box(x0+.02, x0+.93, c0+.02, c0+2.08, .58, .72, 'Cloth')   # cot; the pillow is a separate object
    for x in (x0+.02, x0+.87):
        for y in (c0+.02, c0+2.02): m.box(x, x+.06, y, y+.06, FL, .9, 'Iron')
    for i in range(2):                          # lockers
        y = -.7+i*.62; X = W-T; xf = face(X-.5, y+.3, -pi/2); shell(m, xf, -.3, .3, 0, .5, FL, 2.05, 'Iron', (), (1.72,))
        def vents(d, q, w, h): [d.box(*q(w*.25, w*.75), -.03, -.022, z, z+.02, 'Rubber') for z in (h-.36, h-.29, h-.22, .2, .27)]
        cdoor(xf, f'Locker_{i+1}', -.285, .285, FL+.03, 2.03, 0, i == 0, 'CarPaintCream', 'Chrome', vents)
        m.box(X-.27, X-.25, y+.02, y+.58, 1.62, 1.64, 'Iron')
        if i == 0: m.tube([(X-.26, y+.3, 1.645), (X-.26, y+.3, 1.60), (X-.26, y+.3, 1.585)], [.004]*3, 5, 'Iron')      # hanger; Guardroom_Coat_2 hangs from it
    m.box(-W+T, -W+T+.05, -.75, .55, 1.75, 1.87, 'Wood', True)                                              # coat hooks; Guardroom_Coat_1 hangs from the second
    for i in range(4): m.box(-W+T+.05, -W+T+.13, -.6+i*.33, -.575+i*.33, 1.78, 1.8, 'Iron')
    retint(m, BR, lambda p: 'PlasterCream' if abs(p.x) < W-T and abs(p.y) < L-T and 0 < p.z < H else None, 'Fieldstone'); body = m.mesh('Guardroom_Body'); d = M(); d.box(.02, 1.08, -.035, .035, FL+.02, 2.73, 'Wood')
    for z in (.5, 1.4, 2.3): d.box(.02, .9, -.05, .05, z, z+.08, 'Iron')
    d.box(.94, 1.0, -.1, .1, 1.3, 1.36, 'Chrome'); soft = [place(coat('Guardroom_Coat_1', 3, 1.08), -W+T+.055, -.258, 1.80, pi/2), place(coat('Guardroom_Coat_2', 8, .92, .82), W-T-.17, -.4, 1.60, -pi/2), place(pillow('Guardroom_Pillow'), x0+.475, c0+1.80, .72, .05)]
    export('Guardroom', take()+soft+[obj(body), obj(d.mesh('Guardroom_Door'), loc=(dx, -L+.16, 0))])

# ---------------------------------------------------------------- grave keepsakes: small, faded, each one different (pivot: ground centre)
def keepsakes():
    R = random.Random(77)
    def blob(m, c, r, mat, n=7):
        k = 5; m.rings([[(c[0]+r[0]*sin(pi*j/k)*cos(2*pi*i/n), c[1]+r[1]*sin(pi*j/k)*sin(2*pi*i/n), c[2]-r[2]*cos(pi*j/k)) for i in range(n)] for j in [.35, 1, 2, 3, 4, 4.65]], mat)
    def bloom(m, p, r, mat, droop=0):           # shrivelled flower head
        x = m.xf.copy(); m.xf = x@Matrix.Translation(p)@Matrix.Rotation(droop, 4, 'X'); n = 7
        m.rings([[(r*q*(R.uniform(.7, 1.15) if w else 1)*cos(2*pi*i/n), r*q*(R.uniform(.7, 1.15) if w else 1)*sin(2*pi*i/n), r*z) for i in range(n)] for q, z, w in ((.2, -.5, 0), (.8, 0, 0), (1, .55, 1), (.5, .35, 0), (.1, .5, 0))], mat); m.xf = x
    def leafy(m, p, d, l):
        p, d = V(p), V(d); c = p+d*l*.5; w = d.cross(V((0, 0, 1))).normalized()*l*.2; m.add([p, c+w, p+d*l, c-w, c+V((0, 0, .008)), c-V((0, 0, .004))], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]], 'StemDead')
    def out(name, m, b=0): export('Keepsake_'+name, [obj(m.mesh('Keepsake_'+name, b))])
    m = M(); m.xf = Matrix.Translation((0, 0, .07))@Matrix.Rotation(radians(-84), 4, 'X')      # wrapped rose bouquet lying down
    m.lathe([(.035, -.25), (.05, -.1), (.13, .12), (.12, .12), (.03, -.05)], 8, 'Paper')
    for i in range(7): a = i*.9; q = .075*(i > 0); m.tube([(0, 0, -.33), (q*cos(a)*.6, q*sin(a)*.6, 0), (q*cos(a), q*sin(a), .16+.03*(i % 3))], [.005]*3, 4, 'StemDead'); bloom(m, (q*cos(a), q*sin(a), .17+.03*(i % 3)), .038, 'PetalDead', .3)
    out('RoseBouquet', m)
    m = M(); m.lathe([(.05, 0), (.075, .04), (.08, .14), (.045, .22), (.055, .26), (.045, .26), (.03, .2)], 9, 'Porcelain')   # vase of drooping lilies
    for i in range(5): a = i*1.3; c, s_ = cos(a), sin(a); m.tube([(0, 0, .15), (.04*c, .04*s_, .36), (.12*c, .12*s_, .42), (.18*c, .18*s_, .33+.02*i)], [.006, .005, .005, .004], 4, 'StemDead'); m.xf = Matrix.Translation((.18*c, .18*s_, .31+.02*i))@Matrix.Rotation(pi, 4, 'X'); bloom(m, (0, 0, 0), .04, 'PetalPale'); m.xf = Matrix(); leafy(m, (.03*c, .03*s_, .28), (c*.6, s_*.6, .5), .16)
    out('LilyVase', m)
    m = M(); m.xf = Matrix.Translation((0, 0, .26))@Matrix.Rotation(radians(72), 4, 'X'); n = 14     # wreath propped up
    m.tube([(.2*cos(2*pi*i/n), .2*sin(2*pi*i/n), 0) for i in range(n+1)], [.035]*(n+1), 5, 'StemDead')
    for i in range(22): a = i*.29; leafy(m, (.2*cos(a), .2*sin(a), .02), (cos(a+1.2)*.8, sin(a+1.2)*.8, .4), R.uniform(.07, .12))
    for a in (3.9, 4.4, 5.0, 5.5): bloom(m, (.2*cos(a), .2*sin(a), .045), .042, 'PetalDead' if a < 4.5 else 'PetalPale')
    m.xf = Matrix(); m.box(-.02, .02, .06, .1, 0, .3, 'Wood'); out('Wreath', m)
    m = M(); m.lathe([(.07, 0), (.1, .15), (.115, .15), (.115, .18), (.095, .18), (.09, .15)], 9, 'ToyRed'); m.lathe([(.088, .13), (.02, .16)], 9, 'Gravel')
    for i in range(6): a = i*1.05; m.tube([(0, 0, .15), (.05*cos(a), .05*sin(a), .3), (.14*cos(a), .14*sin(a), .24+.03*(i % 2))], [.006, .005, .002], 4, 'StemDead'); (i % 2) and bloom(m, (.14*cos(a), .14*sin(a), .27), .028, 'PetalPale', 2.2)
    out('DeadPlantPot', m)
    m = M(); m.tube([(-.2, 0, .012), (0, .02, .014), (.17, 0, .02)], [.006]*3, 4, 'StemDead'); m.xf = Matrix.Translation((.19, 0, .035))@Matrix.Rotation(radians(80), 4, 'Y'); bloom(m, (0, 0, 0), .045, 'PetalDead'); m.xf = Matrix(); leafy(m, (-.03, .015, .015), (.5, .7, .1), .09)
    for x, y in ((.12, -.09), (.22, .08), (.05, -.05)): blob(m, (x, y, .006), (.02, .014, .005), 'PetalDead', 5)
    out('SingleRose', m)
    m = M(); P_ = 'Plush'; m.xf = Matrix.Rotation(radians(-10), 4, 'X')@Matrix.Rotation(radians(7), 4, 'Y'); blob(m, (0, 0, .13), (.1, .085, .12), P_); blob(m, (0, -.02, .3), (.085, .08, .08), P_); blob(m, (0, -.095, .28), (.035, .03, .028), 'Paper', 6); blob(m, (0, -.125, .29), (.011, .009, .009), 'Leather', 5)
    for s_ in (-1, 1): blob(m, (s_*.068, 0, .37), (.032, .018, .032), P_, 6); blob(m, (s_*.1, -.045, .165), (.04, .075, .045), P_, 6); blob(m, (s_*.065, -.105, .055), (.047, .1, .047), P_, 6)
    blob(m, (-.032, -.092, .32), (.01, .008, .01), 'Leather', 5); m.box(.022, .044, -.097, -.088, .318, .322, 'Leather'); m.box(.031, .035, -.097, -.088, .309, .331, 'Leather'); out('TeddyBear', m)   # one button eye missing
    m = M(); m.box(-.055, .055, -.13, .13, .03, .075, 'ToyBlue'); m.box(-.045, .045, -.05, .08, .075, .12, 'ToyBlue'); m.box(-.047, .047, -.035, .065, .083, .108, 'Leather')
    for x, y in ((-1, -.08), (1, -.08), (1, .08)): m.xf = Matrix.Translation((x*.06, y, .03))@Matrix.Rotation(pi/2, 4, 'Y'); m.lathe([(.03, -.012), (.03, .012)], 8, 'Leather'); m.xf = Matrix()
    out('ToyCar', m, .006)
    m = M()
    for x, y, z, a, k in ((-.06, 0, 0, .2, 'ToyRed'), (.055, .03, 0, -.35, 'ToyBlue'), (0, .01, .1, .5, 'ToyYellow'), (.05, -.13, 0, .9, 'Wood')): m.xf = Matrix.Translation((x, y, z))@Matrix.Rotation(a, 4, 'Z'); m.box(-.048, .048, -.048, .048, 0, .096, k); text(m, {'ToyRed': 'A', 'ToyBlue': 'M', 'ToyYellow': 'E', 'Wood': 'Y'}[k], .085, 0, -.048, .02, .002, 'Porcelain')
    m.xf = Matrix(); out('AlphabetBlocks', m)
    m = M(); blob(m, (0, 0, .11), (.05, .09, .055), 'ToyYellow'); blob(m, (0, -.07, .19), (.04, .042, .04), 'ToyYellow'); m.rings([[(-.02, -.1, .18), (.02, -.1, .18), (.02, -.1, .195), (-.02, -.1, .195)], [(-.018, -.145, .178), (.018, -.145, .178), (.018, -.145, .186), (-.018, -.145, .186)]], 'ToyRed'); m.box(-.045, .045, -.09, .09, .04, .06, 'Wood')
    for x in (-1, 1):
        for y in (-.06, .06): m.xf = Matrix.Translation((x*.052, y, .032))@Matrix.Rotation(pi/2, 4, 'Y'); m.lathe([(.032, -.008), (.032, .008)], 8, 'ToyRed'); m.xf = Matrix()
    m.tube([(0, -.09, .05), (.05, -.2, .012), (-.03, -.3, .008)], [.003]*3, 3, 'Paper'); out('PullAlongDuck', m)
    m = M(); m.xf = Matrix.Translation((0, 0, .02))@Matrix.Rotation(radians(-14), 4, 'X'); m.lathe([(.12, 0), (.1, .06), (.045, .17), (.04, .22), (.02, .235)], 9, 'Cloth'); blob(m, (0, 0, .29), (.055, .052, .062), 'Porcelain', 8); blob(m, (0, .015, .315), (.062, .056, .056), 'Leather', 8)   # porcelain doll
    for s_ in (-1, 1): m.tube([(s_*.04, 0, .2), (s_*.09, -.03, .14), (s_*.08, -.08, .1)], [.016, .013, .011], 5, 'Porcelain'); m.tube([(s_*.035, -.05, .02), (s_*.04, -.19, .015)], [.017, .014], 5, 'Porcelain'); blob(m, (s_*.02, -.049, .295), (.009, .006, .009), 'Leather', 5)
    m.xf = Matrix(); out('PorcelainDoll', m)
    m = M(); n = 10; R0 = .11; k = 6                                                      # beach ball in faded panels
    for i in range(n): a0, a1 = 2*pi*i/n, 2*pi*(i+1)/n; m.add([(0, 0, R0)]+[(R0*sin(pi*j/k)*cos(a)*.98, R0*sin(pi*j/k)*sin(a)*.98, R0+R0*cos(pi*j/k)*-1*.92) for j in range(k+1) for a in (a0, a1)], [[1+2*j, 2+2*j, 4+2*j, 3+2*j] for j in range(k)]+[[0, 1+2*j, 3+2*j] for j in range(k)]+[[0, 4+2*j, 2+2*j] for j in range(k)], ('ToyRed', 'Porcelain')[i % 2])
    out('Ball', m)
    m = M(); m.box(-.04, .04, -.11, .09, .03, .055, 'ToyRed'); m.box(-.045, .045, .0, .09, .055, .15, 'ToyRed'); m.box(-.055, .055, -.01, .1, .15, .165, 'ToyBlue'); m.xf = Matrix.Translation((0, -.055, .088))@Matrix.Rotation(pi/2, 4, 'X'); m.lathe([(.036, -.055), (.036, .06)], 9, 'ToyBlue'); m.xf = Matrix(); m.lathe([(.014, .115), (.014, .15), (.022, .17)], 7, 'Leather', (0, -.08))
    for x in (-1, 1):
        for y in (-.075, -.01, .06): m.xf = Matrix.Translation((x*.047, y, .03))@Matrix.Rotation(pi/2, 4, 'Y'); m.lathe([(.029, -.007), (.029, .007)], 8, 'ToyYellow'); m.xf = Matrix()
    out('ToyTrain', m)
    m = M(); m.tube([(0, 0, -.1), (.02, 0, .52)], [.008, .008], 5, 'Wood')
    for i in range(4): m.xf = Matrix.Translation((.02, -.018, .5))@Matrix.Rotation(pi/2*i+.3, 4, 'Y'); m.add([(0, 0, 0), (.13, -.004, 0), (.12, -.035, .06), (.01, -.004, .1), (.01, .004, .1), (.12, -.028, .062), (.13, .003, 0), (0, .006, 0)], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 7, 6, 1], [1, 6, 5, 2], [2, 5, 4, 3], [3, 4, 7, 0]], ('ToyRed', 'ToyYellow')[i % 2])
    m.xf = Matrix(); blob(m, (.02, -.035, .5), (.013, .013, .013), 'Chrome', 5); out('Pinwheel', m)
    m = M()
    for x, y, r_, h in ((-.05, 0, .032, .13), (.03, .03, .028, .07), (.03, -.06, .035, .045)): m.lathe([(r_*1.5, 0), (r_*1.3, .012), (r_, .02), (r_*.96, h), (r_*.5, h-.012)], 8, 'Paper', (x, y)); m.tube([(x, y, h-.015), (x+.004, y, h+.018)], [.003, .002], 4, 'Leather')
    out('BurntCandles', m)
    m = M(); m.xf = Matrix.Translation((0, 0, .003))@Matrix.Rotation(radians(-16), 4, 'X'); m.prism([(-.095, 0), (.095, 0), (.095, .25), (-.095, .25)], -.01, .012, 'Y', 'Wood', [[(-.07, .025), (.07, .025), (.07, .225), (-.07, .225)]]); m.box(-.072, .072, -.002, .008, .023, .227, 'Paper'); m.prism([(-.05, .03), (.05, .03), (.04, .085), (.017, .1), (-.017, .1), (-.04, .085)], -.004, .0, 'Y', 'Leather'); m.prism([(.026*cos(2*pi*i/9), .132+.034*sin(2*pi*i/9)) for i in range(9)], -.005, 0, 'Y', 'Leather')
    m.xf = Matrix(); m.box(-.012, .012, .01, .08, 0, .012, 'Wood'); out('PhotoFrame', m)
    m = M(); L_ = [(.036, 0), (.038, .02), (.038, .17), (.014, .22), (.013, .29), (.016, .295), (.016, .305)]; m.lathe(L_, 8, 'BottleGlass'); m.lathe([(.0385, .06), (.0385, .13)], 8, 'Paper'); m.xf = Matrix.Translation((.05, -.12, .038))@Matrix.Rotation(1.0, 4, 'Z')@Matrix.Rotation(pi/2, 4, 'X'); m.lathe(L_, 8, 'BottleGlass'); m.xf = Matrix(); out('OldBottles', m)
    m = M(); m.lathe([(.075, 0), (.08, .02), (.06, .05)], 8, 'Iron'); m.lathe([(.045, .05), (.055, .12), (.045, .2)], 8, 'LampGlass'); m.lathe([(.06, .2), (.065, .22), (.03, .27), (.015, .3)], 8, 'Iron')
    for a in range(4): x, y = .062*cos(a*pi/2), .062*sin(a*pi/2); m.box(x-.005, x+.005, y-.005, y+.005, .03, .21, 'Iron')
    m.tube([(.06*cos(a), 0, .27+.09*sin(a)) for a in [pi*i/8 for i in range(9)]], [.005]*9, 4, 'Iron'); out('Lantern', m)
    m = M()
    for z, a, k, w in ((0, .1, 'Leather', .1), (.036, -.25, 'ToyBlue', .09), (.068, .3, 'ToyRed', .08)): m.xf = Matrix.Translation((0, 0, z))@Matrix.Rotation(a, 4, 'Z'); m.box(-w, w, -w*.72, w*.72, 0, .034, k); m.box(-w+.006, w+.002, -w*.72+.004-.008, w*.72+.004, .005, .029, 'Paper')
    m.xf = Matrix(); out('OldBooks', m)
    m = M()
    for x, a in ((-.07, .15), (.07, -.1)): m.xf = Matrix.Translation((x, 0, 0))@Matrix.Rotation(a, 4, 'Z'); m.rings([[(u*w, y+v*l, z) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, y, l, z in ((.045, -.02, .135, 0), (.045, -.02, .135, .025), (.042, .0, .11, .07), (.04, .06, .055, .11), (.045, .065, .06, .25), (.036, .065, .05, .25), (.03, .065, .045, .15))], 'Leather')
    m.xf = Matrix(); out('WornBoots', m)
    m = M(); m.xf = Matrix.Rotation(radians(8), 4, 'Y'); m.lathe([(.17, .012), (.175, .02), (.1, .03), (.095, .1), (.085, .135), (.03, .12)], 12, 'Leather'); m.lathe([(.102, .03), (.099, .055)], 12, 'PetalDead'); m.xf = Matrix(); out('OldHat', m)
    m = M(); m.box(-.075, .075, -.055, .055, 0, .07, 'Wood'); m.xf = Matrix.Translation((0, .055, .07))@Matrix.Rotation(radians(68), 4, 'X'); m.box(-.075, .075, -.11, 0, 0, .018, 'Wood') ; m.xf = Matrix(); m.box(-.06, .06, -.04, .04, .068, .073, 'PetalDead'); m.lathe([(.02, .073), (.008, .1), (.016, .115), (.002, .14)], 7, 'Porcelain'); m.tube([(.075, 0, .035), (.1, 0, .035), (.1, 0, .06)], [.004]*3, 4, 'Chrome'); out('MusicBox', m)
    m = M(); m.xf = Matrix.Translation((0, 0, .035))@Matrix.Rotation(radians(6), 4, 'X'); V8 = [(.09*sin(2*pi*i/16)*(.72 if i in (4, 12, 3, 13) else 1)*(.8 if i < 4 or i > 12 else 1), .17*-cos(2*pi*i/16)) for i in range(16)]   # violin with snapped strings
    m.prism(V8, -.03, .02, 'Z', 'Wood'); m.box(-.014, .014, -.38, -.13, .005, .028, 'Leather'); m.box(-.02, .02, -.44, -.38, 0, .025, 'Wood'); m.box(-.03, .03, .03, .038, .02, .045, 'Wood'); m.tube([(.01, .04, .045), (.03, -.1, .08), (.07, -.16, .05)], [.0015]*3, 3, 'Chrome'); m.xf = Matrix(); out('BrokenViolin', m)

if not ONLY: SC = (1.15, 1.15, 1.4); stones(); SC = (1, 1, 1)
for n, o, s in (('Straight', 'NS', 1), ('Corner', 'SE', 2), ('TJunction', 'NES', 3), ('Crossing', 'NESW', 4), ('End', 'S', 6)): pave(n, o, s)
# ---------------------------------------------------------------- demonic church: nave furniture, hidden crypt
def skull(m, x, y, z, s=1, rz=0, tilt=0):       # human skull about 0.2 m, faces -Y, rests on z
    o = m.xf; m.xf = o@Matrix.Translation((x, y, z))@Matrix.Rotation(rz, 4, 'Z')@Matrix.Rotation(tilt, 4, 'X')@Matrix.Scale(s, 4)
    m.rings([[(w*cos(2*pi*i/8), c+d*sin(2*pi*i/8), h) for i in range(8)] for w, d, c, h in ((.035, .04, -.05, .0), (.055, .075, -.02, .035), (.07, .095, .0, .09), (.075, .1, .005, .13), (.055, .075, .01, .175), (.008, .01, .01, .195))], 'Bone')
    m.box(-.04, .04, -.105, -.03, -.005, .035, 'Bone')
    for sx in (-1, 1): m.box(*sorted((sx*.012, sx*.05)), -.103, -.06, .075, .112, 'Rubber')
    m.box(-.01, .01, -.106, -.06, .048, .066, 'Rubber')
    for i in range(5): m.box(-.032+i*.0135, -.0305+i*.0135, -.1065, -.1, -.002, .026, 'Rubber')
    m.xf = o
def candle(m, x, y, z, h=.16, r=.03):           # flame uses LampGlass, linked to the glowing material in Unity
    m.lathe([(r*1.7, z), (r*1.25, z+.015), (r, z+.03), (r*.9, z+h), (.003, z+h-.01)], 7, 'Porcelain', (x, y)); m.lathe([(.002, z+h), (.013, z+h+.025), (.009, z+h+.05), (.001, z+h+.085)], 5, 'LampGlass', (x, y))
def candles(m, x, y, z, n, spread, R):
    for _ in range(n): candle(m, x+R.uniform(-spread, spread), y+R.uniform(-spread, spread), z, R.uniform(.06, .24), R.uniform(.022, .038))
def chain(m, x, y, z0, z1):
    n = max(2, int((z1-z0)/.09))
    for i in range(n): z = z0+(z1-z0)*i/n; m.box(x-(.022 if i % 2 else .007), x+(.022 if i % 2 else .007), y-(.007 if i % 2 else .022), y+(.007 if i % 2 else .022), z, z+.105, 'Iron')
def invcross(m, x, y, z, h, t=.16):             # upside-down cross; z = its lowest point, below the crossbar
    m.box(x-t/2, x+t/2, y-t/2, y+t/2, z, z+h, 'Wood'); m.box(x-h*.31, x+h*.31, y-t/2-.01, y+t/2+.01, z+h*.24, z+h*.24+t, 'Wood', True)
def acolyte(m, x, y, z, rz, s=1):               # kneeling hooded figure, faces -Y, empty hood
    o = m.xf; m.xf = o@Matrix.Translation((x, y, z))@Matrix.Rotation(rz, 4, 'Z')@Matrix.Scale(s, 4); n = 11
    R = random.Random(int(x*100+y*10)); wob = [R.uniform(.93, 1.07) for _ in range(n)]
    ring = lambda w, d, c, h: [(w*wob[i]*cos(2*pi*i/n), c+d*wob[i]*sin(2*pi*i/n), h) for i in range(n)]
    m.rings([ring(.36, .50, .10, 0), ring(.34, .46, .10, .10), ring(.28, .34, .10, .34), ring(.25, .22, .02, .60), ring(.27, .20, -.05, .82), ring(.15, .15, -.12, .94)], 'Leather')
    m.rings([ring(.15, .17, -.15, .90), ring(.165, .19, -.17, 1.02), ring(.15, .18, -.17, 1.14), ring(.09, .12, -.13, 1.24), ring(.01, .02, -.08, 1.30)], 'Leather')
    m.prism([(.098*cos(2*pi*i/9), 1.05+.12*sin(2*pi*i/9)) for i in range(9)], -.365, -.30, 'Y', 'Rubber')
    for sx in (-1, 1): m.tube([(sx*.25, -.03, .78), (sx*.27, -.24, .56), (sx*.05, -.40, .68)], [.085, .08, .06], 6, 'Leather')
    m.box(-.05, .05, -.46, -.38, .64, .80, 'Bone'); m.xf = o
def church_props():                             # stands on the nave floor; same origin as the church, real metres
    m = M(); FL = .3*CH[2]; R = random.Random(66)
    def pew(x, y, rz=0, tip=0, w=2.5):
        m.xf = Matrix.Translation((x, y, FL+(.0 if not tip else .24)))@Matrix.Rotation(rz, 4, 'Z')@Matrix.Rotation(tip, 4, 'X'); a = w/2
        m.box(-a, a, -.22, .2, .42, .47, 'Wood', True); m.prism([(.17, .45), (.21, .45), (.30, .98), (.26, .98)], -a, a, 'X', 'Wood', swap=True)
        for x_ in (-a, a-.07): m.prism([(-.26, 0), (.28, 0), (.33, 1.02), (.22, 1.02), (.15, .62), (-.26, .6)], x_, x_+.07, 'X', 'Wood')
        m.xf = Matrix()
    for i, y in enumerate((-1.9, -.6, .7, 2.0, 3.3)):   # facing the altar (+Y), so turned half round
        for sx in (-1, 1):
            k = (i, sx)
            if k == (1, 1): pew(sx*2.6, y, pi+.5, 1.45)
            elif k == (2, -1): pew(sx*2.9, y+.1, pi-.32)
            elif k == (4, 1): pew(sx*2.9, y+.2, pi+.22, -1.5)
            elif k == (3, -1): continue
            else: pew(sx*2.45, y, pi+R.uniform(-.05, .05))
    for i in range(7): m.xf = Matrix.Translation((-2.5+R.uniform(-1, .9), 2.1+R.uniform(-.4, .4), FL+.02+.02*i))@Matrix.Rotation(R.uniform(0, 3), 4, 'Z'); m.box(-.5, .5, -.05, .05, 0, .035, 'Wood', True)   # a smashed one
    m.xf = Matrix()
    # altar on two steps, player can walk round the back of it
    m.box(-2.0, 2.0, 5.9, 7.7, FL-.02, FL+.16, 'Stone'); m.box(-1.0, 1.0, 6.75, 7.4, FL+.16, FL+.98, 'ChurchBrick'); m.box(-1.25, 1.25, 6.6, 7.55, FL+.98, FL+1.12, 'Stone')
    z = FL+1.12; m.box(-.55, .55, 6.57, 7.58, z, z+.012, 'Cloth'); m.box(-.55, .55, 6.565, 6.585, z-.5, z+.012, 'Cloth')
    skull(m, 0, 7.18, z+.012, 1.25)       # at the back: the chalices stand along the front
    for x in (-1.0, -.8, .82, 1.03): candles(m, x, 7.1, z, 3, .1, R)
    for sx in (-1, 1):                          # standing candelabra
        for y in (6.3, 4.9):
            x = sx*(1.75 if y > 5 else 1.35); b = FL+(.16 if y > 5 else 0); m.lathe([(.2, b), (.17, b+.05), (.025, b+.1), (.025, b+1.3)], 8, 'Iron', (x, y)); m.tube([(x-.26, y, b+1.42), (x-.2, y, b+1.24), (x, y, b+1.2), (x+.2, y, b+1.24), (x+.26, y, b+1.42)], [.015]*5, 5, 'Iron')
            for q, h in ((-.26, 1.42), (0, 1.3), (.26, 1.42)): m.lathe([(.05, b+h-.01), (.06, b+h+.01)], 7, 'Iron', (x+q, y)); candle(m, x+q, y, b+h, R.uniform(.12, .22), .025)
    # great cross hung upside down over the altar from the roof truss
    top = 5.0*CH[2]; invcross(m, 0, 6.48, 2.8, 3.7, .3)
    for sx in (-1, 1): chain(m, sx*.07, 6.48, 6.45, top+.1)
    for sx, y in ((-1, 7.9), (1, 8.3), (-1, -3.7), (1, -3.6)):      # skulls heaped in the corners
        for i in range(12): a = R.uniform(0, 1.57); q = R.uniform(0, .55); skull(m, sx*(4.16-q*cos(a)), y+(.3 if y > 0 else 0)+q*sin(a)*(-1 if y > 0 else 1), FL+max(0, .3-q*.62)*R.uniform(.3, 1), R.uniform(.85, 1.1), R.uniform(0, 6.28), R.uniform(-.4, .4))
        candles(m, sx*3.4, y, FL, 4, .16, R)
    for y in (-2.6, -1.2, .1, 1.4, 2.7, 4.0):
        for sx in (-1, 1): candles(m, sx*.98, y, FL, R.randint(1, 3), .07, R)
    export('Church_Props', [obj(m.mesh('Church_Props'))])
def crypt():                                    # behind and below the church; same origin as the church, real metres. The room's furniture, its false end wall and the hall behind that are in scene8_rooms.py
    m = M(); BR, PL = 'ChurchBrick', 'PlasterCream'; FL, D = .3*CH[2], -4.4; CE = -1.0; R = random.Random(13)
    y0, ys, n = 9.58, 10.3, 22; rise, tread = (FL-D)/n, .27; ye = ys+n*tread                    # stair head, first step, foot of the stairs
    # ---- stair house and tunnel
    for sx in (-1, 1): m.prism([(y0, -5), (ye+.2, -5), (ye+.2, -.35), (14.6, -.35), (14.6, 1.95), (y0, 2.87)], *sorted((sx*1.0, sx*1.4)), 'X', BR); m.box(*sorted((sx*1.38, sx*1.5)), y0, 14.7, -.3, .3, 'Stone')
    m.box(-1.4, 1.4, 14.2, 14.6, -.2, 1.98, BR); m.box(-1.5, 1.5, 14.58, 14.7, -.2, .3, 'Stone'); m.box(-1.02, 1.02, 14.2, 14.9, -.2, -.03, 'Stone'); m.box(-1.02, 1.02, 14.9, ye+.2, -.62, -.32, 'Stone')   # raised lintel: 1.8 m heads must clear it
    m.prism([(y0, 2.85), (14.8, 1.9), (14.8, 2.08), (y0, 3.05)], -1.6, 1.6, 'X', 'RoofSlate')
    m.box(-1.0, 1.0, y0, ys, -5, FL, 'FloorSlabs')
    for i in range(n): m.box(-1.0, 1.0, ys+i*tread, ys+(i+1)*tread if i < n-1 else ye+.2, -5, FL-(i+1)*rise, 'FloorSlabs')
    for i in (4, 10, 16): z = FL-i*rise+1.15; y = ys+i*tread; sx = 1 if i % 4 else -1; m.box(*sorted((sx*1.0, sx*.86)), y-.12, y+.12, z, z+.05, 'Stone'); candles(m, sx*.93, y, z+.05, 2, .04, R)
    # ---- the caretaker's room, 9 x 6 m, 3.4 m high. Its far end is left open: the false wall stands there, from b to 5 mm past e (level with e they would flicker)
    X, a, b, e = 4.5, ye+.2, ye+6.2, ye+6.495; f = a+.2; door = arcdoor(1.0, D-.2, D+2.0, .75); k0 = len(m.f)
    m.prism([(-X-.4, D-.2)]+door+[(X+.4, D-.2), (X+.4, CE+.3), (-X-.4, CE+.3)], a-.2, f, 'Y', BR)
    for sx in (-1, 1): m.box(*sorted((sx*X, sx*(X+.4))), a, e, D-.2, CE+.3, BR)
    for i in range(k0, len(m.f)):               # brick behind, plaster on the sides that face the room
        P = [m.v[k] for k in m.f[i]]; q = sum(P, V())/len(P)
        if all(abs(p.y-f) < 1e-4 for p in P) or all(abs(abs(p.x)-X) < 1e-4 for p in P): m.m[i] = PL
    m.box(-X-.2, X+.2, a, e, D-.3, D, 'FloorBoards'); m.box(-X-.2, X+.2, a-.1, e, CE, CE+.35, PL); m.box(-1.0, 1.0, a-.03, f, D-.1, D+.012, 'Wood', True)      # floor, ceiling, doorstep
    m.prism(arcdoor(1.0, D-.01, D+2.0, .75)+arcdoor(1.13, D-.01, D+2.0, .88)[::-1], f-.01, f+.03, 'Y', 'Wood')      # casing round the arch
    for q in ((-X, -1.13), (1.13, X)): room_trim(m, *q, f, 'Y', 1)
    for sx in (-1, 1): room_trim(m, f, e, sx*X, 'X', -sx)
    for y in (17.62, 19.02, 20.42, 21.82):      # beams on wooden brackets
        m.box(-X-.05, X+.05, y-.095, y+.095, CE-.21, CE+.02, 'Wood', True)
        for sx in (-1, 1): m.prism([(sx*(X+.02), CE-.2), (sx*(X-.34), CE-.2), (sx*(X-.29), CE-.27), (sx*(X-.09), CE-.43), (sx*(X-.05), CE-.58), (sx*(X+.02), CE-.6)], y-.055, y+.055, 'Y', 'Wood')
    x, y, z = X, 19.72, CE-.98                  # iron vent, high in the side wall
    for q in ((-.2, .2, -.14, -.11), (-.2, .2, .11, .14), (-.2, -.17, -.11, .11), (.17, .2, -.11, .11)): m.box(x-.022, x+.01, y+q[0], y+q[1], z+q[2], z+q[3], 'Iron')
    m.box(x-.006, x+.01, y-.18, y+.18, z-.12, z+.12, 'Rubber')
    for i in range(6): t = z-.092+i*.036; m.prism([(x-.004, t+.012), (x-.018, t-.008), (x-.015, t-.011), (x-.001, t+.009)], y-.175, y+.175, 'Y', 'Iron')
    for q in (-.185, .185):
        for t in (-.125, .125): m.box(x-.027, x-.02, y+q-.006, y+q+.006, z+t-.006, z+t+.006, 'Chrome')
    export('Church_Crypt', [obj(room_plaster(m.mesh('Church_Crypt')))])
    m = M()                                     # 20 x 10 m ground, with a hole where the stairs go down; pivot at the church's
    hx, h0, h1, A, B_ = 1.2, 9.4, 14.4, 4.7, 14.7
    for q in ((-10, -hx, A, B_), (hx, 10, A, B_), (-hx, hx, A, h0), (-hx, hx, h1, B_)): m.add([(q[0], q[2], 0), (q[1], q[2], 0), (q[1], q[3], 0), (q[0], q[3], 0)], [[0, 1, 2, 3]], 'Grass')
    export('Ground_ChurchCrypt', [obj(m.mesh('Ground_ChurchCrypt', recalc=False, flat_uv=True))])
def skull_stake():                              # goat skull on a pole, for the back of the graveyard
    m = M(); m.tube([(0, 0, -.35), (.02, .01, .8), (-.01, 0, 1.85)], [.055, .05, .035], 6, 'Wood'); z = 1.8
    m.rings([[(w*cos(2*pi*i/8), c, z+h+t*sin(2*pi*i/8)) for i in range(8)] for w, t, c, h in ((.02, .02, .13, .06), (.09, .09, .08, .05), (.10, .09, -.02, .04), (.07, .06, -.14, -.03), (.045, .04, -.28, -.10), (.02, .015, -.33, -.12))], 'Bone')
    for sx in (-1, 1):
        m.box(*sorted((sx*.05, sx*.10)), -.09, -.04, z+.02, z+.07, 'Rubber'); m.tube([(sx*.05, .03, z+.1), (sx*.17, .09, z+.27), (sx*.36, .15, z+.31), (sx*.48, .10, z+.18), (sx*.47, .0, z+.08)], [.035, .034, .028, .018, .004], 6, 'Bone')
    m.box(-.33, .33, -.03, .03, 1.3, 1.36, 'Wood', True)
    for x, l in ((-.28, .4), (-.1, .25), (.2, .5)): m.tube([(x, -.03, 1.32), (x+.02, -.04, 1.32-l)], [.008, .006], 4, 'Leather'); m.box(x-.02, x+.05, -.055, -.03, 1.22-l, 1.33-l, 'Bone')
    export('Skull_Stake', [obj(m.mesh('Skull_Stake'))])

# ---------------------------------------------------------------- ruined walls, family tomb (pivot: ground, centre; run along X)
def ruins():
    for name, seed, prof in (('Wall_Ruined_A', 21, (2.6, 2.6, 2.4, 2.6, 2.6, 2.2, 2.4, 2.6)), ('Wall_Ruined_B', 22, (2.6, 2.4, 2.0, 1.7, 1.5, 1.8, 2.2, 2.6)),
                             ('Wall_Ruined_C', 23, (1.5, 2.0, 2.4, 2.6, 2.6, 2.4, 2.1, 1.6)), ('Wall_Ruined_Short', 24, (1.8, 2.5, 2.6, 2.0))):      # A, B: between lanes. C, Short: stand alone, crumbling at the ends
        R = random.Random(seed); m = M(); top = []; e = len(prof)*.2525
        for i, h in enumerate(prof): x = -e+i*.505; top += [(x, h+R.uniform(-.06, .06)), (x+.505, h+R.uniform(-.06, .06))]
        m.prism([(-e, -.4), (e, -.4)]+top[::-1], -.21, .21, 'Y', 'StoneBrick'); m.box(-e, e, -.29, .29, -.4, .24, 'Stone')
        for i, h in enumerate(prof):
            if h >= 2.55: x = -e+i*.505; m.box(x+.01, x+.49, -.28, .28, h-.02, h+.12, 'Stone')
        for _ in range(5 if name[-1] == 'A' else len(prof)*2):
            m.xf = Matrix.Translation((R.uniform(-e+.3, e-.3), R.choice((-1, 1))*R.uniform(.3, .62), R.uniform(.02, .1)))@Matrix.Rotation(R.uniform(0, 3), 4, 'Z')@Matrix.Rotation(R.uniform(-.4, .4), 4, 'X'); a, b, c = R.uniform(.09, .2), R.uniform(.07, .13), R.uniform(.05, .1); m.box(-a, a, -b, b, -c, c, 'Stone')
        m.xf = Matrix(); export(name, [obj(m.mesh(name, .012))])
    m = M(); W, L, H = 1.6, 2.1, 2.75           # sealed family tomb, 3.6 x 4.8 m, door faces -Y
    m.box(-W-.2, W+.2, -L-.55, L+.2, -.4, .22, 'Stone'); m.box(-.95, .95, -L-.95, -L-.5, -.4, .1, 'Stone'); m.box(-W, W, -L, L, .2, H, 'Limestone'); m.box(-W-.14, W+.14, -L-.42, L+.14, H, H+.24, 'Stone')
    for sx in (-1, 1):
        m.lathe([(.23, .2), (.23, .34), (.16, .42), (.145, H-.3), (.2, H-.18), (.23, H)], 10, 'Stone', (sx*1.22, -L-.22))
        for sy in (-1, 1): m.box(*sorted((sx*(W-.12), sx*(W+.09))), *sorted((sy*(L-.24), sy*(L+.08))), .2, H, 'Stone')
        m.box(*sorted((sx*.66, sx*.86)), -L-.1, -L+.02, .2, 2.12, 'Stone')
    m.box(-.98, .98, -L-.13, -L+.02, 2.08, 2.34, 'Stone')
    m.prism([(-W-.2, H+.24), (W+.2, H+.24), (0, H+1.2)], -L-.36, L+.08, 'Y', 'Stone')
    for sx in (-1, 1): m.prism([(0, H+1.22), (sx*(W+.34), H+.16), (sx*(W+.34), H+.27), (0, H+1.36)], -L-.52, L+.24, 'Y', 'RoofSlate')
    m.box(-.09, .09, -L-.4, -L-.24, H+1.25, H+2.15, 'Stone'); m.box(-.3, .3, -L-.39, -L-.25, H+1.68, H+1.86, 'Stone')
    m.box(-.66, .66, -L-.03, -L+.02, .2, 2.1, 'Rubber')
    for sx in (-1, 1):
        for x in (.02, .60): m.box(*sorted((sx*x, sx*(x+.05))), -L-.09, -L-.04, .22, 2.08, 'Iron')
        for z in (.24, .95, 1.98): m.box(*sorted((sx*.02, sx*.65)), -L-.085, -L-.045, z, z+.06, 'Iron')
        for i in range(4): x = sx*(.14+i*.13); m.box(x-.013, x+.013, -L-.08, -L-.05, .24, 2.04, 'Iron')
        m.box(*sorted((sx*.04, sx*.64)), -L-.075, -L-.055, .28, .95, 'Iron')
    chain(m, .06, -L-.13, .82, 1.25); chain(m, -.06, -L-.13, .9, 1.25); m.box(-.09, .09, -L-.17, -L-.1, .7, .88, 'Iron')
    export('Mausoleum', [obj(m.mesh('Mausoleum', .015))])
# Other builds of ruined wall. Same length and thickness as the ones above, so any 4 m or 2 m piece can take another's place and keep its collider.
def ruin_walls():
    def lump(m, R, x, y, z, r, mat, squash=.7):         # one rough stone
        a = R.uniform(0, 6.28); k = 6; sx, sy = r*R.uniform(.9, 1.35), r*R.uniform(.75, 1.05); c, s = cos(a), sin(a); rs = []
        for q, h in ((.62, -1), (1, -.25), (.92, .45), (.45, 1)): rs.append([(x+c*u-s*v, y+s*u+c*v, z+h*r*squash+R.uniform(-.1, .1)*r) for u, v in [(sx*q*cos(2*pi*i/k)*R.uniform(.88, 1.1), sy*q*sin(2*pi*i/k)*R.uniform(.88, 1.1)) for i in range(k)]])
        m.rings(rs, mat)
    def fallen(m, R, e, n, mat, r=(.07, .16)):          # stones lying along the foot
        for _ in range(n): q = R.uniform(*r); lump(m, R, R.uniform(-e+.25, e-.25), R.choice((-1, 1))*R.uniform(.36, .6), q*.3, q, mat)
    def bricks(m, R, e, n):                             # single fallen bricks
        for _ in range(n):
            m.xf = Matrix.Translation((R.uniform(-e+.25, e-.25), R.choice((-1, 1))*R.uniform(.34, .66), R.uniform(.02, .05)))@Matrix.Rotation(R.uniform(0, 3.1), 4, 'Z')@Matrix.Rotation(R.uniform(-.5, .5), 4, 'X'); m.box(-.11, .11, -.053, .053, -.036, .036, 'BrickRed')
        m.xf = Matrix()
    def lerp(prof, t): t = max(0, min(.9999, t))*(len(prof)-1); i = int(t); return prof[i]+(prof[i+1]-prof[i])*(t-i)

    def rubble(name, seed, L, prof):                    # field stones in mortar: leaning, bulging, slumped in a soft line, loose stones on top
        R = random.Random(seed); m = M(); e = L/2; n = int(L/.2); rs = []
        H = lambda x: lerp(prof, (x+e)/L)+.09*noise.noise(V((x*2.7, seed, .3)))
        for i in range(n+1):
            x = -e+L*i/n; h = H(x); b = .035*noise.noise(V((x*.8, seed+4, 1.7))); end = .8 if i in (0, n) and prof[0 if i == 0 else -1] < 2 else 1
            rs.append([(x, y*end+(b if 0 < i < n else 0)*(z > .3)+R.uniform(-.014, .014), z) for y, z in ((-.29, -.4), (.29, -.4), (.28, .25), (.235+b, h*.5), (.19, h*.88), (.10, h), (-.10, h+.02), (-.19, h*.88), (-.235+b, h*.5), (-.28, .25))])
        m.rings(rs, 'Fieldstone')
        x = -e+.12
        while x < e:                                    # what is left of the top course
            r = R.uniform(.10, .17)
            if R.random() < .82: lump(m, R, min(x, e-.1), R.uniform(-.05, .05), H(x)+r*.25, r, 'Fieldstone')
            x += r*R.uniform(1.7, 2.4)
        for _ in range(int(L*4.5)):                     # stones standing proud of both faces
            x = R.uniform(-e+.2, e-.2); z = R.uniform(.15, H(x)*.85); s = R.choice((-1, 1)); r = R.uniform(.07, .13); lump(m, R, x, s*(.27-.03*z), z, r, 'Fieldstone', .75)
        fallen(m, R, e, int(L*2.5), 'Fieldstone'); export(name, [obj(m.mesh(name))])

    def brick(name, seed, L, prof, piers, holes=()):    # soot-black red brick: piers with stone caps, a coping, and a bite out of it that follows the courses
        R = random.Random(seed); m = M(); e = L/2; n = int(L/.225); w = L/n; C = .15; top = []
        for i in range(n):
            h = round((lerp(prof, (i+.5)/n)+R.uniform(-.09, .09))/C)*C; h = min(h, 2.4); x = -e+i*w; top += [(x, h), (x+w, h)]
        hs = [[(x-a, z), (x+a, z), (x+a, z+.075), (x+a-.11, z+.075), (x+a-.11, z+.15), (x-a+.11, z+.15), (x-a+.11, z+.225), (x-a, z+.225)] for x, z, a in holes]
        m.prism([(-e, -.4), (e, -.4)]+top[::-1], -.17, .17, 'Y', 'BrickRed', hs); m.box(-e, e, -.23, .23, -.4, .15, 'BrickRed'); m.box(-e, e, -.205, .205, .15, .225, 'BrickRed', True)
        for i in range(n):                              # stone coping where the wall still has its full height
            h = top[2*i][1]
            if h >= 2.39: x = -e+i*w; m.prism([(-.24, h), (.24, h), (.24, h+.05), (0, h+.13), (-.24, h+.05)], x+.004, x+w-.004, 'X', 'Stone')
        for x, h in piers:
            x = max(-e+.2, min(e-.2, x)); m.box(x-.2, x+.2, -.28, .28, -.4, h, 'BrickRed'); m.box(x-.24 if x > -e+.25 else -e, x+.24 if x < e-.25 else e, -.315, .315, -.4, .3, 'BrickRed')
            if h > 2.4: m.box(x-.2, x+.2, -.32, .32, h, h+.07, 'Stone'); m.lathe([(.27, h+.07), (.26, h+.11), (.02, h+.26)], 4, 'Stone', (x, 0), pi/4)
            else: [m.box(x+a, x+a+.18, b, b+.2, h-.01, h+R.choice((.07, .15)), 'BrickRed') for a, b in ((-.19, -.26), (.01, .02))]
        bricks(m, R, e, int(L*5)); export(name, [obj(m.mesh(name, .006))])

    rubble('Wall_Rubble', 31, 4.04, (2.45, 2.5, 2.25, 2.05, 2.3, 2.55, 2.4, 2.2, 2.45)); rubble('Wall_Rubble_Short', 32, 2.02, (2.3, 2.45, 2.15, 2.35)); rubble('Wall_Rubble_Alone', 33, 4.04, (.9, 1.7, 2.2, 2.5, 2.35, 2.45, 2.0, 1.5, .8))
    brick('Wall_Brick', 34, 4.04, (2.5, 2.5, 2.5, 2.3, 1.9, 1.75, 2.1, 2.5, 2.5), ((-2, 2.62), (0, 2.1), (2, 2.62)), ((-1.0, 1.35, .22),)); brick('Wall_Brick_Short', 35, 2.02, (2.5, 2.5, 2.2, 2.0, 2.4), ((-1, 2.62),))
    brick('Wall_Brick_Alone', 36, 4.04, (2.5, 2.5, 2.45, 2.2, 2.35, 1.9, 1.4, 1.1, .6), ((-2, 2.62), (.1, 2.25)), ((-.9, 1.5, .33),))

# ---------------------------------------------------------------- the open grave and what is under it (one shared pivot: ground, middle of the grave's shallow end)
def basement():                                 # steps go down along +Y; passages turn towards +X; real metres
    m = M(); R = random.Random(66); D, n, tread, w, gl = -4.2, 18, .28, .65, 3.5; rise = -D/n; ye = n*tread; C = D+2.15; BR, CB = 'Fieldstone', 'ChurchBrick'; T = .3
    # ---- grave and steps: bare earth held up with planks
    for sx in (-1, 1): m.box(*sorted((sx*w, sx*(w+T))), -.3, ye-T, D-.2, -.02, 'Dirt'); m.box(*sorted((sx*(w+.02), sx*(w+T))), ye-T, ye+.3, D-.2, -.1, 'Dirt')
    m.box(-w, w, -.3, 0, D-.2, -.02, 'Dirt')
    for i in range(n): z = (i+1)*-rise; m.box(-w, w, i*tread, (i+1)*tread, D-.2, z, 'Dirt'); m.box(-w+.02, w-.02, (i+1)*tread-.05, (i+1)*tread+.012, z-rise+.02, z+.004, 'Wood', True)
    m.prism([(gl, -.35), (ye+.1, -1.69), (ye+.3, -1.69), (ye+.3, -.1), (gl, -.1)], -w-.02, w+.02, 'X', 'Dirt')
    def frame(y, z0, z1, x=0, ax='Y'):          # crooked pit prop across the passage
        o = m.xf; m.xf = o@Matrix.Translation((x, y, 0))@Matrix.Rotation((0 if ax == 'Y' else pi/2)+R.uniform(-.03, .03), 4, 'Z')
        for sx in (-1, 1): m.box(*sorted((sx*w, sx*(w-.085))), -.07, .07, z0, z1, 'Wood')
        m.box(-w-.03, w+.03, -.085, .085, z1-.1, z1+.02, 'Wood', True); m.xf = o
    frame(gl+.02, -(gl/tread+1)*rise, -.33)
    for i in range(9): x = R.uniform(-.6, .6); y = R.uniform(gl+.1, ye+.6); z = -.32-max(0, y-gl)*.84; m.tube([(x, y, z+.1), (x+R.uniform(-.06, .06), y, z-.08), (x+R.uniform(-.12, .12), y+.03, z-R.uniform(.14, .3))], [.022, .014, .003], 4, 'Bark')
    # ---- passages, cell, shelves, ritual room and the closed-off hollow: solid walls round these empty spaces
    X0, X1, Y0, Y1 = 5.2, 10.4, 14.9, 20.1; CR = D+2.75
    space = [(-w, w, ye, 5.6, -1.7, BR), (-w, w, 5.6, 8.0, C, BR), (-w, 4.6, 6.7, 8.0, C, BR), (3.3, 4.6, 6.7, 13.0, C, BR), (.9, 3.0, 8.9, 11.3, C, BR), (3.0, 3.3, 9.2, 11.0, C, BR), (4.6, 5.4, 10.2, 11.4, C, BR), (3.3, 8.4, 11.7, 13.0, C, BR), (7.1, 8.4, 11.7, Y0, C, CB),
             (X0, X1, Y0, Y1, CR, CB), (X1, X1+.4, 16.9, 18.3, C, CB), (X1+.4, 13.0, 16.2, 19.0, CR, CB)]
    stairs = (-w, w, -.3, ye, 0, '')
    xs = sorted({round(q+d, 4) for s in space for q in s[:2] for d in (-T, 0, T)}); ys = sorted({round(q+d, 4) for s in space for q in s[2:4] for d in (-T, 0, T)})
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            cx, cy = (x0+x1)/2, (y0+y1)/2; inside = lambda s, g=0: s[0]-g < cx < s[1]+g and s[2]-g < cy < s[3]+g
            if any(inside(s) for s in space+[stairs]): continue
            near = [s for s in space if inside(s, T)]
            if near: m.box(x0, x1, y0, y1, D-.2, max(s[4] for s in near)+.25, near[-1][5])
    for x0, x1, y0, y1, c, _ in space: m.box(x0-.02, x1+.02, y0-.02, y1+.02, c+R.uniform(0, .004), c+.25, 'Stone')
    m.box(-w-T, 13.3, ye-.02, Y1+T, D-.25, D, 'FloorSlabs')
    m.box(X1, X1+.4, 16.88, 18.32, C+.2, CR+.2, CB); m.box(7.08, 8.42, Y0-.3, Y0, C+.2, CR+.2, CB); m.box(-w-.02, w+.02, 5.6, 5.75, C+.1, -1.5, 'Stone')     # close the gaps where a low ceiling meets a high one
    for y in (5.85, 6.55): frame(y, D, C)
    for x in (1.0, 2.6, 5.9): frame(7.35 if x < 3 else 12.35, D, C, x, 'X')
    frame(9.0, D, C, 3.95); frame(Y0-.15, D, C, 7.75)
    # ---- the cell
    for i in range(14): y = 9.2+1.8*(i+.5)/14; m.tube([(3.15, y, D-.02), (3.15+R.uniform(-.008, .008), y, C+.02)], [.017, .017], 5, 'Iron')
    for z in (.35, 1.1, 1.85): m.box(3.12, 3.18, 9.2, 11.0, D+z, D+z+.05, 'Iron')
    m.box(3.18, 3.24, 9.95, 10.13, D+1.0, D+1.22, 'Iron'); chain(m, 3.24, 10.04, D+.55, D+1.0)
    for y in (9.5, 10.6): chain(m, .95, y, D+.75, D+1.6); m.box(.9, .99, y-.07, y+.07, D+1.58, D+1.7, 'Iron'); m.lathe([(.05, D+.68), (.065, D+.72), (.05, D+.76)], 7, 'Iron', (.96, y))
    m.lathe([(.12, D), (.16, D+.28), (.145, D+.28), (.11, D+.04)], 9, 'Wood', (2.6, 9.15)); skull(m, 1.15, 11.05, D, 1, .8, .2)
    for i in range(6): t = R.uniform(0, 3.1); x, y = 1.35+R.uniform(-.2, .2), 10.95+R.uniform(-.15, .15); m.tube([(x-.16*cos(t), y-.16*sin(t), D+.03), (x+.16*cos(t), y+.16*sin(t), D+.035)], [.018, .018], 5, 'Bone')
    # ---- shelves for what the victims carried (the things themselves are scene objects)
    for z in (.45, 1.02, 1.56): m.box(4.78, 5.4, 10.2, 11.4, D+z-.045, D+z, 'Wood', True)
    for y in (10.24, 11.36): m.box(4.8, 4.86, y-.035, y+.035, D, D+1.9, 'Wood')
    # ---- pinned papers joined with red thread, far wall of the last passage
    pins = []
    for i in range(11): x, z = 3.75+R.uniform(0, 3.0), D+R.uniform(.95, 1.75); a, b = R.uniform(.07, .11), R.uniform(.09, .14); m.xf = Matrix.Translation((x, 12.985, z))@Matrix.Rotation(R.uniform(-.25, .25), 4, 'Y'); m.box(-a, a, -.004, .012, -b, b, 'Paper'); m.xf = Matrix(); pins.append((x, 12.972, z+b*.7))
    for a, b in zip(pins, pins[1:]+pins[:1]): m.tube([a, ((a[0]+b[0])/2, 12.97, (a[2]+b[2])/2-.03), b], [.005]*3, 3, 'ToyRed')
    # ---- ritual room
    cx, cy = (X0+X1)/2, 17.3
    for i in range(7): t = 2*pi*i/7-pi/2; candles(m, cx+1.18*cos(t), cy+1.18*sin(t), D, 3, .06, R)
    for i in range(7):
        t = 2*pi*(i+.5)/7-pi/2
        if i % 2: skull(m, cx+1.2*cos(t), cy+1.2*sin(t), D, 1.05, t-pi/2)
    y = Y1-.62; m.box(cx-1.0, cx+1.0, y-.5, y+.5, D, D+.14, 'Stone'); m.box(cx-.75, cx+.75, y-.3, y+.3, D+.14, D+.82, CB); m.box(cx-.92, cx+.92, y-.42, y+.42, D+.82, D+.95, 'Stone'); z = D+.95
    m.box(cx-.4, cx+.4, y-.44, y+.3, z, z+.012, 'Cloth'); m.box(cx-.4, cx+.4, y-.445, y-.42, z-.4, z+.012, 'Cloth'); m.lathe([(.06, z+.01), (.03, z+.05), (.13, z+.11), (.16, z+.19), (.145, z+.19), (.03, z+.12)], 10, 'Iron', (cx, y+.25)); m.box(cx+.33, cx+.365, y-.3, y+.02, z, z+.03, 'Chrome'); m.box(cx+.29, cx+.405, y-.33, y-.3, z, z+.035, 'Wood')      # the middle of the front edge is kept free for the skull on its sack
    m.box(cx-.455, cx-.275, y-.24, y+.02, z, z+.045, 'Paper'); m.box(cx-.47, cx-.26, y-.255, y+.035, z-.002, z+.03, 'Leather')
    for sx in (-1, 1): skull(m, cx+sx*.68, y-.05, z, 1.1, -sx*.3); candles(m, cx+sx*.7, y+.22, z, 4, .1, R)
    invcross(m, cx, Y1-.07, D+1.18, 1.25, .11)
    for sx, sy in ((-1, 1), (1, 1), (-1, -1)):  # bone piles in the corners
        bx, by = cx+sx*2.2, (Y1-.4 if sy > 0 else Y0+.4)
        for i in range(8): skull(m, bx+R.uniform(-.3, .3), by+R.uniform(-.25, .25), D+(0 if i < 5 else .15), R.uniform(.9, 1.1), R.uniform(-3, 3), R.uniform(-.3, .3))
        for i in range(12): t = R.uniform(0, 3.1); x, q = bx+R.uniform(-.35, .35), by+R.uniform(-.28, .28); m.tube([(x-.2*cos(t), q-.2*sin(t), D+R.uniform(.02, .12)), (x+.2*cos(t), q+.2*sin(t), D+R.uniform(.02, .12))], [.02, .017], 5, 'Bone')
        candles(m, bx-sx*.5, by-sy*.35, D, 3, .1, R)
    for i in range(15):                         # charms of bone and twig on strings
        x, y = R.uniform(X0+.3, X1-.3), R.uniform(Y0+.5, Y1-1.2); l = R.uniform(.25, .62); z = CR-l; m.tube([(x, y, CR), (x, y, z)], [.005, .005], 3, 'Leather')
        for t in (0, 2.1, 4.2): m.tube([(x+.11*cos(t+i), y+.03, z-.02+.11*sin(t+i)), (x+.11*cos(t+i+2.1), y+.03, z-.02+.11*sin(t+i+2.1))], [.009, .009], 4, 'Bone' if i % 3 else 'Bark')
    for x, y in ((X0+.7, 16.4), (X1-.8, 19.0)): chain(m, x, y, CR-1.0, CR)
    # ---- the hollow behind the bars: iron rings in the floor for his chains. He himself and the bars (cell_bars) are separate, because both move
    for sy in (-1, 1):
        x, y = 11.67, 17.6+sy*.28; m.box(x-.085, x+.085, y-.085, y+.085, D-.02, D+.016, 'Iron'); m.tube([(x, y-.032, D), (x, y-.03, D+.05), (x, y, D+.075), (x, y+.03, D+.05), (x, y+.032, D)], [.013]*5, 6, 'Iron')
        for p in (-.062, .062):
            for q in (-.062, .062): m.lathe([(.013, D+.012), (.013, D+.024), (.007, D+.029)], 6, 'Iron', (x+p, y+q))
        o = m.xf; m.xf = Matrix.Translation((x, y, D+.066))@Matrix.Rotation(sy*.5, 4, 'Z')@Matrix.Rotation(-1.22, 4, 'Y')@Matrix.Translation((0, 0, -.062)); ring = lambda t: [(.011*sin(q), (.062+.011*cos(q))*sin(t), (.062+.011*cos(q))*cos(t)) for q in [2*pi*j/6 for j in range(6)]]; m.rings([ring(2*pi*i/14) for i in range(15)], 'Iron'); m.xf = o
    for i in range(6): candles(m, R.uniform(11.1, 12.8), R.choice((16.45, 18.75)), D, 2, .08, R)
    export('Cult_Basement', [obj(m.mesh('Cult_Basement'))])
    # ---- on the surface
    m = M()
    for sx in (-1, 1):                          # planks round the edge and thrown-up earth
        m.box(*sorted((sx*(w-.03), sx*(w+.13))), .05, gl+.1, -.1, .045, 'Wood', True); rs = []
        for i in range(9): y = .1+gl*i/8; h = (.05 if i in (0, 8) else R.uniform(.16, .3)); c = sx*(w+.33); rs.append([(c+q*R.uniform(.9, 1.1), y, k*h-.04) for q, k in ((-.24, 0), (-.13, .8), (.02, 1), (.15, .7), (.26, 0))])
        m.rings(rs, 'Dirt')
    m.box(-w-.13, w+.13, gl-.02, gl+.14, -.12, .06, 'Wood', True)
    export('Grave_Open', [obj(m.mesh('Grave_Open'))])
    m = M(); hx, hy, n_ = -1.85, 1.75, 22       # the heap of dug earth, by itself so that it can grow; pivot on the ground under its middle
    m.rings([[((a+.09*noise.noise(V((3*cos(t), 3*sin(t), h*4))))*cos(t)*(1+R.uniform(-.035, .035))+o, (b+.13*noise.noise(V((3*cos(t), 3*sin(t), h*4+7))))*sin(t)*(1+R.uniform(-.035, .035)), h+.05*noise.noise(V((2*cos(t), 2*sin(t), h*3)))+R.uniform(-.012, .012)) for t in [2*pi*i/n_ for i in range(n_)]] for a, b, h, o in ((.76, 1.40, -.08, 0), (.72, 1.33, .06, 0), (.62, 1.15, .24, 0), (.53, .98, .42, .02), (.42, .78, .60, .04), (.28, .54, .76, .05), (.13, .26, .85, .06))], 'Dirt')
    for _ in range(26):                         # clods, on it and rolled off it
        t, k = R.uniform(0, 6.28), R.choice((R.uniform(.35, .95), R.uniform(1.0, 1.22))); x, y, r = .74*k*cos(t), 1.36*k*sin(t), R.uniform(.035, .10); z = max(-.01, .86*(1-k**1.5)); q = R.uniform(0, 1); m.rings([[(x+r*w*R.uniform(.8, 1.15)*cos(2*pi*i/6+q), y+r*w*R.uniform(.8, 1.15)*sin(2*pi*i/6+q), z+r*h) for i in range(6)] for w, h in ((.55, -.45), (1, -.05), (.85, .45), (.3, .72))], 'Dirt')
    export('Grave_Heap', [obj(m.mesh('Grave_Heap'), loc=(hx, hy, 0))])
    m = M(); at = Matrix.Translation((.04, gl+.62, 0))@Matrix.Rotation(radians(4), 4, 'Y')@Matrix.Rotation(radians(7), 4, 'X'); m.xf = at; m.prism([(-.5, -.3), (.5, -.3), (.5, .95), (.38, 1.12), (.3, 1.3), (.12, 1.42), (0, 1.38), (-.14, 1.44), (-.33, 1.28), (-.4, 1.1), (-.5, .95)], -.11, .11, 'Y', 'Stone')
    for t in (0, pi): m.xf = at@Matrix.Rotation(t, 4, 'Z'); text(m, 'HERE LIES', .13, 0, -.113, .86, .008); text(m, 'NO ONE', .19, 0, -.113, .6, .008)      # the same words on both faces: it is dug from one side and walked past on the other
    m.xf = Matrix(); export('Grave_Headstone', [obj(m.mesh('Grave_Headstone'))])
    m = M(); a, b, c, d = -.8, 9.2, -1.2, 8.8   # 10 x 10 m ground tile with the grave cut out of it
    for q in ((a, -w, c, d), (w, b, c, d), (-w, w, c, 0), (-w, w, gl, d)): m.add([(q[0], q[2], 0), (q[1], q[2], 0), (q[1], q[3], 0), (q[0], q[3], 0)], [[0, 1, 2, 3]], 'Grass')
    export('Ground_OpenGrave', [obj(m.mesh('Ground_OpenGrave', recalc=False, flat_uv=True))])
# ---------------------------------------------------------------- names for headstones: raised like R.I.P., each mesh shares its headstone's pivot
FIRST = 'AGNES SILAS EDITH AMOS MABEL ENOCH FLORA JONAS HESTER CALEB MARTHA ELIAS RUTH OSCAR CLARA THOMAS ADA WALTER IVY HENRY NELL ARTHUR ROSE GEORGE'.split()
LAST = 'HOLLOW MARSH VANE CROWE THORNE ASHBY GRIMES WARD PIKE LOCKE BLACKETT RUSK FENWICK SLATE HARROW MOSS DUNN CARVER WELLS GRAVES TULLY RAVEN COLE BRIAR'.split()
def names():                                    # Name_<headstone>_<number>
    R = random.Random(1887); O = []; pairs = [(f, l) for f in FIRST for l in LAST]; R.shuffle(pairs)
    def worn(s): i = R.randrange(1, len(s)); return s[:i]+' '+s[i+1:] if R.random() < .22 and len(s) > 4 else s      # a letter has dropped off
    for kind, count, lines in (('Rounded', 36, ((.62, .10), (.50, .10), (.39, .075), .137, .54)), ('Square', 40, ((.51, .085), (.41, .085), (.325, .065), .147, .58)), ('Obelisk', 16, (None, (.47, .085), None, .302, .52))):
        for k in range(count):
            f, l = pairs.pop(); m = M(); y0 = R.randint(1788, 1868); y1 = y0+R.choice((0, 3, 6, 9, 17, 24, 31, 42, 58, 71)); L1, L2, L3, y, W = lines
            for ln, s in ((L1, worn(f)), (L2, worn(l)), (L3, f'{y0}-{y1}')):
                if ln: text(m, s, min(ln[1], W/(.66*len(s))), 0, -y, ln[0], .007)
            O.append(obj(m.mesh(f'Name_{kind}_{k+1:02}')))
    export('Grave_Names', O)

# ---------------------------------------------------------------- burial store: supplied model, rebuilt with this project's textures (pivot: ground, centre; door faces -Y)
def burial_room(src=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Source', 'BurialRoom.glb')):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=src); new = [o for o in bpy.data.objects if o not in old]; bpy.context.view_layer.update()
    body, props, lamps = M(), M(), []
    for o in new:
        if o.type != 'MESH': continue
        mat = o.data.materials[0].name.split('.')[0].replace('_Lit', '')
        if mat.startswith('Mark_'): continue                    # blood and writing are flat marks in the scene, as in the other buildings
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.verts.index_update(); vs = [o.matrix_world@v.co for v in bm.verts]; fs = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
        if o.name.startswith('Gable boarding'): vs = [V((max(-w, min(w, v.x)), v.y, v.z)) for v in vs for w in [max(.05, 4.45+(4.93-v.z)/.327)]]     # keep the board ends under the slates
        if o.name.startswith('Foundation'): vs = [V((v.x, v.y, .015 if v.z > -.01 else v.z)) for v in vs]             # its top was exactly level with the grass, and the two flickered
        if o.name.startswith('Lamp glass'): m = M(); lamps.append((o.matrix_world.translation.copy(), m))
        else: m = body if o.parent and o.parent.name.startswith('01') else props
        mat = {'StoneBrick': 'Limestone', 'Pavement': 'FloorSlabs'}.get(mat, mat) if o.name.startswith(('Limestone', 'Uneven', 'Stone buttress', 'Foundation')) else mat
        m.add(vs, fs, mat, mat == 'Wood' and o.dimensions.z < max(o.dimensions.x, o.dimensions.y))
    for o in new: bpy.data.objects.remove(o)
    lamps.sort(key=lambda l: (round(l[0].y, 1), l[0].x))
    export('BurialRoom', [obj(body.mesh('BurialRoom_Body')), obj(props.mesh('BurialRoom_Props'))]+[obj(m.mesh(f'BurialRoom_Lamp_{i+1}')) for i, (_, m) in enumerate(lamps)])

# ---------------------------------------------------------------- vegetation (pivot: ground centre). No colliders in Unity, so it never blocks anyone
def leaf(m, p, u, w, L, mat):                   # folded leaf from p along u; a thin closed solid
    u = u.normalized(); s = u.cross(V((0, 0, 1))); s = s.normalized() if s.length > .05 else V((1, 0, 0)); n = s.cross(u); c = p+u*L*.42
    m.add([p, c+s*w, p+u*L, c-s*w, c+n*w*.45], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 3, 2, 1]], mat)
def vegetation():
    up = V((0, 0, 1)); flat_ = lambda a: V((cos(a), sin(a), 0))
    def fern(name, seed, mat, n, size):
        R = random.Random(seed); m = M()
        for i in range(n):
            u = flat_(2*pi*i/n+R.uniform(-.25, .25)); L = size*R.uniform(.75, 1.1); H = L*R.uniform(.55, .85); side = u.cross(up)
            P = [u*(.03+L*.8*t)+up*(H*(1.75*t-1.25*t*t*t)-.04) for t in [k/8 for k in range(9)]]; m.tube(P, [.009*(1-.1*k) for k in range(9)], 3, 'StemDead')
            for k in range(1, 9):
                d = (P[k]-P[k-1]).normalized(); q = L*.30*sin(pi*(.18+.80*k/9))
                for sx in (-1, 1): leaf(m, P[k], side*sx+d*.55-up*.18, q*.20, q*R.uniform(.85, 1.1), mat)
            leaf(m, P[8], P[8]-P[7], L*.02, L*.10, mat)
        export(name, [obj(m.mesh(name))])
    fern('Veg_Fern', 3, 'Leaf', 9, .72); fern('Veg_Fern_Dead', 8, 'StemDead', 7, .62)
    def shrub(name, seed, size, dead):          # twiggy bush; dead: share of brown leaves
        R = random.Random(seed); m = M()
        for i in range(13):
            u = (flat_(2.4*i+R.uniform(-.3, .3))*R.uniform(.35, .95)+up).normalized(); L = size*R.uniform(.7, 1.1); p = u*.02-up*.05; P = [p]
            for k in range(4): u = (u+V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.4, .5)))*.3).normalized(); p = p+u*L/4; P.append(p)
            m.tube(P, [.016, .012, .009, .006, .002], 4, 'Bark')
            for k in range(1, 5):
                for _ in range(5):
                    a = P[k]+(P[k-1]-P[k])*R.random(); d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.5, .7))).normalized(); b = a+d*R.uniform(.05, .13)*size
                    leaf(m, b, d+V((0, 0, -.3)), .032*size, .12*size*R.uniform(.8, 1.3), 'PetalDead' if R.random() < dead else 'Leaf')
        export(name, [obj(m.mesh(name))])
    shrub('Veg_Shrub_A', 21, 1.0, .08); shrub('Veg_Shrub_B', 27, .75, .35)
    R = random.Random(41); m = M()              # bramble: thorny canes arching back to the ground
    for i in range(10):
        a = 2*pi*i/10+R.uniform(-.4, .4); u = flat_(a); L = R.uniform(.7, 1.25); H = R.uniform(.45, .95); w = u.cross(up)*R.uniform(-.25, .25); o = flat_(R.uniform(0, 6.28))*.08
        P = [o+u*L*t+w*sin(pi*t)+up*(H*4*t*(1-t)*(1-.25*t)-.05) for t in [k/9 for k in range(10)]]; m.tube(P, [.013-.0011*k for k in range(10)], 4, 'Bark')
        for k in range(1, 9):
            for _ in range(2): d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.6, 1))).normalized(); q = P[k]+(P[k+1]-P[k])*R.random(); m.tube([q, q+d*.035], [.005, .0006], 3, 'Bark')
            if R.random() < .55: leaf(m, P[k], V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.7, .2))), .022, .08, R.choice(['PetalDead', 'StemDead', 'Leaf']))
    export('Veg_Bramble', [obj(m.mesh('Veg_Bramble'))])
    R = random.Random(52); m = M()              # tall dead weeds with umbrella seed heads
    for i in range(8):
        b = flat_(R.uniform(0, 6.28))*R.uniform(.02, .22); H = R.uniform(.6, 1.15); u = flat_(R.uniform(0, 6.28))*R.uniform(.04, .2); P = [b+u*t*t+up*(H*t-.05*(t == 0)) for t in (0, .35, .7, 1)]
        m.tube(P, [.008, .007, .005, .004], 4, 'StemDead')
        for k in range(7): e = P[3]+flat_(k*.9)*.075*(1 if k else 0)+up*.06; m.tube([P[3], e], [.003, .002], 3, 'StemDead'); m.lathe([(.002, e.z-.012), (.013, e.z), (.004, e.z+.012)], 4, 'StemDead', (e.x, e.y))
        for t in (1, 2): leaf(m, P[t], flat_(R.uniform(0, 6.28))-up*.5, .016, .16, 'StemDead')
    export('Veg_Weeds', [obj(m.mesh('Veg_Weeds'))])
    R = random.Random(63); m = M()              # pale toadstools
    for i in range(8):
        a = 2.4*i; r = .035+.022*i; x, y = r*cos(a), r*sin(a); h = R.uniform(.05, .13); c = h*R.uniform(.38, .5)
        m.lathe([(c*.22, -.03), (c*.17, h*.6), (c*.2, h)], 6, 'PetalPale', (x, y)); m.lathe([(c*.25, h-.008), (c, h-.004), (c*.86, h+c*.35), (c*.45, h+c*.62), (.001, h+c*.7)], 8, 'PetalDead' if i % 3 else 'PetalPale', (x, y), a)
    export('Veg_Mushrooms', [obj(m.mesh('Veg_Mushrooms'))])

def ivy():                                              # climbing ivy: pivot on the ground at the foot of a wall, which is the plane Y = 0; grows out towards -Y
    def patch(name, seed, W, H, stems, bare):           # bare: share of the leaves that have died
        R = random.Random(seed); m = M()
        for i in range(stems):
            x0 = W*.35*(2*i/(stems-1)-1); x = x0*.6+R.uniform(-.05, .05); a = x0/W*1.3; h = H*R.uniform(.65, 1)*(1-.35*abs(x0/W)); k = 10; P = []
            for j in range(k+1): P.append(V((x, -.018, h*j/k-.05*(j == 0)))); a += R.uniform(-.35, .35)-a*.12; x += h/k*sin(a)
            m.tube(P, [.013*(1-.75*j/k) for j in range(k+1)], 4, 'Bark'); runs = [(P, 1)]
            for j in (3, 5, 7, 8):                      # side shoots
                s = R.choice((-1, 1)); q = [P[j]]
                for t in range(4): q.append(q[-1]+V((s*R.uniform(.05, .11), 0, R.uniform(-.02, .09))))
                m.tube(q, [.006, .005, .004, .003, .002], 3, 'Bark'); runs.append((q, 0))
            for Q, main in runs:
                for j in range(1, len(Q)):
                    for _ in range(4 if main else 3):
                        c = Q[j].lerp(Q[j-1], R.random())+V((R.uniform(-.1, .1), -R.uniform(.012, .06), R.uniform(-.06, .06))); d = V((R.uniform(-.8, .8), -R.uniform(.15, .6), -R.uniform(.3, 1)))
                        if c.z > .02: L = R.uniform(.09, .15); leaf(m, c, d, L*.42, L, R.choice(('PetalDead', 'StemDead', 'StemDead', 'StemDead')) if R.random() < bare else 'Leaf')
        export(name, [obj(m.mesh(name))])
    patch('Veg_Ivy_A', 71, 1.7, 1.9, 6, .08); patch('Veg_Ivy_B', 72, 1.1, 1.35, 4, .3); patch('Veg_Ivy_Dead', 73, 1.5, 1.7, 5, .97)

# ---------------------------------------------------------------- first-person arms and torch. Written in Unity camera space (x right, y up, z forward, eye at 0, real metres)
def hands():
    CAM = Matrix(((-1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # camera space -> Blender axes
    def skin(name, tubes, nails, sleeve, xf):
        m = M(); m.xf = CAM@xf
        for P, r in tubes: m.tube(P, r, 10, 'Skin')
        o = obj(m.mesh(name+'_raw')); bpy.context.view_layer.objects.active = o      # melt the tubes into one skin, then simplify to low-poly
        a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = .0022
        a = o.modifiers.new('s', 'SMOOTH'); a.factor = .5; a.iterations = 5
        a = o.modifiers.new('d', 'DECIMATE'); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a.ratio = min(1, 1900/max(1, len(e.data.polygons)*2)); bpy.context.view_layer.update()
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; m = M(); m.add([v.co.copy() for v in e.vertices], list({frozenset(p.vertices): list(p.vertices) for p in e.polygons}.values()), 'Skin'); bpy.data.objects.remove(o)
        m.xf = CAM@xf
        for p, d, n, w in nails:                # tip centre, finger direction, outward normal, half width
            p, d, n = V(p), V(d).normalized(), V(n); n = (n-d*n.dot(d)).normalized(); s = d.cross(n)
            ring = lambda k, h: [p+n*h+s*w*k*cos(2*pi*i/8)+d*w*1.25*k*sin(2*pi*i/8) for i in range(8)]
            m.rings([ring(1, w*.75), ring(1, w*1.12), ring(.6, w*1.28)], 'Bone')
        P, r = sleeve; P = [V(p) for p in P]; m.tube([P[0], P[0]+(P[1]-P[0])*.04, P[0]+(P[1]-P[0])*.12]+P[1:], [r[0]*.86, r[0]*1.08, r[0]]+r[1:], 12, 'Leather')
        k = P[0]+(P[1]-P[0])*.16; m.tube([k, k+(P[1]-P[0])*.05], [r[0]*1.05, r[0]*1.05], 12, 'Leather')      # cuff seam
        return m.mesh(name)
    # right hand: torch lies along +z through the fist, thumb on top, fingers wrapped underneath
    T = Matrix.Translation((.20, -.185, .40))@Matrix.Rotation(radians(-5), 4, 'Y')@Matrix.Rotation(radians(-3), 4, 'X')
    K = [(.034, -.002, .036), (.038, -.010, .012), (.037, -.017, -.012), (.033, -.021, -.034)]; W = [(.026, .010, -.098), (.032, .004, -.100), (.033, -.006, -.101), (.028, -.016, -.100)]
    tubes = [([W[i], (V(W[i])+V(K[i]))/2+V((.005, 0, 0)), K[i]], [.017, .0155, .0125]) for i in range(4)]; nails = []
    for i, r in enumerate((.0105, .011, .0105, .0092)):
        z = K[i][2]; c = lambda a, q, dz: (q*cos(radians(a)), q*sin(radians(a)), z+dz)
        F = [K[i], c(-52, .037, .004), c(-92, .034, .005), c(-138, .031, .005), c(-178, .030, .004), c(-205, .029, .003)]; tubes.append((F, [r*1.12, r*1.08, r*1.05, r, r*.93, r*.7]))
    th = [(.018, .008, -.085), (.014, .026, -.050), (.004, .034, -.012), (-.003, .033, .016), (-.006, .030, .034)]; tubes.append((th, [.019, .0165, .0125, .0115, .008])); nails.append((th[3], (-.03, -.05, .3), (-.1, 1, 0), .0068))
    w, e = (.030, -.004, -.095), (.095, -.150, -.42); mid = lambda t: tuple(V(w)+(V(e)-V(w))*t)
    tubes += [([w, mid(.12), mid(.4)], [.0245, .025, .031])]
    A = obj(skin('Arm_R', tubes, nails, ([mid(.14), mid(.5), mid(1.15)], [.041, .052, .062]), T))
    m = M(); m.xf = CAM@T
    m.lathe([(.012, -.104), (.0195, -.100), (.0195, -.088), (.0175, -.085), (.0175, .062), (.021, .068), (.031, .098), (.033, .102), (.033, .128), (.029, .130)], 14, 'Iron')
    for z in (-.07, .050, .058): m.lathe([(.0170, z-.003), (.0192, z-.002), (.0192, z+.002), (.0170, z+.003)], 14, 'Rubber')
    m.lathe([(.002, .1305), (.028, .1300), (.026, .1325), (.002, .1335)], 14, 'LampGlass'); m.box(-.005, .005, .015, .022, .052, .066, 'Rubber'); B = obj(m.mesh('Torch'))
    # left hand: loose and half curled, back of the hand up
    T = Matrix.Translation((-.205, -.205, .385))@Matrix.Rotation(radians(16), 4, 'Y')@Matrix.Rotation(radians(-8), 4, 'X')@Matrix.Rotation(radians(-18), 4, 'Z')
    K = [(.031, -.001, .004), (.009, .003, .009), (-.013, .001, .002), (-.033, -.006, -.010)]; W = [(.017, -.002, -.092), (.006, .001, -.094), (-.006, 0, -.094), (-.017, -.004, -.092)]; tubes = []; nails = []
    for i, (l, r) in enumerate(((.043, .0100), (.048, .0104), (.044, .0099), (.035, .0088))):
        tubes.append(([W[i], (V(W[i])+V(K[i]))/2, K[i]], [.0165, .0155, .0122])); p = V(K[i]); F = [p]; s = (1.5-i)*.07
        for a, q in ((14+3*i, 1), (44+4*i, .62), (68+4*i, .5)): d = V((s, -sin(radians(a)), cos(radians(a)))); F += [p+d*l*q*.5, p+d*l*q]; p = p+d*l*q
        tubes.append((F, [r*1.15, r, r*1.06, r*.96, r*1.0, r*.92, r*.62])); nails.append((F[5], d, (0, cos(radians(68)), sin(radians(68))), r*.62))
    th = [(.014, -.012, -.080), (.036, -.018, -.052), (.050, -.024, -.022), (.054, -.030, .004), (.051, -.035, .020)]; tubes.append((th, [.018, .0165, .0122, .0112, .0075])); nails.append((th[3], (-.05, -.1, .3), (.45, 1, 0), .0068))
    w, e = (0, -.002, -.088), (-.045, -.130, -.42); tubes.append(([w, mid(.12), mid(.4)], [.0245, .025, .031]))
    C = obj(skin('Arm_L', tubes, nails, ([mid(.14), mid(.5), mid(1.15)], [.041, .052, .062]), T))
    for o in (A, C):
        for p in o.data.polygons: p.use_smooth = o.data.materials[p.material_index].name == 'Skin'
    export('FirstPerson_Arms', [A, B, C])

def reach():                                    # the free hand in the poses it needs to touch things, real size, in Unity axes (x right, y up, z forward) like hands()
    # Reach_Key: pivot in the middle of the key's bow, key along +z. Reach_Palm: pivot on the palm, pressing towards +z. Reach_Grip: pivot in the middle of an upright bar.
    # Each hand ends at a round wrist; Reach_Sleeve (pivot at the wrist, arm along -z) is turned towards the shoulder by ReachingHand, which also holds the wrist positions.
    CAM = Matrix(((-1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    def hand(name, fingers, palm, wrist, thumb, nails, xf=Matrix()):
        m = M(); m.xf = CAM@xf
        for F, r in fingers: m.tube(F, [r*1.15]+[r*1.04]*(len(F)-2)+[r*.7], 10, 'Skin')
        for a, b in palm: m.tube([V(wrist).lerp(V(a), .25), a, (V(a)+V(b))/2, b], [.0120, .0165, .0155, .0122], 10, 'Skin')
        m.tube([V(wrist).lerp(V(thumb[0]), .2)]+thumb, [.010, .0165, .0165, .0125, .0112, .0078], 10, 'Skin')
        c = sum((V(a) for a, _ in palm), V())/len(palm); w = V(wrist); m.tube([w+(w-c).normalized()*.012, w, (w+c)/2, c], [.017, .0245, .0245, .0190], 12, 'Skin')
        o = obj(m.mesh(name+'_raw')); bpy.context.view_layer.objects.active = o
        a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = .0020
        a = o.modifiers.new('s', 'SMOOTH'); a.factor = .5; a.iterations = 4
        a = o.modifiers.new('d', 'DECIMATE'); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a.ratio = min(1, 2400/max(1, len(e.data.polygons)*2)); bpy.context.view_layer.update()
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; m = M(); m.add([v.co.copy() for v in e.vertices], list({frozenset(p.vertices): list(p.vertices) for p in e.polygons}.values()), 'Skin'); bpy.data.objects.remove(o)
        m.xf = CAM@xf
        for p, d, n, k in nails:
            p, d, n = V(p), V(d).normalized(), V(n); n = (n-d*n.dot(d)).normalized(); s = d.cross(n)
            ring = lambda q, h: [p+n*h+s*k*q*cos(2*pi*i/8)+d*k*1.25*q*sin(2*pi*i/8) for i in range(8)]
            m.rings([ring(1, k*.75), ring(1, k*1.30), ring(.6, k*1.46)], 'Bone')
        me = m.mesh(name)
        for p in me.polygons: p.use_smooth = me.materials[p.material_index].name == 'Skin'
        return obj(me)
    P = []
    # key: a fist with the thumb pressing the bow onto the side of the first finger. Modelled thumb up, then rolled palm up, so turning the key brings the thumb up
    F = [([(-.040, -.012, -.030), (-.036, -.014, -.008), (-.030, -.0165, .012), (-.014, -.0175, .016), (.002, -.0175, .010), (.012, -.020, -.002), (.012, -.023, -.014)], .0105),
         ([(-.040, -.031, -.034), (-.037, -.034, -.012), (-.031, -.037, .009), (-.014, -.038, .012), (.002, -.038, .006), (.011, -.039, -.008), (.010, -.040, -.020)], .0108),
         ([(-.037, -.050, -.040), (-.034, -.054, -.020), (-.029, -.057, -.001), (-.013, -.058, .002), (.001, -.058, -.004), (.009, -.058, -.017), (.008, -.058, -.029)], .0102),
         ([(-.032, -.066, -.048), (-.030, -.071, -.031), (-.025, -.074, -.015), (-.012, -.075, -.012), (-.001, -.075, -.017), (.006, -.074, -.028), (.005, -.073, -.038)], .0090)]
    W = [(-.024, -.022, -.110), (-.026, -.032, -.112), (-.025, -.043, -.112), (-.022, -.052, -.110)]
    T = [(-.012, -.028, -.100), (-.002, -.006, -.072), (-.004, .011, -.036), (-.002, .0155, -.010), (.000, .0140, .012)]
    P.append(hand('Reach_Key', F, [(W[i], F[i][0][0]) for i in range(4)], (-.024, -.038, -.135), T, [(T[3], (.02, -.02, .22), (0, 1, 0), .0068)], Matrix.Rotation(radians(90), 4, 'Z')))
    # palm: flat against the door, fingers up and a little apart
    F = []; N = []
    for x, y, l, r, s in ((.033, .040, .074, .0096, .10), (.011, .046, .082, .0100, .02), (-.011, .043, .076, .0095, -.07), (-.031, .032, .060, .0084, -.20)):
        q = lambda k, z: (x+s*l*k, y+l*k, z); f = [q(0, -.015), q(.25, -.0135), q(.5, -.0125), q(.75, -.0105), q(1, -.0095)]; F.append((f, r)); N.append((q(.88, -.0105), (s, 1, .02), (0, 0, -1), r*.66))
    W = [(.017, -.045, -.021), (.006, -.047, -.022), (-.007, -.047, -.022), (-.018, -.044, -.020)]; T = [(.014, -.046, -.021), (.034, -.024, -.019), (.053, .000, -.0145), (.064, .021, -.0125), (.070, .037, -.0100)]
    P.append(hand('Reach_Palm', F, [(W[i], F[i][0][0]) for i in range(4)], (0, -.072, -.030), T, N+[(T[3], (.3, .8, .08), (.15, 0, -1), .0066)]))
    # grip: fingers round the far side of the bar and back, thumb across the near side
    F = []
    for y, r in ((.034, .0102), (.012, .0106), (-.010, .0101), (-.031, .0090)):
        F.append(([(q*cos(radians(a)), y, q*sin(radians(a))) for a, q in ((197, .044), (165, .041), (130, .037), (95, .034), (60, .033), (25, .032), (-8, .031))], r))
    W = [(-.036, .015, -.082), (-.038, .005, -.084), (-.037, -.007, -.084), (-.034, -.018, -.082)]; T = [(-.028, .012, -.074), (-.014, .028, -.054), (.002, .036, -.038), (.019, .035, -.031), (.033, .032, -.022)]
    P.append(hand('Reach_Grip', F, [(W[i], F[i][0][0]) for i in range(4)], (-.036, -.002, -.106), T, [(T[3], (.5, -.1, .25), (-.35, .2, -1), .0066)]))
    m = M(); m.xf = CAM; R = random.Random(21); Z = [.012, .002, -.02]; K = [.034, .040, .0385]     # creased cloth: a slim forearm, a little fuller towards the elbow
    while Z[-1] > -1.06: Z.append(Z[-1]-R.uniform(.018, .034)); K.append((.040+.012*min(1, -Z[-1]/.3))*(1.035 if len(Z) % 2 else .965)+R.uniform(-.0008, .0008))
    m.tube([(R.uniform(-.0015, .0015), R.uniform(-.0015, .0015), z) for z in Z+[-1.1]], K+[.052], 14, 'Leather'); m.tube([(0, 0, -.026), (0, 0, -.034)], [.0418, .0418], 14, 'Leather')
    me = m.mesh('Reach_Sleeve')
    for p in me.polygons: p.use_smooth = True
    P.append(obj(me)); export('FirstPerson_Reach', P)

# ---------------------------------------------------------------- loose furniture and things to read (pivot: floor, middle of the front edge / centre of the book)
def furniture():
    m = M(); xf = Matrix(); shell(m, xf, -.55, .55, 0, .5, .08, 1.98, 'Wood', (), (.50, 1.0, 1.45)); m.box(-.6, .6, -.05, .52, 1.98, 2.05, 'Wood', True); m.box(-.58, .58, -.03, .5, 0, .09, 'Wood', True)
    m.prism([(-.6, 2.05), (.6, 2.05), (.42, 2.14), (0, 2.24), (-.42, 2.14)], -.03, .01, 'Y', 'Wood', swap=True)
    for i, a in enumerate((-.53, .005)): drawer(xf, f'Cupboard_{i+1}', a, a+.525, .11, .485, 0, .44, fill=loose); cdoor(xf, f'Cupboard_{i+1}', a, a+.525, .52, 1.955, 0, i == 0)
    for i, (x, z, r, h) in enumerate(((-.38, 1.461, .05, .2), (-.22, 1.461, .06, .15), (.3, 1.461, .045, .24), (.1, 1.011, .06, .17))): m.lathe([(r, z), (r, z+h*.7), (r*.45, z+h*.82), (r*.5, z+h)], 8, 'BottleGlass' if i % 2 else 'Porcelain', (x, .28))
    m.box(-.4, -.05, .15, .42, 1.012, 1.10, 'Cloth'); export('Furn_Cupboard', take()+[obj(m.mesh('Cupboard_Body'))])
    m = M(); shell(m, xf, -.48, .48, 0, .48, .1, .95, 'Wood', (), (.385, .665)); m.box(-.52, .52, -.04, .5, .95, .99, 'Wood', True)
    for x in (-.48, .42):
        for y in (0, .42): m.box(x, x+.06, y, y+.06, 0, .1, 'Wood')
    for q, (a, b) in enumerate(((.125, .372), (.398, .652))): drawer(xf, f'Chest_{q+1}', -.455, .455, a, b, 0, .42, fill=loose)
    m.box(-.011, .011, 0, .46, .676, .93, 'Wood')
    for i, a in enumerate((-.455, .015)): drawer(xf, f'Chest_{i+3}', a, a+.44, .678, .925, 0, .42, fill=loose)
    export('Furn_Chest', take()+[obj(m.mesh('Chest_Body'))])
    m = M(); shell(m, xf, -.24, .24, 0, .38, .06, .62, 'Wood', (), (.44,)); m.box(-.27, .27, -.03, .4, .62, .65, 'Wood', True)
    for x in (-.24, .2):
        for y in (0, .34): m.box(x, x+.04, y, y+.04, 0, .06, 'Wood')
    drawer(xf, 'Bedside_1', -.22, .22, .455, .60, 0, .33, fill=loose); cdoor(xf, 'Bedside_1', -.22, .22, .085, .43, 0, True); export('Furn_Bedside', take()+[obj(m.mesh('Bedside_Body'))])
def poster():                                   # a sheet 0.27 x 0.36 m pinned to a board: pivot in the middle of its back, front faces -Y. Its picture is set in Unity, and it is flat where the date goes
    nx, ny, w, h = 10, 14, .135, .18; m = M(); P = lambda i, j: (lambda x, z: (x, -.003-.09*max(0, -z/h-.82)**1.6*(1.2+x/w)-.006*max(0, abs(x)/w-.6)*(.5-z/h*.5), z))(w*(2*i/nx-1), h*(2*j/ny-1))
    m.add([P(i, j) for j in range(ny+1) for i in range(nx+1)], [[j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i] for j in range(ny) for i in range(nx)], 'Paper'); s_ = obj(m.mesh('Poster', recalc=False)); L_ = s_.data.uv_layers[0].data
    for f in s_.data.polygons:
        f.use_smooth = True
        for li, vi in zip(f.loop_indices, f.vertices): c = s_.data.vertices[vi].co; L_[li].uv = (c.x/w/2+.5, c.z/h/2+.5)
    m = M()
    for x in (-.118, .118): m.xf = Matrix.Translation((x, -.004, .163))@Matrix.Rotation(pi/2, 4, 'X'); m.lathe([(.0055, 0), (.0065, .002), (.004, .0045), (.0005, .0055)], 10, 'Chrome')
    export('Poster', [join([s_, obj(m.mesh('pins'))])])
def torn_book():                                # the Undertaker's Handbook, open: the one page that is left, and on the bare back cover the ragged stubs of all those ripped out after it
    R = random.Random(44); m = M(); m.box(-.185, .185, -.13, .13, 0, .005, 'BookRed'); m.box(-.012, .012, -.13, .13, .004, .007, 'Leather'); Z = list(zip((.004, .03, .08, .14, .176), (.012, .029, .031, .024, .015)))
    m.rings([[(-x, y, .004) for x, _ in Z]+[(-x, y, z) for x, z in Z[::-1]] for y in (-.122, .122)], 'PageEdge'); m.add([(-x, y, z+.0012) for x, z in Z for y in (-.118, .118)], [[2*i+1, 2*i+3, 2*i+2, 2*i] for i in range(4)], 'PageText')
    m.box(.010, .172, -.119, .119, .004, .0056, 'Leather')                                                  # the lining of the back cover
    def sheet(P, F, k): m.add(P, F, k); m.add([V(p)-V((0, 0, .0004)) for p in P], [f[::-1] for f in F], 'Paper')
    n = 40
    for q in range(11):                         # stubs: each one leans a little further over, torn unevenly down its length
        lean = .10+q*.13; base = R.uniform(.016, .034); a, b = R.uniform(0, 9), R.uniform(12, 30); P = []
        for i in range(n+1):
            y = -.119+.238*i/n; w_ = max(.005, base+.016*noise.noise(V((y*b, a, q)))+.007*noise.noise(V((y*140, a, q)))+R.uniform(-.0018, .0018))
            if q in (6, 9): w_ += .035*math.exp(-((y-(.07 if q == 6 else -.085))/.022)**2)                     # a longer strip that held on
            for t in (0, .5, 1): g_ = lean*(.55+.7*t); P.append((.003+q*.0011+w_*t*sin(g_), y, .008+w_*t*cos(g_)*(1-.25*t)))
        sheet(P, [[3*i+k, 3*i+3+k, 3*i+4+k, 3*i+1+k][::-1] for i in range(n) for k in (0, 1)], 'PageText')
    for x, y, r in ((.095, -.075, .016), (.135, .03, .010), (.08, .088, .008), (-.10, -.095, .009)):         # scraps
        z = (.0064 if x > 0 else .034); a0 = R.uniform(0, 6); P = [(x, y, z)]+[(x+r*R.uniform(.55, 1.25)*cos(a0+2*pi*i/9), y+r*.7*R.uniform(.55, 1.25)*sin(a0+2*pi*i/9), z+R.uniform(0, .003)) for i in range(9)]; sheet(P, [[0, i+1, (i+1) % 9+1] for i in range(9)], 'PageText')
    export('Book_Torn', [obj(m.mesh('Book_Torn', recalc=False))])
def readables():
    poster(); torn_book()
    for name, k in (('Book_Leather', 'Leather'), ('Book_Red', 'ToyRed'), ('Book_Blue', 'ToyBlue')):
        m = M(); m.box(-.09, .09, -.125, .125, 0, .005, k); m.box(-.09, .09, -.125, .125, .037, .042, k); m.rings([[(-.088, y, .001), (-.099, y, .012), (-.099, y, .030), (-.088, y, .041)] for y in (-.125, .125)], k); m.box(-.086, .083, -.119, .119, .005, .037, 'PageEdge', True)
        for y in (-.085, .075): m.box(-.101, -.09, y, y+.01, .006, .036, 'Iron')
        for a in ((-.07, .07, -.105, -.1), (-.07, .07, .1, .105), (-.07, -.065, -.1, .1), (.065, .07, -.1, .1)): m.box(*a, .041, .0435, 'ToyYellow')
        export(name, [obj(m.mesh(name))])
    m = M(); m.box(-.185, .185, -.13, .13, 0, .005, 'Leather')
    for s_ in (-1, 1): X = [(0, .012), (.03, .030), (.08, .031), (.14, .023), (.176, .014)]; m.rings([[(s_*x, y, .004) for x, _ in X]+[(s_*x, y, z) for x, z in X[::-1]] for y in (-.122, .122)], 'Paper'); m.add([(s_*x, y, z+.0012) for x, z in X for y in (-.118, .118)], [[2*i, 2*i+2, 2*i+3, 2*i+1][::-s_] for i in range(4)], 'PageText')
    m.box(-.004, .006, -.15, .122, .012, .0135, 'ToyRed'); export('Book_Open', [obj(m.mesh('Book_Open', recalc=False))])
    m = M(); P = [(-.075, .004), (-.03, .0015), (.03, .0015), (.075, .006)]; v = [(x, y, z+(.004 if y > 0 and x > 0 else 0)) for x, z in P for y in (-.105, .105)]; f = [[2*i, 2*i+2, 2*i+3, 2*i+1] for i in range(3)]; m.add(v, f, 'PageText'); m.add([(x, y, z-.0008) for x, y, z in v], [q[::-1] for q in f], 'Paper'); export('Note', [obj(m.mesh('Note', recalc=False))])

# ---------------------------------------------------------------- the dead: sculpted, then a sheet is dropped over them with Blender's cloth simulation (head at +Y, lies on z 0)
def corpse(name, seed, sheets, tag, cut, hair, arm_out=False, face=False):       # sheets: (from y, to y, half width, thread spacing); face: lay a small cloth over the face (leave hair 0 under it)
    from mathutils.bvhtree import BVHTree
    R = random.Random(seed); m = M(); digits = []; T_ = 'SkinDead'; j = lambda a=.012: R.uniform(-a, a)
    def blob(c, r, n=12): m.lathe([(max(1e-4, sin(pi*i/8)), -cos(pi*i/8)) for i in range(9)], n, T_); [m.v.__setitem__(k, V((c[0]+m.v[k][0]*r[0], c[1]+m.v[k][1]*r[1], c[2]+m.v[k][2]*r[2]))) for k in range(len(m.v)-9*n, len(m.v))]
    m.rings([[(w*(abs(cos(a))**.8)*(1 if cos(a) > 0 else -1), y, z+h*(abs(sin(a))**.85)*(1 if sin(a) > 0 else -1)) for a in [2*pi*i/20 for i in range(20)]] for y, w, z, h in ((.70, .052, .085, .052), (.62, .058, .09, .056), (.575, .10, .095, .062), (.535, .165, .098, .075), (.47, .185, .10, .088), (.38, .178, .108, .102), (.28, .162, .11, .106), (.18, .146, .10, .092), (.08, .142, .092, .078), (-.02, .152, .093, .082), (-.10, .165, .095, .090), (-.17, .150, .092, .082))], T_)
    for sx in (-1, 1):
        m.tube([(sx*.02, .55, .155), (sx*.09, .555, .165), (sx*.17, .55, .145)], [.010, .011, .010], 6, T_); blob((sx*.085, .40, .165), (.082, .075, .040)); blob((sx*.185, .505, .10), (.055, .065, .062))
        out = arm_out and sx > 0; E = (sx*(.30 if out else .245), .20+j(), .07); H = (sx*(.42 if out else .265), -.05+j(), .045); m.tube([(sx*.185, .50, .10), (sx*.225, .36, .088), E, ((E[0]+H[0])/2, (E[1]+H[1])/2, .064), H], [.050, .046, .037, .036, .024], 10, T_)
        d = (V(H)-V(E)).normalized(); u = V((d.y, -d.x, 0))*sx; P0 = V(H)+d*.055; m.tube([V(H)-d*.005, P0, P0+d*.035], [.026, .035, .033], 10, T_)
        for i, (o, l) in enumerate(((-.028, .068), (-.010, .078), (.010, .072), (.027, .055))): q = P0+d*.022-u*o; a = R.uniform(.25, .5); digits.append(([q, q+d*(.008+l*.45)+V((0, 0, .008)), q+d*(.008+l*.8)+V((0, 0, .002-a*.02)), q+d*(.008+l*cos(a))+V((0, 0, -.014))], .0096, V((0, 0, 1))))
        q = P0-d*.03+u*.022; digits.append(([q, q+d*.035+u*.024+V((0, 0, .008)), q+d*.056+u*.029+V((0, 0, .007)), q+d*.074+u*.030+V((0, 0, .003))], .0122, V((u.x*.5, u.y*.5, .8))))
        f = .035+j(); m.tube([(sx*.085, -.12, .095), (sx*.10, -.30, .098), (sx*.10, -.47, .088), (sx*.102, -.52, .092), (sx*.105, -.64, .075), (sx*.108, -.78, .062), (sx*.11, -.875, .055)], [.086, .076, .056, .053, .052, .036, .031], 12, T_); blob((sx*.10, -.50, .122), (.036, .042, .026))
        m.tube([(sx*.11, -.895, .035), (sx*.113, -.915, .075), (sx*(.122+f), -.935, .15), (sx*(.13+f), -.94, .200)], [.030, .034, .034, .026], 9, T_); m.tube([(sx*(.108+f), -.938, .13), (sx*(.103+f), -.940, .195)], [.022, .0165], 9, T_); m.tube([(sx*(.140+f), -.938, .12), (sx*(.163+f), -.942, .180)], [.020, .0135], 9, T_)
        for i in range(5):                      # toes: the big one on the inside, each with its own bend
            x = sx*(.101+f+(0, .0245, .0420, .0580, .0725)[i]); l = (.050, .046, .041, .035, .028)[i]; z = (.205, .207, .203, .196, .186)[i]; k = j(.004); digits.append(([V((x-sx*.001*i, -.940, z-.014)), V((x, -.934+k, z+l*.42)), V((x+sx*.001*i, -.937+k, z+l*.78)), V((x+sx*.0015*i, -.944+k, z+l))], (.0150, .0112, .0107, .0100, .0094)[i], V((0, 1, .15))))
    o = obj(m.mesh('raw')); bpy.context.view_layer.objects.active = o
    a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = .0045
    a = o.modifiers.new('s', 'SMOOTH'); a.factor = .5; a.iterations = 7
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); g = lambda q, c, w: math.exp(-((q-c)/w)**2)
    for v in me.vertices:                       # what the smoothing washes out: navel, ribs, breastbone, hollow under the ribs
        x, y, z = v.co
        if v.normal.z > .25 and abs(x) < .19 and -.05 < y < .52 and z > .1: q = abs(x); v.co.z += -.011*g(q, 0, .0075)*g(y, .065, .010)+.0025*g(q, 0, .017)*g(y, .080, .006)-.0035*g(q, 0, .012)*g(y, .38, .09)+.0026*sin((y+.42*q)*2*pi/.036)*g(q, .092, .045)*g(y, .255, .065)-.007*g(q, 0, .06)*g(y, .19, .045)-.002*g(q, 0, .006)*g(y, .15, .06)
    o = obj(me); bpy.context.view_layer.objects.active = o; a = o.modifiers.new('d', 'DECIMATE'); me.calc_loop_triangles(); a.ratio = min(1, 9500/len(me.loop_triangles)); bpy.context.view_layer.update()
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; m = M(); m.add([v.co.copy() for v in e.vertices], list({frozenset(p.vertices): list(p.vertices) for p in e.polygons}.values()), T_); bpy.data.objects.remove(o)
    # head: an egg with the features raised or sunk on the face side. x sideways, u towards the crown, f out of the face
    turn_ = Matrix.Translation((0, .765, .098))@Matrix.Rotation(R.uniform(-.28, .28), 4, 'Y')@Matrix.Rotation(-.10, 4, 'X'); g = lambda q, c, w: math.exp(-((q-c)/w)**2)
    def head(k, back=False):
        N_, L_ = (36, 24) if back else (76, 56); rows = []
        for a in range(1, L_):
            t = pi*a/L_; ring = []
            for b in range(N_):
                p = 2*pi*b/N_; dx, du, df = sin(t)*sin(p), -cos(t), sin(t)*cos(p); x, u, f = .073*dx, .112*du+.012, .094*df
                if u < 0: x *= 1-.30*min(1, -u/.10)**1.3; f *= 1+(.06 if df > 0 else -.35)*min(1, -u/.09)
                x *= 1-.10*g(u, .030, .02)*(df > .1)
                if df > .15:
                    s_ = min(1, (df-.15)*3); q = abs(x)
                    f += 1.3*s_*(.010*g(q, 0, .008)*g(u, .014, .022)+.024*g(q, 0, .011)*g(u, -.010, .012)+.009*g(q, .012, .007)*g(u, -.014, .008)+.008*g(q, .027, .022)*g(u, .036, .008)-.021*g(q, .030, .014)*g(u, .017, .011)+.009*g(q, .030, .011)*g(u, .014, .007)-.003*g(q, .030, .012)*g(u, .0085, .002)
                              +.007*g(q, .044, .013)*g(u, -.006, .012)-.014*g(q, .042, .014)*g(u, -.036, .018)+.007*g(q, 0, .019)*g(u, -.040, .0045)+.007*g(q, 0, .016)*g(u, -.054, .0055)-.007*g(q, 0, .021)*g(u, -.047, .0028)+.010*g(q, 0, .015)*g(u, -.080, .012))
                if back: h_ = max(0, min(1, (u-.050+.012*sin(p*5))/.02)) if df > .25 else max(0, min(1, (u+.045)/.03)); x, u, f = [q_*(.93+(k-.93)*h_*(1+.012*sin(p*17+a*2))) for q_ in (x, u, f)]
                ring.append(turn_@V((x, u, f)))
            rows.append(ring)
        m.rings(rows, 'Feather' if back else T_)
    head(1)
    if hair: head(hair, True)
    for sx in (-1, 1): o_ = m.xf; m.xf = turn_@Matrix.Translation((sx*.072, .004, -.008))@Matrix.Rotation(sx*.35, 4, 'Y'); m.rings([[(sx*h, r*.019*sin(2*pi*i/9)*1.5, r*.017*cos(2*pi*i/9)) for i in range(9)] for h, r in ((-.006, .9), (.006, 1), (.010, .85), (.008, .6), (.004, .45), (.006, .1))], T_); m.xf = o_
    nails = M()                                 # on their own until the sheets have fallen, or these catch on them
    for P_, r, up in digits:                    # fingers and toes go on after the smoothing, or they melt together: knuckles, pads and nails
        n_ = 11; q = [V(p) for p in P_]; cat = lambda t: (lambda k, u: .5*((2*q[k])+(q[min(k+1, 3)]-q[max(k-1, 0)])*u+(2*q[max(k-1, 0)]-5*q[k]+4*q[min(k+1, 3)]-q[min(k+2, 3)])*u*u+(3*q[k]-q[max(k-1, 0)]-3*q[min(k+1, 3)]+q[min(k+2, 3)])*u**3))(min(int(t*3), 2), t*3-min(int(t*3), 2))
        C_ = [cat(t) for t in (0, .14, .28, .38, .50, .62, .72, .82, .90, .96, 1)]; m.tube(C_, [r*k for k in (1.05, .98, .95, 1.07, .92, .93, 1.02, 1.03, .92, .68, .22)], 10, T_)
        # a nail is a thin curved plate that lies on the upper side (up), from the cuticle to just past the tip
        toe = up.y > .9; c_ = cat(.80); d_ = (cat(.90)-cat(.70)).normalized(); n__ = (up-d_*up.dot(d_)).normalized(); s__ = d_.cross(n__); end = (cat(1)-c_).length+.06*r; ln = (1.30 if toe else 1.45)*r; rs = []
        for q_, w_, h_ in ((0, .62, .98), (.10, .86, 1.055), (.35, 1, 1.075), (.75, 1, 1.065), (.93, .90, 1.04), (1, .66, 1.02)):      # along the nail: half width, height
            arc = [radians(50)*w_*(k/4-1) for k in range(9)]; o__ = c_+d_*(end-ln*(1-q_)); on_ = lambda a, k: o__+n__*(r*k*cos(a))+s__*(r*k*sin(a)); rs.append([on_(a, h_) for a in arc]+[on_(a, h_-.10) for a in arc[::-1]])
        nails.rings(rs, 'Bone')
    skin = BVHTree.FromPolygons([V(v) for v in m.v], m.f)
    down = lambda x, y, h: (x, y, (skin.ray_cast(V((x, y, 1)), V((0, 0, -1)))[0] or V((0, 0, .19))).z+h)
    for sx in (-1, 1): m.rings([[down(sx*.090+r*cos(2*pi*i/16), .388+r*.92*sin(2*pi*i/16), h) for i in range(16)] for r, h in ((.0135, -.003), (.0130, .0003), (.0070, .0008), (.0046, .0014), (.0040, .0042), (.0018, .0050))], 'Skin')
    ray = turn_.to_3x3()@V((0, 0, -1)); on = lambda x, u, h=.0004: (lambda q: (q[0] if q[0] else turn_@V((x, u, .09)))-ray*h)(skin.ray_cast(turn_@V((x, u, .3)), ray))
    for sx in (-1, 1):                          # closed lashes, brows
        m.tube([on(sx*(.0175+.0245*k/6), .0085-.0035*sin(pi*k/6)) for k in range(7)], [.0004, .0011, .0014, .0015, .0014, .0012, .0004], 4, 'Rubber')
        for k in range(11): a = k/10; q = on(sx*(.012+.034*a), .034+.006*sin(pi*a*.8)); w_ = on(sx*(.012+.034*a+.007), .037+.006*sin(pi*a*.8)-.003*a, .0012); m.tube([q, w_], [.0016, .0004], 3, 'Feather')
    m.tube([on(.021*(k/4-1), -.047-.002*abs(k/4-1)**2) for k in range(9)], [.0003]+[.0012]*7+[.0003], 4, 'PetalDead')
    if cut:                                     # post-mortem incision, sewn up with thick thread
        top = lambda x, y: (skin.ray_cast(V((x, y, 1)), V((0, 0, -1)))[0] or V((x, y, .19))).z+.002
        for L_ in ([(-.14, .50), (-.07, .44), (0, .38)], [(.14, .50), (.07, .44), (0, .38)], [(0, .38), (.004, .28), (-.003, .16), (.002, .06), (0, 0)]):
            P = [V(a).lerp(V(b), k/6) for a, b in zip(L_, L_[1:]) for k in range(6)]+[V(L_[-1])]; m.tube([(x, y, top(x, y)) for x, y in P], [.0035]*len(P), 4, 'PetalDead')
            for a, b in list(zip(P, P[1:]))[::2]: c = (a+b)/2; n = V((a.y-b.y, b.x-a.x)).normalized()*.013; m.tube([(c.x-n.x, c.y-n.y, top(c.x-n.x, c.y-n.y)), (c.x, c.y, top(c.x, c.y)+.003), (c.x+n.x, c.y+n.y, top(c.x+n.x, c.y+n.y))], [.0016]*3, 3, 'Rubber')
    if tag:                                     # a string round the big toe, and the tag that hangs from it
        P_, r, _ = digits[-5]; c = V(P_[1]).lerp(V(P_[2]), .1); m.tube([c+V((cos(a)*r*1.10, sin(a)*r*1.10, 0)) for a in [2*pi*i/14-pi/2 for i in range(15)]], [.0011]*15, 4, 'Leather'); m.tube([c+V((0, -r*1.10, 0)), (.146, -.9605, .205), (.150, -.9620, .180)], [.0011]*3, 4, 'Leather')
        m.box(.118, .182, -.962, -.960, .085, .185, 'Paper')
    B = obj(m.mesh(name, recalc=True)); objs = [B, obj(nails.mesh(name+'_n', recalc=True))]
    for y0, y1, hw, gap in sheets:
        nx, ny = int(2*hw/gap), int((y0-y1)/gap); vs = [(-hw+2*hw*i/nx+R.uniform(-.002, .002), y1+(y0-y1)*k/ny+R.uniform(-.002, .002), .37+.012*sin(i*.35+seed)*cos(k*.22)) for k in range(ny+1) for i in range(nx+1)]; fs = [[k*(nx+1)+i, k*(nx+1)+i+1, (k+1)*(nx+1)+i+1, (k+1)*(nx+1)+i] for k in range(ny) for i in range(nx)]
        me = bpy.data.meshes.new('sheet'); me.from_pydata(vs, [], fs); C = obj(me); tm = M(); tm.box(-.33, .33, -1.05, 1.0, -.03, 0, 'Chrome'); tb = obj(tm.mesh('table'))
        for q in (B, tb): c = q.modifiers.new('c', 'COLLISION'); q.collision.thickness_outer = .006; q.collision.cloth_friction = 12
        c = C.modifiers.new('cl', 'CLOTH'); c.settings.quality = 7; c.settings.mass = .25; c.settings.bending_stiffness = .15; c.settings.tension_stiffness = 12; c.settings.compression_stiffness = 12; c.settings.air_damping = 2; c.collision_settings.distance_min = .005; c.collision_settings.collision_quality = 3; sc = bpy.context.scene; c.point_cache.frame_start = 1; c.point_cache.frame_end = 55; sc.frame_start = 1; sc.frame_end = 55
        for f in range(1, 56): sc.frame_set(f)
        d = C.modifiers.new('sm', 'SMOOTH'); d.factor = .5; d.iterations = 5; d = C.modifiers.new('d', 'DECIMATE'); d.ratio = .5; e = C.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; m = M(); m.add([v.co+V((0, 0, .004)) for v in e.vertices], [list(p.vertices) for p in e.polygons], 'Cloth'); print('SHEET', name, 'z', min(v.co.z for v in e.vertices), max(v.co.z for v in e.vertices), len(e.polygons))
        for q in (C, tb): bpy.data.objects.remove(q)
        B.modifiers.clear(); sc.frame_set(1); objs.append(obj(m.mesh(name+'_s', recalc=False)))
    if face:                                    # shaped, not simulated: a loose cloth tucks itself under the head and looks like a bandage
        import numpy as np
        g_ = .0085; xs = np.arange(-.225, .226, g_); ys = np.arange(.555, .985, g_); X, Y = np.meshgrid(xs, ys)
        top_ = np.array([[(skin.ray_cast(V((x, y, 1)), V((0, 0, -1)))[0] or V((0, 0, 0))).z for x in xs] for y in ys]); Z = np.zeros_like(top_)
        for k in zip(*np.nonzero(top_ > .02)): d = np.hypot(X-X[k], Y-Y[k]); Z = np.maximum(Z, top_[k]-.35*d-8.5*d*d)      # hangs from every high point, steeper further down
        a_ = np.arctan2(X, Y-.765); fall = np.clip((.17-Z)/.17, 0, 1)*np.clip(Z/.05, 0, 1); Z = Z+fall*(.009*np.sin(a_*11+seed)+.006*np.sin(a_*19+seed*2)); Z = np.maximum(Z, .004+.003*np.sin(X*70+seed)**2*np.cos(Y*43)**2)
        for _ in range(3): P_ = np.pad(Z, 1, mode='edge'); Z = np.maximum((P_[:-2, 1:-1]+P_[2:, 1:-1]+P_[1:-1, :-2]+P_[1:-1, 2:]+4*Z)/8, top_)
        ny, nx = Z.shape; m = M(); m.add([(X[j_, i]+.006*sin(Y[j_, i]*31+seed), Y[j_, i]+.005*sin(X[j_, i]*37+seed), Z[j_, i]+.006) for j_ in range(ny) for i in range(nx)], [[j_*nx+i, j_*nx+i+1, (j_+1)*nx+i+1, (j_+1)*nx+i] for j_ in range(ny-1) for i in range(nx-1)], 'Cloth'); objs.append(obj(m.mesh(name+'_f', recalc=False)))
    for q in objs: wrap(q, ('SkinDead', 'Cloth', 'Skin', 'Bone'), 0, -.05, .2, 'Y')                             # skin and sheet textures run round the body
    for q in objs: q.data.shade_smooth() if hasattr(q.data, 'shade_smooth') else [setattr(p, 'use_smooth', True) for p in q.data.polygons]
    if len(objs) > 1: join(objs)
    export(name, [B])
def bodies(): corpse('Body_Autopsy', 5, [(.02, -.74, .46, .0164)], False, True, 0, face=True); corpse('Body_Sheeted', 11, [(.99, -.80, .46, .0164)], True, False, 0); corpse('Body_Uncovered', 23, [(.36, -.78, .46, .0164)], True, False, 0, face=True); corpse('Body_ArmOut', 31, [(.99, -1.02, .46, .0164)], False, False, 0, True)
def player_leg(side, cloth='CoatWool'):         # one of the player's own legs, -1 left, 1 right: pivot at the hip, sole 0.93 m below it, toes towards -Y
    m = M(); R = random.Random(52+side); Z = [0]; rs = []
    while Z[-1] > -.80: Z.append(Z[-1]-R.uniform(.022, .040))
    Z = Z[:-1]+[-.812, -.832, -.846, -.852]
    for j, z in enumerate(Z):
        r = curve([(-.86, .061), (-.80, .060), (-.70, .058), (-.60, .062), (-.50, .062), (-.44, .064), (-.25, .078), (0, .092)], z)*(1.03 if j % 2 else .975)*(.985 if j == len(Z)-1 else 1); y = curve([(-.86, .012), (-.62, .012), (-.46, -.012), (-.2, 0), (0, .004)], z)+R.uniform(-.0015, .0015)
        rs.append([(r*cos(2*pi*k/18)*(1+.012*sin(k*2.3+j)), y+r*1.06*sin(2*pi*k/18), z+.006*sin(2*pi*k/18+j*1.7)) for k in range(18)])
    m.rings(rs, cloth); m.tube([(0, .012, -.80), (0, .010, -.86), (0, .002, -.895)], [.047, .046, .044], 14, 'Leather'); shoe = []; sole = []
    for y, w_, h, x in ((.090, .020, .052, 0), (.080, .032, .078, 0), (.045, .0375, .098, 0), (0, .0375, .104, 0), (-.045, .0385, .088, .001), (-.095, .0455, .066, .003), (-.140, .0460, .056, .004), (-.172, .0370, .047, .002), (-.192, .0200, .034, 0)):
        shoe.append([(-side*x+w_*(abs(cos(t))**.8)*(1 if cos(t) > 0 else -1), y, -.915+h*.5+h*.5*sin(t)) for t in [2*pi*k/14 for k in range(14)]]); sole.append([(-side*x+(w_+.004)*q, y-(.004 if y < 0 else -.004), z) for q, z in ((-1, -.93), (1, -.93), (1, -.908), (-1, -.908))])
    m.rings(shoe, 'Leather'); m.rings(sole, 'Rubber')
    for k in range(5): y = -.022-.021*k; z = -.915+curve([(-.14, .056), (-.095, .066), (-.045, .088), (0, .104)], y)-.001; m.tube([(-.017, y-.004, z-.006), (0, y, z), (.017, y+.004, z-.006)], [.0022]*3, 5, 'Rubber')
    o = obj(m.mesh(f'Player_Leg_{"L" if side < 0 else "R"}')); wrap(o, (cloth, 'Leather'), 0, 0, .065, 'Z'); return o
def cot_hand():                                 # what is under the guard's cot, and the player's own legs for it to take hold of. Both only show during GrabScare
    # Grab_Hand: a dead arm 0.95 m long, reaching towards -Y. Pivot in the middle of the ankle it grips, which stands along Z. The mesh is closed; the shape keys Open_0 (first finger) to Open_4 (thumb) each open one finger
    S_ = (0, .14, .28, .38, .50, .62, .72, .82, .90, .96, 1); K_ = (.72, .98, .93, 1.10, .90, .92, 1.08, 1.0, .90, .66, .22); RA = .046
    FIN = [(.036, .0088, .120), (.012, .0092, .134), (-.012, .0088, .126), (-.034, .0078, .102)]; st = lambda a, r: V((r*sin(radians(a)), r*cos(radians(a)), 0))
    def path(i, open_):                         # centre line of a finger, and which way its back faces
        s_, (z, r, l), a0 = (1, FIN[i], 38) if i < 4 else (-1, (.010, .0108, .096), 30); p0 = st(s_*a0, .060)+V((0, 0, z)); P = [p0]; N = []; n = 40
        for k in range(n):
            s = (k+.5)/n; q = P[-1]
            if open_: a = s_*radians((40 if i < 4 else 58)-(78 if i < 4 else 62)*s); d = V((sin(a), -cos(a), ((.020, .006, -.008, -.024)[i] if i < 4 else .10*l)/l*(1-s*.6)*1.6)).normalized()
            else:
                a = math.atan2(q.x, q.y); d = V((s_*cos(a), -s_*sin(a), (0 if i < 4 else .24))); c = V((q.x, q.y, 0)); d = (d+c.normalized()*((RA+r-c.length)*18)).normalized()
            P.append(q+d*(l/n)); N.append(V((-d.y*s_, d.x*s_, 0)).normalized())
        at = lambda t: P[min(n, round(t*n))]
        return [at(t) for t in S_], N[int(n*.84)], (at(1)-at(.8)).normalized(), at(.87), r
    def fingers(m, open_):
        R_ = []
        for i in range(5):
            a = len(m.v); C, up, d, c, r = path(i, open_); T_ = [(C[min(j+1, 10)]-C[max(j-1, 0)]).normalized() for j in range(11)]; U_ = [t.cross(V((0, 0, 1))).normalized() for t in T_]; m.rings([[c_+r*k*(cos(2*pi*j/10)*u+sin(2*pi*j/10)*t.cross(u)) for j in range(10)] for c_, k, t, u in zip(C, K_, T_, U_)], 'SkinDead'); s = d.cross(up).normalized(); up = s.cross(d).normalized(); rs = []
            for h, k, e in ((.35*r, .8, 0), (.80*r, 1, .10), (.90*r, .84, .16)): rs.append([c+up*(h-.28*r*cos(2*pi*j/12)**2)+s*(r*.66*k*cos(2*pi*j/12))+d*(r*((1.75+e) if sin(2*pi*j/12) > 0 else .8)*k*sin(2*pi*j/12)) for j in range(12)])        # a long, broken nail
            m.rings(rs, 'Bone'); R_.append((a, len(m.v)))
        return R_
    m = M(); w = V((0, .160, 0))
    for i in range(4): k = st(38, .060)+V((0, 0, FIN[i][0])); m.tube([w+V((.002, .012, FIN[i][0]*.42)), w.lerp(k, .45)+V((.004, 0, 0)), k+V((-.001, .010, 0)), k+V((.001, 0, 0)), k+V((.002, -.007, 0))], [.0125, .0108, .0124, .0128, .0080], 10, 'SkinDead'); i < 3 and m.tube([w.lerp(k, .35)+V((-.002, 0, -.011)), k+V((-.007, .012, -.011))], [.010, .0085], 8, 'SkinDead')
    t0 = st(-30, .060)+V((0, 0, .010)); m.tube([w+V((-.006, .004, .006)), w.lerp(t0, .5)+V((-.006, 0, .003)), t0, t0+V((-.003, -.008, .001))], [.0135, .0142, .0136, .0085], 10, 'SkinDead')
    m.tube([(0, .150, 0), (0, .185, 0), (.002, .26, -.002), (0, .36, -.008), (0, .46, -.018), (0, .70, -.030), (0, .95, -.045)], [.0185, .0178, .0205, .0265, .0300, .034, .038], 14, 'SkinDead')
    for x, z in ((.013, .011), (-.012, .008), (.012, -.012)): m.tube([(x*.9, .165, z*.9), (x*1.15, .25, z*1.2), (x*1.1, .36, z*1.3)], [.0062, .0074, .008], 7, 'SkinDead')     # bones and sinews under the skin
    m.tube([(.0165, .182, -.004), (.0175, .192, -.004)], [.0065, .0065], 8, 'SkinDead')
    o = obj(m.mesh('raw')); bpy.context.view_layer.objects.active = o; a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = .0024; a = o.modifiers.new('s', 'SMOOTH'); a.factor = .5; a.iterations = 4
    a = o.modifiers.new('d', 'DECIMATE'); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a.ratio = min(1, 3400/max(1, len(e.data.polygons)*2)); bpy.context.view_layer.update()
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; arm = ([v.co.copy() for v in e.vertices], list({frozenset(p.vertices): list(p.vertices) for p in e.polygons}.values())); bpy.data.objects.remove(o)
    def build(open_, name):
        m = M(); m.add(*arm, 'SkinDead'); own = fingers(m, open_); R = random.Random(41); Y = [.30, .335, .37, .43, .50, .58, .68, .80, .96]; rs = []      # a rotten sleeve, torn off short
        for j, y in enumerate(Y): rs.append([((.046+.030*(y-.3)/.66)*(1+R.uniform(-.07, .07))*cos(2*pi*k/18), y+(R.choice((-.030, -.008, .012, .026)) if j == 0 else R.uniform(-.008, .008)), -.004-.045*(y-.16)/.8+(.043+.030*(y-.3)/.66)*(1+R.uniform(-.07, .07))*sin(2*pi*k/18)) for k in range(18)])
        m.rings(rs, 'Cloth'); return m.mesh(name), own, len(m.v)
    me, own, n = build(False, 'Grab_Hand'); me2, _, n2 = build(True, 'open'); assert n == n2 == len(me.vertices) == len(me2.vertices), (n, n2, len(me.vertices), len(me2.vertices))
    H = obj(me); wrap(H, ('SkinDead', 'Cloth', 'Bone'), 0, 0, .05, 'Y'); H.shape_key_add(name='Basis', from_mix=False)
    for i, (a, b) in enumerate(own):
        k = H.shape_key_add(name=f'Open_{i}', from_mix=False)
        for v in range(a, b): k.data[v].co = me2.vertices[v].co
    export('Grab_Hand', [H])
    # Player_Leg_L, _R: pivot at the hip, sole 0.93 m below it, toes towards -Y. Dark trousers over a work boot. Player_Hem: the bottom of their jacket, between the hips, so the legs don't end in mid-air
    legs = []; m = M(); R = random.Random(60); m.rings([[(a*(1+R.uniform(-.02, .02))*cos(2*pi*k/22), b*(1+R.uniform(-.02, .02))*sin(2*pi*k/22), z+(.008*sin(k*1.9) if j == 0 else 0)) for k in range(22)] for j, (z, a, b) in enumerate(((-.17, .205, .150), (-.155, .212, .156), (-.05, .205, .150), (.08, .185, .135), (.22, .19, .14), (.34, .20, .15)))], 'Leather'); m.tube([(0, -.158, z) for z in (-.16, -.05, .08, .2, .33)], [.006]*5, 5, 'Chrome'); o = obj(m.mesh('Player_Hem')); wrap(o, ('Leather',), 0, 0, .18, 'Z'); legs.append(o)
    legs += [player_leg(side) for side in (-1, 1)]
    export('Player_Legs', legs)
def lenora():                                   # a necklace left on a grave, and the name for the cross there
    from mathutils.bvhtree import BVHTree
    g = G['Mound']; tree = BVHTree.FromPolygons([v.co for v in g.vertices], [p.vertices for p in g.polygons]); K = 1.9; P_ = 3.0; X0, Y0 = .06, .70       # shares the pivot of Grave_Plot and lies on its gravel, at the head end
    def ground(x, y): h = tree.ray_cast(V((x, y, 2)), V((0, 0, -1)))[0]; return h.z if h else 0
    def lie(x, y): c, s = cos(.35), sin(.35); x, y = K*(c*x-s*y)+X0, K*(s*x+c*y)+Y0; return V((x, y, ground(x, y)+.0125))
    m = M(); n = 144; C = [lie(.052*cos(t)*(1+.16*sin(3*t+.7)), .060*sin(t)*(1+.10*sin(2*t))+.022) for t in [2*pi*i/n-pi/2 for i in range(n)]]; L_ = [0]
    for _ in range(6): C = [V((c.x, c.y, max(c.z, (C[i-1].z+c.z+C[(i+1) % n].z)/3))) for i, c in enumerate(C)]       # a chain bridges the smallest hollows
    for a, b in zip(C, C[1:]+C[:1]): L_.append(L_[-1]+(b-a).length)
    def at(s): s %= L_[-1]; i = next(j for j in range(n) if L_[j+1] >= s); return C[i].lerp(C[(i+1) % n], (s-L_[i])/(L_[i+1]-L_[i]))
    links = 2*round(L_[-1]/.0500)       # thick, so that it can be made out from standing height by torchlight
    for i in range(links):
        s = L_[-1]*i/links; c, d = at(s), (at(s+.005)-at(s-.005)).normalized(); u = d.cross(V((0, 0, 1))).normalized(); up = u.cross(d); tilt = .35 if i % 2 else 1.15; w = (u*cos(tilt)+up*sin(tilt)).normalized(); N_ = d.cross(w); vs = []
        for j in range(10): q = 2*pi*j/10; p = c+d*(.0185*cos(q))+w*(.0110*sin(q)); o_ = (p-c).normalized(); vs += [p+(o_*cos(e)+N_*sin(e))*.0050 for e in [2*pi*k/5 for k in range(5)]]
        m.add(vs, [[j*5+e, j*5+(e+1) % 5, ((j+1) % 10)*5+(e+1) % 5, ((j+1) % 10)*5+e] for j in range(10) for e in range(5)], 'Gold')
    a, b = C[0], lie(0, -.038-.022); z = max(ground(b.x+dx, b.y+dy) for dx in (-.02, 0, .02) for dy in (-.04, -.02, 0, .02))+.0150; d = V((b.x-a.x, b.y-a.y, 0)).normalized()       # a drop of dark red glass in a gold claw
    m.xf = Matrix.Translation((a.x+d.x*.016, a.y+d.y*.016, z))@Matrix.Rotation(math.atan2(d.y, d.x)+pi/2, 4, 'Z')@Matrix.Rotation(radians(90), 4, 'X')@Matrix.Diagonal((P_, P_*.62, P_, 1))
    m.lathe([(.0008, .0), (.0060, .0040), (.0092, .0100), (.0086, .0160), (.0050, .0215), (.0008, .0250)], 9, 'CarPaintCleanRed'); m.lathe([(.0070, .0040), (.0080, .0052), (.0070, .0064)], 12, 'Gold'); m.tube([(0, 0, -.004), (0, 0, .002)], [.0018, .0042], 7, 'Gold')
    for q in (-1, 1): m.tube([(q*.0088, 0, .013), (q*.0072, 0, .005), (q*.002, 0, 0)], [.0010, .0013, .0012], 5, 'Gold')
    N = obj(m.mesh('Necklace'))
    for p in N.data.polygons: p.use_smooth = N.data.materials[p.material_index].name == 'Gold'
    export('Lenora_Necklace', [N])
    global SC; sc, SC = SC, (1.15, 1.15, 1.4); m = M()       # on the block under the cross, and shares the headstone's pivot like the others
    for s, size, z in (('LENORA VANE', .078, .268), ('1851-1874', .056, .205)): text(m, s, size, 0, -.200, z, .006)
    O = obj(m.mesh('Name_Lenora')); SC = sc; export('Grave_Name_Lenora', [O])
def spider():                                   # leg span about 0.45 m, faces -Y. Legs pivot at the hip along their own X; fangs hang from their own pivots and point down
    R = random.Random(8); m = M(); H_, J_ = 'Feather', 'PetalDead'
    def ball(m, c, r, mat, n=14, k=10): m.rings([[(c[0]+r[0]*sin(pi*j/k)*cos(2*pi*i/n), c[1]+r[1]*-cos(pi*j/k), c[2]+r[2]*sin(pi*j/k)*sin(2*pi*i/n)) for i in range(n)] for j in range(1, k)], mat)
    def fur(m, c, r, n, l, w=.0011, back=.5):
        for _ in range(n): d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); p = V((c[0]+d.x*r[0]*.95, c[1]+d.y*r[1]*.95, c[2]+d.z*r[2]*.95)); q = p+(d+V((0, back, 0))).normalized()*l*R.uniform(.5, 1.3); m.tube([p, q], [w, .0002], 3, R.choice((H_, H_, H_, J_)))
    A = ((0, .078, .060), (.047, .064, .045)); C = ((0, -.016, .045), (.036, .042, .025))
    ball(m, *A, H_, 18, 12); fur(m, *A, 620, .019); ball(m, *C, H_, 16, 10); fur(m, *C, 380, .012); ball(m, (0, .022, .047), (.012, .02, .011), H_, 8, 6)
    ball(m, (0, -.050, .056), (.021, .016, .016), H_, 12, 8); fur(m, (0, -.050, .058), (.021, .015, .016), 90, .008, .0008, -.2)       # brow
    for x, y, z, r in ((.0072, -.0640, .0600, .0062), (.0195, -.0585, .0610, .0042), (.0095, -.0600, .0705, .0034), (.0215, -.0520, .0690, .0032)):
        for sx in (-1, 1): ball(m, (sx*x, y, z), (r*1.22, r*.8, r*1.22), 'Rubber', 9, 7); ball(m, (sx*x, y-r*.45, z), (r*.8, r*.75, r*.8), 'Eyes', 9, 7)
    ball(m, (0, -.050, .022), (.011, .014, .010), 'PetalDead', 9, 7)       # the mouth behind the fangs
    for sx in (-1, 1): m.tube([(sx*.026, -.044, .040), (sx*.042, -.074, .058), (sx*.040, -.106, .048), (sx*.032, -.126, .026), (sx*.030, -.130, .012)], [.0062, .0068, .0062, .0046, .002], 8, H_); fur(m, (sx*.040, -.095, .050), (.007, .030, .010), 60, .010, .0008, -.3)
    P = [obj(m.mesh('Spider_Body'))]
    for sx in (-1, 1):                          # jaw and fang, one each side
        m = M(); ball(m, (0, -.004, -.012), (.0125, .0135, .021), H_, 11, 9); fur(m, (0, -.006, -.012), (.0125, .0130, .020), 90, .008, .0008, -.6)
        m.tube([(0, -.009, -.028), (sx*.001, -.014, -.040), (-sx*.001, -.0145, -.053), (-sx*.004, -.010, -.066)], [.0062, .0050, .0032, .0003], 9, 'Rubber'); P.append(obj(m.mesh(f'Spider_Fang_{"RL"[sx > 0]}'), loc=(sx*.0135, -.056, .044)))
    for sx in (-1, 1):
        for i, (a, L) in enumerate(((58, 1.12), (22, .94), (-16, .92), (-50, 1.15))):       # degrees forward of straight out
            m = M(); pts = [V(p)*L for p in ((0, 0, 0), (.022, 0, .012), (.082, 0, .070), (.105, 0, .072), (.168, 0, .008), (.215, 0, -.036), (.232, 0, -.045))]; rad = [.0092, .0105, .0085, .0088, .0062, .0036, .0008]
            m.tube(pts, rad, 9, H_)
            for k in (2, 4): m.tube([pts[k], pts[k].lerp(pts[k+1], .16)], [rad[k]*1.1, rad[k]*1.08], 9, J_)
            for _ in range(190): k = R.randrange(1, 6); p = pts[k].lerp(pts[k+1], R.random()); d = V((R.uniform(-.2, .8), R.gauss(0, 1), R.gauss(0, 1))).normalized(); m.tube([p, p+d*R.uniform(.007, .019)], [.0009, .0002], 3, R.choice((H_, H_, J_)))
            t = -radians(a) if sx > 0 else pi+radians(a); P.append(obj(m.mesh(f'Spider_Leg_{"RL"[sx > 0]}{i+1}'), loc=(sx*.024, -.032+.012*i, .045), rz=t))
    for o in P: o.data.shade_smooth()
    export('Spider', P)

def rat():                                      # nose to tail root about 0.26 m, faces -Y, feet at z 0. RatScare hangs the parts on each other: legs, head and tail on the two halves of the back, which bend at the middle
    R = random.Random(23); m = M(); F_, S_ = 'RatFur', 'Skin'
    def ball(m, c, r, mat, n=12, k=8): m.rings([[(c[0]+r[0]*sin(pi*j/k)*cos(2*pi*i/n), c[1]+r[1]*-cos(pi*j/k), c[2]+r[2]*sin(pi*j/k)*sin(2*pi*i/n)) for i in range(n)] for j in range(1, k)], mat)
    def hide(m, prof, n, l, lie=1.5):           # prof: (y, half width, half height, z). A lumpy skin, then wet tufts lying backwards
        k = 18; m.rings([[((rx*(1+.05*sin(5*a+y*90)))*cos(a), y, z+rz*(1+.04*sin(3*a+y*130))*sin(a)) for a in [2*pi*i/k for i in range(k)]] for y, rx, rz, z in prof], F_)
        for _ in range(n):
            j = R.randrange(len(prof)-1); f = R.random(); y, rx, rz, z = [a+(b-a)*f for a, b in zip(prof[j], prof[j+1])]; a = R.uniform(-.5, pi+.5); o = V((cos(a), 0, sin(a)))
            p = V((rx*.97*cos(a), y, z+rz*.97*sin(a))); q = p+(o*R.uniform(.35, .9)+V((R.gauss(0, .3), lie, R.gauss(0, .2)))).normalized()*l*R.uniform(.5, 1.4); m.tube([p, p.lerp(q, .6)+o*.0008, q], [.0013, .0009, .0002], 3, F_ if R.random() > .06 else 'PetalDead')
    P = []; Z = .055                            # the back bends at (0, 0, Z)
    hide(m, [(-.030, .027, .030, -.003), (.005, .035, .038, -.001), (.040, .041, .043, 0), (.075, .038, .040, -.004), (.100, .024, .026, -.011), (.116, .010, .011, -.015)], 900, .015); P.append(obj(m.mesh('Rat_Rump'), loc=(0, 0, Z)))
    m = M(); hide(m, [(.034, .030, .032, -.002), (.002, .034, .036, -.001), (-.028, .031, .034, -.003), (-.052, .025, .029, -.004), (-.074, .018, .021, -.003)], 700, .012); P.append(obj(m.mesh('Rat_Chest'), loc=(0, 0, Z)))
    m = M(); hide(m, [(.014, .015, .017, 0), (-.010, .0205, .021, .002), (-.028, .018, .018, .001), (-.046, .0118, .0115, -.004), (-.060, .0074, .0070, -.008), (-.067, .0040, .0040, -.009)], 380, .007)
    ball(m, (0, -.0675, -.008), (.0042, .0034, .0034), S_)
    for sx in (-1, 1):
        ball(m, (sx*.0182, -.003, .0225), (.0105, .0026, .0125), S_, 12, 8); ball(m, (sx*.0182, -.0050, .0220), (.0078, .0018, .0095), 'PetalDead', 10, 6)       # ragged ears
        ball(m, (sx*.0150, -.0300, .0080), (.0046, .0052, .0050), 'Rubber', 10, 8); ball(m, (sx*.0172, -.0322, .0092), (.0026, .0028, .0028), 'Eyes', 9, 7)
        m.tube([(sx*.0014, -.0610, -.0125), (sx*.0015, -.0635, -.0185), (sx*.0012, -.0620, -.0250)], [.0014, .0013, .0005], 6, 'Bone')
        for i in range(8): a = R.uniform(-.5, .5); l = R.uniform(.020, .036); m.tube([(sx*.006, -.056, -.008), (sx*(.006+l*.6), -.060-l*.15, -.008+a*l*.5), (sx*(.006+l), -.054, -.010+a*l)], [.00035, .00025, .0001], 3, 'Bone')
    P.append(obj(m.mesh('Rat_Head'), loc=(0, -.066, Z)))
    def foot(m, y, z, L):                       # bare foot flat on the floor, claws forward
        m.tube([(0, y, z+.004), (0, y-L*.6, z+.0032)], [.0036, .0044], 7, S_)
        for a in (-.55, -.18, .18, .55): e = V((L*.55*sin(a), y-L*.55-L*.45*cos(a), z+.0024)); m.tube([(0, y-L*.5, z+.0034), e], [.0020, .0014], 5, S_); m.tube([e, e+V((.003*sin(a), -.0048, -.0018))], [.0010, .0001], 4, 'Bone')
    for sx in (-1, 1):
        h = .043; m = M(); m.tube([(0, 0, .004), (sx*.003, .008, -.015), (sx*.003, 0, -.028)], [.0105, .0085, .0050], 9, F_); m.tube([(sx*.003, 0, -.026), (0, -.001, -h+.004)], [.0040, .0032], 7, S_); foot(m, .001, -h, .017); P.append(obj(m.mesh(f'Rat_Front_{"RL"[sx > 0]}'), loc=(sx*.021, -.046, h)))
        h = .050; m = M(); ball(m, (0, -.004, -.008), (.0125, .0230, .0210), F_); m.tube([(sx*.002, -.012, -.020), (sx*.002, .012, -.034)], [.0095, .0052], 9, F_); m.tube([(sx*.002, .011, -.032), (0, .014, -h+.005)], [.0046, .0036], 7, S_); foot(m, .015, -h, .034); P.append(obj(m.mesh(f'Rat_Back_{"RL"[sx > 0]}'), loc=(sx*.030, .064, h)))
    n = 10; L = .026; r = lambda i: .0062*(1-i/n)**.8+.0011
    for i in range(n):                          # bare, ringed tail
        m = M(); q = 5; pts = [(0, -.002+(L+.004)*j/(q*2), 0) for j in range(q*2+1)]; m.tube(pts, [(r(i)+(r(i+1)-r(i))*j/(q*2))*(1.0 if j % 2 else .90) for j in range(q*2+1)], 8, S_); P.append(obj(m.mesh(f'Rat_Tail_{i}'), loc=(0, .110+L*i, .041)))
    for o in P: o.data.shade_smooth()
    export('Rat', P)
    m = M(); k = 15; r = [R.uniform(.90, 1.12) for _ in range(k+1)]; arc = lambda s, w: [(s*.072*r[i]*w(i)*cos(pi*i/k), s*.105*r[i]*w(i)*sin(pi*i/k)) for i in range(k+1)]      # a gnawed hole for a board: lies on the surface, faces -Y, floor at z 0
    m.prism(arc(1, lambda i: 1), -.002, 0, 'Y', 'Rubber')
    for i in range(k): a = pi*(i+R.random())/k; c = V((.074*cos(a), 0, .108*sin(a))); t = V((-sin(a), 0, cos(a))); u = V((cos(a), 0, sin(a))); w = R.uniform(.006, .011); m.add([c-t*w+u*.007, c+t*w+u*.007, c+t*w*.5-u*R.uniform(.004, .016), c-t*w*.4+u*.002+V((0, -.007, 0)), c+t*w*.4+u*.002+V((0, -.007, 0))], [[0, 1, 4, 3], [1, 2, 4], [2, 3, 4], [2, 0, 3], [0, 2, 1]], 'Wood')
    export('Rat_Hole', [obj(m.mesh('Rat_Hole'))])

def key():                                      # old iron key about 0.13 m long with a paper tag, lying flat; bow at -Y
    m = M(); m.tube([(.021*cos(2*pi*i/16), -.048+.024*sin(2*pi*i/16), .006) for i in range(17)], [.0042]*17, 7, 'Iron')
    m.tube([(0, -.025, .006), (0, .066, .006)], [.0045, .0042], 8, 'Iron')
    for y, r in ((-.022, .0075), (-.015, .006), (.034, .006)): m.tube([(0, y-.002, .006), (0, y+.002, .006)], [r, r], 8, 'Iron')
    for a, b, x in ((.042, .049, .022), (.051, .055, .015), (.057, .064, .022)): m.box(.002, x, a, b, .0038, .0082, 'Iron')
    m.box(.002, .009, .042, .064, .0038, .0082, 'Iron')
    m.tube([(-.012, -.068, .008), (-.022, -.078, .010), (-.030, -.076, .004)], [.0009]*3, 4, 'Leather')
    m.xf = Matrix.Translation((-.045, -.072, .001))@Matrix.Rotation(.5, 4, 'Z'); m.prism([(-.026, -.013), (.012, -.013), (.019, 0), (.012, .013), (-.026, .013)], 0, .0012, 'Z', 'Paper'); m.xf = Matrix()
    export('Key_Mortuary', [obj(m.mesh('Key_Mortuary'))])

def lock_plate():                               # small lock for a drawer: a plate with a keyhole. Pivot in the middle of the hole, on the surface it is fixed to
    m = M(); hole = [(.0085*cos(a), .003+.0085*sin(a)) for a in [radians(-62+i*(304/11)) for i in range(12)]]+[(-.006, -.017), (.006, -.017)]
    m.prism([(-.026, -.034), (.026, -.034), (.026, .026), (0, .036), (-.026, .026)], -.005, 0, 'Y', 'Chrome', [hole]); m.box(-.014, .014, -.0012, 0, -.022, .016, 'Rubber')
    for x in (-.019, .019):
        for z in (-.027, .021): m.box(x-.003, x+.003, -.0075, -.005, z-.003, z+.003, 'Iron')
    export('Lock_Plate', [obj(m.mesh('Lock_Plate'))])

def padlock():                                  # four-number padlock hanging on a staple. Pivot in the middle of the row of wheels, .027 out from the surface. Wheel 1 is the left one
    m = M(); m.box(-.052, .052, -.019, .019, -.034, .032, 'Iron'); P = [obj(m.mesh('Padlock_Body', .003))]
    m = M(); [m.box(*sorted((s*.043, s*.049)), -.0215, -.018, -.0012, .0012, 'Chrome') for s in (-1, 1)]; P.append(obj(m.mesh('Padlock_Mark')))
    for i in range(4):
        m = M(); r = .0245; m.prism([(r*cos(radians(18+36*k)), r*sin(radians(18+36*k))) for k in range(10)], -.0085, .0085, 'X', 'Porcelain')
        for d in range(10): m.xf = Matrix.Rotation(-radians(36*d), 4, 'X'); text(m, str(d), .0155, 0, -r*cos(radians(18)), -.0054, .0004, 'Rubber')       # 0 faces the front
        P.append(obj(m.mesh(f'Padlock_Wheel_{i+1}'), loc=(-.03+.02*i, 0, 0)))
    m = M(); m.tube([(-.056, 0, -.012), (-.056, 0, .02)]+[(-.028-.028*cos(pi*k/8), 0, .024+.026*sin(pi*k/8)) for k in range(9)]+[(0, 0, .02), (0, 0, -.004)], [.0052]*13, 8, 'Chrome'); P.append(obj(m.mesh('Padlock_Shackle'), loc=(.028, 0, .026)))
    m = M(); m.box(-.02, .02, .0235, .027, .046, .1, 'Iron'); m.tube([(0, .008+.016*cos(2*pi*k/14), .0765+.016*sin(2*pi*k/14)) for k in range(15)], [.0024]*15, 6, 'Iron'); P.append(obj(m.mesh('Padlock_Hasp')))
    export('Padlock', P)

def waking_body():                              # what the player sees of themselves as they wake on the slab. Pivots at the hips, standing up, front faces -Y. Unity bends the legs (WakingBody)
    m = M(); R = random.Random(60); n = 28          # the bottom of the jacket, with creases across the lap
    def ring(z, a, f, b, w=.012): return [(a*(1+R.uniform(-w, w))*cos(2*pi*k/n), (b if sin(2*pi*k/n) > 0 else f)*(1+R.uniform(-w, w))*sin(2*pi*k/n), z+.004*sin(k*1.9)) for k in range(n)]
    m.rings([ring(*q) for q in ((-.115, .188, .118, .12), (-.100, .196, .126, .13), (-.05, .192, .128, .13), (.0, .186, .124, .125), (.06, .178, .118, .12), (.12, .176, .118, .12))], 'Leather'); m.tube([(0, -.128, z) for z in (-.105, -.05, 0, .06, .11)], [.005]*5, 6, 'Chrome'); hem = obj(m.mesh('Waking_Hem'))
    m = M(); m.rings([ring(*q) for q in ((.05, .178, .110, .110), (.075, .187, .118, .11), (.10, .182, .112, .11), (.16, .184, .114, .11), (.19, .180, .108, .11), (.25, .188, .114, .11), (.31, .194, .116, .11), (.37, .200, .116, .11), (.43, .204, .108, .11), (.48, .196, .092, .10), (.52, .150, .072, .085), (.55, .092, .062, .070))], 'Leather')
    m.tube([(0, -curve([(.05, .114), (.10, .116), (.19, .112), (.31, .120), (.40, .116), (.48, .096), (.53, .070)], z), z) for z in (.05, .10, .16, .22, .28, .34, .40, .45, .49, .53)], [.0055]*10, 6, 'Chrome')      # zip
    c = [(.088*cos(t), -.004+.074*sin(t), .555-.018*sin(t)) for t in [2*pi*k/18 for k in range(19)]]; m.tube(c, [.017]*19, 7, 'Leather')      # collar
    for sx in (-1, 1): m.tube([(sx*.150, .006, .490), (sx*.190, .010, .480), (sx*.222, .020, .435), (sx*.238, .030, .36), (sx*.246, .036, .28), (sx*.250, .040, .20)], [.060, .068, .066, .061, .060, .058], 14, 'Leather'); m.tube([(sx*(.172+.062*cos(t)*.12), .010+.071*sin(t), .478+.071*cos(t)) for t in [2*pi*k/16 for k in range(17)]], [.004]*17, 5, 'Leather')      # upper arms, and the seams where they are sewn on
    top = obj(m.mesh('Waking_Jacket')); [wrap(o, ('Leather',), 0, 0, .18, 'Z') for o in (hem, top)]
    legs = [player_leg(side, 'Denim') for side in (-1, 1)]      # what they wore at home, in scene0_house.py
    for o in legs: o.name = o.name.replace('Player', 'Waking'); o.data.name = o.name
    export('Waking_Body', [hem, top]+legs)
def lights():                                   # a wall switch (pivot on the wall, middle of the plate) and a hanging lamp (pivot in the middle of the bulb), both to be placed in Unity
    m = M(); m.box(-.042, .042, -.010, 0, -.066, .066, 'Porcelain'); m.box(-.034, .034, -.015, -.009, -.058, .058, 'Porcelain'); m.box(-.009, .009, -.0165, -.0145, -.022, .022, 'Rubber')
    for z in (-.044, .044): m.box(-.004, .004, -.018, -.014, z-.004, z+.004, 'Iron')
    v = M(); v.tube([(0, .002, 0), (0, -.012, 0), (0, -.030, 0), (0, -.036, 0)], [.0045, .0050, .0075, .0045], 8, 'Chrome')
    export('Light_Switch', [obj(m.mesh('Light_Switch_Plate', .002)), obj(v.mesh('Light_Switch_Lever'), loc=(0, -.014, 0))])
    m = M(); m.tube([(0, 0, 1.25), (0, 0, .12)], [.012, .012], 4, 'Iron'); m.lathe([(.05, .17), (.34, -.06), (.32, -.08), (.04, .12)], 10, 'Iron')      # same shape as pend() in mortuary()
    g = M(); g.lathe([(.03, .1), (.09, 0), (.07, -.1), (.01, -.13)], 7, 'LampGlass'); export('Lamp_Pendant', [obj(m.mesh('Lamp_Shade')), obj(g.mesh('Lamp_Bulb'))])
    # Desk_Lamp: iron foot, bent brass arm, a small shade like the ones on the ceilings. Pivot under the foot; the arm reaches .36 towards -Y and the bulb hangs at (0, -.36, .37)
    m = M(); m.lathe([(.088, 0), (.090, .012), (.080, .022), (.040, .032), (.020, .046), (.016, .060)], 20, 'Iron'); m.lathe([(.016, .055), (.019, .062), (.016, .072), (.010, .080)], 12, 'Gold')
    A = [(0, 0, .07), (0, .012, .18), (0, .010, .30), (0, -.012, .41), (0, -.060, .495), (0, -.130, .545), (0, -.210, .555), (0, -.290, .530), (0, -.340, .490), (0, -.358, .452)]; m.tube(A, [.0075]*len(A), 10, 'Gold')
    m.lathe([(.012, .462), (.020, .452), (.022, .430), (.032, .424)], 14, 'Gold', (0, -.36)); m.lathe([(.030, .432), (.052, .422), (.118, .352), (.124, .340), (.118, .340), (.050, .412), (.020, .418)], 20, 'Iron', (0, -.36)); m.box(.045, .058, -.008, .008, .026, .040, 'Gold')
    g = M(); g.lathe([(.012, .415), (.014, .398), (.028, .376), (.030, .362), (.022, .345), (.002, .336)], 14, 'LampGlass', (0, -.36)); export('Desk_Lamp', [obj(m.mesh('Desk_Lamp')), obj(g.mesh('Desk_Lamp_Bulb'))])

def ghost():                                    # 2.45 m, starved, arms down to its shins. The head pivots at the neck, the arms at the shoulders. Made to be read in a glimpse: pale face, black holes, wrong proportions
    n = 28; R = random.Random(91); wob = [R.uniform(.96, 1.04) for _ in range(n)]
    def ring(w, d, c, h, fold=0, torn=0):
        k = [wob[i]*(1+fold*sin(9*2*pi*i/n+.6)) for i in range(n)]; return [(w*k[i]*cos(2*pi*i/n), c+d*k[i]*sin(2*pi*i/n), h+R.uniform(0, torn)) for i in range(n)]
    m = M(); m.rings([ring(.27, .30, .10, .06, .16, .22), ring(.235, .25, .08, .40, .14), ring(.175, .17, .05, .85, .11), ring(.140, .115, .015, 1.18, .08), ring(.150, .118, -.02, 1.42, .06), ring(.168, .115, -.06, 1.64, .04), ring(.185, .095, -.09, 1.79, .02), ring(.12, .08, -.105, 1.865), ring(.055, .055, -.12, 1.90)], 'Cloth')
    m.tube([(0, -.10, 1.84), (0, -.125, 1.95), (0, -.15, 2.07)], [.046, .036, .040], 9, 'SkinDead')
    for sx in (-1, 1): m.tube([(sx*.01, -.165, 1.87), (sx*.08, -.17, 1.855), (sx*.165, -.12, 1.835)], [.010, .014, .012], 6, 'SkinDead')      # collarbones
    parts = [obj(m.mesh('Ghost_Body'))]
    for sx in (-1, 1):
        a = M(); q = 12; c = [R.uniform(-.09, .02) for _ in range(q)]; tube = lambda r, x, y, z, k=0: [(x+r*cos(2*pi*i/q), y+r*sin(2*pi*i/q), z+k*c[i]) for i in range(q)]
        a.rings([tube(.03, -sx*.05, 0, .045), tube(.060, 0, 0, .01), tube(.056, sx*.025, 0, -.14), tube(.070, sx*.045, -.01, -.30, 1), tube(.058, sx*.045, -.01, -.28, 1), tube(.03, sx*.03, 0, -.12)], 'Cloth')
        a.tube([(sx*.02, 0, -.08), (sx*.05, -.01, -.30), (sx*.075, -.02, -.50), (sx*.078, -.025, -.535), (sx*.075, -.045, -.58), (sx*.065, -.09, -.82), (sx*.06, -.12, -1.02)], [.034, .028, .024, .033, .026, .023, .018], 9, 'SkinDead')      # knobbly elbow
        a.rings([[(sx*.06+w*cos(2*pi*i/10), -.125+d*sin(2*pi*i/10), z) for i in range(10)] for w, d, z in ((.018, .016, -1.01), (.032, .016, -1.05), (.040, .015, -1.10), (.037, .012, -1.13))], 'SkinDead')
        for f, (x, spread, ln) in enumerate(((-.030, -.34, .25), (-.010, -.10, .30), (.011, .12, .29), (.031, .36, .24), (-.038, -.95, .17))):      # the last is the thumb
            P = [(sx*(.06+x), -.125, -1.12 if f < 4 else -1.06)]
            for part, bend in ((.38, .15), (.34, .55), (.28, .20)): e = P[-1]; P.append((e[0]+sx*sin(spread)*ln*part, e[1]-sin(bend)*ln*part, e[2]-cos(bend)*cos(spread)*ln*part))
            a.tube(P, [.0105, .0125, .0100, .0060], 6, 'SkinDead'); d = V(P[-1])-V(P[-2]); a.tube([V(P[-1])-d*.25, V(P[-1])+d*.2, V(P[-1])+d*.75], [.0072, .0066, .0010], 6, 'Rubber')
        parts.append(obj(a.mesh('Ghost_Arm_'+('R' if sx < 0 else 'L')), loc=(sx*.185, -.09, 1.79)))
    # Head, measured from the neck. The face is a sheet pushed in and out: no eyes in the sockets, and a mouth hanging open far too long
    dip = lambda x, y, cx, cy, rx, ry, p=2: max(0, 1-(((x-cx)/rx)**2+((y-cy)/ry)**2))**(1/p); Z = .165
    def skin(u, v):                             # u, v: -1..1. Returns the point and how deep in a hole it is
        w = .082*(1-.42*max(0, -v)**1.5-.10*max(0, v)**3); x = u*w; y = v*.170; ax = abs(x); d = .055+.080*max(0, 1-(u*u*.90+v*v*.35))**.5
        d += .013*dip(ax, y, .032, .085, .034, .016)+.013*dip(ax, y, .052, .022, .022, .020)+.013*dip(x, y, 0, .030, .010, .040)-.017*dip(ax, y, .050, -.040, .026, .060)       # brow, cheekbones, nose; sunken cheeks
        eye, mouth, nose = dip(ax, y, .035, .052, .0300, .0290), dip(x, y, 0, -.080, .037+.004*sin(y*150), .076, 3), dip(ax, y, .007, .006, .006, .012)
        d -= .036*eye+.055*mouth+.014*nose+.0016*sin(x*240+3*sin(y*70))*(1-max(eye, mouth)); return (x, -.02-d, y+Z), max(eye, mouth, nose)
    c = M(); K = 60; N = 34; g = [skin(0, 0)[0]]+[skin(r*cos(2*pi*i/K), r*sin(2*pi*i/K))[0] for r in [((k+1)/N)**.9 for k in range(N)] for i in range(K)]       # rings from the middle out, so the edge is smooth
    at = lambda k, i: 1+k*K+i % K; c.add(g, [[0, at(0, i), at(0, i+1)] for i in range(K)]+[[at(k, i), at(k+1, i), at(k+1, i+1), at(k, i+1)] for k in range(N-1) for i in range(K)], 'SkinDead')
    fm = c.mesh('f', recalc=False)
    for f in fm.polygons: f.use_smooth = True
    h = M()
    for cx, cz, rx, rz, back in ((-.035, .052, .0297, .0287, .020), (.035, .052, .0297, .0287, .020), (0, -.080, .0390, .0755, .022), (-.007, .006, .0055, .011, .010), (.007, .006, .0055, .011, .010)):      # what is in the holes: nothing. Each sits a little below the skin
        y = skin(cx/.075, cz/.170)[0][1]; edge = min(skin((cx+sx*rx*1.25)/.075, cz/.170)[0][1] for sx in (-1, 1)); h.prism([(cx+rx*cos(2*pi*i/22), cz+Z+rz*sin(2*pi*i/22)) for i in range(22)], edge+back*.55, edge+back*.55+.012, 'Y', 'Feather')
    E = lambda w, d, y, z: [(w*cos(2*pi*i/16), y+d*sin(2*pi*i/16), z) for i in range(16)]
    h.rings([E(.045, .045, .0, -.03), E(.058, .062, .02, .06), E(.084, .078, .025, .15), E(.092, .088, .02, .24), E(.080, .082, .01, .31), E(.045, .05, .005, .352), E(.008, .01, .005, .364)], 'Feather')      # skull, under the hair
    for up in (1, -1):                          # uneven teeth
        for i in range(8): t = -1+2*(i+.5)/8; x = .029*t; e = -.080+up*.070*(1-t*t)**.5; ln = R.uniform(.010, .020); a0 = V((x, -.118-.010*(1-t*t), e+Z)); h.tube([a0, a0+V((-x*.1, -.002, -up*ln*.6)), a0+V((-x*.15, .002, -up*ln))], [.0034, .0028, .0008], 5, 'Bone')
    low = M()                                   # hair below the jaw is a part of its own, so that it still hangs when the head tips
    def strand(a_, w, long, out, wild, drift=0, over=0):  # wet hair, from the crown down
        cx, cy = cos(a_), sin(a_); r = 1+out; j_ = lambda q: R.uniform(-q, q)*wild; f = max(0, -cy-.2)
        P = [(.012*cx, .008+.012*cy, .362+j_(.004)), (.060*cx+j_(.006), .006+.060*cy, .344+j_(.006)), (.094*cx*r+j_(.006), .010+(.090+.012*f)*cy*r, .245), (.101*cx*r+drift*.4+j_(.010), .008+(.096+.030*f)*cy*r, .11), (.108*cx*r+drift*.8+j_(.020), (.105+.045*f)*cy*r, -.07), (.112*cx*r+drift+j_(.040), -.008+(.112+.050*f)*cy*r+j_(.02), .10-long)]
        P = [(x, y-over*k, z) for (x, y, z), k in zip(P, (0, .55, 1, 1, .75, .3))]                      # over: clear of the face
        h_ = [V(p) for p in P]; h.tube([*h_[:4], h_[3].lerp(h_[4], .75)], [w*.5, w*1.0, w*1.1, w*.95, w*.4], 5, 'Feather'); low.tube([h_[3].lerp(h_[4], .15), h_[4], h_[5]], [w*.8, w*.75, .0012], 5, 'Feather')
    for i in range(96):
        a_ = 2*pi*i/96+R.uniform(-.05, .05)
        if sin(a_) < -.72: continue                                                                    # parted in front of the face
        strand(a_, R.uniform(.006, .015), R.uniform(.40, .92), R.uniform(0, .16), 1)
    for i in range(6): strand(radians(R.uniform(-132, -112)), R.uniform(.0025, .0065), R.uniform(.45, .80), R.uniform(.02, .12), .8, R.uniform(0, .035), .062)     # stuck across one eye
    me = h.mesh('Ghost_Head'); k = len(me.materials); bm = bmesh.new(); bm.from_mesh(me); nf = len(bm.faces); bm.from_mesh(fm); bm.faces.ensure_lookup_table()
    for f in bm.faces[nf:]: f.material_index += k
    for t in fm.materials: me.materials.append(t)
    bm.to_mesh(me); bm.free(); parts += [obj(me, loc=(0, -.145, 2.05)), obj(low.mesh('Ghost_Hair'), loc=(0, -.145, 2.05))]; export('Ghost', parts)

for f in ('ending_models.py', 'ending_credits.py', 'ending_stranger.py', 'ending_road.py', 'scene8_rooms.py', 'scene8_figures.py', 'scene0_house.py', 'scene3_things.py', 'scene4_things.py'):     # the car, the stranger, the road and what lies about in the credits; the rooms and the figures of the devil's skull; the house of Scene 0; the chalices of Scene 3
    f = os.path.join(HERE, f)
    if os.path.exists(f): exec(compile(open(f, encoding='utf-8').read(), f, 'exec'))

if ONLY:
    for f in ONLY: globals()[f]()
else:
    grounds(); yard(); church(); graveyard()

    crow(); pine('Pine_A', 5, 9.5); pine('Pine_B', 9, 8.0); pine('Pine_Tall', 14, 11.5, 3.4); cars(); lamp(); lot()

    mortuary(); guardroom(); clean_cars(); keepsakes()
    church_props(); crypt(); study(); study_map(); false_wall(); shrine(); skull_stake()
    ruins(); ruin_walls(); broken_paths(); basement(); cell_bars()
    SC = (1.15, 1.15, 1.4); names(); SC = (1, 1, 1)     # same scale as the headstones
    burial_room()
    vegetation(); ivy(); hands(); reach(); furniture(); readables(); bodies(); spider(); rat(); cot_hand(); waking_body(); lenora(); key(); lock_plate(); padlock(); lights(); ghost()
    getaway_car(); getaway_wreck(); driver(); new_grave(); stranger(); road(); ending_props()
    devil(); devil_skull(); shovel()
    house(); house_things(); house_remote(); intruder()
    chalices(); necklace_offered()
    last_tomb(); marsh(); broken_mirror()
