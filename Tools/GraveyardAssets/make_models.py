"""Graveyard model set -> FBX. Run: Blender -b -P make_models.py -- OUTDIR   (OUTDIR/Textures must exist)
Blender: Z up, fronts face -Y (becomes +Z / forward in Unity). 1 unit = 1 m."""
import bpy, bmesh, sys, os, math, random
from math import sin, cos, pi, radians
from mathutils import Vector as V, Matrix, noise
from mathutils.geometry import tessellate_polygon
OUT = sys.argv[sys.argv.index('--')+1]; TEX = OUT+'/Textures'
TILE = dict(Stone=2, StoneBrick=2, RoofSlate=2, Wood=1.5, Iron=1, Bark=1, Grass=5, Gravel=1.5, Pavement=2, StainedGlass=1, Asphalt=4, CarPaintRed=2, CarPaintBlue=2, CarPaintGreen=2, CarPaintCream=2, CarGlass=1.5, Rubber=.5, Needles=1.2, Feather=.4, LinePaint=1.5, LampGlass=1, CarPaintCleanRed=2, CarPaintCleanBlue=2, CarPaintCleanSilver=2, CarPaintCleanBlack=2, CarGlassClean=1.5, Chrome=1, Cloth=1.2,
            PetalDead=.2, PetalPale=.2, StemDead=.2, Plush=.4, ToyRed=.4, ToyBlue=.4, ToyYellow=.4, Porcelain=.4, Paper=.3, Leather=.3, BottleGlass=.4, ChurchBrick=4, Bone=.4, Embers=.6, Eyes=1, Dirt=2)  # metres per repeat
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
def export(fname, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=f'{OUT}/{fname}.fbx', use_selection=True, object_types={'MESH'}, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y',
        bake_space_transform=True, mesh_smooth_type='FACE', path_mode='RELATIVE', bake_anim=False)
    t = sum(len(p.vertices)-2 for o in objs for p in o.data.polygons); print(f'MODEL {fname}: {len(objs)} obj, {t} tris')
    for o in objs: bpy.data.objects.remove(o)
def text(m, s, size, x, y, z, depth, mat='Iron'):           # raised lettering on a front (-Y) face
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.resolution_u = 1; c.extrude = depth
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
    me = m.mesh('Pavement_'+name, .012); G['P_'+name] = me; export('Pavement_'+name, [obj(me)])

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

