# The rooms of the devil's skull: what stands in the caretaker's room under the church, the false wall at its end and the pieces it bursts into,
# the hall with the statue behind it, and the bars in the grave's basement.
# Not run by itself: make_models.py loads it and shares its helpers (M, obj, export, book, skull, chain ...).
# Build only these with ONLY=crypt,study,study_map,false_wall,shrine,basement,cell_bars
# Everything of the church is built where it stands, in the church's own space, so that all of it can share the church's position.

MATS['StatueStone'] = bpy.data.materials.new('StatueStone'); TILE['StatueStone'] = 1.6

ROOM_D, ROOM_C, ROOM_X = -4.4, -1.0, 4.5        # the caretaker's room: floor, ceiling, half its width (see crypt)
WALL_A, WALL_B = 22.44, 22.74                   # the false wall: the face in the room, the face in the hall

# ---------------------------------------------------------------- helpers
def room_at(x, y, z, a=0): return Matrix.Translation((x, y, z))@Matrix.Rotation(a, 4, 'Z')     # a as in face(): 0 looks towards -Y, pi/2 towards +X, pi towards +Y, -pi/2 towards -X
def room_part(m, name, xf, bevel=0):            # an object of its own. It is built in place, so its texture fits its surroundings, and only then gets its pivot at xf
    me = m.mesh(name, bevel); me.transform(xf.inverted()); return obj(me, name, xf.to_translation(), xf.to_euler().z)
def room_trim(m, a, b, at, ax, s):              # skirting board and picture rail along a wall of the caretaker's room, from a to b. at: where the wall's face is; s: which way it looks. Never thicker than .03: the map and the blood hang just before them
    for prof in SKIRTING, PICTURE_RAIL: m.prism([(at+s*p, z) for p, z in prof], a, b, 'X' if ax == 'Y' else 'Y', 'Wood', swap=True)
SKIRTING = [(-.01, -4.42), (.028, -4.42), (.028, -4.245), (.020, -4.222), (.012, -4.21), (-.01, -4.205)]
PICTURE_RAIL = [(-.01, -1.515), (.012, -1.51), (.020, -1.49), (.028, -1.475), (.028, -1.455), (.010, -1.44), (-.01, -1.44)]
def room_skin(m, fn, nu, nv, th, mat, keep=None, swap=False):       # cloth, leather or skin: a closed sheet of thickness th over the surface fn(u, v). keep(i, j) says which squares are there, so that it can be torn
    g = [[V(fn(i/nu, j/nv)) for i in range(nu+1)] for j in range(nv+1)]; q = nu+1; n = q*(nv+1)
    def nor(i, j): c = (g[j][min(i+1, nu)]-g[j][max(i-1, 0)]).cross(g[min(j+1, nv)][i]-g[max(j-1, 0)][i]); return c.normalized() if c.length > 1e-9 else V((0, 0, 1))
    vs = [p for r in g for p in r]+[g[j][i]-nor(i, j)*th for j in range(nv+1) for i in range(q)]; on = {(i, j) for i in range(nu) for j in range(nv) if keep is None or keep(i, j)}; fs = []
    for i, j in sorted(on):
        a = [j*q+i, j*q+i+1, (j+1)*q+i+1, (j+1)*q+i]; fs += [a, [k+n for k in a[::-1]]]
        for d, s, t in (((0, -1), 0, 1), ((1, 0), 1, 2), ((0, 1), 2, 3), ((-1, 0), 3, 0)):
            if (i+d[0], j+d[1]) not in on: fs.append([a[t], a[s], a[s]+n, a[t]+n])
    ids = {k: o for o, k in enumerate(sorted({k for f in fs for k in f}))}; m.add([vs[k] for k in ids], [[ids[k] for k in f] for f in fs], mat, swap)
def room_fuse(m, voxel, smooth, tris, push=None):       # shapes grown into one carved piece, then cut down to facets. push(co, normal): moves every point before that, for folds and ribs
    o = obj(m.mesh('raw')); bpy.context.view_layer.objects.active = o; names = [q.name for q in o.data.materials]
    a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel; a = o.modifiers.new('s', 'SMOOTH'); a.factor = .5; a.iterations = smooth
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    if push:
        for v, p in [(v, push(v.co.copy(), v.normal.copy())) for v in me.vertices]: v.co = p
    o = obj(me); a = o.modifiers.new('d', 'DECIMATE'); me.calc_loop_triangles(); a.ratio = min(1, tris/max(1, len(me.loop_triangles))); bpy.context.view_layer.update()
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; r = M(); r.add([v.co.copy() for v in e.vertices], list({frozenset(p.vertices): list(p.vertices) for p in e.polygons}.values()), names[0]); bpy.data.objects.remove(o); return r
def room_mesh(m, name):                         # like m.mesh(name), but also right for very hollow or jagged shapes, which mesh() sometimes turns inside out
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in m.v]; fs = [bm.faces.new([vs[i] for i in f]) for f in m.f]; bmesh.ops.recalc_face_normals(bm, faces=fs); bm.verts.index_update(); seen = set()
    for f in fs:
        if f in seen: continue
        isle, todo = [], [f]; seen.add(f)
        while todo:
            g = todo.pop(); isle.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); todo.append(h)
        c = isle[0].verts[0].co; vol = sum((g.verts[0].co-c).dot((g.verts[i].co-c).cross(g.verts[i+1].co-c)) for g in isle for i in range(1, len(g.verts)-1))
        if vol < 0: bmesh.ops.reverse_faces(bm, faces=isle)
    m.f = [[v.index for v in f.verts] for f in fs]; bm.free(); return m.mesh(name, recalc=False)
def room_into(m, *others):                      # adds other builders' shapes to m
    for r in others: o = len(m.v); m.v += r.v; m.f += [[o+i for i in f] for f in r.f]; m.m += r.m; m.sw += r.sw
def room_thin(o, tris):                         # fewer triangles, texture kept
    bpy.context.view_layer.objects.active = o; o.data.calc_loop_triangles(); a = o.modifiers.new('d', 'DECIMATE'); a.ratio = min(1, tris/len(o.data.loop_triangles)); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = obj(me, o.name, o.location, o.rotation_euler.z); bpy.data.objects.remove(o); return q

def room_plaster(me):                           # the plaster's picture is dirty at the bottom and clean at the top, so on these walls it has to start at the floor, which is not at z 0
    L = me.uv_layers[0].data; k = next((i for i, q in enumerate(me.materials) if q.name == 'PlasterCream'), -1)
    for p in me.polygons:
        if p.material_index == k and abs(p.normal.z) < .92:
            for li in p.loop_indices: L[li].uv.y -= ROOM_D/TILE['PlasterCream']
    return me
def room_cloth(o, *mats, size=1, soft_=True):   # one piece of cloth, not a patch on every facet: textured straight from above, the front or the side, and shaded smooth unless soft_ is off
    L = o.data.uv_layers[0].data
    for p in o.data.polygons:
        k = o.data.materials[p.material_index].name
        if k not in mats: continue
        n = [abs(q) for q in p.normal]; a = n.index(max(n)) if n[2] < .6 else 2; b, c = ((1, 2), (0, 2), (0, 1))[a]; p.use_smooth = soft_ and p.area < .02
        for li, vi in zip(p.loop_indices, p.vertices): v = o.data.vertices[vi].co; L[li].uv = (v[b]/TILE[k]/size, v[c]/TILE[k]/size)
    return o

# ---------------------------------------------------------------- the caretaker's things
def room_cup(m, x, y, z, r, h, a=0, mat='Porcelain', drink=None):       # hollow, with an ear on the side a points to
    m.lathe([(r*.62, z), (r*.66, z+h*.05), (r*.92, z+h*.4), (r, z+h), (r*.90, z+h), (r*.80, z+h*.35), (r*.5, z+h*.12)], 12, mat, (x, y))
    m.tube([(x+cos(a)*r*q, y+sin(a)*r*q, z+h*k) for q, k in ((.90, .82), (1.35, .86), (1.62, .60), (1.35, .30), (.86, .26))], [r*.13]*5, 5, mat)
    if drink: m.lathe([(r*.7, z+h*.3), (r*.88, z+h*.72), (.001, z+h*.722)], 12, drink, (x, y))
def room_picture(m, xf, w, h, scene):                # a framed landscape cut from flat shapes. scene: (material, outline in 0..1), back to front
    o = m.xf; m.xf = xf; t = .045; a, b = w/2, h/2
    for s in (-1, 1): m.prism([(s*a, -b), (s*a, b), (s*(a-t), b-t), (s*(a-t), -b+t)], -.030, 0, 'Y', 'Wood'); m.prism([(-a, s*b), (a, s*b), (a-t, s*(b-t)), (-a+t, s*(b-t))], -.030, 0, 'Y', 'Wood', swap=True)
    for s in (-1, 1): m.box(*sorted((s*(a-t), s*(a-t-.008))), -.020, -.004, -b+t, b-t, 'ToyYellow'); m.box(-a+t, a-t, -.020, -.004, *sorted((s*(b-t), s*(b-t-.008))), 'ToyYellow')
    X, Z = (lambda u: (u-.5)*(w-2*t)), (lambda v: (v-.5)*(h-2*t))
    for i, (k, P) in enumerate(scene): m.prism([(X(u), Z(v)) for u, v in P], -.006-.0016*i, -.002, 'Y', k)
    m.tube([(-w*.3, -.006, b-.01), (0, -.006, b+.13), (w*.3, -.006, b-.01)], [.002]*3, 4, 'Iron'); m.box(-.006, .006, -.012, .004, b+.124, b+.142, 'Iron'); m.xf = o
def room_bed(m, x0, x1, y0, y1):                     # iron bedstead, head at y0. Returns the pillow
    F = 'Iron'; cx = (x0+x1)/2; o = m.xf
    for y, H, C in ((y0, 1.04, .22), (y1, .74, .14)):
        for x in (x0, x1): m.lathe([(.030, 0), (.024, .03), (.021, .06), (.021, H), (.030, H+.01), (.030, H+.025), (.018, H+.035), (.032, H+.065), (.020, H+.10), (.001, H+.108)], 8, F, (x, y))
        top = lambda t: (x0+(x1-x0)*t, y, H-.06+C*sin(pi*t)**.8); m.tube([top(i/10) for i in range(11)], [.015]*11, 7, F); m.tube([(x0, y, .40), (x1, y, .40)], [.014]*2, 6, F); m.tube([(x0, y, H-.20), (x1, y, H-.20)], [.012]*2, 6, F)
        for i in range(1, 8): t = i/8; p = top(t); m.tube([(p[0], y, .40), (p[0], y, p[2])], [.0085]*2, 5, F); m.lathe([(.001, H-.225), (.018, H-.20), (.001, H-.175)], 6, F, (p[0], y))
        for s in (-1, 1): m.tube([(cx+s*(.05+.075*sin(t)), y-.001, H-.06+C*.45+.075*cos(t)-.075) for t in [pi*2*i/10 for i in range(11)]], [.007]*11, 5, F)       # scrolls
    for x in (x0, x1): m.box(x-.012, x+.012, y0, y1, .33, .40, F)
    for i in range(9): y = y0+.14+(y1-y0-.28)*i/8; m.box(x0, x1, y-.02, y+.02, .385, .397, F)
    a, b, z0, z1 = x0+.02, x1-.02, .395, .555   # mattress: rounded, sagging where somebody has slept for years
    def ring(y, k=0): sag = .022*sin(pi*(y-y0)/(y1-y0)); return [(a+k, y, z0+.03+k), (a+k+.03, y, z0+k), (b-k-.03, y, z0+k), (b-k, y, z0+.03+k), (b-k, y, z1-.04-k), (b-k-.035, y, z1-k), (cx+.2, y, z1-k-sag*.7), (cx, y, z1-k-sag), (cx-.2, y, z1-k-sag*.7), (a+k+.035, y, z1-k), (a+k, y, z1-.04-k)]
    ys = [y0+.045+(y1-y0-.09)*i/8 for i in range(9)]; m.rings([ring(ys[0], .03)]+[ring(y) for y in [ys[0]+.02]+ys[1:-1]+[ys[-1]-.02]]+[ring(ys[-1], .03)], 'Ticking')
    def over(p0, p1, lift, hang, seed, puff=1): # bedclothes from p0 to p1 along the bed, hanging down on both sides
        L = (b-a)+2*hang
        def f(u, v):
            y = p0+(p1-p0)*v; s = u*L; n_ = noise.noise(V((u*5+seed, y*3.1, 2)))*.014*puff+noise.noise(V((u*12+seed, y*8, 5)))*.005*puff; k = min(s, L-s)
            if k < hang: x = (a-.012-lift-n_) if s < L/2 else (b+.012+lift+n_); return x+(-1 if s < L/2 else 1)*.012*sin(y*31+seed)*(1-k/hang), y, z1-.035-(hang-k)+.004*sin(y*17+seed)
            q = (s-hang)/(b-a); return a-.012-lift+(b-a+.024+2*lift)*q, y, z1+lift+.004+n_*1.1-.030*(1-min(1, (k-hang)/.05))**2-.018*sin(pi*q)*sin(pi*(y-y0)/(y1-y0))
        return f
    room_skin(m, over(y0+.06, y0+.72, .002, .10, 3, .6), 22, 10, .006, 'Cloth'); room_skin(m, over(y0+.60, y1-.055, .012, .17, 7), 26, 22, .012, 'ToyBlue'); room_skin(m, over(y0+.55, y0+.76, .026, .15, 7, .8), 26, 5, .008, 'Cloth')      # sheet, blanket, and the sheet turned down over it
    for i in range(3):                          # another blanket, folded in four at the foot
        z = z1+.016+i*.030; y = y1-.42; g = .006*(i % 2); P = [(-.15+g, .003), (-.165+g, .012), (-.15+g, .027), (.14-g, .028), (.158-g, .015), (.14-g, .002)]; m.rings([[(x, y+p, z+q+.004*sin(x*9+i)) for p, q in P] for x in [a+.09+(b-a-.18)*k/9 for k in range(10)]], 'Plush')
    w = place(pillow('pillow'), cx+.01, y0+.30, 0, .04); w.location = o@V((cx+.01, y0+.30, z1-.006)); return w