# ---------------------------------------------------------------- fence, gate, mound, trees
def spear(m, x, z, r=.035): m.lathe([(.012, z), (r, z+.05), (.001, z+.17)], 4, 'Iron', (x, 0))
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
        G[name] = m.mesh(name)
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
    m.box(-W+T, W-T, Y0+T, Y1-T, 0, FL, 'Pavement'); m.box(-.8, .8, Y0-T, Y0+T, 0, FL, 'Pavement'); m.box(-t+T, t-T, F+T, Y0-T, 0, FL, 'Pavement'); m.box(-.8, .8, F, F+T, 0, FL, 'Pavement')
    for sx in (-1, 1): m.box(*sorted((sx*(W-.02), sx*(W+.12))), Y0, Y1+.12, -.3, .4, 'Stone')
    m.box(-sw, sw, Y1-T, Y1, 0, FL, 'Pavement')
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
    export(name, [obj(m.mesh(name))])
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
def drawers(m, X0, cw, cols, FL, open_):        # morgue cabinet, 3 high, backs onto y 3.5 and faces -Y; open_: (column, row)
    X1 = X0+cw*cols; m.box(X0, X1, 2.62, 3.5, FL, FL+3.3, 'Iron')
    for c in range(cols):
        for q in range(3):
            x = X0+c*cw; z = FL+.18+q*1.02
            if (c, q) == open_:
                m.box(x+.1, x+cw-.1, 2.6, 2.64, z+.06, z+.9, 'Rubber'); m.box(x+.2, x+cw-.2, .55, 2.64, z+.08, z+.14, 'Chrome')
                for a in (x+.2, x+cw-.24): m.box(a, a+.04, .55, 2.64, z+.12, z+.24, 'Chrome')
                m.box(x+.05, x+.1, 1.75, 2.6, z+.03, z+.93, 'Chrome'); continue
            m.box(x+.06, x+cw-.06, 2.55, 2.64, z+.02, z+.94, 'Chrome'); m.box(x+cw/2-.18, x+cw/2+.18, 2.49, 2.52, z+.42, z+.47, 'Iron')
            for a in (-.17, .15): m.box(x+cw/2+a, x+cw/2+a+.03, 2.5, 2.56, z+.42, z+.47, 'Iron')
            m.box(x+.2, x+.5, 2.535, 2.56, z+.7, z+.84, 'Paper')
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
        m.prism(run(F+T, K-T, H), *sorted((sx*W, sx*(W-T))), 'X', BR, [rect(y, .8, z, z+.7) for y, z in slits]+[big])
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
    m.box(-W+T, W-T, F+T, K-T, 0, FL, 'Pavement'); m.box(-1.2, 1.2, F, F+T, 0, FL, 'Pavement')
    m.box(-W+T, W-T, F+T, Y1, CG, CG+.1, 'Wood'); m.box(-W+T, W-T, Y1, Y3, CW, CW+.1, 'Wood'); m.box(-W+T, W-T, Y3, K-T, CG, CG+.1, 'Wood')
    for y in (-7.3, -5.4, 8.9, 10.9, 12.7, 15.6): m.box(-W+T, W-T, y-.12, y+.12, CG-.25, CG+.02, 'Wood', True)
    for y in (-2.6, .6, 2.6, 4.6, 6.6): m.box(-W+T, W-T, y-.09, y+.09, CW-.18, CW+.02, 'Wood', True)
    def frame(ax, c, w, h, a, b):               # timber door frame, open doorway
        def Q(u0, u1, z0, z1): m.box(*((u0, u1, a-.04, b+.04) if ax == 'Y' else (a-.04, b+.04, u0, u1)), z0, z1, 'Wood')
        Q(c-w/2-.05, c-w/2+.06, FL, h+.05); Q(c+w/2-.06, c+w/2+.05, FL, h+.05); Q(c-w/2-.05, c+w/2+.05, h-.05, h+.1)
    for y, w, h in ((Y1, 1.7, 3.0), (Y3+P, 1.7, 2.9), (Y4+P, 1.9, 3.0)): m.prism(run(-W+T, W-T, CG, [(0, w, h)]), y-P, y, 'Y', BR); frame('Y', 0, w, h, y-P, y)
    for sx in (-1, 1):
        a, b = sorted((sx*R0, sx*(R0+P))); ds = [(CY, 1.35, 2.7), (2.9, 1.45, 2.7)]; m.prism(run(Y1, Y3, CW, ds), a, b, 'X', BR)
        for c, w, h in ds: frame('X', c, w, h, a, b)
        B(sx*(R0+P), sx*(W-T), Y2, Y2+P, 0, CW, BR)
    bulbs = []
    def pend(n, x, y, zc, z, r=.34):            # the bulb is its own object so its glow can flicker with that room's light
        m.tube([(x, y, zc), (x, y, z+.2)], [.012, .012], 4, 'Iron'); m.lathe([(.05, z+.25), (r, z+.02), (r-.02, z), (.04, z+.2)], 10, 'Iron', (x, y))
        g = M(); g.lathe([(.03, .1), (.09, 0), (.07, -.1), (.01, -.13)], 7, 'LampGlass'); bulbs.append(obj(g.mesh('Mortuary_Bulb_'+n), loc=(x, y, z+.08)))
    pend('Hall', 0, -6.2, CG, 3.8); pend('Cold', 0, 10.8, CG, 3.7); pend('Corridor', 0, 2.0, CW, 3.2, .26); pend('Autopsy', -2.6, 3.9, CW, 2.75, .5); pend('Office', -2.7, CY, CW, 3.0); pend('Coffins', 2.6, 4.3, CW, 3.0)
    # ---- entrance hall
    m.box(-.85, .85, -8.2, -4.1, FL, FL+.015, 'Cloth')
    m.box(2.0, 2.65, -6.9, -4.7, FL, 1.2, 'Wood', True); m.box(1.92, 2.75, -7.0, -4.6, 1.2, 1.27, 'Wood'); m.box(2.12, 2.5, -6.1, -5.6, 1.27, 1.33, 'Leather'); m.box(2.14, 2.48, -6.08, -5.62, 1.325, 1.338, 'Paper'); m.lathe([(.07, 1.27), (.06, 1.31), (.015, 1.34), (.01, 1.36)], 8, 'Chrome', (2.2, -5.1))
    for i in range(4): B(4.02, 4.3, -6.9+i*.56, -6.42+i*.56, .9, 1.0, 'Wood'); m.box(4.05, 4.28, -6.8+i*.56, -6.55+i*.56, 1.0, 1.22+.04*(i % 3), ('Leather', 'ToyRed', 'ToyBlue', 'Leather')[i])
    def bench(x0, x1, y0, y1, back):            # back: which side carries the backrest
        m.box(x0, x1, y0, y1, FL+.42, FL+.48, 'Wood', x1-x0 < y1-y0)
        ln = x1-x0 > y1-y0
        for t in (0, 1): m.box(*((x0+.05 if not t else x1-.13, x0+.13 if not t else x1-.05, y0+.04, y1-.04) if ln else (x0+.04, x1-.04, y0+.05 if not t else y1-.13, y0+.13 if not t else y1-.05)), FL, FL+.42, 'Wood')
        m.box(*{'-x': (x0, x0+.05, y0, y1), '+y': (x0, x1, y1-.05, y1)}[back], FL+.48, FL+.98, 'Wood')
    bench(-4.22, -3.75, -7.9, -5.7, '-x')
    m.box(-4.25, -3.75, -4.5, -3.9, FL, 2.5, 'Wood', True); m.box(-3.76, -3.72, -4.42, -3.98, 1.85, 2.35, 'Porcelain'); m.box(-3.73, -3.71, -4.21, -4.19, 2.1, 2.3, 'Iron'); m.box(-3.73, -3.71, -4.2, -4.05, 2.09, 2.11, 'Iron'); m.box(-4.3, -3.7, -4.55, -3.87, 2.5, 2.6, 'Wood')
    m.box(-3.2, -1.7, Y1-P-.05, Y1-P, 1.5, 2.5, 'Wood', True)
    for i, (x, z) in enumerate(((-3.1, 1.95), (-2.7, 1.65), (-2.65, 2.08), (-2.2, 1.8), (-2.05, 2.12))): m.box(x, x+.28, Y1-P-.06-.002*i, Y1-P-.05, z, z+.34, 'Paper')
    # ---- office and records (-X side): each group is drawn facing its wall, then turned into place
    m.xf = turn(3.2, 5.5, -pi/2)                # desk under the window
    m.box(5.6, 7.4, -6.55, -5.85, .96, 1.03, 'Wood'); m.box(5.65, 6.15, -6.5, -5.9, FL, .96, 'Wood', True); m.box(6.85, 7.35, -6.5, -5.9, FL, .96, 'Wood', True)
    m.box(6.25, 6.7, -6.4, -6.08, 1.03, 1.045, 'Paper'); m.box(6.85, 7.15, -6.4, -6.0, 1.03, 1.09, 'Leather'); m.box(6.87, 7.16, -6.38, -6.02, 1.09, 1.14, 'ToyBlue'); m.lathe([(.05, 1.03), (.05, 1.1), (.02, 1.12)], 7, 'BottleGlass', (6.0, -6.2))
    m.xf = m.xf@Matrix.Translation((6.6, -6.95, FL))@Matrix.Rotation(pi-.25, 4, 'Z'); m.box(-.23, .23, -.23, .23, .46, .51, 'Wood'); m.box(-.2, .2, .165, .2, .72, 1.0, 'Wood', True)
    for x in (-.2, .16):
        for y in (-.2, .16): m.box(x, x+.045, y, y+.045, 0, .46 if y < 0 else 1.05, 'Wood')
    m.xf = turn(3.2, 4.7, -pi/2)
    for i in range(3):                          # filing cabinets, one drawer hanging open
        y = -6.6+i*.72; m.box(7.7, 8.3, y, y+.68, FL, 1.75, 'Iron')
        for q in range(3): d = .32 if (i, q) == (1, 2) else 0; z = FL+.06+q*.48; m.box(7.67-d, 7.75, y+.04, y+.64, z, z+.43, 'Chrome'); m.box(7.64-d, 7.68-d, y+.24, y+.44, z+.2, z+.24, 'Iron')
        if i == 1: m.box(7.4, 7.7, y+.1, y+.58, FL+1.2, FL+1.52, 'Paper')
    m.xf = turn(3.2, 6.4, -pi/2); R = random.Random(11); m.box(4.8, 4.86, -7.1, -4.45, FL, 2.5, 'Wood')
    for y in (-7.1, -5.78, -4.51): m.box(4.8, 5.18, y, y+.06, FL, 2.5, 'Wood')
    for q in range(5):
        z = FL+.06+q*.53; m.box(4.8, 5.18, -7.1, -4.45, z, z+.05, 'Wood', True)
        if q == 4: continue
        for y0 in (-7.02, -5.7):
            y = y0
            while y < y0+1.06:
                w = R.uniform(.04, .1)
                if R.random() > .14: m.box(4.88, 4.8+R.uniform(.27, .34), y, y+w-.006, z+.05, z+R.uniform(.3, .43), R.choice(('Leather', 'Leather', 'ToyRed', 'ToyBlue', 'Paper', 'PetalDead')))
                y += w
    # ---- viewing chapel (+X side): bier under the coloured window (coffin is a separate model), pews, candles
    m.xf = turn(-3.2, CY, pi/2)
    m.box(-1.0, 1.0, -6.85, -6.25, FL, .8, 'Wood', True); m.box(-1.15, 1.15, -6.98, -6.12, .8, .88, 'Wood'); m.box(-1.18, 1.18, -7.0, -6.1, .5, .82, 'Cloth')
    for x0, x1 in ((-1.75, -.6), (.6, 1.8)):
        for y in (-5.35, -4.5): bench(x0, x1, y-.4, y, '+y')
    for x in (-1.45, 1.48):
        m.lathe([(.16, FL), (.14, FL+.05), (.025, FL+.1), (.025, 1.45), (.1, 1.5), (.1, 1.53)], 8, 'Iron', (x, -6.7)); m.lathe([(.035, 1.53), (.032, 1.78), (.005, 1.8)], 7, 'Porcelain', (x, -6.7))
    m.xf = Matrix(); m.box(2.45, 2.57, Y2-.06, Y2, 1.55, 2.95, 'Wood'); m.box(2.15, 2.87, Y2-.06, Y2, 1.95, 2.07, 'Wood')      # cross hung upside down
    # ---- autopsy room (-X side): tiled walls, drain table, sink counter, instruments
    x0, x1, y0, y1 = -W+T, -R0-P, Y2+P, Y3
    for a in ((x0, x0+.03, y0, y1), (x1-.03, x1, y0, 2.12), (x1-.03, x1, 3.68, y1), (x0, x1, y1-.03, y1), (x0, x1, y0, y0+.03)): m.box(*a, FL, 1.75, 'Porcelain')
    AX = -2.6; m.box(AX-.2, AX+.2, 3.4, 4.4, FL, .84, 'Porcelain'); m.box(AX-.45, AX+.45, 2.8, 5.0, .84, .92, 'Chrome')
    for a in ((AX-.45, AX-.4, 2.8, 5.0), (AX+.4, AX+.45, 2.8, 5.0), (AX-.45, AX+.45, 2.8, 2.85), (AX-.45, AX+.45, 4.95, 5.0)): m.box(*a, .9, .98, 'Chrome')
    m.xf = Matrix.Translation((-9.1, Y3-3.5, 0))
    m.box(4.85, 7.8, 2.92, 3.47, FL, 1.08, 'Wood'); m.box(4.83, 7.85, 2.86, 3.47, 1.08, 1.14, 'Chrome'); m.box(5.3, 6.1, 2.95, 3.38, 1.135, 1.15, 'Rubber'); m.tube([(5.7, 3.42, 1.14), (5.7, 3.42, 1.5), (5.7, 3.3, 1.56), (5.7, 3.18, 1.48)], [.02]*4, 6, 'Chrome')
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
    m.box(9.4, 9.5, .6, 1.05, 1.1, 1.13, 'Chrome'); m.box(9.38, 9.52, .48, .62, 1.1, 1.15, 'Wood'); m.box(9.45, 9.49, 1.4, 1.75, 1.1, 1.14, 'Wood'); m.box(9.38, 9.56, 1.72, 1.8, 1.1, 1.17, 'Iron')
    for i in range(4): m.prism([(2.92+i*.02, FL), (2.96+i*.02, FL), (3.49, 2.5-.12*i), (3.45, 2.5-.12*i)], 9.95+i*.2, 10.12+i*.2, 'X', 'Wood', swap=True)
    # ---- gurney left in the corridor
    m.xf = turn(2.85, 14.4, -pi/2); C1 = -1.9
    m.box(8.0, 9.8, C1-.68, C1-.06, .92, .98, 'Chrome'); m.box(8.05, 9.75, C1-.64, C1-.1, .98, 1.06, 'Cloth'); m.box(8.1, 9.7, C1-.6, C1-.14, .5, .53, 'Chrome')
    for x in (8.08, 9.68):
        for y in (C1-.64, C1-.14): m.box(x, x+.04, y, y+.04, FL+.1, .92, 'Chrome'); m.box(x-.03, x+.07, y+.005, y+.035, FL, FL+.1, 'Rubber')
    # ---- cold storage: 5 x 3 drawers along the +X wall, one left open
    m.xf = turn(W-T-3.5, 10.85, -pi/2); drawers(m, -3.05, 1.22, 5, FL, (1, 1)); m.xf = Matrix()
    for i in range(7): m.box(-.3+i*.09, -.26+i*.09, 10.5, 11.1, FL, FL+.012, 'Iron')                         # floor drain
    # ---- crematorium: brick furnace under the chimney, loading tray, urns, ash, chute of bones
    f0, f1 = 17.7, K-T; mouth = arcdoor(.55, 1.0, 1.65, .4)
    m.prism([(-1.5, FL), (1.5, FL), (1.5, 2.7), (-1.5, 2.7)], f0, f0+.3, 'Y', BR, [mouth]); B(-1.5, -.7, f0+.3, f1, FL, 2.7, BR); B(.7, 1.5, f0+.3, f1, FL, 2.7, BR); B(-.7, .7, f0+.3, f1, FL, .95, BR); B(-.7, .7, f0+.3, f1, 2.1, 2.7, BR)
    m.prism([(x*1.22, 1+(z-1)*1.13) for x, z in mouth], f0-.05, f0+.02, 'Y', 'Iron', [mouth]); B(-1.6, 1.6, f0-.08, f1, 2.7, 2.82, 'Stone'); B(-.6, .6, 18.1, 19.3, 2.8, 12.4, BR); B(-.72, .72, 17.98, 19.42, 12.4, 12.65, 'Stone'); B(-.35, .35, 18.35, 19.05, 12.6, 13.1, 'Iron')
    m.xf = turn(-.62, f0-.06, -2.1); m.box(0, 1.1, -.04, .04, 1.0, 2.05, 'Iron'); m.box(.1, 1.0, -.07, .07, 1.2, 1.28, 'Chrome'); m.box(.1, 1.0, -.07, .07, 1.75, 1.83, 'Chrome'); m.xf = Matrix()
    for x in (-.3, .27): m.box(x, x+.05, f0-1.9, f0+.7, .98, 1.03, 'Chrome')
    m.box(-.33, .33, f0-1.9, f0+.6, 1.03, 1.06, 'Chrome')
    for x in (-.28, .24): m.box(x, x+.04, f0-1.8, f0-1.76, FL, .98, 'Chrome'); m.box(x, x+.04, f0-.3, f0-.26, FL, .98, 'Chrome')
    m.lathe([(.75, FL-.02), (.55, FL+.12), (.25, FL+.26), (.02, FL+.32)], 11, 'Gravel', (2.6, 18.7)); R = random.Random(9)
    for i in range(9): a, q = R.uniform(0, 6.28), R.uniform(.15, .6); skull(m, 2.6+q*cos(a), 18.7+q*sin(a)*.8, FL+.3-q*.38, .85, R.uniform(0, 6.28), R.uniform(-.5, .4))
    for z in (1.0, 1.55, 2.1):                  # shelves of urns
        B(-W+T, -W+T+.34, 14.7, 17.3, z, z+.05, 'Wood', True)
        for i in range(6):
            if R.random() > .16: r = R.uniform(.075, .1); m.lathe([(r*.6, z+.05), (r, z+.17), (r*.95, z+.24), (r*.45, z+.29), (r*.55, z+.31), (.01, z+.36)], 8, R.choice(('Porcelain', 'Iron', 'Leather')), (-W+T+.18, 14.95+i*.42))
    for x in (3.2, 3.9): m.tube([(x, 14.45, 1.75), (x+.05, 14.4, FL)], [.018, .018], 5, 'Wood'); m.box(x-.12, x+.14, 14.36, 14.42, FL, FL+.34, 'Iron')
    g = M(); R = random.Random(3)
    for i in range(16): x, y, r = R.uniform(-.55, .55), R.uniform(f0+.35, f1-.2), R.uniform(.09, .2); g.lathe([(r, .93), (r*.8, .95+r*.5), (.01, .95+r*.8)], 5, 'Embers', (x, y), R.random())
    bulbs.append(obj(g.mesh('Mortuary_Embers')))
    body = m.mesh('Mortuary_Body')
    def leaf(sg):
        m = M(); w = 1.17; P = [(0, FL+.02), (0, 2.98)]+[(1.2-1.2*cos(pi*i/6), 2.98+.7*sin(pi*i/6)) for i in range(1, 4)]+[(w, 3.67), (w, FL+.02)]
        P = [(min(x, w), z) for x, z in P[:-2]]+[(w, FL+.02)]; m.prism([(sg*x, z) for x, z in P], -.05, .05, 'Y', 'Iron')
        for z in (.55, 1.6, 2.65): m.box(*sorted((0, sg*w)), -.075, .075, z, z+.12, 'Chrome')
        for x in (.12, 1.05): m.box(*sorted((sg*(x-.05), sg*(x+.05))), -.07, .07, .3, 2.95, 'Iron')
        m.box(*sorted((sg*.92, sg*1.0)), -.14, .14, 1.25, 1.55, 'Chrome'); return m.mesh('Mortuary_Door_'+('L' if sg > 0 else 'R'))
    export('Mortuary', bulbs+[obj(body), obj(leaf(1), loc=(-1.19, F+.25, 0)), obj(leaf(-1), loc=(1.19, F+.25, 0))])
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
    m.box(1.5, 2.0, y0+.1, y0+.7, .62, .98, 'Wood'); m.box(1.1, 1.45, y0+.18, y0+.45, 1.05, 1.1, 'Leather'); m.box(1.12, 1.43, y0+.2, y0+.43, 1.095, 1.107, 'Paper')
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
    x0, c0 = -W+T+.03, 1.2; m.box(x0, x0+.95, c0, c0+2.1, .5, .58, 'Wood'); m.box(x0+.02, x0+.93, c0+.02, c0+2.08, .58, .72, 'Cloth'); m.box(x0+.1, x0+.85, c0+1.62, c0+2.0, .72, .82, 'Cloth')   # cot
    for x in (x0+.02, x0+.87):
        for y in (c0+.02, c0+2.02): m.box(x, x+.06, y, y+.06, FL, .9, 'Iron')
    for i in range(2):                          # lockers
        y = -.7+i*.62; X = W-T; m.box(X-.5, X, y, y+.6, FL, 2.05, 'Iron'); m.box(X-.53, X-.49, y+.04, y+.56, FL+.08, 1.98, 'CarPaintCream'); m.box(X-.56, X-.52, y+.46, y+.5, 1.05, 1.2, 'Chrome')
        for q in range(3): m.box(X-.535, X-.525, y+.16, y+.42, 1.65+q*.07, 1.67+q*.07, 'Rubber')
    m.box(-W+T, -W+T+.05, -.75, .55, 1.75, 1.87, 'Wood', True)                                              # coat hooks and an old coat
    for i in range(4): m.box(-W+T+.05, -W+T+.13, -.6+i*.33, -.575+i*.33, 1.78, 1.8, 'Iron')
    m.rings([[(-W+T+.02+d*a, -.27+w*b, z) for a, b in ((0, -1), (1, -1), (1, 1), (0, 1))] for z, w, d in ((.75, .27, .2), (1.4, .2, .16), (1.68, .2, .14), (1.8, .05, .08))], 'Rubber')
    body = m.mesh('Guardroom_Body'); d = M(); d.box(.02, 1.08, -.035, .035, FL+.02, 2.73, 'Wood')
    for z in (.5, 1.4, 2.3): d.box(.02, .9, -.05, .05, z, z+.08, 'Iron')
    d.box(.94, 1.0, -.1, .1, 1.3, 1.36, 'Chrome'); export('Guardroom', [obj(body), obj(d.mesh('Guardroom_Door'), loc=(dx, -L+.16, 0))])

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

SC = (1.15, 1.15, 1.4); stones(); SC = (1, 1, 1)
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
    skull(m, 0, 6.95, z+.012, 1.25); m.lathe([(.05, z+.01), (.02, z+.06), (.09, z+.12), (.11, z+.2), (.1, z+.2), (.02, z+.13)], 9, 'Iron', (.36, 6.85))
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
def crypt():                                    # behind and below the church; same origin as the church, real metres
    m = M(); BR = 'ChurchBrick'; FL, D = .3*CH[2], -4.4; CE = -1.0; R = random.Random(13)
    y0, ys, n = 9.58, 10.3, 22; rise, tread = (FL-D)/n, .27; ye = ys+n*tread                    # stair head, first step, foot of the stairs
    # ---- stair house and tunnel
    for sx in (-1, 1): m.prism([(y0, -5), (ye+.2, -5), (ye+.2, -.35), (14.6, -.35), (14.6, 1.95), (y0, 2.87)], *sorted((sx*1.0, sx*1.4)), 'X', BR); m.box(*sorted((sx*1.38, sx*1.5)), y0, 14.7, -.3, .3, 'Stone')
    m.box(-1.4, 1.4, 14.2, 14.6, -.2, 1.98, BR); m.box(-1.5, 1.5, 14.58, 14.7, -.2, .3, 'Stone'); m.box(-1.02, 1.02, 14.2, 14.9, -.2, -.03, 'Stone'); m.box(-1.02, 1.02, 14.9, ye+.2, -.62, -.32, 'Stone')   # raised lintel: 1.8 m heads must clear it
    m.prism([(y0, 2.85), (14.8, 1.9), (14.8, 2.08), (y0, 3.05)], -1.6, 1.6, 'X', 'RoofSlate')
    m.box(-1.0, 1.0, y0, ys, -5, FL, 'Pavement')
    for i in range(n): m.box(-1.0, 1.0, ys+i*tread, ys+(i+1)*tread if i < n-1 else ye+.2, -5, FL-(i+1)*rise, 'Pavement')
    for i in (4, 10, 16): z = FL-i*rise+1.15; y = ys+i*tread; sx = 1 if i % 4 else -1; m.box(*sorted((sx*1.0, sx*.86)), y-.12, y+.12, z, z+.05, 'Stone'); candles(m, sx*.93, y, z+.05, 2, .04, R)
    # ---- chamber 9 x 11 m, 3.4 m high
    X, a, b = 4.5, ye+.2, ye+11.2; door = arcdoor(1.0, D-.2, D+2.0, .75)
    m.prism([(-X-.4, D-.2)]+door+[(X+.4, D-.2), (X+.4, CE+.3), (-X-.4, CE+.3)], a-.2, a+.2, 'Y', BR); m.box(-X-.4, X+.4, b, b+.4, D-.2, CE+.3, BR)
    for sx in (-1, 1): m.box(*sorted((sx*X, sx*(X+.4))), a, b+.2, D-.2, CE+.3, BR)
    m.box(-X-.2, X+.2, a-.1, b+.2, D-.3, D, 'Pavement'); m.box(-X-.2, X+.2, a-.1, b+.2, CE, CE+.35, 'Stone')
    cols = (a+2.6, a+5.4, a+8.2); cx = 2.75
    for y in cols:
        for sx in (-1, 1): m.lathe([(.42, D), (.42, D+.14), (.30, D+.24), (.24, D+.4), (.24, D+2.0), (.34, D+2.2), (.40, D+2.34), (.40, D+2.46)], 10, 'Stone', (sx*cx, y))
        k = 10; o_ = [(cx*cos(pi*i/k), D+2.45+.93*sin(pi*i/k)) for i in range(k+1)]; m.prism(o_+[(x*.88, D+2.45+(z-D-2.45)*.72) for x, z in o_[::-1]], y-.17, y+.17, 'Y', 'Stone')      # ribs
    # ---- walls of skulls
    for sx in (-1, 1):
        for q, z in enumerate((D+.55, D+1.15, D+1.75)):
            m.box(*sorted((sx*X, sx*(X-.34))), a+.5, b-.5, z-.07, z, 'Stone'); y = a+.7
            while y < b-.65:
                if R.random() > .1: skull(m, sx*(X-.17), y, z, R.uniform(.92, 1.12), sx*-pi/2+R.uniform(-.35, .35), R.uniform(-.12, .1))
                elif R.random() > .4: candles(m, sx*(X-.17), y, z, 2, .06, R)
                y += R.uniform(.235, .29)
    # ---- ring of hooded figures round the floor sigil
    sy = a+4.0
    for t in (35, 90, 145, 205, 335): t = radians(t); x, y = 1.95*cos(t), sy+1.95*sin(t); acolyte(m, x, y, D, t-pi/2, 1.02)
    for k in range(5): t = pi*2*k/5-pi/2; candles(m, 1.05*cos(t), sy+1.05*sin(t), D, 3, .05, R)
    # ---- altar and the horned idol
    y = b-3.1; m.box(-1.25, 1.25, y-.55, y+.55, D, D+.16, 'Stone'); m.box(-.95, .95, y-.34, y+.34, D+.16, D+.9, BR); m.box(-1.15, 1.15, y-.48, y+.48, D+.9, D+1.04, 'Stone'); z = D+1.04
    m.box(-.5, .5, y-.5, y+.5, z, z+.012, 'Cloth'); m.lathe([(.07, z+.01), (.03, z+.05), (.14, z+.12), (.17, z+.2), (.155, z+.2), (.03, z+.13)], 10, 'Iron', (0, y)); m.box(.3, .34, y-.22, y+.12, z+.012, z+.03, 'Chrome'); m.box(.25, .39, y-.25, y-.22, z+.012, z+.035, 'Iron'); m.box(.3, .34, y-.36, y-.25, z+.012, z+.035, 'Leather')
    for x in (-.9, .85): skull(m, x, y-.1, z, 1.15, R.uniform(-.3, .3)); candles(m, x, y+.25, z, 4, .1, R)
    y = b-1.0; m.box(-1.5, 1.5, y-.7, b, D, D+.3, 'Stone'); z = D+.3; n_ = 12
    E = lambda w, d, c, h: [(w*(1+.07*(i % 2))*cos(2*pi*i/n_), y+c+d*(1+.07*(i % 2))*sin(2*pi*i/n_), z+h) for i in range(n_)]
    m.rings([E(.52, .42, 0, 0), E(.46, .36, 0, .35), E(.34, .28, 0, .95), E(.36, .27, 0, 1.3), E(.44, .27, 0, 1.6), E(.40, .24, 0, 1.75), E(.13, .14, -.02, 1.87)], 'Stone')
    m.rings([E(.12, .13, -.04, 1.82), E(.16, .17, -.06, 1.95), E(.17, .18, -.06, 2.07), E(.12, .13, -.03, 2.18), E(.02, .02, -.02, 2.22)], 'Stone')
    m.rings([[(w*cos(2*pi*i/8), y+c, z+h+t*sin(2*pi*i/8)) for i in range(8)] for w, t, c, h in ((.12, .12, -.14, 2.0), (.085, .085, -.30, 1.93), (.055, .055, -.42, 1.87), (.02, .02, -.45, 1.86))], 'Stone')         # goat muzzle
    for sx in (-1, 1):
        m.tube([(sx*.1, y-.02, z+2.1), (sx*.27, y+.02, z+2.28), (sx*.46, y+.08, z+2.32), (sx*.60, y+.05, z+2.22), (sx*.66, y-.06, z+2.36), (sx*.62, y-.14, z+2.52)], [.06, .055, .048, .038, .026, .006], 7, 'Bone')
        m.tube([(sx*.14, y, z+2.02), (sx*.30, y+.02, z+1.97), (sx*.37, y+.02, z+1.9)], [.035, .04, .005], 5, 'Stone')
        m.lathe([(.001, z+2.05), (.032, z+2.065), (.032, z+2.09), (.001, z+2.105)], 7, 'Eyes', (sx*.085, y-.232))
        m.tube([(sx*.38, y, z+1.62), (sx*.62, y-.12, z+1.36), (sx*.66, y-.48, z+1.42)], [.11, .09, .06], 7, 'Stone'); m.lathe([(.05, z+1.4), (.09, z+1.47), (.02, z+1.52)], 6, 'Stone', (sx*.66, y-.52))
        for q in (-.05, 0, .05): m.tube([(sx*.66+q, y-.54, z+1.48), (sx*.66+q*1.6, y-.64, z+1.56), (sx*.66+q*1.5, y-.62, z+1.66)], [.016, .013, .003], 4, 'Bone')
        w = [(.18, 1.55), (.55, 2.35), (1.0, 2.62), (1.62, 2.30), (1.95, 1.55), (1.62, 1.75), (1.45, 1.15), (1.12, 1.50), (.85, .85), (.62, 1.35), (.3, .95)]; m.prism([(sx*px, z+pz) for px, pz in w], y+.26, y+.34, 'Y', 'Leather')   # bat wings
        for q in ((1.95, 1.55), (1.45, 1.15), (.85, .85)): m.tube([(sx*.55, y+.25, z+2.35), (sx*(q[0]*.55+.3), y+.23, z+(q[1]+2.4)/2), (sx*q[0], y+.27, z+q[1])], [.035, .025, .008], 5, 'Bone')
        candles(m, sx*1.15, y-.4, z, 6, .16, R)
        for i in range(9): skull(m, sx*(.95+R.uniform(0, .45)), y+R.uniform(-.25, .3), z+(0 if i < 6 else .15), 1, R.uniform(-.6, .6))
    # ---- hanging cage with what is left of someone, chains
    x, y, z = 3.55, a+1.5, D+.95
    m.lathe([(.36, z), (.36, z+.04)], 10, 'Iron', (x, y)); m.lathe([(.37, z+1.05), (.37, z+1.09)], 10, 'Iron', (x, y))
    for i in range(10): t = 2*pi*i/10; m.tube([(x+.35*cos(t), y+.35*sin(t), z), (x+.35*cos(t), y+.35*sin(t), z+1.08), (x+.2*cos(t), y+.2*sin(t), z+1.32), (x, y, z+1.42)], [.012]*4, 4, 'Iron')
    chain(m, x, y, z+1.42, CE); skull(m, x-.05, y-.1, z+.1, 1, .5, .3)
    for i in range(9): t = R.uniform(0, 3.1); q = R.uniform(.12, .22); c, s = q*cos(t), q*sin(t); m.tube([(x-c, y-s, z+.06+.01*i), (x+c, y+s, z+.07+.01*i)], [.018, .018], 5, 'Bone')
    for x, y, h in ((-3.6, a+1.2, 1.15), (-1.4, a+8.0, .9), (1.5, a+6.7, .8), (-3.55, a+6.8, 1.0), (3.5, a+9.0, 1.1)): chain(m, x, y, CE-h, CE); m.tube([(x, y, CE-h), (x, y, CE-h-.1), (x+.07, y, CE-h-.17), (x+.13, y, CE-h-.1), (x+.12, y, CE-h-.04)], [.014, .014, .013, .01, .003], 5, 'Iron')
    export('Church_Crypt', [obj(m.mesh('Church_Crypt'))])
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
    m.box(-W-.2, W+.2, -L-.55, L+.2, -.4, .22, 'Stone'); m.box(-.95, .95, -L-.95, -L-.5, -.4, .1, 'Stone'); m.box(-W, W, -L, L, .2, H, 'StoneBrick'); m.box(-W-.14, W+.14, -L-.42, L+.14, H, H+.24, 'Stone')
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
# ---------------------------------------------------------------- the open grave and what is under it (one shared pivot: ground, middle of the grave's shallow end)
def basement():                                 # steps go down along +Y; passages turn towards +X; real metres
    m = M(); R = random.Random(66); D, n, tread, w, gl = -4.2, 18, .28, .65, 3.5; rise = -D/n; ye = n*tread; C = D+2.15; BR, CB = 'StoneBrick', 'ChurchBrick'; T = .3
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
    m.box(-w-T, 13.3, ye-.02, Y1+T, D-.25, D, 'Pavement')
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
    m.box(cx-.4, cx+.4, y-.44, y+.3, z, z+.012, 'Cloth'); m.box(cx-.4, cx+.4, y-.445, y-.42, z-.4, z+.012, 'Cloth'); m.lathe([(.06, z+.01), (.03, z+.05), (.13, z+.11), (.16, z+.19), (.145, z+.19), (.03, z+.12)], 10, 'Iron', (cx, y)); m.box(cx+.24, cx+.275, y-.3, y+.02, z+.012, z+.03, 'Chrome'); m.box(cx+.2, cx+.315, y-.33, y-.3, z+.012, z+.035, 'Wood')
    m.box(cx-.36, cx-.18, y-.24, y+.02, z+.012, z+.045, 'Paper'); m.box(cx-.375, cx-.165, y-.255, y+.035, z+.01, z+.03, 'Leather')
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
    # ---- the hollow behind the bars, and who kneels in it
    for i in range(11): y = 16.9+1.4*(i+.5)/11; m.tube([(X1+.2, y, D-.02), (X1+.2, y, C+.02)], [.02, .02], 5, 'Iron')
    for z in (.3, 1.2, 1.95): m.box(X1+.165, X1+.235, 16.9, 18.3, D+z, D+z+.05, 'Iron')
    acolyte(m, 12.05, 17.6, D, -pi/2, 1.45)
    for sy in (-1, 1): m.lathe([(.001, D+1.545), (.024, D+1.56), (.024, D+1.58), (.001, D+1.592)], 6, 'Eyes', (11.50, 17.6+sy*.055))
    for i in range(6): candles(m, R.uniform(11.1, 12.8), R.choice((16.45, 18.75)), D, 2, .08, R)
    export('Cult_Basement', [obj(m.mesh('Cult_Basement'))])
    # ---- on the surface
    m = M()
    for sx in (-1, 1):                          # planks round the edge and thrown-up earth
        m.box(*sorted((sx*(w-.03), sx*(w+.13))), .05, gl+.1, -.1, .045, 'Wood', True); rs = []
        for i in range(9): y = .1+gl*i/8; h = (.05 if i in (0, 8) else R.uniform(.16, .3)); c = sx*(w+.33); rs.append([(c+q*R.uniform(.9, 1.1), y, k*h-.04) for q, k in ((-.24, 0), (-.13, .8), (.02, 1), (.15, .7), (.26, 0))])
        m.rings(rs, 'Dirt')
    m.box(-w-.13, w+.13, gl-.02, gl+.14, -.12, .06, 'Wood', True)
    n_ = 11; m.rings([[(-1.85+a*R.uniform(.88, 1.12)*cos(2*pi*i/n_)+o, 1.75+b*R.uniform(.88, 1.12)*sin(2*pi*i/n_), h+R.uniform(-.03, .03)) for i in range(n_)] for a, b, h, o in ((.72, 1.35, -.08, 0), (.62, 1.15, .28, 0), (.42, .8, .62, .04), (.16, .3, .86, .06))], 'Dirt')
    for _ in range(9): x, y = -1.85+R.uniform(-.8, .8), 1.75+R.uniform(-1.4, 1.4); m.lathe([(.001, 0), (R.uniform(.05, .11), .03), (.001, .1)], 5, 'Dirt', (x, y))
    m.tube([(-1.7, 1.5, .55), (-1.5, 1.35, 1.62)], [.022, .02], 6, 'Wood'); m.xf = Matrix.Translation((-1.72, 1.52, .5))@Matrix.Rotation(.18, 4, 'Y'); m.box(-.11, .11, -.012, .012, -.16, .16, 'Iron'); m.xf = Matrix()
    m.xf = Matrix.Translation((-1.12, 3.35, .03))@Matrix.Rotation(.9, 4, 'Z')@Matrix.Rotation(.1, 4, 'X'); m.prism([(-.3, 0), (.3, 0), (.36, .75), (.2, .95), (.05, .82), (-.1, 1.0), (-.36, .8)], 0, .05, 'Z', 'Wood', swap=True); m.xf = Matrix()
    m.xf = Matrix.Translation((-1.35, -.75, .02))@Matrix.Rotation(-.7, 4, 'Z')@Matrix.Rotation(-.06, 4, 'Y'); m.prism([(-.33, 0), (-.18, .12), (0, -.03), (.2, .1), (.34, 0), (.24, .72), (-.24, .72)], 0, .05, 'Z', 'Wood', swap=True); m.xf = Matrix()
    m.xf = Matrix.Translation((.04, gl+.62, 0))@Matrix.Rotation(radians(4), 4, 'Y')@Matrix.Rotation(radians(7), 4, 'X'); m.prism([(-.5, -.3), (.5, -.3), (.5, .95), (.38, 1.12), (.3, 1.3), (.12, 1.42), (0, 1.38), (-.14, 1.44), (-.33, 1.28), (-.4, 1.1), (-.5, .95)], -.11, .11, 'Y', 'Stone')
    text(m, 'HERE LIES', .13, 0, -.113, .86, .008); text(m, 'NO ONE', .19, 0, -.113, .6, .008); m.xf = Matrix()
    export('Grave_Open', [obj(m.mesh('Grave_Open'))])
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
        if o.name.startswith('Lamp glass'): m = M(); lamps.append((o.matrix_world.translation.copy(), m))
        else: m = body if o.parent and o.parent.name.startswith('01') else props
        m.add(vs, fs, mat, mat == 'Wood' and o.dimensions.z < max(o.dimensions.x, o.dimensions.y))
    for o in new: bpy.data.objects.remove(o)
    lamps.sort(key=lambda l: (round(l[0].y, 1), l[0].x))
    export('BurialRoom', [obj(body.mesh('BurialRoom_Body')), obj(props.mesh('BurialRoom_Props'))]+[obj(m.mesh(f'BurialRoom_Lamp_{i+1}')) for i, (_, m) in enumerate(lamps)])

grounds(); yard(); church(); graveyard()

crow(); pine('Pine_A', 5, 9.5); pine('Pine_B', 9, 8.0); pine('Pine_Tall', 14, 11.5, 3.4); cars(); lamp(); lot()

mortuary(); guardroom(); clean_cars(); keepsakes()
church_props(); crypt(); skull_stake()
ruins(); basement()
SC = (1.15, 1.15, 1.4); names(); SC = (1, 1, 1)     # same scale as the headstones
burial_room()