def study():                                    # nothing in here is odd, and that is the point. The floor inside 2.45 m of (0, 19.40) stays empty, and so does the end wall
    m = M(); O = []; R = random.Random(1887); D = ROOM_D; W = ROOM_X; DW = 16.64; WD = 'Wood'; low = Matrix.Translation((0, 0, D))
    # ---- desk, against the side wall at x -4.5, looking into the room
    T = room_at(-3.76, 21.42, D, pi/2); shell(m, T, -.70, -.26, .02, .66, .08, .75, WD, (), (.535,), .02); m.xf = T
    m.box(-.69, -.27, .05, .65, -.01, .085, WD, True)
    m.prism([(-.045, .765), (-.03, .752), (.715, .752), (.715, .792), (-.03, .792), (-.045, .782)], -.755, .755, 'X', WD, swap=True); m.box(-.67, .67, .03, .50, .78, .7945, 'BookGreen'); [m.box(a, b, c, d, .78, .7955, 'ToyYellow') for a, b, c, d in ((-.655, .655, .042, .047), (-.655, .655, .483, .488), (-.655, -.65, .042, .488), (.65, .655, .042, .488))]
    for z0, z1 in ((.095, .305), (.315, .525)): m.box(-.684, -.276, .005, .03, z0, z1, WD, True); m.box(-.655, -.305, -.002, .01, z0+.025, z1-.025, WD, True); grip(m, -.48, -.001, (z0+z1)/2, .055, 'Iron')      # only the drawer above these two opens
    for y in (.06, .64): m.lathe([(.022, -.01), (.026, .03), (.018, .05), (.030, .12), (.036, .30), (.030, .50), (.020, .54), (.034, .57), (.034, .60)], 9, WD, (.67, y)); m.box(.634, .706, y-.036, y+.036, .60, .755, WD)
    m.box(-.27, .64, .045, .065, .665, .755, WD, True); m.box(.66, .68, .09, .61, .665, .755, WD, True); m.box(-.27, .64, .625, .645, .30, .755, WD, True); m.tube([(.67, .09, .14), (.67, .61, .14)], [.014]*2, 6, WD)
    shell(m, T, -.735, .735, .535, .705, .79, 1.07, WD, (-.45, -.17, .17, .45), (.93,), .014); m.xf = T; m.box(-.75, .75, .525, .71, 1.068, 1.085, WD, True); m.prism([(-.75, 1.08), (.75, 1.08), (.62, 1.115), (.2, 1.13), (0, 1.16), (-.2, 1.13), (-.62, 1.115)], .690, .705, 'Y', WD, swap=True)     # pigeonholes
    for a, b, z0, z1 in ((-.441, -.179, .805, .922), (.179, .441, .805, .922)): m.box(a+.003, b-.003, .528, .55, z0, z1, WD, True); m.box((a+b)/2-.008, (a+b)/2+.008, .515, .53, .855, .871, 'Iron')
    for x0, x1, z in ((-.721, -.459, .938), (-.441, -.179, .938), (.179, .441, .938), (.459, .721, .804), (-.721, -.459, .804)):       # letters standing and lying in them
        x = x0+R.uniform(.02, .05)
        while x < x1-.05:
            if R.random() < .55: h = R.uniform(.075, .115); m.box(x, x+.0025, .56, .685, z, z+h, 'Paper'); x += R.uniform(.004, .016)
            else: h = R.uniform(.008, .02); w_ = min(.13, x1-x-.01); m.box(x, x+w_, .555, .68, z, z+h, R.choice(('Paper', 'PageEdge'))); x += w_+.02
    for i in range(3): m.xf = T@Matrix.Translation((-.08+.075*i, .62, .825+.004*(i % 2))); m.tube([(0, -.075, 0), (0, .06, 0)], [.021, .021], 9, 'Paper')
    m.xf = T@Matrix.Translation((.0, .62, .955))@Matrix.Rotation(.2, 4, 'Z'); m.box(-.11, .11, -.045, .045, -.021, .02, 'Leather')
    # what lies on it. The middle, x -.10 to .35 and y .05 to .40, is left free for the register
    for i in range(6): m.xf = T@Matrix.Translation((-.50+R.uniform(-.012, .012), .145+R.uniform(-.012, .012), .7945+i*.0022))@Matrix.Rotation(.12+R.uniform(-.10, .10), 4, 'Z'); m.box(-.10, .10, -.135, .135, 0, .002, 'Paper' if i < 5 else 'PageText')
    m.xf = T@Matrix.Translation((-.215, .17, .7945))@Matrix.Rotation(-.35, 4, 'Z'); m.box(-.055, .055, -.085, .085, 0, .0015, 'PageText')
    m.xf = T@Matrix.Translation((-.47, .10, .809)); [m.tube([(s*.030+.022*cos(q), .0165*sin(q)+.01, .002) for q in [2*pi*i/12 for i in range(13)]], [.0014]*13, 4, 'Iron') for s in (-1, 1)]; m.tube([(-.008, .012, .003), (0, .016, .006), (.008, .012, .003)], [.0014]*3, 4, 'Iron'); [m.tube([(s*.052, .012, .003), (s*.056, .07, .004), (s*.045-.02, .115, .002)], [.0014]*3, 4, 'Iron') for s in (-1, 1)]       # spectacles
    m.xf = T; m.box(.455, .665, .30, .42, .7945, .812, WD, True); m.rings([[(.515+a*r, .36+b*r, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in ((.030, .81), (.033, .815), (.033, .852), (.016, .862), (.014, .875), (.018, .878), (.018, .884))], 'BottleGlass'); m.lathe([(.013, .883), (.013, .8848)], 8, 'Rubber', (.515, .36))
    m.lathe([(.021, .81), (.021, .846), (.016, .85), (.001, .85)], 10, 'Gold', (.605, .36)); m.box(.47, .655, .305, .312, .81, .817, 'Iron')
    m.tube([(.42, .075, .799), (.50, .12, .800), (.585, .172, .803)], [.0032, .0042, .0036], 6, WD); m.tube([(.42, .075, .799), (.405, .0665, .7975), (.392, .059, .796)], [.0038, .0028, .0006], 5, 'Gold')      # pen
    room_cup(m, .60, .19, .7945, .042, .095, .4, 'Porcelain', 'Leather')
    m.xf = Matrix()
    d = M(); d.xf = X_ = T@Matrix.Translation((-.48, .245, .557)); w, h, q = .208, .168, .235                        # the drawer: .39 x .44 m inside, empty. Pivot in the middle of its bottom
    d.box(-w, w, -q-.024, -q, -.004, h, WD, True); d.box(-w+.03, w-.03, -q-.032, -q-.02, .022, h-.028, WD, True); grip(d, 0, -q-.030, .082, .055, 'Iron'); a = w-.008
    for s in (-1, 1): d.box(*sorted((s*a, s*(a-.012))), -q, q, 0, .125, WD, True)
    d.box(-a, a, q-.012, q, 0, .125, WD, True); d.box(-a+.004, a-.004, -q, q-.004, 0, .010, 'FloorBoards'); O.append(room_part(d, 'Drawer_Study_1', X_))
    d = M(); d.xf = X_ = T@Matrix.Translation((-.565, .375, .794)); B = 'Iron'          # oil lamp: foot, green glass font, burner; the chimney glows and is separate
    d.lathe([(.075, 0), (.078, .008), (.066, .018), (.030, .030), (.016, .05), (.014, .085), (.022, .095), (.018, .105)], 14, B); d.lathe([(.018, .10), (.056, .118), (.070, .145), (.062, .172), (.028, .190)], 14, 'BottleGlass'); d.lathe([(.030, .186), (.034, .192), (.034, .208), (.042, .213), (.042, .224), (.026, .228)], 14, 'Gold')
    for i in range(10): q = 2*pi*i/10; d.box(.040*cos(q)-.004, .040*cos(q)+.004, .040*sin(q)-.004, .040*sin(q)+.004, .222, .240, 'Gold')
    d.tube([(.03, 0, .20), (.066, 0, .20)], [.0035]*2, 5, 'Gold'); d.lathe([(.001, .19), (.011, .192), (.011, .208), (.001, .21)], 8, 'Gold', (.072, 0)); d.tube([(-.055, 0, .15), (-.10, .0, .165), (-.112, 0, .125), (-.085, 0, .06), (-.05, 0, .03)], [.005]*5, 6, B); O.append(room_part(d, 'Study_Lamp', X_))
    d = M(); d.xf = T@Matrix.Translation((-.565, .375, .794)); d.lathe([(.030, .226), (.033, .235), (.046, .262), (.048, .285), (.038, .318), (.026, .350), (.023, .385), (.025, .428), (.021, .428), (.001, .420)], 14, 'LampGlass'); O.append(room_part(d, 'Study_Lamp_Glass', T@Matrix.Translation((-.565, .375, 1.10))))
    for x, z, a, k in ((-.52, 1.62, .03, 'Paper'), (-.20, 1.70, -.05, 'PageText'), (.12, 1.58, .02, 'Paper'), (.45, 1.66, .06, 'PageText'), (.44, 1.38, -.04, 'Paper')):     # notes pinned above it
        m.xf = T@Matrix.Translation((x, .738, z))@Matrix.Rotation(a, 4, 'Y'); w, h = R.uniform(.075, .11), R.uniform(.10, .15); room_skin(m, lambda u, v: (w*(2*u-1), -.004-.016*max(0, .35-v)**2*9*abs(2*u-1.2), h*(2*v-1)), 4, 5, .001, k); m.box(-.006, .006, -.014, 0, h-.022, h-.010, 'Chrome')
    m.xf = Matrix()
    # ---- its chair, pushed back
    d = M(); d.xf = X_ = room_at(-3.27, 21.80, D, -pi/2+.55)
    d.rings([[(sx*(.205-.02*(sy > 0)-k), sy*.195, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, k in ((.425, .008), (.432, 0), (.452, 0), (.458, .01))], WD)
    d.rings([[(cos(a)*r*(1-.10*sin(a)), sin(a)*r*.95-.005, z+.006*sin(3*a)) for a in [2*pi*i/16 for i in range(16)]] for r, z in ((.165, .455), (.182, .468), (.178, .485), (.13, .497), (.03, .490))], 'BookGreen')
    for sx in (-1, 1):
        d.lathe([(.013, 0), (.018, .05), (.014, .10), (.021, .16), (.021, .30), (.014, .345), (.021, .38), (.021, .43)], 8, WD, (sx*.175, -.165)); d.tube([(sx*.165, .17, 0), (sx*.165, .165, .22), (sx*.168, .170, .45), (sx*.176, .215, .72), (sx*.182, .262, .99)], [.014, .019, .020, .017, .012], 7, WD); d.lathe([(.012, .985), (.018, 1.0), (.012, 1.018), (.001, 1.022)], 7, WD, (sx*.182, .262))
        for z in (.13, .25): d.tube([(sx*.175, -.165, z), (sx*.165, .167, z+.01)], [.009]*2, 6, WD)
    for y, z in ((-.165, .20), (.166, .17)): d.tube([(-.17, y, z), (0, y, z), (.17, y, z)], [.009, .013, .009], 6, WD)
    for z in (.60, .74, .88):
        y = .17+(z-.45)*.165
        def slat(u, v): x = -.178+.356*u; return x, y+.030*sin(pi*u)-.006+(v-.5)*.012, z+(v-.5)*(.050+.030*sin(pi*u))+.012*sin(pi*u)
        room_skin(d, slat, 10, 2, .010, WD, swap=True)
    O.append(room_part(d, 'Study_Chair', X_))
    # ---- bookshelf, opposite the desk
    T = room_at(4.155, 21.30, D, -pi/2); Z = (.10, .49, .85, 1.20, 1.53, 1.84); shell(m, T, -.75, .75, 0, .32, .08, 2.14, WD, (), tuple(z-.011 for z in Z[1:]), .022); m.xf = T
    m.box(-.77, .77, -.02, .33, -.01, .085, WD, True); m.prism([(-.015, 2.12), (-.05, 2.17), (-.05, 2.19), (.33, 2.19), (.33, 2.12)], -.79, .79, 'X', WD, swap=True); m.prism([(-.75, 2.18), (.75, 2.18), (.6, 2.235), (.25, 2.25), (0, 2.31), (-.25, 2.25), (-.6, 2.235)], -.02, .0, 'Y', WD, swap=True)
    for s in (-1, 1): m.box(*sorted((s*.752, s*.70)), -.012, .004, .08, 2.13, WD)
    loose_ = {3: ((-.30, .046, .262, 'BookRed'), (.32, .038, .245, 'BookBlue')), 4: ((-.50, .052, .255, 'BookGreen'), (.06, .034, .230, 'PetalDead')), 5: ((-.16, .044, .225, 'Leather'), (.42, .040, .235, 'BookRed'))}; k = 0       # these six can fall out
    for i, z in enumerate(Z):
        x = -.722; hm = (Z[i+1] if i < 5 else 2.12)-z-.045; stop = [(q[0], q) for q in loose_.get(i, ())]+[(.722 if i not in (1,) else .22, None)]
        for x1, q in stop:
            shelf_of_books(m, x, x1-.003, .035, z+.0002, hm, R)
            if q:
                k += 1; w, h, c = q[1:]; d = M(); d.xf = T@Matrix.Translation((x1, .022, z+.0004)); book(d, w, h, h*.70, c, random.Random(k)); O.append(room_part(d, f'Study_Book_{k}', T@Matrix.Translation((x1+w/2, .022+h*.35, z+h/2)))); x = x1+w+.004
    m.box(.27, .69, .05, .29, Z[1], Z[1]+.17, WD, True); m.box(.26, .70, .04, .30, Z[1]+.165, Z[1]+.19, WD, True); m.box(.45, .51, .032, .045, Z[1]+.13, Z[1]+.18, 'Iron')      # a box among them
    m.rings([[(-.62+a, .06+b, z) for a, b in ((0, 0), (.52, 0), (.52, .22), (0, .22))] for z in (2.19, 2.36)], 'Leather'); [m.box(-.62+x, -.62+x+.035, .053, .287, 2.188, 2.366, 'Leather') for x in (.09, .39)]; m.tube([(-.42, .055, 2.30), (-.42, .03, 2.31), (-.30, .03, 2.31), (-.30, .055, 2.30)], [.007]*4, 5, 'Leather')       # suitcase, rolled maps
    for i, (x, y) in enumerate(((.18, .10), (.26, .20), (.225, .15))): m.xf = T@Matrix.Translation((x+.18, y, 2.215+(.045 if i == 2 else 0)))@Matrix.Rotation(R.uniform(-.12, .12), 4, 'Z'); m.tube([(-.24, 0, 0), (.24, 0, 0)], [.025]*2, 9, 'Paper')
    # ---- bed, mat, stool, trunk
    m.xf = low; pil = room_bed(m, 3.54, 4.445, 16.90, 18.88)
    for i in range(9):                          # a mat plaited from old clothes
        r = 1-i/9; m.prism([(3.02+.31*r*cos(q)*(1+.012*sin(11*q+i)), 17.95+(.25+.31*r)*sin(q)) for q in [2*pi*j/30 for j in range(30)]], -.01, .007+.0009*i, 'Z', ('Plush', 'BookBlue', 'CoatWool', 'Plush', 'BookGreen', 'PetalPale', 'Plush', 'BookBlue', 'CoatWool')[i])
    sx, sy = 3.20, 16.93; m.lathe([(.165, .43), (.175, .438), (.175, .455), (.165, .462)], 16, WD, (sx, sy))
    for i in range(3): q = 2*pi*i/3+.5; m.tube([(sx+.10*cos(q), sy+.10*sin(q), .435), (sx+.15*cos(q), sy+.15*sin(q), -.01)], [.017, .013], 7, WD); p = 2*pi*(i+1)/3+.5; m.tube([(sx+.13*cos(q), sy+.13*sin(q), .19), (sx+.13*cos(p), sy+.13*sin(p), .19)], [.008]*2, 5, WD)
    lay(m, sx-.02, sy+.02, .462, .5, .032, .20, 'Leather', R); room_cup(m, sx+.09, sy-.075, .462, .034, .07, 2.4)
    x0, x1, y0, y1 = 3.62, 4.44, 18.99, 19.42; m.box(x0, x1, y0, y1, .03, .34, WD, True)     # trunk
    lid = [(y0-.01, .335), (y1+.01, .335), (y1+.01, .40), (y1-.05, .455), ((y0+y1)/2, .475), (y0+.05, .455), (y0-.01, .40)]; m.prism(lid, x0-.012, x1+.012, 'X', WD, swap=True)
    for x in (x0+.10, (x0+x1)/2, x1-.10): m.box(x-.022, x+.022, y0-.018, y1+.018, .02, .335, 'Iron'); m.prism([(p[0]+(-.010 if p[0] < (y0+y1)/2-.01 else .010 if p[0] > (y0+y1)/2+.01 else 0), p[1]+(.007 if p[1] > .34 else 0)) for p in lid], x-.022, x+.022, 'X', 'Iron')
    m.box((x0+x1)/2-.045, (x0+x1)/2+.045, y0-.026, y0-.01, .27, .37, 'Iron'); m.box((x0+x1)/2-.006, (x0+x1)/2+.006, y0-.030, y0-.02, .295, .318, 'Rubber')
    for x, s in ((x0, -1), (x1, 1)): m.tube([(x, y0+.14, .22), (x+s*.028, y0+.15, .205), (x+s*.028, y1-.15, .205), (x, y1-.14, .22)], [.008]*4, 5, 'Leather')
    # ---- washstand
    T = room_at(-4.03, 18.86, D, pi/2); m.xf = T
    for x in (-.33, .33):
        for y in (.03, .41): m.lathe([(.016, -.01), (.022, .04), (.014, .07), (.024, .13), (.024, .16)], 8, WD, (x, y)); m.box(x-.021, x+.021, y-.021, y+.021, .15, .75, WD)
    m.box(-.35, .35, .02, .42, .20, .222, WD, True); m.box(-.33, .33, .012, .03, .60, .75, WD, True); m.box(-.33, .33, .415, .43, .60, .75, WD, True); [m.box(*sorted((s*.335, s*.318)), .03, .41, .60, .75, WD, True) for s in (-1, 1)]; m.box(-.27, .27, .002, .015, .615, .735, WD, True); m.box(-.016, .016, -.016, .004, .665, .69, 'Porcelain')
    m.rings([[(sx_*(.375-k), .215+sy_*(.235-k), z) for sx_, sy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, k in ((.748, .006), (.754, 0), (.772, 0), (.778, .006))], 'Limestone'); m.prism([(-.37, .775), (.37, .775), (.37, .87), (.30, .93), (-.30, .93), (-.37, .87)], .43, .448, 'Y', 'Limestone')
    m.lathe([(.075, .776), (.080, .786), (.150, .82), (.195, .872), (.205, .876), (.200, .882), (.186, .876), (.140, .826), (.07, .802), (.001, .800)], 20, 'Porcelain', (-.09, .21)); m.lathe([(.143, .8285), (.001, .829)], 16, 'CarGlassClean', (-.09, .21))
    jx, jy = .22, .25; m.lathe([(.052, .776), (.058, .784), (.050, .795), (.082, .85), (.088, .90), (.070, .96), (.046, 1.00), (.048, 1.035), (.060, 1.055), (.050, 1.052), (.038, 1.03), (.036, .98)], 16, 'Porcelain', (jx, jy)); m.tube([(jx+.045, jy, 1.035), (jx+.105, jy, 1.045), (jx+.128, jy, .985), (jx+.110, jy, .915), (jx+.080, jy, .885)], [.008, .009, .009, .009, .008], 6, 'Porcelain')
    m.rings([[(jx-.046+a, jy+b, 1.012+c) for a, b, c in ((0, -.026, 0), (0, .026, 0), (0, .020, .046), (0, -.020, .046))], [(jx-.088+a, jy+b, 1.045+c) for a, b, c in ((0, -.006, 0), (0, .006, 0), (0, .008, .020), (0, -.008, .020))]], 'Porcelain')
    m.lathe([(.040, .777), (.048, .790), (.042, .790), (.034, .783)], 10, 'Porcelain', (.10, .06)); m.box(.078, .122, .045, .075, .784, .800, 'PetalPale')
    m.tube([(-.352, .06, .66), (-.42, .06, .66), (-.42, .38, .66), (-.352, .38, .66)], [.008]*4, 6, WD)     # towel on its rail
    def towel(u, v): s = v*.86-.40; g_ = .010*sin(u*19+1)+.006*sin(u*41+v*3); return ((-.432-g_*min(1, -s*4)) if s < -.012 else (-.408+g_*min(1, s*4)) if s > .012 else -.42+s, .09+.26*u+.012*sin(v*5), .672-max(0, abs(s)-.012))
    room_skin(m, towel, 16, 22, .005, 'Cloth')
    m.lathe([(.11, .222), (.135, .235), (.14, .40), (.148, .405), (.14, .41), (.128, .40), (.12, .25)], 14, 'Porcelain', (.12, .22))      # slop pail
    # ---- stove, with its pipe going up through the ceiling
    m.xf = low; sx, sy = -3.93, 17.32; F = 'Iron'; m.box(-4.47, -3.40, 16.80, 17.84, -.02, .028, 'Stone')
    for q in (.8, 2.9, 5.0): m.tube([(sx+.17*cos(q), sy+.17*sin(q), .17), (sx+.25*cos(q), sy+.25*sin(q), .12), (sx+.24*cos(q), sy+.24*sin(q), .02)], [.026, .022, .030], 6, F)
    m.lathe([(.15, .13), (.215, .16), (.225, .20), (.215, .225), (.255, .31), (.268, .40), (.250, .50), (.210, .57), (.215, .595), (.260, .605), (.272, .625), (.272, .650), (.255, .660), (.001, .662)], 16, F, (sx, sy))
    m.lathe([(.085, .655), (.085, .70), (.068, .71), (.068, 3.42)], 12, F, (sx-.13, sy)); [m.lathe([(.068, z), (.077, z+.008), (.077, z+.035), (.068, z+.043)], 12, F, (sx-.13, sy)) for z in (1.25, 2.05, 2.80)]; m.lathe([(.068, 3.33), (.13, 3.365), (.14, 3.41)], 12, F, (sx-.13, sy)); m.tube([(sx-.13, sy, 1.08), (sx-.02, sy, 1.08)], [.005]*2, 5, F); m.lathe([(.001, 1.062), (.014, 1.07), (.014, 1.09), (.001, 1.098)], 7, 'Porcelain', (sx-.012, sy))
    o_ = m.xf; m.xf = low@Matrix.Translation((sx, sy, 0))@Matrix.Rotation(radians(112), 4, 'Z')   # its door looks into the room
    m.box(-.105, .105, -.282, -.225, .315, .475, F); m.box(-.085, .085, -.290, -.27, .335, .455, F); [m.box(-.065, .065, -.2935, -.285, z, z+.012, 'Rubber') for z in (.352, .380, .408, .436)]; m.box(.108, .135, -.275, -.235, .335, .365, F); m.box(.108, .135, -.275, -.235, .425, .455, F); m.tube([(-.095, -.285, .40), (-.105, -.318, .40), (-.105, -.322, .36)], [.006]*3, 5, F)
    m.box(-.085, .085, -.245, -.19, .165, .225, F); m.box(-.06, .06, -.2475, -.24, .180, .210, 'Rubber'); m.prism([(-.12, -.20), (.12, -.20), (.15, -.35), (-.15, -.35)], .135, .150, 'Z', F); m.xf = o_
    kx, ky = sx+.105, sy+.05; m.lathe([(.082, .661), (.098, .675), (.100, .70), (.088, .755), (.055, .785), (.050, .79), (.046, .80), (.012, .81), (.010, .818), (.016, .826), (.010, .836), (.001, .838)], 16, 'Chrome', (kx, ky)); m.tube([(kx+.08*cos(.4), ky+.08*sin(.4), .705), (kx+.135*cos(.4), ky+.135*sin(.4), .735), (kx+.165*cos(.4), ky+.165*sin(.4), .785)], [.020, .015, .010], 7, 'Chrome')
    m.tube([(kx+a*cos(.4), ky+a*sin(.4), z) for a, z in ((-.080, .76), (-.088, .83), (-.055, .885), (0, .90), (.055, .885), (.088, .83), (.080, .76))], [.006, .006, .008, .009, .008, .006, .006], 6, F)
    bx, by = -3.36, 17.14; m.lathe([(.095, .0), (.100, .01), (.140, .27), (.150, .275), (.146, .285), (.132, .275), (.094, .03), (.001, .028)], 14, F, (bx, by)); m.tube([(bx+.143*cos(q), by+.143*sin(q)*.9, .27-.035*sin(q)) for q in [pi*i/8+.3 for i in range(9)]], [.005]*9, 5, F)      # coal bucket and its little shovel
    for i in range(22): q = R.uniform(0, 6.28); r = R.uniform(0, .092); s = R.uniform(.022, .038); z = .235+.045*(1-r/.1)+R.uniform(-.01, .015); m.rings([[(bx+r*cos(q)+s*k*R.uniform(.7, 1.2)*cos(2*pi*j/5+i), by+r*sin(q)+s*k*R.uniform(.7, 1.2)*sin(2*pi*j/5+i), z+h*s) for j in range(5)] for k, h in ((.6, -.8), (1, 0), (.55, .75))], 'Rubber')
    o_ = m.xf; m.xf = low@Matrix.Translation((bx-.17, by-.22, .02))@Matrix.Rotation(.24, 4, 'X')@Matrix.Rotation(-.10, 4, 'Y'); m.tube([(0, 0, .13), (0, 0, .56)], [.008]*2, 6, F); m.lathe([(.001, .55), (.016, .565), (.001, .58)], 6, F); m.prism([(-.055, 0), (.055, 0), (.050, .14), (.012, .165), (-.012, .165), (-.050, .14)], -.006, .006, 'Y', F); m.xf = o_
    for i, (x, y, z) in enumerate(((-4.33, 17.98, .055), (-4.33, 18.09, .055), (-4.33, 18.20, .05), (-4.33, 18.035, .15), (-4.33, 18.145, .148), (-4.33, 18.09, .24))): r = R.uniform(.044, .054); m.tube([(x-.13+R.uniform(-.02, .02), y, z), (x+.17+R.uniform(-.03, .03), y+R.uniform(-.01, .01), z)], [r, r*.96], 7, 'Bark')
    # ---- by the door: shelf with the tea things, broom; hooks with his coat, scarf and cap, boots under them
    T = room_at(-2.72, DW, D, pi); m.xf = T
    for z in (1.42, 1.76):
        m.box(-.50, .50, -.19, 0, z, z+.022, WD, True)
        for x in (-.38, .38): m.prism([(0, z+.002), (-.165, z+.002), (-.165, z-.018), (-.05, z-.055), (-.03, z-.15), (0, z-.17)], x-.012, x+.012, 'X', WD)
    z = 1.442; o_ = m.xf; m.xf = T@Matrix.Translation((-.36, -.095, z))@Matrix.Rotation(.15, 4, 'Z'); m.box(-.055, .055, -.045, .045, 0, .125, 'BookRed'); m.box(-.058, .058, -.048, .048, .122, .150, 'BookRed'); m.box(-.030, .030, -.0465, -.04, .03, .10, 'ToyYellow'); m.box(-.022, .022, -.048, -.04, .038, .092, 'BookRed'); m.box(-.059, .059, -.049, .049, .119, .1225, 'ToyYellow'); m.xf = o_
    for x, a in ((-.20, -2.0), (-.07, -1.2), (.06, -1.7)): m.lathe([(.034, z), (.062, z+.008), (.066, z+.013), (.03, z+.010)], 14, 'Porcelain', (x, -.10)); room_cup(m, x, -.10, z+.010, .038, .062, a)
    m.lathe([(.048, z), (.055, z+.01), (.078, z+.055), (.068, z+.105), (.036, z+.128), (.034, z+.134), (.008, z+.146), (.012, z+.156), (.001, z+.165)], 16, 'BookBlue', (.30, -.095)); m.tube([(.235, -.095, z+.05), (.195, -.095, z+.075), (.175, -.095, z+.12)], [.018, .012, .008], 6, 'BookBlue'); m.tube([(.365, -.095, z+.10), (.405, -.095, z+.095), (.41, -.095, z+.055), (.37, -.095, z+.035)], [.006]*4, 6, 'BookBlue')
    z = 1.782
    for x, r, h, k in ((-.40, .042, .13, 'BottleGlass'), (-.29, .038, .10, 'Porcelain'), (.34, .046, .15, 'BottleGlass'), (.43, .034, .09, 'Porcelain')): m.lathe([(r*.9, z), (r, z+.01), (r, z+h*.75), (r*.7, z+h*.86), (r*.74, z+h*.88), (r*.74, z+h), (.001, z+h)], 12, k, (x, -.09))
    for i, x in enumerate((-.13, .02, .17)): m.xf = T@Matrix.Translation((x, -.035, z+.095))@Matrix.Rotation(radians(78), 4, 'X'); m.lathe([(.055, 0), (.095, .012), (.098, .016), (.055, .006), (.001, .005)], 18, 'Porcelain'); m.lathe([(.060, .0075), (.066, .0095), (.062, .0085)], 18, 'BookBlue')
    m.xf = T
    for x in (-.30, -.10, .10, .30): m.tube([(x, -.10, 1.765), (x, -.10, 1.735), (x, -.115, 1.725), (x, -.128, 1.738)], [.003]*4, 4, F)
    for x, a in ((-.10, .5), (.30, -.4)): o_ = m.xf; m.xf = T@Matrix.Translation((x, -.118, 1.695))@Matrix.Rotation(a, 4, 'Z')@Matrix.Rotation(1.35, 4, 'Y'); room_cup(m, .0, 0, -.045, .036, .062, pi); m.xf = o_
    m.xf = low@Matrix.Translation((-1.72, DW+.22, .0))@Matrix.Rotation(.155, 4, 'X')@Matrix.Rotation(-.05, 4, 'Y')          # broom
    m.tube([(0, 0, .28), (0, 0, 1.40)], [.0125, .0115], 7, WD); m.lathe([(.022, .27), (.030, .285), (.022, .34), (.014, .37)], 8, 'Leather')
    m.rings([[(cos(a)*w_*(1+.05*(i % 2)), sin(a)*d_*(1+.05*(i % 2)), h+(.012*(i % 3) if h < .05 else 0)) for i, a in enumerate([2*pi*j/18 for j in range(18)])] for w_, d_, h in ((.155, .045, -.005), (.135, .042, .10), (.075, .034, .22), (.026, .024, .295))], 'PageEdge'); [m.rings([[(cos(a)*w_*1.045, sin(a)*d_*1.06, h+q) for a in [2*pi*j/18 for j in range(18)]] for q in (-.004, .004)], 'BookRed') for w_, d_, h in ((.105, .0385, .16), (.088, .0365, .195))]
    T = room_at(2.10, DW, D, pi); m.xf = T; m.prism([(-.72, 1.70), (.72, 1.70), (.72, 1.81), (.70, 1.83), (-.70, 1.83), (-.72, 1.81)], -.026, .004, 'Y', WD, swap=True)
    HK = (-.54, -.18, .18, .54)
    for x in HK: m.box(x-.014, x+.014, -.032, -.02, 1.72, 1.80, F); m.tube([(x, -.03, 1.735), (x, -.075, 1.725), (x, -.095, 1.75), (x, -.092, 1.775)], [.006, .0065, .006, .007], 6, F); m.tube([(x, -.03, 1.785), (x, -.065, 1.80), (x, -.078, 1.825)], [.005, .005, .007], 6, F)
    def world(o, q): p = T@V(q); o.location = p; o.rotation_euler = (0, 0, pi); return o
    ct = world(room_thin(coat('coat', 5, 1.06, .95), 5200), (HK[1], -.028, 1.755))
    sc_ = M(); sc_.xf = T@Matrix.Translation((HK[2], -.086, 1.765))     # scarf
    def scarf(u, v):
        s = v*1.36-.60; k = min(1, abs(s)/.30); w_ = .035+.055*k; lay_ = .022*sin(u*8+s*2)*(.4+k*.6); y = (-.018-.022*k) if s > 0 else .010
        return (w_*(2*u-1)+(.028 if s > 0 else -.030)*k+.008*sin(s*9), y+lay_*.6-(.006 if s > 0 else 0), .010-max(0, abs(s)-.014)+(.012 if abs(s) < .02 else 0))
    room_skin(sc_, scarf, 10, 40, .007, 'BookGreen'); [sc_.box(-.030-.09+.18*i/11-.004, -.030-.09+.18*i/11+.004, .002, .008, -.645-R.uniform(0, .02), -.575, 'BookGreen') for i in range(12)]; [sc_.box(.028-.09+.18*i/11-.004, .028-.09+.18*i/11+.004, -.050, -.043, -.805-R.uniform(0, .02), -.735, 'BookGreen') for i in range(12)]; room_into(m, sc_)
    m.xf = T@Matrix.Translation((HK[3], -.105, 1.715))@Matrix.Rotation(radians(72), 4, 'X')          # flat cap, hung up by its lining
    m.rings([[(cos(a)*r*(1+.03*sin(8*a)), sin(a)*r*1.12+.01, z+.012*sin(a)) for a in [2*pi*i/20 for i in range(20)]] for r, z in ((.088, -.022), (.092, .0), (.118, .018), (.116, .038), (.085, .058), (.03, .066), (.006, .064))], 'CoatWool'); room_skin(m, lambda u, v: ((.085+.022*v)*sin((u-.5)*2.0), -.095-(.062*v*cos((u-.5)*2.0))-.0, -.012-.016*v*v), 12, 4, .006, 'CoatWool'); m.lathe([(.012, .064), (.010, .071), (.001, .073)], 8, 'CoatWool', (0, .01))
    for s in (-1, 1):                           # boots
        m.xf = T@Matrix.Translation((HK[1]+.03+s*.075, -.30, -.004))@Matrix.Rotation(s*.10+.06, 4, 'Z'); K = 'Leather'
        sole = lambda k, dy=0: [(k*(.040+.012*(b < 0)-.010*(abs(b) > .8))*a, dy+.135*b*(k*.12+.88)) for a, b in ((0, -1.0), (.55, -.93), (.95, -.70), (1.0, -.38), (.80, .05), (.72, .45), (.80, .80), (.45, 1.0), (-.45, 1.0), (-.80, .80), (-.72, .45), (-.80, .05), (-1.0, -.38), (-.95, -.70), (-.55, -.93))]
        m.prism(sole(1.06), 0, .018, 'Z', 'Rubber'); m.box(-.034, .034, .068, .140, -.002, .020, 'Rubber'); L = lambda z, k, y0, y1: [(p[0]*k, y0+(y1-y0)*((p[1]+.135)/.27), z) for p in sole(1)]
        m.rings([L(.016, 1.03, -.137, .135), L(.045, 1.04, -.136, .135), L(.075, .92, -.118, .133), L(.098, .82, -.050, .132), L(.135, .86, -.010, .132), L(.24, .98, -.018, .136), L(.33, 1.08, -.024, .138), L(.345, 1.08, -.020+.01*s, .134), L(.342, .95, -.012, .126), L(.20, .85, .0, .12)], K)
        for z in (.10, .13, .165, .20, .235): m.box(-.026, .026, -.030-.004*(z > .12)+max(0, .13-z)*-.6, .0, z, z+.006, 'PageEdge')
    # ---- pictures and the clock
    sky = [(0, 0), (1, 0), (1, 1), (0, 1)]
    room_picture(m, room_at(W, 17.86, D+1.93, -pi/2), .74, .52, (('PetalPale', sky), ('ToyYellow', [(.70+.055*cos(a), .74+.08*sin(a)) for a in [2*pi*i/12 for i in range(12)]]), ('CarPaintCleanBlue', [(0, .40), (.12, .52), (.26, .66), (.40, .50), (.55, .60), (.70, .47), (.86, .56), (1, .45), (1, 0), (0, 0)]), ('Needles', [(0, .32), (.20, .42), (.45, .36), (.72, .43), (1, .34), (1, 0), (0, 0)]),
        ('Grass', [(0, .24), (.3, .30), (.6, .24), (1, .30), (1, 0), (0, 0)]), ('ToyBlue', [(.42, 0), (.50, .12), (.46, .22), (.55, .27), (.60, .265), (.55, .20), (.64, .10), (.66, 0)]), ('Porcelain', [(.16, .24), (.29, .24), (.29, .37), (.16, .37)]), ('BookRed', [(.14, .37), (.31, .37), (.27, .47), (.18, .47)]), ('Leather', [(.205, .24), (.235, .24), (.235, .32), (.205, .32)]),
        ('Bark', [(.80, .16), (.825, .16), (.82, .42), (.805, .42)]), ('Leaf', [(.72, .38), (.90, .38), (.93, .50), (.86, .62), (.78, .62), (.70, .51)])))
    room_picture(m, room_at(-W, 18.86, D+1.72, pi/2), .56, .42, (('Paper', sky), ('Limestone', [(.10, .74), (.22, .80), (.36, .78), (.44, .72), (.30, .70)]), ('CarPaintCleanBlue', [(0, .44), (1, .44), (1, 0), (0, 0)]), ('BookBlue', [(0, .44), (.18, .54), (.38, .50), (.58, .46), (.7, .44)]), ('BookBlue', [(0, .12), (.4, .16), (1, .10), (1, 0), (0, 0)]),
        ('Leather', [(.50, .30), (.76, .30), (.82, .37), (.46, .37)]), ('Bark', [(.625, .36), (.64, .36), (.636, .82), (.629, .82)]), ('Porcelain', [(.645, .40), (.80, .42), (.645, .80)]), ('Cloth', [(.62, .41), (.51, .43), (.62, .74)])))
    T = room_at(-W, 20.02, D+1.95, pi/2); m.xf = T; o8 = lambda r, n=8: [(r*cos(2*pi*(i+.5)/n), r*sin(2*pi*(i+.5)/n)) for i in range(n)]      # wall clock with a pendulum box
    m.prism(o8(.205), -.055, 0, 'Y', WD, holes=[o8(.155)[::-1]]); m.prism(o8(.168), -.068, -.05, 'Y', WD, holes=[o8(.150)[::-1]]); m.prism([(.152*cos(2*pi*i/24), .152*sin(2*pi*i/24)) for i in range(24)], -.044, -.01, 'Y', 'Porcelain')
    m.prism([(-.115, -.17), (.115, -.17), (.115, -.42), (.06, -.475), (-.06, -.475), (-.115, -.42)], -.055, 0, 'Y', WD); m.prism([(-.075, -.20), (.075, -.20), (.075, -.40), (.045, -.435), (-.045, -.435), (-.075, -.40)], -.058, -.05, 'Y', 'Rubber')
    for a, b in (((-.085, -.19), (.085, -.19)), ((-.085, -.41), (-.05, -.445)), ((.085, -.41), (.05, -.445)), ((-.05, -.445), (.05, -.445)), ((-.085, -.19), (-.085, -.41)), ((.085, -.19), (.085, -.41))): m.tube([(a[0], -.060, a[1]), (b[0], -.060, b[1])], [.007]*2, 5, WD)
    m.tube([(0, -.061, -.20), (.012, -.061, -.34)], [.003]*2, 4, 'Gold'); m.xf = T@Matrix.Translation((.013, -.058, -.355))@Matrix.Rotation(pi/2, 4, 'X'); m.lathe([(.028, 0), (.028, .005), (.001, .009)], 14, 'Gold')
    for i in range(12): a = pi/6*i; m.xf = T@Matrix.Rotation(a, 4, 'Y'); w_ = .0065 if i % 3 == 0 else .0035; m.box(-w_, w_, -.0455, -.04, .108 if i % 3 else .098, .136, 'Rubber')
    for i in range(60): a = pi/30*i; m.xf = T@Matrix.Rotation(a, 4, 'Y'); i % 5 and m.box(-.001, .001, -.045, -.04, .140, .146, 'Rubber')
    m.xf = Matrix()
    for n_, L, w_, y in (('H', .080, .0075, -.050), ('M', .122, .0052, -.056)):       # both point straight up; turn them about the axis that looks out of the wall
        d = M(); d.xf = X_ = T@Matrix.Translation((0, y, 0)); d.prism([(-w_, -.018), (w_, -.018), (w_*.8, L*.55), (w_*1.7, L*.70), (0, L), (-w_*1.7, L*.70), (-w_*.8, L*.55)], -.0015, .0015, 'Y', 'Rubber'); d.xf = X_@Matrix.Rotation(pi/2, 4, 'X'); d.lathe([(.010, -.002), (.010, .003), (.001, .004)], 10, 'Rubber'); O.append(room_part(d, 'Study_Clock_Hand_'+n_, X_))
    body = room_cloth(obj(m.mesh('Study_Furniture')), 'ToyBlue', 'Cloth', 'Plush', 'BookGreen', 'CoatWool'); body = join([body, pil, ct]); body.name = body.data.name = 'Study_Furniture'; export('Study_Furniture', [body]+O)

# ---------------------------------------------------------------- the false wall
def wall_cells(R):                              # breaks the wall's outline into jagged cells: small in the middle, larger towards the edges. -> [(corner loop, is it blown out)], corners given as keys into P
    x0, x1, z0, z1 = -ROOM_X-.02, ROOM_X+.02, ROOM_D-.02, ROOM_C+.02; S = []
    top = lambda x: -1.32+.05*sin(x*2.3+1)+.05*sin(x*5.1); side = lambda x, z: 3.72+.10*sin(z*4+(1 if x > 0 else 3))-1.25*max(0, (z+2.35)/1.05)**2.2
    blown = lambda x, z: z < top(x) and abs(x) < side(x, z)
    x = x0+.1
    while x < x1:                               # along the floor: pairs of cells that meet at the height of the sill
        h = .06+.055*(.5+.5*sin(x*3.3))+R.uniform(-.02, .02)-(.03 if abs(x) < .8 else 0); g = R.uniform(.09, .13); S += [(x, ROOM_D-g, False), (x+R.uniform(-.03, .03), ROOM_D+2*h+g, abs(x) < 3.66)]; x += R.uniform(.25, .36)
    low = len(S)
    for _ in range(6000):
        x, z = R.uniform(x0, x1), R.uniform(ROOM_D+.42, z1); d = math.hypot(x/3.7, (z+2.75)/1.7); r = .235+.21*min(1.2, d)**1.6
        if all(math.hypot(x-q[0], z-q[1]) > r*(1 if i >= low else .74) for i, q in enumerate(S)): S.append((x, z, blown(x, z)))
    P, cells, mid = {}, [], {}
    def key(p): k = (round(p[0], 3), round(p[1], 3)); P.setdefault(k, p); return k
    for i, (sx, sz, b) in enumerate(S):
        C = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        for j, q in enumerate(S):
            if j != i and C: nx, nz = q[0]-sx, q[1]-sz; C = half_plane(C, nx, nz, (nx*(q[0]+sx)+nz*(q[1]+sz))/2)
        C = [q for q, p in zip(C, C[-1:]+C[:-1]) if key(q) != key(p)]
        if len(C) > 2: cells.append(([key(q) for q in C], b and max(q[1] for q in C) < -1.20 and max(abs(q[0]) for q in C) < 3.93))
    edge = lambda k: abs(k[0]-x0) < .002 or abs(k[0]-x1) < .002 or abs(k[1]-z0) < .002 or abs(k[1]-z1) < .002
    def split(a, b):                            # an edge doesn't break straight; both its neighbours get the same bends
        t = (min(a, b), max(a, b))
        if t not in mid:
            (ax, az), (bx, bz) = P[t[0]], P[t[1]]; l = math.hypot(bx-ax, bz-az); n = 1 if edge(a) and edge(b) or l < .09 else min(4, 1+int(l/.10)); q = []
            for i in range(1, n): f = i/n+R.uniform(-.10, .10)/n; w = R.uniform(-1, 1)*min(.026, l*.10); q.append(key((ax+(bx-ax)*f-(bz-az)/l*w, az+(bz-az)*f+(bx-ax)/l*w)))
            mid[t] = q
        return mid[t] if a == t[0] else mid[t][::-1]
    out = []
    for C, b in cells:
        L = []
        for a, c in zip(C, C[1:]+C[:1]): L += [a]+split(a, c)
        out.append((L, b))
    return P, out, edge
def half_plane(C, nx, nz, d):                   # the part of an outline on the near side of a line
    out = []
    for p, q in zip(C, C[1:]+C[:1]):
        a, b = nx*p[0]+nz*p[1]-d, nx*q[0]+nz*q[1]-d
        if a <= 0: out.append(p)
        if a*b < 0: t = a/(a-b); out.append((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t))
    return out
def on_trim(m, C):                              # the skirting board and picture rail, as far as they run over this outline
    for prof in SKIRTING, PICTURE_RAIL:
        for (p0, a), (p1, b) in zip(prof[1:-1], prof[2:-1]):
            if b-a < .001: continue
            D = half_plane(half_plane(C, 0, 1, b), 0, -1, -a) if C else []; D = [q for q, r in zip(D, D[-1:]+D[:-1]) if math.hypot(q[0]-r[0], q[1]-r[1]) > .0005]
            if len(D) < 3 or abs(sum(q[0]*r[1]-r[0]*q[1] for q, r in zip(D, D[1:]+D[:1])))/2 < 2e-5: continue
            n = len(D); y = lambda z: WALL_A-(p0+(p1-p0)*(z-a)/(b-a)); vs = [(x, y(z), z) for x, z in D]+[(x, WALL_A+.004, z) for x, z in D]
            m.add(vs, [list(range(n)), [i+n for i in range(n)][::-1]]+[[i, (i+1) % n, (i+1) % n+n, i+n] for i in range(n)], 'Wood', True)
def false_wall():                               # the end wall of the caretaker's room: whole, burst, and lying in heaps
    R = random.Random(1859); PL, BK, FAR = 'PlasterCream', 'BrickRed', 'ChurchBrick'; X = ROOM_X+.02
    m = M(); m.box(-X, X, WALL_A, WALL_B, ROOM_D-.02, ROOM_C+.02, FAR)
    for i, f in enumerate(m.f):
        if all(abs(m.v[k].y-WALL_A) < 1e-5 for k in f): m.m[i] = PL
    room_trim(m, -X, X, WALL_A, 'Y', -1); O = [obj(room_plaster(m.mesh('FalseWall_Whole')))]
    P, cells, edge = wall_cells(R); Y = (0, .034, .15, .30); shift = {}
    def at(k, j):                               # where a corner lies at depth j. Every neighbour asks the same question, so the chunks fit exactly
        if (k, j) not in shift: a = (0, .010, .034, .040)[j]; d = R.uniform(-a, a), R.uniform(-a, a); shift[k, j] = (0, 0) if edge(k) else d
        d = shift[k, j]; return V((P[k][0]+d[0], WALL_A+Y[j], P[k][1]+d[1]))
    owner = {}
    for i, (L, b) in enumerate(cells):
        for a, c in zip(L, L[1:]+L[:1]): owner.setdefault(frozenset((a, c)), []).append(i)
    def solid(m, ids, back, plain=False):       # these cells as one closed body; no faces between two of them. plain: corners only, for the heap
        id_, vs = {}, []
        def v(k, j):
            if (k, j) not in id_: id_[k, j] = len(vs); vs.append(at(k, j))
            return id_[k, j]
        fs, mt = [], []; own = set(ids)
        for i in ids:
            L = cells[i][0]; J = (0, 1, 2, 3)
            if plain: L = [k for q, k in enumerate(L) if len(owner[frozenset((k, L[q-1]))]+owner[frozenset((k, L[(q+1) % len(L)]))]) and (q % 2 == 0 or len(L) < 7)]; J = (0, 1, 3)
            fs += [[v(k, 0) for k in L], [v(k, 3) for k in L[::-1]]]; mt += [PL, back]
            for a, c in zip(L, L[1:]+L[:1]):
                if not plain and len(own & set(owner[frozenset((a, c))])) > 1: continue
                for j, h in zip(J, J[1:]): fs.append([v(a, j), v(a, h), v(c, h), v(c, j)]); mt.append(PL if j == 0 else BK)
        n = len(m.f); m.add(vs, fs, BK); m.m[n:] = mt
    stay = [i for i, c in enumerate(cells) if not c[1]]; gone = [i for i, c in enumerate(cells) if c[1]]
    m = M(); solid(m, stay, FAR); [on_trim(m, [P[k] for k in cells[i][0]]) for i in stay]
    for i in stay:                              # bricks sticking out of the broken edge, behind the plaster
        L = cells[i][0]
        for a, c in zip(L, L[1:]+L[:1]):
            if len(set(owner[frozenset((a, c))])-set(stay)) == 0 or edge(a) and edge(c): continue
            p = (V(P[a])+V(P[c]))/2
            if p.y < -3.95 or R.random() < .30: continue
            q = V((0-p.x, -2.9-p.y)).normalized(); y = WALL_A+R.choice((.052, .170)); w, h = R.uniform(.085, .115), .034
            if abs(q.x) > .5: x = p.x+q.x*R.uniform(-.055, .02); m.box(x-w, x+w, y, y+.10, p.y-h, p.y+h, BK)
            else: z = p.y+q.y*R.uniform(-.03, .015); m.box(p.x-w, p.x+w, y, y+.10, z-h, z+h, BK)
    O.append(obj(room_plaster(room_mesh(m, 'FalseWall_Frame')))); chunks = []
    gone.sort(key=lambda i: math.hypot(sum(P[k][0] for k in cells[i][0])/len(cells[i][0]), sum(P[k][1] for k in cells[i][0])/len(cells[i][0])+2.7))
    for n, i in enumerate(gone):                # numbered from the middle outwards
        m = M(); solid(m, [i], BK); on_trim(m, [P[k] for k in cells[i][0]]); me = room_plaster(room_mesh(m, f'FalseWall_Piece_{n:03}')); lo, hi = [V((f(v.co[a] for v in me.vertices) for a in range(3))) for f in (min, max)]; c = (lo+hi)/2; me.transform(Matrix.Translation(-c)); O.append(obj(me, me.name, c)); q = M(); solid(q, [i], BK, True); chunks.append((q, c))
    lo = min(P[k][0] for i in gone for k in cells[i][0]), min(P[k][1] for i in gone for k in cells[i][0]); hi = max(P[k][0] for i in gone for k in cells[i][0]), max(P[k][1] for i in gone for k in cells[i][0]); sill = max(at(k, j).z for i in stay for k in cells[i][0] for j in range(4) if abs(P[k][0]) < 3.3 and P[k][1] < -3.9)
    print('INFO8 pieces', len(gone), 'opening x', lo[0], hi[0], 'z', lo[1], hi[1], 'sill', sill-ROOM_D)
    # ---- the same wall afterwards: a low bank of rubble with a way over the middle
    m = M(); f_ = WALL_A+.10; side = lambda x: smooth(1.15, 2.9, abs(x)); nz = lambda x, y, k, s: noise.noise(V((x*k+s, y*k, 3)))
    def H(x, y):                                # how high it lies. It keeps clear of the desk and the bookshelf at the sides
        A = .085+.34*side(x)*(1-.35*smooth(3.4, 4.4, abs(x))); d = y-f_; w = (.95+.35*side(x)+.45*nz(x, 0, .9, 4)) if d < 0 else .34; a = 20.45+1.70*smooth(2.3, 3.5, abs(x))+.55*nz(x, y, 1.6, 7)
        return (A*math.exp(-(d/w)**2)*(1+.35*nz(x, y, 2.2, 9))+.030*nz(x, y, 5, 2))*smooth(0, .5, y-a)-.026+.030*nz(x, y, 3.1, 5)*(d < -.4)
    U = lambda u, v: (-4.46+8.92*u, 20.4+2.72*v); room_skin(m, lambda u, v: (*U(u, v), ROOM_D-.03+max(0, H(*U(u, v))+.03)), 90, 34, .02, 'PetalPale', lambda i, j: max(H(*U((i+a)/90, (j+b)/34)) for a in (0, 1) for b in (0, 1)) > -.004)
    def lies(src, c, x, y, s, rot, sink):       # one chunk on the heap; it never reaches higher than one can step
        vs = [rot@((v-c)*s) for v in src.v]; z0 = min(v.z for v in vs); h = ROOM_D+max(-.01, H(x, y))-sink-z0; 
        for near, lim in ((.7, .22), (1.3, .33), (9, .78)): h = min([h]+[ROOM_D+lim-v.z for v in vs if abs(v.x+x) < near])
        if max(v.z for v in vs)+h < ROOM_D+.02 or max(abs(v.x+x) for v in vs) > 4.44 or max(v.y+y for v in vs) > 23.12: return
        o = len(m.v); m.v += [v+V((x, y, h)) for v in vs]; m.f += [[o+i for i in f] for f in src.f]; m.m += src.m; m.sw += src.sw
    def spill(): x = R.choice((-1, 1))*4.2*R.random()**(.55); return x, (f_-abs(R.gauss(0, .85)) if abs(x) < 2.9 else f_-R.uniform(-.1, .3)) if R.random() < .82 else f_+R.uniform(0, .45)
    for i in range(150):
        src, c = R.choice(chunks); x, y = spill()
        if y < 20.35: continue
        flat = Matrix.Rotation(R.choice((-1, -1, 1))*pi/2+R.gauss(0, .28), 3, 'X'); rot = Matrix.Rotation(R.uniform(0, 6.28), 3, 'Z')@Matrix.Rotation(R.gauss(0, .22), 3, 'Y')@flat@Matrix.Diagonal((1, R.uniform(.45, .8), 1)); s = R.uniform(.45, .85) if abs(x) < 1.4 or y < 21.6 else R.uniform(.7, 1.15); lies(src, c, x, y, s, rot, R.uniform(.02, .06))
    for i in range(130):                        # single bricks, plaster crumbs
        x, y = spill()
        if y < 20.3: continue
        b = M(); a = R.random() < .5; w = (R.uniform(.05, .108), .05, .033) if a else (R.uniform(.02, .06), R.uniform(.02, .05), R.uniform(.008, .016)); b.rings([[(sx*w[0]*R.uniform(.88, 1), sy*w[1]*R.uniform(.9, 1), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (-w[2], w[2])], BK if a else R.choice((PL, 'Paper')))
        lies(b, V((0, 0, 0)), x, y, 1, Matrix.Rotation(R.uniform(0, 6.28), 3, 'Z')@Matrix.Rotation(R.gauss(0, .3), 3, 'X')@Matrix.Rotation(R.gauss(0, .3), 3, 'Y'), .012)
    for i in range(7): x, y = R.uniform(-3.2, 3.2), R.uniform(21.2, 22.4); m.xf = Matrix.Translation((x, y, ROOM_D+max(0, H(x, y))+.03))@Matrix.Rotation(R.uniform(-.6, .6), 4, 'Z')@Matrix.Rotation(R.uniform(-.12, .12), 4, 'Y')@Matrix.Rotation(R.uniform(-1.5, .4), 4, 'X'); l = R.uniform(.25, .7); m.prism([(-l, -.09), (l-.05, -.10), (l, .02), (l-.12, .09), (-l+.08, .10), (-l+.03, .01)], -.012, .012, 'Y', 'Wood', swap=True)      # splinters of the skirting board
    m.xf = Matrix(); O.append(room_cloth(obj(room_mesh(m, 'FalseWall_Rubble')), 'PetalPale', size=4.5)); v = [q for q in m.v if abs(q.x) < 1.2]; print('INFO8 rubble highest in the middle', max(q.z for q in v)-ROOM_D, 'overall', max(q.z for q in m.v)-ROOM_D, 'reaches', min(q.y for q in m.v)); export('Study_FalseWall', O)

# ---------------------------------------------------------------- the statue: horned, winged, sitting, one hand raised and the other held out for more
def idol():                                     # 4.5 m tall. Pivot under the middle of it, front faces -Y. -> (stone, eyes, a frame lying in the open palm)
    K = 'StatueStone'; R = random.Random(666); g = lambda q, c, w: math.exp(-((q-c)/w)**2); stone = M(); raw = M()
    def ball(c, r, xf=Matrix(), n=14):          # an egg
        o = raw.xf; raw.xf = o@Matrix.Translation(c)@xf@Matrix.Diagonal((*r, 1)); raw.lathe([(max(1e-3, sin(pi*i/9)), -cos(pi*i/9)) for i in range(10)], n, K); raw.xf = o
    def oval(w, d, c, h, n=20, e=.85): return [(w*abs(cos(a))**e*(1 if cos(a) > 0 else -1), c+d*abs(sin(a))**e*(1 if sin(a) > 0 else -1), h) for a in [2*pi*i/n for i in range(n)]]
    # ---- starved body, leaning forward a little
    raw.rings([oval(.44, .33, .22, 1.30), oval(.40, .29, .22, 1.52), oval(.355, .24, .21, 1.72), oval(.35, .235, .19, 1.90), oval(.43, .285, .17, 2.10), oval(.505, .325, .155, 2.32), oval(.56, .32, .15, 2.52), oval(.60, .27, .165, 2.66), oval(.46, .22, .18, 2.78), oval(.22, .19, .13, 2.90), oval(.185, .18, .06, 3.06), oval(.17, .17, .00, 3.22)], K)
    for s in (-1, 1):
        ball((s*.245, -.115, 2.50), (.225, .085, .125), Matrix.Rotation(s*.22, 4, 'Y')); ball((s*.60, .16, 2.66), (.165, .175, .165)); ball((s*.36, .33, 2.55), (.20, .14, .22))        # chest, shoulder, shoulder blade
        raw.tube([(s*.05, -.085, 2.74), (s*.25, -.075, 2.755), (s*.44, .0, 2.785), (s*.60, .12, 2.79)], [.034, .038, .036, .03], 8, K)      # collar bone
        raw.tube([(s*.12, .04, 3.12), (s*.09, -.055, 2.92), (s*.045, -.095, 2.76)], [.045, .042, .03], 8, K)         # the cords of the neck
        for i in range(6): z = 2.33-i*.092; w = .47-.022*i; raw.tube([(s*w*cos(a), .165-(.330-.013*i)*sin(a)-.004, z-.085*sin(a)**2+.02*cos(a)) for a in (.12, .45, .80, 1.12, 1.36-.05*i)], [.020, .026, .027, .024, .014], 7, K)       # ribs
    for i in range(4): ball((0, -.035-.012*(i == 0)+.012*i, 1.98-.115*i), (.115, .045, .040))
    # ---- arms. The one at -X is raised, the one at +X held out low with its palm up
    up = ((-.62, .15, 2.68), (-.90, .06, 2.47), (-1.13, -.06, 2.26), (-1.17, -.24, 2.56), (-1.16, -.36, 2.96)); lo = ((.62, .15, 2.68), (.86, .12, 2.36), (1.03, .06, 2.03), (1.02, -.36, 1.86), (.97, -.78, 1.74))
    for P in (up, lo):
        A, B, C, D_, E = [V(p) for p in P]; raw.tube([A, A.lerp(B, .55), B, B.lerp(C, .6), C, C.lerp(D_, .35), D_, D_.lerp(E, .6), E], [.150, .152, .128, .104, .100, .112, .096, .072, .064], 12, K); ball(C, (.108, .108, .108))
        raw.tube([C.lerp(D_, .2)+V((0, 0, -.03)), D_+V((0, -.03, -.035)), E], [.05, .035, .02], 6, K)        # a sinew
    # ---- goat's legs, knees apart
    for s in (-1, 1): raw.tube([(s*.26, .15, 1.36), (s*.42, -.35, 1.44), (s*.53, -.80, 1.42), (s*.55, -.80, 1.12), (s*.54, -.56, .70), (s*.55, -.52, .52), (s*.56, -.70, .30), (s*.56, -.80, .17)], [.25, .245, .215, .17, .115, .098, .075, .095], 12, K)
    # ---- the robe over his lap: across the knees, down between them and to the floor at the sides
    n = 150
    def hem(z, t):                              # one outline of the robe; t runs from the hem (0) to the lap (1)
        hx, yf, yb = 1.02-.10*t, -1.02+.02*t, .58; out = []
        for i in range(n):
            a = 2*pi*i/n; c, s_ = cos(a), sin(a); x = hx*abs(c)**.88*(1 if c > 0 else -1); y = (yb if s_ > 0 else -yf)*abs(s_)**.70*(1 if s_ > 0 else -1); front = max(0, -s_)**.7
            y += front*((.52-.16*t)*g(x, 0, .25)+.16*g(abs(x), .95, .22)); deep = (.075*(1-t)**.7+.014)*(1-.75*g(abs(x), .55, .20)*t); q = x*19+1.1*sin(z*1.9+x*2.4)+.7*sin(x*6.1)
            f = deep*(abs(sin(q))**.6*1.5-.75+.35*sin(q*2.3+z*2))*front+.045*(1-t*.8)*sin(a*19+z*1.6)*(1-front); out.append((x+f*c*.6, y+f*(-1 if s_ < 0 else 1)*.95, z+(.05*sin(x*7+2)+.03*sin(x*17))*(1-t)**6))
        return out
    top = lambda k, z, c=-.02: [(x*k, (y-c)*k+c, z+.085*g(abs(x), .53, .21)*g(y, -.75, .45)-.10*g(x, 0, .24)*g(y, -.6, .45)-.06*g(abs(x), 1.0, .22)) for x, y, _ in hem(1.38, 1)]
    raw.rings([hem(.40+.98*q, q) for q in [i/14 for i in range(15)]]+[top(.975, 1.455), top(.92, 1.525), top(.82, 1.575), top(.68, 1.60, .08), top(.50, 1.65, .18), top(.42, 1.74, .22), top(.38, 1.76, .22)], K)
    raw.rings([oval(.415+.012*(i % 2), .285+.012*(i % 2), .205, 1.70+.028*i, 26) for i in range(5)], K)         # girdle
    for q, x in enumerate((-.05, .06)): raw.tube([(x*.3, -.10, 1.75), (x, -.17, 1.62), (x*1.4, -.34, 1.555), (x*1.6, -.50, 1.42), (x*1.5, -.56, 1.05+.1*q), (x*1.7, -.57, .82+.1*q)], [.022, .024, .024, .024, .022, .032], 7, K)
    def carve(p, nrm):                          # chisel marks and wear, nothing regular
        k = noise.noise(p*2.6)*.012+noise.noise(p*9)*.0045; return p+nrm*k
    room_into(stone, room_fuse(raw, .021, 3, 10000, carve))
    # ---- head: a goat's, looking down at whoever comes
    raw = M(); hd = Matrix.Translation((0, -.05, 3.23))@Matrix.Rotation(.17, 4, 'X')@Matrix.Scale(1.22, 4); raw.xf = hd; ball((0, .02, .03), (.185, .235, .200)); ball((0, -.10, .10), (.150, .13, .11))
    raw.rings([[(w*abs(cos(a))**.8*(1 if cos(a) > 0 else -1), y, z+h*abs(sin(a))**.85*(1 if sin(a) > 0 else -1)) for a in [2*pi*i/16 for i in range(16)]] for y, w, h, z in ((-.05, .150, .140, .03), (-.17, .125, .118, .005), (-.29, .098, .092, -.035), (-.41, .082, .072, -.075), (-.51, .080, .062, -.103), (-.575, .066, .050, -.118), (-.605, .035, .028, -.122))], K)
    raw.rings([[(w*cos(a), y, z+h*sin(a)) for a in [2*pi*i/14 for i in range(14)]] for y, w, h, z in ((-.02, .10, .07, -.10), (-.16, .078, .050, -.142), (-.30, .058, .036, -.176), (-.42, .050, .030, -.203), (-.50, .046, .030, -.214), (-.535, .024, .016, -.212))], K)        # lower jaw, hanging open
    for s in (-1, 1):
        raw.tube([(s*.028, -.235, .125), (s*.085, -.225, .150), (s*.150, -.160, .150), (s*.195, -.06, .115)], [.034, .046, .046, .026], 8, K); raw.tube([(s*.172, -.03, .015), (s*.150, -.135, -.012), (s*.112, -.255, -.040), (s*.082, -.36, -.068)], [.036, .042, .032, .016], 8, K)
        raw.tube([(s*.030, -.20, .075), (s*.036, -.36, .012), (s*.034, -.50, -.045)], [.028, .024, .022], 7, K); ball((s*.045, -.565, -.088), (.030, .028, .026)); ball((s*.115, .06, .20), (.075, .085, .06)); raw.tube([(s*.10, -.05, -.10), (s*.074, -.20, -.135)], [.045, .03], 7, K)
    sock = [hd@V((s*.100, -.226, .072)) for s in (-1, 1)]; nost = [hd@V((s*.040, -.600, -.104)) for s in (-1, 1)]
    def face_(p, nrm):
        for c in sock: p = p+(hd.to_3x3()@V((0, 1, 0))).normalized()*.085*math.exp(-((p-c).length/.050)**2)
        for c in nost: p = p+(hd.to_3x3()@V((0, 1, .35))).normalized()*.035*math.exp(-((p-c).length/.019)**2)
        q = hd.inverted()@p; w = .0055*g(q.y, -.30, .16)*g(abs(q.x), .04, .05)*sin(q.y*95)*(q.z > -.10); return p+nrm*(w+noise.noise(p*12)*.004)
    room_into(stone, room_fuse(raw, .0105, 2, 4200, face_)); eyes = M()
    for s in (-1, 1): c = hd@V((s*.100, -.196, .070)); eyes.xf = Matrix.Translation(c)@Matrix.Rotation(.20, 4, 'X')@Matrix.Rotation(s*.30, 4, 'Z')@Matrix.Diagonal((1.35, .9, .72, 1)); eyes.lathe([(max(1e-3, .031*sin(pi*i/6)), -.031*cos(pi*i/6)) for i in range(7)], 9, 'Eyes')
    # ---- horns, with their rings; ears; teeth; beard; mane
    def spline(P, t): P = [V(p) for p in P]; k = min(len(P)-2, int(t*(len(P)-1))); f = t*(len(P)-1)-k; a, b, c, d = P[max(0, k-1)], P[k], P[k+1], P[min(len(P)-1, k+2)]; return .5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
    def tuft(p, d, l, r): p, d = V(p), V(d).normalized(); u = d.cross(V((.3, .9, .2))).normalized(); w = d.cross(u); b = p+d*l*.5+V((0, 0, -.02*l)); stone.rings([[p+(u*cos(a)+w*sin(a))*r for a in (0, 1.57, 3.14, 4.71)], [b+(u*cos(a+.3)*1.05+w*sin(a+.3)*.8)*r for a in (0, 1.57, 3.14, 4.71)], [p+d*l+V((R.uniform(-.02, .02), R.uniform(-.02, .02), -.10*l))+(u*cos(a)+w*sin(a))*.004 for a in (0, 1.57, 3.14, 4.71)]], K)
    for s in (-1, 1):
        P = ((s*.125, -.02, 3.44), (s*.21, .04, 3.68), (s*.40, .13, 3.93), (s*.68, .14, 4.08), (s*.90, .04, 4.08), (s*1.00, -.10, 4.20), (s*.98, -.17, 4.36), (s*.93, -.18, 4.50)); N = 48; pts = [spline(P, i/N) for i in range(N+1)]; rad = [(.108*(1-i/N)**.80+.004)*(1+(.10 if i % 3 == 0 else -.035)*(1-i/N)**.4) for i in range(N+1)]; stone.tube(pts, rad, 8, K)
        def ear(u, v): w = .070*sin(pi*min(1, v*1.12+.06))**.8*(1-v*.25); a = (u-.5)*2; return V((s*(.195+.42*v), .055+.055*a*a-.02*v, 3.275-.17*v*v+.06*v))+V((s*.03*a, -.015*a, w*a))
        room_skin(stone, ear, 6, 9, .020, K)
        for i, (y, l) in enumerate(((-.50, .040), (-.545, .034), (-.43, .030), (-.37, .024))): a = hd@V((s*(.052 if i != 1 else .022), y, -.150+.03*(i > 1))); stone.tube([a, a+V((0, -.004, -l*1.3))], [.0105, .002], 5, K)       # upper teeth
        for i, (y, l) in enumerate(((-.505, .055), (-.44, .026))): a = hd@V((s*.036, y, -.188)); stone.tube([a, a+V((s*.004, -.004, l))], [.0105, .002], 5, K)
    for i in range(20): q = R.uniform(0, 1); a = R.uniform(-1, 1); tuft(hd@V((a*.052, -.50+.30*q, -.225+.05*q)), (a*.25, -.12+.10*q, -1), R.uniform(.26, .40)*(1-.45*q), R.uniform(.026, .038))       # beard
    for i in range(46): a = R.uniform(-2.5, 2.5); h = R.uniform(0, 1); r = .185+.13*(1-h); tuft((r*sin(a)*(1.05+.35*(1-h)), .06+.06*(1-h)-r*cos(a)*.95, 2.86+.30*h), (sin(a)*.55, -cos(a)*.45, -1), R.uniform(.15, .27), R.uniform(.030, .046))
    # ---- hands
    def hand(W, xf, fingers, thumb):            # xf: palm lies in its X-Y plane, fingers along +X, its inside looks up (+Z). Each finger: (y at the knuckle, length, spread, three bends)
        nonlocal raw; raw = M(); raw.xf = xf; raw.rings([[(x, w*cos(a), z+h*sin(a)*(1 if sin(a) < 0 else .72)) for a in [2*pi*i/14 for i in range(14)]] for x, w, h, z in ((-.20, .044, .040, 0), (-.10, .066, .060, 0), (.0, .078, .058, 0), (.09, .128, .056, -.004), (.20, .152, .050, -.004), (.285, .146, .042, -.002), (.315, .12, .026, 0))], K); ball((.09, thumb[0]*.095, .018), (.10, .060, .042)); ball((.12, -thumb[0]*.095, .014), (.12, .045, .034)); tips = []
        for y, L, sp, b in fingers:
            p = V((.285, y, -.004)); a = 0; P = [p-V((.05, 0, 0)), p]; e = Matrix.Rotation(sp, 3, 'Z')
            for l, q in zip((.46, .31, .23), b): a += q; p = p+e@V((cos(a), 0, sin(a)))*L*l; P.append(p)
            raw.tube(P, [.036, .040, .034, .030, .022], 9, K); [ball(P[k], (r, r, r*.95), n=9) for k, r in ((1, .046), (2, .040), (3, .034))]; tips.append((P[-1], (P[-1]-P[-2]).normalized(), e@V((-sin(a), 0, cos(a)))))
        s, P = thumb; raw.tube([V(p) for p in P], [.050, .044, .036, .026], 9, K); ball(P[2], (.041,)*3, n=9); d = (V(P[-1])-V(P[-2])).normalized(); tips.append((V(P[-1]), d, V((0, -s, .6)).normalized())); room_into(stone, room_fuse(raw, .0115, 2, 1300, lambda p, nrm: p+nrm*noise.noise(p*14)*.003))
        o = stone.xf
        for p, d, inn in tips:                  # claws, ridged and too long
            stone.xf = xf; P = [p-d*.035, p+d*.02, p+d*.075+inn*.012, p+d*.125+inn*.036, p+d*.155+inn*.066]; stone.tube(P, [.020, .024, .018, .010, .002], 7, K)
        stone.xf = o
    Wu, Wl = V(up[4]), V(lo[4]); X = V((-.03, -.16, 1)).normalized(); Z = (V((.12, -1, -.16))-X*V((.12, -1, -.16)).dot(X)).normalized(); xf = Matrix([X, Z.cross(X), Z]).transposed().to_4x4(); xf.translation = Wu+X*.09
    hand(Wu, xf, [(-.105, .33, -.16, (.75, 1.25, .9)), (-.038, .40, -.04, (.60, 1.30, 1.0)), (.036, .42, .02, (.03, .10, .08)), (.106, .38, .13, (.00, .14, .10))], (1, ((.04, .10, .01), (.13, .175, .035), (.21, .215, .085), (.27, .215, .145))))
    X = V((-.07, -1, -.13)).normalized(); Z = (V((-.12, -.02, 1))-X*V((-.12, -.02, 1)).dot(X)).normalized(); xf = Matrix([X, Z.cross(X), Z]).transposed().to_4x4(); xf.translation = Wl+X*.09
    hand(Wl, xf, [(-.108, .33, -.20, (.10, .38, .42)), (-.036, .40, -.06, (.04, .32, .38)), (.036, .42, .05, (.02, .30, .40)), (.106, .37, .20, (.08, .36, .42))], (1, ((.04, .10, .01), (.10, .190, .030), (.17, .255, .070), (.23, .285, .125))))
    palm = xf@Matrix.Translation((.27, 0, .045))
    # ---- cloven hooves and the shaggy hair over them
    for s in (-1, 1):
        for t in (-1, 1): stone.rings([[(s*.56+t*(.012+w*(.5+.5*cos(a))), -.88+dy+d*sin(a), z) for a in [2*pi*i/9 for i in range(9)]] for w, d, dy, z in ((.105, .175, -.02, -.03), (.108, .180, -.02, .015), (.094, .145, .015, .11), (.078, .105, .05, .20), (.05, .07, .08, .25))], K)
        for i in range(22): a = 2*pi*i/22+R.uniform(-.1, .1); q = i % 2; tuft((s*.56+(.075+.02*q)*cos(a), -.77-.02*q+(.080+.02*q)*sin(a), .33+.09*q), (cos(a)*.42, sin(a)*.42, -1), R.uniform(.17, .25), R.uniform(.028, .040))
    # ---- wings: a wrist high above each shoulder, long bones spread from it, torn skin between them
    for s in (-1, 1):
        S_ = V((s*.40, .42, 2.62)); E_ = V((s*1.15, .62, 3.30)); H_ = V((s*2.05, .55, 4.06)); tips = [V((s*4.86, .10, 3.72)), V((s*4.90, -.02, 2.42)), V((s*4.18, .10, 1.30)), V((s*3.08, .28, .74)), V((s*1.82, .46, .62))]; root = V((s*.55, .50, 1.30))
        stone.tube([S_, S_.lerp(E_, .5)+V((0, .05, -.06)), E_, E_.lerp(H_, .5)+V((0, .02, .04)), H_], [.115, .088, .100, .066, .082], 9, K); stone.tube([H_, H_+V((s*.02, -.05, .10)), H_+V((s*.10, -.12, .20)), H_+V((s*.22, -.16, .23))], [.05, .038, .024, .003], 7, K)
        def bone(T, k): t = lambda q: H_.lerp(T, q)+V((s*.10*sin(pi*q)*(1 if k < 4 else .3), .20*sin(pi*q), (.34-.06*k)*sin(pi*q))); return t
        bones = [bone(T, k) for k, T in enumerate(tips)]
        for k, b in enumerate(bones): stone.tube([b(i/9) for i in range(10)]+[b(1)+(b(1)-b(.94)).normalized()*.10], [.060-.0042*i+(.012 if i in (4, 7) else 0) for i in range(10)]+[.003], 7, K)
        last = lambda q: (E_.lerp(root, q)+V((s*.10*sin(pi*q), .10*sin(pi*q), 0))); W_ = bones+[last]
        for k in range(5):
            a, b = W_[k], W_[k+1]; nu, nv = 9, 18; sd = k*3.7+(20 if s > 0 else 0); cut_ = .20 if k < 4 else .16; holes = [(R.uniform(.25, .75), R.uniform(.45, .92), R.uniform(.06, .12)) for _ in range(2 if k < 4 else 1)]
            def skin(u, v): A, B = a(v), b(v); p = A.lerp(B, u); q = sin(pi*u); w = v**1.5; hub = W_[k](0); return p+V((0, .16*q*w+.020*sin(u*14+v*5+k)*w, 0))+(hub-p)*cut_*q*w*v+V((0, .012*noise.noise(p*4), 0))
            def rough_(u, v): f = lambda q, n_, k_: q+(.42/n_)*noise.noise(V((u*37.7+sd, v*51.3, k_)))*1.6 if 0 < round(q*n_) < n_ else q; return skin(f(u, nu, 1), f(v, nv, 8) if v < 1 else 1-.05*abs(noise.noise(V((u*31, sd, 4)))))       # crooked squares, so that a hole has no straight sides
            def whole(i, j):
                u, v = (i+.5)/nu, (j+.5)/nv; r = v+.10*noise.noise(V((u*4.5+sd, 3, sd)))*1.4+.07*noise.noise(V((u*13, sd, 1)))
                return not (r > .985 and .5 < i < nu-1.5) and all(math.hypot((u-hu)*1.1, v-hv) > hr*(1+.5*noise.noise(V((u*9+hv*9, v*9, sd)))) for hu, hv, hr in holes)
            room_skin(stone, rough_, nu, nv, .026, K, whole)
            for u in ((.33, .66) if k < 4 else ()): stone.tube([skin(u, .12+.72*i/6)+V((0, -.004, 0)) for i in range(7)], [.013, .015, .014, .012, .010, .008, .003], 5, K)      # veins
    # ---- throne
    m = stone; m.box(-.92, .92, -.10, 1.02, -.05, 1.24, K); m.box(-1.02, 1.02, -.02, 1.08, -.05, .16, K); m.box(-.99, .99, -.06, 1.05, 1.10, 1.26, K)
    m.prism([(-.86, 1.2), (.86, 1.2), (.86, 2.55), (.70, 2.90), (.40, 3.18), (0, 3.38), (-.40, 3.18), (-.70, 2.90), (-.86, 2.55)], .74, 1.00, 'Y', K); m.prism([(-.96, 1.2), (-.78, 1.2), (-.78, 2.55), (-.63, 2.84), (-.36, 3.08), (0, 3.26), (.36, 3.08), (.63, 2.84), (.78, 2.55), (.78, 1.2), (.96, 1.2), (.96, 2.60), (.78, 2.98), (.45, 3.28), (0, 3.50), (-.45, 3.28), (-.78, 2.98), (-.96, 2.60)], .68, 1.04, 'Y', K)
    for s in (-1, 1): m.box(*sorted((s*.80, s*1.04)), -.16, .72, 1.24, 1.40, K); m.lathe([(.10, -.05), (.10, .10), (.075, .16), (.065, .60), (.075, 1.02), (.10, 1.10), (.10, 1.40), (.06, 1.44)], 10, K, (s*.96, -.10)); skull(m, s*.96, -.10, 1.42, 1.25, 0)
    for i in range(len(m.m)): m.m[i] = K        # the skulls on it are carved from the same stone
    return m, eyes, palm


# ---------------------------------------------------------------- the hall
def skull_far(m, x, y, z, s=1, rz=0, tilt=0):   # a cheaper skull() for the shelves nobody gets close to
    o = m.xf; m.xf = o@Matrix.Translation((x, y, z))@Matrix.Rotation(rz, 4, 'Z')@Matrix.Rotation(tilt, 4, 'X')@Matrix.Scale(s, 4)
    m.rings([[(w*cos(2*pi*(i+.5)/6), c+d*sin(2*pi*(i+.5)/6), h) for i in range(6)] for w, d, c, h in ((.045, .05, -.045, .0), (.070, .09, -.01, .055), (.080, .108, .003, .115), (.060, .080, .01, .175), (.012, .015, .01, .197))], 'Bone'); m.box(-.038, .038, -.105, -.03, -.005, .036, 'Bone')
    for sx in (-1, 1): m.add([(sx*.010, -.104, .078), (sx*.050, -.100, .084), (sx*.042, -.098, .114), (sx*.014, -.104, .108), (sx*.028, -.05, .096)], [[0, 1, 2, 3], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'Rubber')
    m.add([(-.011, -.106, .046), (.011, -.106, .046), (0, -.105, .070), (0, -.05, .055)], [[0, 1, 2], [0, 1, 3], [1, 2, 3], [2, 0, 3]], 'Rubber'); m.add([(-.030, -.1068, .014), (.030, -.1068, .014), (0, -.1062, .023), (0, -.07, .017)], [[0, 1, 2], [0, 1, 3], [1, 2, 3], [2, 0, 3]], 'Rubber'); m.xf = o
def worshipper(m, x, y, z, rz, s, R, reach_=0): # like acolyte(), with folds in the robe, the soles of the feet showing, and the train spread behind. Faces -Y. reach_: both arms lifted to the idol
    o = m.xf; m.xf = o@Matrix.Translation((x, y, z))@Matrix.Rotation(rz, 4, 'Z')@Matrix.Scale(s, 4); n = 16; p, q, bow, L = R.uniform(0, 6), R.uniform(0, 6), R.uniform(.0, .10), 'Leather'
    ring = lambda w, d, c, h, f, tail=0: [(w*k*cos(a), c-bow*max(0, h-.45)*1.2+d*k*sin(a)+tail*max(0, sin(a))**3, h) for i in range(n) for a in [2*pi*i/n] for k in [1+f*(sin(7*a+p)+.7*sin(11*a+q+h*2))]]
    m.rings([ring(.44, .52, .10, -.02, .07, .30), ring(.41, .49, .10, .05, .07, .24), ring(.355, .42, .11, .16, .062, .10), ring(.315, .35, .10, .30, .055, .02), ring(.275, .275, .065, .46, .045), ring(.245, .22, .015, .62, .035), ring(.275, .20, -.04, .79, .022), ring(.262, .18, -.075, .89, .016), ring(.16, .15, -.11, .965, .01)], L)
    m.rings([ring(.262, .225, .02, .585, .018), ring(.268, .232, .015, .60, .018), ring(.262, .225, .01, .618, .018)], 'Bark')      # rope belt
    m.rings([ring(.155, .165, -.13, .92, .02), ring(.182, .200, -.150, 1.00, .02), ring(.180, .205, -.155, 1.10, .015), ring(.145, .175, -.130, 1.20, .01), ring(.085, .120, -.075, 1.30, .01), ring(.035, .060, .005, 1.375, .01), ring(.004, .010, .050, 1.40, .0)], L)
    m.prism([(.108*cos(2*pi*i/9), 1.055+.125*sin(2*pi*i/9)) for i in range(9)], -.365-bow*.7, -.28-bow*.7, 'Y', 'Rubber')
    for sx in (-1, 1):
        if reach_: m.tube([(sx*.24, -.05, .84), (sx*.40, -.13, 1.02), (sx*.415, -.24, 1.20), (sx*.42, -.30, 1.32)], [.075, .080, .088, .108], 8, L); m.tube([(sx*.42, -.299, 1.318), (sx*.42, -.3045, 1.329)], [.090, .090], 8, 'Rubber'); m.tube([(sx*.42, -.28, 1.28), (sx*.42, -.33, 1.44)], [.030, .022], 5, 'SkinDead'); [m.tube([(sx*.42+k*.022, -.33, 1.42), (sx*.42+k*.040, -.35-.01*abs(k), 1.54-.012*k*k)], [.012, .006], 4, 'SkinDead') for k in (-1.5, -.5, .5, 1.5)]
        else: m.tube([(sx*.25, -.05, .80), (sx*.29, -.26, .58), (sx*.07, -.41, .70)], [.085, .085, .065], 7, L); m.box(*sorted((sx*.008, sx*.045)), -.47, -.40, .66, .84, 'SkinDead')
        m.rings([[(sx*.13+w*cos(a), .70+c+.012*sin(a), .055+h*sin(a)) for a in [2*pi*i/8 for i in range(8)]] for w, h, c in ((.038, .045, -.16), (.042, .050, .06), (.046, .055, .13), (.030, .035, .155))], 'SkinDead')       # heels
    m.xf = o
def cage(m, x, y, z, top, R):                   # what is left of someone, hung up in iron. z: its floor, top: what the chain hangs from
    for h in (0, .52, 1.05): m.rings([[(x+r*cos(2*pi*i/12), y+r*sin(2*pi*i/12), z+h+q) for i in range(12)] for r, q in ((.365, 0), (.365, .035), (.335, .035), (.335, 0), (.365, 0))], 'Iron')
    m.lathe([(.35, z+.004), (.35, z+.028)], 12, 'Iron', (x, y))
    for i in range(12): t = 2*pi*i/12; m.tube([(x+.35*cos(t), y+.35*sin(t), z), (x+.35*cos(t), y+.35*sin(t), z+1.08), (x+.21*cos(t), y+.21*sin(t), z+1.32), (x, y, z+1.43)], [.013]*4, 3, 'Iron')
    m.lathe([(.05, z+1.40), (.06, z+1.44), (.02, z+1.50)], 7, 'Iron', (x, y)); chain(m, x, y, z+1.47, top); a = R.uniform(0, 6.28); c, s = cos(a), sin(a); P = lambda u, v, h: (x+u*c-v*s, y+u*s+v*c, z+h)
    m.tube([P(.10, .18, .10), P(.05, .20, .28), P(.02, .16, .46), P(.0, .10, .60)], [.030, .024, .022, .020], 6, 'Bone'); q = P(-.02, .04, .60); skull(m, *q, 1, a+R.uniform(-.4, .4), .5)      # sat down, and never got up
    for i in range(5): h = .30+.055*i; w = .125-.012*abs(i-2); m.tube([P(.03-w*cos(t), .185-.03*(i/4)-w*1.15*sin(t), h-.03*sin(t)) for t in (-.35, .3, .95, 1.57, 2.2, 2.85, 3.5)], [.010]*7, 4, 'Bone')
    for k in (-1, 1): m.tube([P(.07*k, .14, .08), P(.15*k, -.12, .34)], [.024, .020], 5, 'Bone'); m.tube([P(.15*k, -.12, .34), P(.13*k, -.24, .05)], [.020, .014], 5, 'Bone'); m.tube([P(.15*k, .12, .52), P(.21*k, -.02, .34), P(.30*k, -.16, .46)], [.016, .013, .010], 5, 'Bone')
def handbook(kind, R):                          # the Undertaker's Handbook, as in torn_book() but simpler: red boards, and the stubs of the pages somebody has torn out. Lies on z 0
    m = M(); B, S = 'BookRed', 'PageText'
    def stubs(x0, n, k, tilt, base):            # ragged strips standing in the fold
        for q in range(n):
            lean = tilt+q*.27; P = []; sd = R.uniform(0, 99)
            for i in range(k+1): y = -.118+.236*i/k; w = max(.010, base+.030*noise.noise(V((y*24, sd, 0)))+.012*noise.noise(V((y*70, sd, 5)))); P += [V((x0+q*.0022, y, .006)), V((x0+q*.0022+w*sin(lean), y, .006+w*cos(lean)))]
            F = [[2*i, 2*i+2, 2*i+3, 2*i+1] for i in range(k)]; j = len(P); m.add(P+[p+V((.0009, 0, .0003)) for p in P], F+[[a+j for a in f[::-1]] for f in F]+[[2*i+1, 2*i+3, 2*i+3+j, 2*i+1+j] for i in range(k)]+[[2*i, 2*i+j, 2*i+2+j, 2*i+2] for i in range(k)]+[[0, 1, 1+j, j], [2*k, 2*k+j, 2*k+1+j, 2*k+1]], S)
    if kind == 'open':                          # face up, as he finds his own: one leaf at the most on the left, nothing but stubs on the right
        m.box(-.187, -.010, -.131, .131, 0, .006, B); m.box(.010, .187, -.131, .131, 0, .006, B); m.box(-.012, .012, -.131, .131, .0005, .0045, B); m.box(.012, .176, -.121, .121, .004, .0075, 'Leather')
        if R.random() < .6: Z = ((-.004, .012), (-.05, .029), (-.12, .025), (-.176, .013)); m.rings([[(x, y, .005) for x, _ in Z]+[(x, y, z) for x, z in Z[::-1]] for y in (-.122, .122)], 'PageEdge'); m.rings([[(x, y, z-.004) for x, z in Z]+[(x, y, z+.0012) for x, z in Z[::-1]] for y in (-.118, .118)], S)
        else: m.box(-.176, -.012, -.121, .121, .004, .0075, 'Leather')
        stubs(-.004, 4, 7, .06, .036)
    elif kind == 'shut':                        # almost empty, so the boards sink together
        t = R.uniform(.012, .022); m.box(-.090, .090, -.131, .131, 0, .006, B); m.rings([[(-.090+(.186*a), y, .006+t+h+.010*a*(-1)) for a, h in ((0, 0), (1, 0), (1, .006), (0, .006))] for y in (-.131, .131)], B)
        m.rings([[(x, y, z) for x, z in ((-.088, .0), (-.098, .008), (-.098, t+.003), (-.088, t+.011))] for y in (-.131, .131)], B); m.box(-.088, R.uniform(.02, .07), -.119, .119, .006, .006+t*.45, 'PageEdge', True)
        for y in (-.09, -.03, .03, .09): m.box(-.1005, -.094, y-.004, y+.004, .003, t+.008, 'Leather')
        P = [(-.02, -.118)]+[(.075+.022*noise.noise(V((y*31, t*900, 0))), y) for y in [-.118+.236*i/9 for i in range(10)]]+[(-.02, .118)]; m.prism(P, .0065+t*.45, .0085+t*.45, 'Z', S)
    else:                                       # thrown down on its face, back broken
        for k in (-1, 1): m.rings([[(k*(.004+.176*u), y, .070-.062*u+h) for u, h in ((0, 0), (1, 0), (1, .006), (0, .006))] for y in (-.131, .131)], B); m.rings([[(k*(.006+.165*u), y, .062-.060*u+h) for u, h in ((0, 0), (1, 0), (1, .004), (0, .004))] for y in (-.119, .119)], 'PageEdge')
        m.rings([[(x, y, z) for x, z in ((-.012, .068), (.012, .068), (.007, .080), (-.007, .080))] for y in (-.131, .131)], B); [m.box(-.0125, .0125, y-.004, y+.004, .068, .0825, 'Leather') for y in (-.09, -.03, .03, .09)]
    return m
def fall(shapes, spots, ground):                # lets things drop until they lie still. -> where each one ended up
    sc = bpy.context.scene; bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.substeps_per_frame = 12; w.solver_iterations = 20; w.point_cache.frame_start = 1; w.point_cache.frame_end = 150; sc.frame_set(1)
    def body(o, kind, shape): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(type=kind); b = o.rigid_body; b.collision_shape = shape; b.friction = .85; b.restitution = 0; b.use_margin = True; b.collision_margin = .001; b.angular_damping = .3; return o
    G_ = [body(o, 'PASSIVE', 'MESH') for o in ground]; B = []
    for h, xf in zip(shapes, spots): o = obj(h); o.matrix_world = xf; bpy.context.view_layer.update(); B.append(body(o, 'ACTIVE', 'CONVEX_HULL'))
    for f in range(1, 151): sc.frame_set(f)
    e = bpy.context.evaluated_depsgraph_get(); out = [o.evaluated_get(e).matrix_world.copy() for o in B]; bpy.ops.rigidbody.world_remove(); sc.frame_set(1)
    for o in B+G_: bpy.data.objects.remove(o)
    return out
# where the hall meets the room (Y0) its stone stands 2 mm proud of the room's floor, walls and ceiling, or the two flicker
def shrine():                                   # behind the false wall: seven steps down into a hall that is taller, deeper and older than the church over it
    R = random.Random(1666); m = M(); F = [M() for _ in range(5)]; BR, ST = 'ChurchBrick', 'Stone'; FL, CE, X = -6.0, ROOM_C+.3, 5.5; Y0, Y1 = WALL_B, 35.7; rise = (ROOM_D-FL)/7; HR = .36; T0 = Y0+.40; T1 = T0+6*HR; cx = 3.9; cols = (26.45, 28.65, 30.85)
    def lit(x, y, z, n, spread, tall=1):        # candles; their flames go to one of five objects, by how near the statue they are
        f = F[sum(y > q for q in (25.45, 27.55, 29.2, 30.75))]
        for _ in range(n): u, v, h, r = x+R.uniform(-spread, spread), y+R.uniform(-spread, spread), R.uniform(.06, .24)*tall, R.uniform(.022, .038); m.lathe([(r*1.7, z-.004), (r*1.25, z+.015), (r, z+.03), (r*.9, z+h), (.003, z+h-.01)], 5, 'Porcelain', (u, v)); f.lathe([(.002, z+h-.004), (.013, z+h+.025), (.009, z+h+.05), (.001, z+h+.085)], 5, 'LampGlass', (u, v))
    # ---- walls, floor, ceiling
    for s in (-1, 1): m.box(*sorted((s*X, s*(X+.4))), Y0-.4, Y1+.4, FL-.2, CE+.3, BR); m.box(*sorted((s*(ROOM_X+.38), s*(X+.05))), Y0-.4, Y0, FL-.2, CE+.3, BR); m.box(*sorted((s*(ROOM_X-.002), s*(ROOM_X+.42))), Y0-.005, Y0+.22, ROOM_D-.1, CE+.02, ST)
    m.box(-X-.2, X+.2, Y1, Y1+.4, FL-.2, CE+.3, BR); m.box(-X-.2, X+.2, T1-.1, Y1+.2, FL-.3, FL, 'FloorSlabs'); m.box(-X-.2, X+.2, Y0, Y1+.2, CE, CE+.35, ST); m.box(-ROOM_X-.42, ROOM_X+.42, Y0-.005, Y0+.22, ROOM_C-.002, CE+.02, ST)
    # ---- the steps, and a runner down them to the altar
    for i in range(7): z = ROOM_D-i*rise; a = Y0-.005 if i == 0 else T0+(i-1)*HR; b = T0+i*HR; m.box(-ROOM_X, ROOM_X, a, b-.03, FL-.2, z-.07, BR); m.box(-ROOM_X-.01, ROOM_X+.01, a, b, z-.075, z+.002*(i == 0), ST)
    for s in (-1, 1):                           # the blocks at their sides
        for a, b, z in ((Y0-.005, T0+1.4*HR, ROOM_D+.10), (T0+1.4*HR, T0+4.2*HR, ROOM_D-.55), (T0+4.2*HR, T1+.35, FL+.55)): m.box(*sorted((s*ROOM_X, s*(X+.05))), a, b, FL-.2, z-.1, BR); m.box(*sorted((s*(ROOM_X-.05), s*(X+.05))), a, b+.04, z-.1, z, ST)
    rw = .78; m.box(-rw, rw, Y0+.32, T0+.012, ROOM_D-.01, ROOM_D+.012, 'BookRed')
    for i in range(1, 7): z = ROOM_D-i*rise; y = T0+(i-1)*HR; m.box(-rw, rw, y-.002, y+HR+.012, z-.01, z+.012, 'BookRed'); m.box(-rw, rw, y-.002, y+.012, z, z+rise+.012, 'BookRed')
    m.box(-rw, rw, T1-.002, T1+.012, FL, FL+rise+.012, 'BookRed'); m.prism([(-rw, T1), (rw, T1)]+[(rw-2*rw*i/12, 29.05+.05*(i % 2)+R.uniform(-.03, .03)) for i in range(13)], FL-.01, FL+.012, 'Z', 'BookRed')
    for s in (-1, 1): m.box(*sorted((s*(rw-.09), s*(rw-.06))), T1, 29.0, FL, FL+.0135, 'ToyYellow')
    # ---- pillars, ribs, the bosses where they cross
    zc, hr = -2.95, 1.93                        # where the arches spring from, and how far they rise
    def rib(P, w, h, mat=ST):                   # a moulded rib along P, standing on edge
        for w_, h_, d in ((w, h, 0), (w*.52, h*.45, h*.75)):
            rs = []
            for j, p in enumerate(P): t = (P[min(j+1, len(P)-1)]-P[max(j-1, 0)]).normalized(); u = t.cross(V((0, 0, 1))).normalized(); v = u.cross(t); v = -v if v.z > 0 else v; rs.append([p+u*a*w_/2+v*b for a, b in ((-1, d), (1, d), (1, d+h_), (-1, d+h_))])
            m.rings(rs, mat)
    for y in cols:
        for s in (-1, 1):
            o = m.xf; m.xf = Matrix.Translation((s*cx, y, 0)); m.lathe([(.60, FL-.02), (.60, FL+.16)], 8, ST, rot=pi/8); m.lathe([(.54, FL+.15), (.54, FL+.24), (.46, FL+.34), (.42, FL+.36), (.45, FL+.42), (.40, FL+.50), (.30, FL+.56)], 12, ST); m.lathe([(.265, FL+.5), (.265, zc-.40)], 10, ST)
            for q in range(4): a = pi/4+pi/2*q; m.tube([(.255*cos(a), .255*sin(a), FL+.45), (.255*cos(a), .255*sin(a), zc-.38)], [.085]*2, 7, ST)
            m.lathe([(.28, zc-1.62), (.375, zc-1.58), (.375, zc-1.50), (.28, zc-1.46)], 12, ST); m.lathe([(.30, zc-.46), (.38, zc-.42), (.38, zc-.36), (.33, zc-.32), (.36, zc-.18), (.50, zc-.04), (.52, zc+.02)], 12, ST); m.lathe([(.60, zc+.0), (.60, zc+.12)], 8, ST, rot=pi/8); m.xf = o
            for q in range(6): a = 2*pi*q/6; skull_far(m, s*cx+.375*cos(a), y+.375*sin(a), zc-.34, .82, a+pi/2)
        k = 16; rib([V((cx*cos(pi*i/k), y, zc+.10+hr*sin(pi*i/k))) for i in range(k+1)], .36, .17)
        for s in (-1, 1): rib([V((s*(cx+(X-cx+.1)*sin(pi/2*i/7)), y, zc+.10+(hr*.62)*(1-cos(pi/2*i/7))**.7)) for i in range(8)][::s], .26, .14); m.box(*sorted((s*(X+.02), s*(X-.26))), y-.24, y+.24, FL-.02, CE+.02, ST); m.box(*sorted((s*X, s*(X-.36))), y-.31, y+.31, FL-.02, FL+.32, ST); m.box(*sorted((s*X, s*(X-.34))), y-.30, y+.30, zc-.10, zc+.06, ST)
    for a, b in zip(cols, cols[1:]):
        c = V((0, (a+b)/2, CE+.03)); m.lathe([(.001, CE-.30), (.07, CE-.27), (.10, CE-.20), (.21, CE-.15), (.24, CE-.06), (.24, CE+.02)], 10, ST, (0, c.y))
        for s in (-1, 1):
            for y in (a, b): p = V((s*cx, y, zc+.10)); rib([V((p.x+(c.x-p.x)*(1-cos(pi/2*i/9)), p.y+(c.y-p.y)*(1-cos(pi/2*i/9)), p.z+(c.z-p.z)*sin(pi/2*i/9))) for i in range(10)], .20, .12)
            rib([V((s*cx, a+(b-a)*(.5-.5*cos(pi*i/10)), zc+.10+1.25*sin(pi*i/10))) for i in range(11)], .24, .15)
    # ---- walls of skulls between the pillars
    for s in (-1, 1):
        for a, b in ((T1+.42, cols[0]-.30), (cols[0]+.30, cols[1]-.30), (cols[1]+.30, cols[2]-.30), (cols[2]+.30, 33.35)):
            m.box(*sorted((s*X, s*(X-.40))), a-.02, b+.02, FL-.02, FL+.42, ST)
            for q, z in enumerate((FL+.42, FL+.92, FL+1.42, FL+1.92, FL+2.42, FL+2.92)):
                if q: m.box(*sorted((s*X, s*(X-.33))), a, b, z-.06, z, ST)
                y = a+.13
                while y < b-.10:
                    k = R.random()
                    if k > .13: (skull if q == 2 and y < 30.5 and k > .55 else skull_far)(m, s*(X-.17), y, z, R.uniform(.92, 1.14), s*-pi/2+R.uniform(-.35, .35), R.uniform(-.12, .10))
                    elif k > .035: lit(s*(X-.17), y, z, 2, .05)
                    y += R.uniform(.245, .305)
            if b > 33: m.box(*sorted((s*(X+.02), s*(X-.40))), b, b+.34, FL-.02, CE+.02, ST)
            for q in range(int((b-a)/.42)): y = a+.21+q*.42; m.prism([(y-.17, FL+3.06), (y+.17, FL+3.06), (y+.17, FL+3.42), (y, FL+3.62), (y-.17, FL+3.42)], *sorted((s*(X+.01), s*(X-.035))), 'X', 'Rubber'); skull_far(m, s*(X-.10), y, FL+3.06, 1.25, s*-pi/2); m.box(*sorted((s*X, s*(X-.20))), y-.21, y+.21, FL+3.0, FL+3.06, ST)     # a row of niches over them
    # ---- the congregation, in rows on both sides of the aisle, all looking the same way
    for j, y in enumerate((25.95, 27.10, 28.25)):
        for s in (-1, 1):
            for i, x in enumerate((1.45, 2.45)): worshipper(m, s*x+R.uniform(-.06, .06), y+R.uniform(-.07, .07)+.10*i, FL, pi+R.uniform(-.10, .10)+s*.06*i, R.uniform(.98, 1.08), R, (j, i, s) in ((2, 0, 1), (1, 1, -1), (0, 0, -1)))
            lit(s*.98, y+.48, FL, 2, .06); lit(s*.99, y-.12, FL, 1, .04); lit(s*3.15, y+.30, FL, 3, .10)
    for s in (-1, 1):                           # by the steps: more light, and more of the dead
        lit(s*5.0, Y0+.55, ROOM_D+.10, 4, .20); lit(s*4.95, T0+.95, ROOM_D-.55, 5, .20); lit(s*4.95, T1-.05, FL+.55, 5, .20)
        for i in range(13): x, y = s*(5.32-abs(R.gauss(0, .26))), T0+.62+R.uniform(0, .9); skull(m, max(-5.36, min(5.36, x)), y, ROOM_D-.55+(0 if i < 9 else .15), R.uniform(.9, 1.1), R.uniform(-1.5, 1.5), R.uniform(-.2, .3))
        for y in (25.70, 29.45):                # tall iron candle trees at both ends of the rows
            x = s*(2.55 if y > 29 else 3.02); m.lathe([(.22, FL-.01), (.18, FL+.05), (.03, FL+.10), (.024, FL+.60), (.04, FL+.64), (.024, FL+.68), (.024, FL+1.55)], 8, 'Iron', (x, y))
            for q in range(5): a = 2*pi*q/5+.3; h = FL+1.48; m.tube([(x, y, FL+1.05), (x+.15*cos(a), y+.15*sin(a), FL+1.12), (x+.25*cos(a), y+.25*sin(a), h-.06), (x+.25*cos(a), y+.25*sin(a), h)], [.012]*4, 5, 'Iron'); m.lathe([(.015, h-.02), (.05, h), (.055, h+.02)], 7, 'Iron', (x+.25*cos(a), y+.25*sin(a))); lit(x+.25*cos(a), y+.25*sin(a), h+.018, 1, 0, .8)
            m.lathe([(.05, FL+1.54), (.055, FL+1.56)], 7, 'Iron', (x, y)); lit(x, y, FL+1.558, 1, 0, 1.1)
    # ---- the altar
    ay = 29.62; m.box(-1.45, 1.45, ay-.55, ay+.50, FL-.01, FL+.13, ST); m.box(-1.0, 1.0, ay-.30, ay+.30, FL+.12, FL+.74, BR); m.box(-1.22, 1.22, ay-.42, ay+.42, FL+.74, FL+.87, ST); az = FL+.87
    for x in (-1.0, -.36, .36, 1.0): m.box(x-.07, x+.07, ay-.35, ay-.28, FL+.12, FL+.75, ST)
    for x in (-.68, 0, .68): skull(m, x, ay-.32, FL+.30, 1.35, 0)
    m.box(-.46, .46, ay-.44, ay+.43, az, az+.012, 'Cloth'); m.prism([(-.46, az+.012), (.46, az+.012), (.46, az-.42)]+[(.46-.92*i/8, az-.40-.05*(i % 2)) for i in range(1, 8)]+[(-.46, az-.44)], ay-.445, ay-.428, 'Y', 'Cloth')
    m.lathe([(.075, az+.01), (.03, az+.05), (.15, az+.12), (.18, az+.20), (.165, az+.20), (.03, az+.13)], 12, 'Iron', (-.08, ay+.17)); m.box(.17, .205, ay-.10, ay+.26, az+.010, az+.026, 'Chrome'); m.box(.125, .25, ay-.13, ay-.10, az+.010, az+.03, 'Iron'); m.box(.17, .205, ay-.24, ay-.13, az+.010, az+.032, 'Leather')
    for s in (-1, 1): skull(m, s*1.08, ay-.22, az, 1.15, -s*.35); lit(s*1.02, ay+.17, az, 5, .13)
    # ---- the stepped stand of the statue
    for q, z in enumerate((-5.8, -5.6, -5.4)): g_ = .26*(2-q); m.box(-2.55-g_, 2.55+g_, 30.97-g_, 33.75+g_, FL-.02 if q == 0 else z-.21, z-.05, BR); m.box(-2.58-g_, 2.58+g_, 30.94-g_, 33.78+g_, z-.06, z, ST)
    for s in (-1, 1): lit(s*2.28, 31.35, -5.4, 7, .20, 1.2); lit(s*2.86, 30.80, -5.8, 4, .09); lit(s*2.25, 32.95, -5.4, 5, .22, 1.3)
    for s in (-1, 1):
        for i in range(12): x, y = s*(1.75+R.uniform(0, .75)), 32.25+R.uniform(-.25, .45); (skull if i > 8 else skull_far)(m, x, y, -5.4+(0 if i < 8 else .15), R.uniform(.95, 1.15), -s*.3+R.uniform(-.7, .7), R.uniform(-.2, .3))
    # ---- cages, chains, long banners behind the wings
    for x, y, z in ((4.62, 27.55, -3.75), (-4.62, 29.75, -3.45), (-4.60, 25.35, -3.2)): cage(m, x, y, z, CE, R)
    for x, y, h in ((-3.0, 25.6, 1.0), (3.1, 25.9, .8), (-2.2, 27.5, .7), (2.3, 28.0, .9), (-4.9, 31.6, 1.9), (4.8, 31.5, 1.5), (4.6, 25.3, 1.3), (-2.7, 30.3, .8), (2.8, 30.2, 1.0)): chain(m, x, y, CE-h, CE); m.tube([(x, y, CE-h+.02), (x, y, CE-h-.10), (x+.08, y, CE-h-.18), (x+.15, y, CE-h-.10), (x+.13, y, CE-h-.03)], [.015, .015, .014, .011, .003], 5, 'Iron')
    for s in (-1, 1):
        for x in (1.75, 3.05, 4.35): room_skin(m, lambda u, v: (s*x+(u-.5)*.86, Y1-.07-.05*sin(u*13+x*3)*v**.6, CE-.55-(4.0+.22*abs(sin(u*9+x)))*v), 12, 5, .012, 'BookRed'); m.tube([(s*x-.50, Y1-.09, CE-.53), (s*x+.50, Y1-.09, CE-.53)], [.022]*2, 6, 'Iron')
    # ---- the idol
    stone, eyes, palm = idol(); at_ = Matrix.Translation((0, 32.2, -5.4)); a = room_cloth(obj(room_mesh(stone, 'Shrine_Statue'), loc=(0, 32.2, -5.4)), 'StatueStone', soft_=False)
    # ---- and what everybody before him brought here: their Handbooks. Dropped, not placed
    m.xf = Matrix(); near = M(); near.box(-6, 6, 28, 35, FL-.3, FL, ST)
    for q, z in enumerate((-5.8, -5.6, -5.4)): g_ = .26*(2-q); near.box(-2.58-g_, 2.58+g_, 30.94-g_, 33.78+g_, FL-.02, z, ST)
    near.box(-1.22, 1.22, ay-.42, ay+.42, FL, az, ST); near.box(-1.45, 1.45, ay-.55, ay+.50, FL, FL+.13, ST); st2 = obj(a.data.copy(), loc=(0, 32.2, -5.4)); books = []; spots = []
    def put_(b, xf): o = len(H.v); H.v += [xf@v for v in b.v]; H.f += [[o+i for i in f] for f in b.f]; H.m += b.m; H.sw += b.sw
    H = M()
    for x, y, n in ((-.24, 31.42, 13), (.02, 31.30, 8), (.25, 31.44, 11), (-.12, 31.08, 4), (.22, 31.08, 3), (-1.02, 31.36, 12), (-1.27, 31.28, 7), (-1.06, 31.09, 4), (1.03, 31.38, 11), (1.26, 31.26, 8), (1.04, 31.08, 4)):      # the oldest: stacked, once
        z = -5.402; a_ = R.uniform(-.5, .5)
        for i in range(n): t = R.uniform(.022, .032); b = M(); b.box(-.093, .093, -.131, .131, 0, .0055, 'BookRed'); b.box(-.093, .093, -.131, .131, t-.0055, t, 'BookRed'); b.box(-.0935, .080, -.121, .121, .005, t-.005, 'PageEdge', True); put_(b, Matrix.Translation((x+R.uniform(-.018, .018), y+R.uniform(-.018, .018), z))@Matrix.Rotation(a_+R.uniform(-.22, .22)+pi*(R.random() < .5), 4, 'Z')); z += t+.0004
    for x, y, z, tl, a_ in ((-.02, 31.045, -5.265, .95, .10), (-1.10, 31.02, -5.262, .98, -.16), (1.12, 31.015, -5.270, .92, .20), (-.62, 30.80, -5.488, .88, .12), (.64, 30.80, -5.488, .90, -.14), (-1.62, 31.13, -5.268, 1.0, .35), (1.66, 31.12, -5.268, .95, -.32)): put_(handbook('open', R), Matrix.Translation((x, y, z))@Matrix.Rotation(a_, 4, 'Z')@Matrix.Rotation(tl, 4, 'X'))       # these lean against the rest, open towards whoever comes in
    heaps = ((-1.12, 31.12, .36), (1.15, 31.12, .36), (.0, 31.16, .26), (-1.45, 30.85, .30), (1.50, 30.85, .30), (0, 30.75, .30))
    for i in range(44):
        hx, hy, sp = heaps[(0, 1, 2, 0, 1, 3, 4, 2, 0, 1, 5)[i % 11]]; kind = ('open', 'shut', 'open', 'down', 'shut')[(i+i//10) % 5]; up_ = .35 if kind == 'open' else .7
        books.append(handbook(kind, R)); spots.append(Matrix.Translation((hx+R.gauss(0, sp*.45), hy+R.gauss(0, sp*.32), -4.92+.022*i))@Matrix.Rotation(R.uniform(-.9, .9)+(0 if kind == 'open' else R.uniform(0, 6.28)), 4, 'Z')@Matrix.Rotation(R.uniform(-up_, up_)*.6, 4, 'X')@Matrix.Rotation(R.uniform(-up_, up_)*.6, 4, 'Y'))
    lie = fall([b.mesh('b') for b in books], spots, [obj(near.mesh('near')), st2, obj(H.mesh('old'))])
    for b, xf in zip(books, lie): put_(b, xf)
    for kind, x, y, z, a_ in (('shut', -.70, ay-.16, 0, .2), ('shut', -.69, ay-.17, .030, -.25), ('shut', -.71, ay-.15, .060, .5), ('open', -.70, ay-.17, .092, .12), ('open', .66, ay-.16, 0, -.18), ('down', .74, ay+.13, 0, .7), ('open', -.24, ay-.18, .012, .08)): put_(handbook(kind, R), Matrix.Translation((x, y, az+z))@Matrix.Rotation(a_, 4, 'Z'))
    for kind, x, y, z, a_ in (('shut', .02, .01, .0, 1.3), ('shut', -.01, -.02, .030, 1.75), ('open', .015, .0, .062, 1.45)): put_(handbook(kind, R), at_@palm@Matrix.Translation((x, y, z))@Matrix.Rotation(a_+pi, 4, 'Z'))
    e = obj(eyes.mesh('Shrine_Statue_Eyes'), loc=(0, 32.2, -5.4)); o = [room_cloth(obj(m.mesh('Shrine')), 'Leather', soft_=False), a, e, obj(H.mesh('Shrine_Handbooks'))]+[obj(f.mesh(f'Shrine_Flames_{i+1}')) for i, f in enumerate(F)]
    print('INFO8', {q.name: sum(len(p.vertices)-2 for p in q.data.polygons) for q in o}, 'books', len(books)+17, '+ 85 stacked', 'lowest hold', min(x.translation.z for x in lie)); export('Shrine', o)

# ---------------------------------------------------------------- the bars in the grave's basement. Same space as Cult_Basement; he comes from +X and breaks out towards -X
def cell_bars():
    R = random.Random(88); D, C, X, A, B = -4.2, -2.05, 10.6, 16.9, 18.3; I = 'Iron'; n = 9; ys = [A+.07+(B-A-.14)*(i+.5)/n for i in range(n)]; levels = (.42, 1.14, 1.80)
    def strip(m, P, w, t, side):                # flat iron along P; side: which way its broad face looks
        rs = []
        for j, p in enumerate(P): d = (V(P[min(j+1, len(P)-1)])-V(P[max(j-1, 0)])).normalized(); u = d.cross(V(side)).normalized(); v = u.cross(d); rs.append([V(p)+u*a*w/2+v*b*t/2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        m.rings(rs, I)
    def bolt(m, x, y, z, ax): o = m.xf; m.xf = o@Matrix.Translation((x, y, z))@(Matrix.Rotation(-pi/2, 4, 'Y') if ax == 'X' else Matrix.Rotation(pi/2 if ax == '-Y' else -pi/2, 4, 'X')); m.lathe([(.021, -.004), (.021, .003), (.016, .004), (.016, .013), (.009, .017)], 6, I); m.xf = o
    def frame(m, bent):                         # an iron frame let into the opening, held to the wall by straps
        k = lambda t: bent*sin(pi*t); up = lambda y, s: [(X-k(i/10)*(.15 if s < 0 else .24), y+s*k(i/10)*.012*bent, D-.03+(C-D+.05)*i/10) for i in range(11)]
        for y, s in ((A+.035, -1), (B-.035, 1)): strip(m, up(y, s), .07, .10, (1, 0, 0))
        strip(m, [(X-k(i/12)*.21, A+(B-A)*i/12, C-.045-k(i/12)*.05) for i in range(13)], .09, .10, (1, 0, 0)); strip(m, [(X-k(i/12)*.05, A+(B-A)*i/12, D+.02) for i in range(13)], .07, .10, (1, 0, 0))
        for s, y in ((-1, A), (1, B)):
            for q, z in enumerate((.30, .95, 1.55, 2.00)):
                z += D; out = bent*(.05 if (q, s) in ((1, 1), (2, -1), (2, 1)) else 0)      # some have been dragged off the wall
                m.box(10.40, X-.04, *sorted((y+s*.004, y-s*.012)), z-.030, z+.030, I); o = m.xf; m.xf = Matrix.Translation((10.40-out, y, z))@Matrix.Rotation(-s*out*3.2, 4, 'Z'); m.box(-.014, .004, *sorted((-s*.012, s*.21)), -.030, .030, I); [bolt(m, -.013, s*v, 0, 'X') for v in (.075, .165) if not (out and v > .1)]; m.xf = o
    def lock(m):                                # a lock box between two bars, a hasp, a ring
        y, z = (ys[6]+ys[7])/2, D+1.165; m.box(X-.062, X-.018, y-.095, y+.095, z-.125, z+.125, I); m.box(X-.070, X-.060, y-.075, y+.075, z-.105, z+.105, I); [bolt(m, X-.069, y+a, z+b, 'X') for a in (-.058, .058) for b in (-.088, .088)]
        o = m.xf; m.xf = Matrix.Translation((X-.070, y, z+.012))@Matrix.Rotation(-pi/2, 4, 'Y'); m.lathe([(.017, 0), (.017, .003)], 10, 'Rubber'); m.xf = o; m.prism([(y-.006, z+.004), (y+.006, z+.004), (y+.012, z-.034), (y-.012, z-.034)], X-.0732, X-.069, 'X', 'Rubber')
        m.tube([(X-.066, y-.03, z-.055), (X-.092, y-.03, z-.062), (X-.096, y-.022, z-.098), (X-.096, y+.022, z-.098), (X-.092, y+.03, z-.062), (X-.066, y+.03, z-.055)], [.007]*6, 5, I); strip(m, [(X-.040, y+.09, z+.05), (X-.040, B-.05, z+.05)], .045, .012, (1, 0, 0))
    def rod(m, P, r=.0205, torn=(0, 0)):        # a bar. torn: which ends are broken off
        rad = [r*R.uniform(.96, 1.05) for _ in P]; P = [V(p) for p in P]
        for e, (a, b) in enumerate(((0, 1), (-1, -2))):
            if torn[e]: d = (P[a]-P[b]).normalized(); w = V((R.uniform(-.006, .006), R.uniform(-.008, .008), 0)); q = [P[a]+d*.018+w, P[a]+d*.050+w*2.4]; P = q[::-1]+P if e == 0 else P+q; rad = [.003, r*.72]+rad if e == 0 else rad+[r*.72, .003]
        m.tube(P, rad, 7, I)
    wob = [[R.uniform(-.006, .006) for _ in range(5)] for _ in ys]; at = lambda i, t: V((X, ys[i]+wob[i][min(4, int(t*4.99))], D+(C-D)*t))
    def collars(m, i): [m.box(X-.030, X+.030, ys[i]-.030, ys[i]+.030, D+z-.034, D+z+.034, I) for z in levels]
    w = M(); frame(w, 0); lock(w)
    for i in range(n): rod(w, [at(i, t) for t in (0, .25, .5, .75, 1)]); collars(w, i)
    for z in levels: w.box(X-.021, X+.021, A+.02, B-.02, D+z-.022, D+z+.022, I)
    O = [obj(w.mesh('Bars_Whole'))]; f = M(); frame(f, 1); gone = []
    for i in range(n):                          # stumps, torn off at different heights and bent the way he came
        e = 1-abs(i-(n-1)/2)/(n/2); lo, hi = R.uniform(.05, .13)+(.10 if i in (1, 6) else 0), R.uniform(.05, .11)+(.12 if i in (3, 7) else 0); gone.append((lo, 1-hi)); b = .05+.07*e
        rod(f, [at(i, 0)+V((-.02*e, 0, 0)), at(i, lo*.5)+V((-.03*e-b*.35, 0, 0)), at(i, lo)+V((-.05*e-b, R.uniform(-.02, .02), 0))], torn=(0, 1)); rod(f, [at(i, 1)+V((-.10*e, 0, -.05)), at(i, 1-hi*.5)+V((-.12*e-b*.3, 0, -.02)), at(i, 1-hi)+V((-.12*e-b, R.uniform(-.02, .02), 0))], torn=(0, 1))
    for z in levels:                            # what is left of the cross bars
        for y, s in ((A+.03, 1), (B-.03, -1)): l = R.uniform(.06, .17); strip(f, [(X-.12, y, D+z), (X-.15, y+s*l*.5, D+z), (X-.22, y+s*l, D+z+R.uniform(-.02, .02)), (X-.25, y+s*(l+.03), D+z+.004)], .044, .022, (1, 0, 0))
    O.append(obj(f.mesh('Bars_Frame')))
    def loose_(m, k): me = m.mesh(f'Bars_Piece_{k}'); a, b = [V((q(v.co[j] for v in me.vertices) for j in range(3))) for q in (min, max)]; c = (a+b)/2; me.transform(Matrix.Translation(-c)); O.append(obj(me, me.name, c))
    span = {0: ((2, 1),), 1: ((0, 1), (1, 1)), 2: (), 3: ((0, 1), (2, 1)), 4: ((1, 1),), 5: ((2, 1),), 6: ((0, 1),), 7: ((2, 1),), 8: ()}      # which cross bars each bar takes with it: (level, how many bars wide)
    for i in range(n):
        m = M(); lo, hi = gone[i]; e = 1-abs(i-(n-1)/2)/(n/2); k_ = R.uniform(.25, .75); amp = .06+.13*e; bow = lambda t: V((-amp*math.exp(-((t-k_)/.33)**2)-.03, .03*sin(t*5+i), 0)); ts = [lo+.02+(hi-lo-.04)*j/8 for j in range(9)]
        rod(m, [at(i, t)+bow((t-lo)/(hi-lo)) for t in ts], torn=(1, 1))
        for q, z in enumerate(levels):
            t = z/(C-D); p = V((X, ys[i], D+z))+bow((t-lo)/(hi-lo)); m.box(p.x-.030, p.x+.030, p.y-.030, p.y+.030, p.z-.034, p.z+.034, I)
            for lv, wide in span[i]:
                if lv == q: g_ = (B-A-.14)/n*wide; strip(m, [p+V((-.012, -g_*.45, -.01)), p, p+V((-.01, g_*.5, .0)), p+V((-.05, g_*.93, .012*(-1)**i))], .044, .040, (1, 0, 0))
        loose_(m, i)
    m = M(); lock(m); strip(m, [(X-.02, ys[6]-.02, D+1.14), (X, (ys[6]+ys[7])/2, D+1.14), (X-.02, ys[7]+.03, D+1.14)], .044, .040, (1, 0, 0)); loose_(m, 9)
    export('Cell_Bars', O)

def study_map():                                # the caretaker's map: a sheet between two battens, hung from a nail, a rail under it, and one of the pins with a name tag.
    # Origin: the middle of the picture, and the point of the pin. The wall is .02 behind the picture. Nothing stands out more than .013, as the blood runs just before it
    for q in ('Map_Graveyard', 'Thread_Red'): MATS.setdefault(q, bpy.data.materials.new(q)); TILE.setdefault(q, .1)
    W, H = .75, .93; R = random.Random(41); m = M()
    for z, over_ in ((H, .035), (-H, .035)): m.prism([(.020, z-.022), (.020, z+.022), (-.004, z+.024), (-.012, z+.014), (-.012, z-.014), (-.004, z-.024)], -W-over_, W+over_, 'X', 'Wood')
    for x in (-W-.035, W+.035):                 # the turned ends of the battens
        for z in (H, -H): o = m.xf; m.xf = Matrix.Translation((x, .004, z))@Matrix.Rotation(pi/2 if x > 0 else -pi/2, 4, 'Y'); m.lathe([(.014, 0), (.017, .006), (.010, .012), (.016, .022), (.013, .032), (.004, .038)], 8, 'Wood'); m.xf = o
    m.tube([(-.52, .006, H+.02), (-.02, .010, H+.16), (.02, .010, H+.16), (.52, .006, H+.02)], [.0035]*4, 5, 'Bark'); m.box(-.006, .006, -.006, .020, H+.150, H+.164, 'Iron')
    z = -H-.085; m.prism([(.020, z-.030), (.020, z+.030), (-.006, z+.030), (-.012, z+.022), (-.012, z-.022), (-.006, z-.030)], -.40, .40, 'X', 'Wood')     # the rail the pins wait in
    for x in (-.37, .37): o = m.xf; m.xf = Matrix.Translation((x, -.012, z))@Matrix.Rotation(pi/2, 4, 'X'); m.lathe([(.007, -.002), (.007, .0005), (.003, .001)], 8, 'Iron'); m.xf = o
    parts = [obj(m.mesh('Map_Battens', .002))]
    n = 14; c = lambda i: -W+2*W*i/n; bow = lambda x: .0025*sin(x*5.1+.7)+.0015*sin(x*11.3)     # old paper never hangs quite flat
    me = bpy.data.meshes.new('Map_Picture'); me.from_pydata([(c(i), bow(c(i)), sz*(H-.005)) for i in range(n+1) for sz in (-1, 1)], [], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)]); me.materials.append(MATS['Map_Graveyard'])
    uv = me.uv_layers.new(name='UVMap').data
    for l in me.loops: v = me.vertices[l.vertex_index].co; uv[l.index].uv = ((v.x+W)/(2*W), (v.z+H)/(2*H))
    for p in me.polygons: p.use_smooth = True
    me.update(); parts.append(obj(me)); export('Study_Map', parts)

    m = M(); o = m.xf; m.xf = Matrix.Rotation(pi/2, 4, 'X')     # along -Y, away from the wall
    m.lathe([(.0002, 0), (.0008, .004), (.0009, .034)], 6, 'Chrome'); m.lathe([(.0015, .0285), (.0050, .0300), (.0066, .0345), (.0060, .0385), (.0035, .0415), (.0008, .0425)], 10, 'Thread_Red'); m.xf = o
    m.tube([(.0010, -.024, -.0005), (.0045, -.0245, -.010), (.0015, -.0250, -.020)], [.0007]*3, 4, 'Bark'); m.tube([(-.0010, -.024, -.0005), (-.0040, -.0240, -.010), (-.0010, -.0250, -.020)], [.0007]*3, 4, 'Bark')
    tag = [(-.021, -.052), (.021, -.052), (.021, -.024), (.012, -.016), (-.012, -.016), (-.021, -.024)]
    m.prism([(x+z*.10, z) for x, z in tag], -.0262, -.0250, 'Y', 'Paper'); m.prism([(-.0195, -.0475), (.0125, -.0475), (.0150, -.0275), (-.0165, -.0275)], -.0266, -.0261, 'Y', 'PageText')
    export('Map_Pin', [obj(m.mesh('Map_Pin'))])
