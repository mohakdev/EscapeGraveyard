# What only the credits show: the player slumped over the wheel after the crash, and his grave.
# Not run by itself: make_models.py loads it after ending_models.py. Build only these with ONLY=driver,new_grave

MATS['StoneNew'] = bpy.data.materials.new('StoneNew'); TILE['StoneNew'] = .8

def melt(tubes, mat, voxel, tris, smooth=5):    # tubes grown into one skin, then simplified to low-poly
    m = M()
    for P, r in tubes: m.tube(P, r, 10, mat)
    o = obj(m.mesh('raw')); bpy.context.view_layer.objects.active = o
    a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel
    a = o.modifiers.new('s', 'SMOOTH'); a.factor = .5; a.iterations = smooth
    a = o.modifiers.new('d', 'DECIMATE'); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a.ratio = min(1, tris/max(1, len(e.data.polygons)*2)); bpy.context.view_layer.update()
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; m = M(); m.add([v.co.copy() for v in e.vertices], [list(p.vertices) for p in e.polygons], mat); bpy.data.objects.remove(o); return m.mesh('skin')

def driver():                                   # seen from outside, never from close by, and never his face. Same space as the car, so it needs no moving
    R = random.Random(12); L = 'Leather'
    def ring(c, w, d, tilt, crease=0, seed=0, n=16):    # an oval across the spine; tilt: how far the spine leans forward there, in degrees
        a = radians(tilt); f = V((0, -cos(a), -sin(a))); return [V(c)+V((1, 0, 0))*(w*cos(2*pi*i/n))+f*(d*sin(2*pi*i/n)*(1 if sin(2*pi*i/n) > 0 else .92))+V((0, 0, crease*sin(i*2.4+seed*1.7))) for i in range(n)]
    m = M()                                     # the jacket: hips on the seat, chest on the wheel
    m.rings([ring((-.36, .235, .545), .165, .115, 8), ring((-.36, .225, .585), .178, .125, 10, .006, 1), ring((-.36, .195, .66), .172, .120, 24, .010, 2), ring((-.36, .145, .745), .178, .118, 36, .008, 3), ring((-.36, .075, .835), .190, .122, 46, .010, 4),
             ring((-.36, -.005, .915), .205, .122, 54, .008, 5), ring((-.358, -.085, .980), .215, .112, 62, .006, 6), ring((-.355, -.150, 1.022), .190, .092, 68, .005, 7), ring((-.352, -.200, 1.046), .125, .076, 72), ring((-.350, -.232, 1.056), .085, .066, 74)], L)
    for z0, k in ((1.050, 0), (1.062, .012)): m.rings([ring((-.350, -.225-k*.4, z0+k), .088-k, .070-k, 74), ring((-.349, -.262-k*.4, z0+.012+k), .080-k, .064-k, 76), ring((-.349, -.262-k*.4, z0+.013+k), .070-k, .054-k, 76)], L)      # collar, standing up a little
    # arms down to the elbows. Left: dropped between the seats. Right: over the sill of the broken window
    m.tube([(-.505, -.075, 1.000), (-.600, -.105, 1.020), (-.720, -.120, 1.040), (-.835, -.125, 1.050), (-.888, -.125, 1.030)], [.066, .070, .062, .056, .053], 12, L); m.tube([(-.215, -.070, .990), (-.145, -.080, .940), (-.120, -.110, .800), (-.125, -.170, .660)], [.066, .068, .060, .054], 12, L)
    for x, y, z, s in ((-.62, -.105, 1.055, .02), (-.70, -.115, 1.068, -.015), (-.17, -.075, .985, .015)): m.tube([(x-.012, y-.055, z-.012), (x, y, z+.012), (x+.012+s, y+.052, z-.014)], [.008, .013, .008], 6, L)       # creases
    m.tube([(-.352, -.215, 1.064), (-.35, -.295, 1.075)], [.052, .047], 12, 'Skin')
    # the back of a head: short dark hair. The face is down behind the wheel and can't be seen
    H = Matrix.Translation((-.345, -.392, 1.082))@Matrix.Rotation(radians(-16), 4, 'Z')@Matrix.Rotation(radians(64), 4, 'X'); h = M(); h.xf = H; n = 22; rows = []
    for z, w, d, y in ((-.088, .050, .058, .010), (-.060, .066, .078, .012), (-.025, .076, .094, .008), (.015, .080, .101, .004), (.055, .077, .098, .004), (.088, .064, .082, .006), (.110, .040, .052, .008), (.120, .014, .018, .010)): rows.append([(w*cos(2*pi*i/n)*(1+.035*sin(i*5.1+z*90)), y+d*sin(2*pi*i/n)*(1+.035*sin(i*4.3+z*70)), z+.004*sin(i*3.7)) for i in range(n)])
    h.rings(rows, 'Feather')
    for sx in (-1, 1): h.rings([[(sx*(.078+k), .004+r*.016*cos(2*pi*i/8), -.012+r*.028*sin(2*pi*i/8)) for i in range(8)] for k, r in ((-.006, 1), (.006, 1.05), (.011, .75), (.007, .5))], 'Skin')
    for i in range(210):                         # tufts, so that it isn't a helmet
        a, b = R.uniform(0, 2*pi), R.uniform(.05, 1); z = -.05+.165*b; k = max(0, 1-((z-.015)/.108)**2)**.5; p = V((.079*k*cos(a), .005+.100*k*sin(a), z)); o = V((p.x/.08, (p.y-.005)/.1, (z-.015)/.10)).normalized(); t = V((-o.y, o.x, 0)) if abs(o.z) < .95 else V((1, 0, 0)); d = (o*.45+V((0, .75, -.45))+t*R.uniform(-.5, .5)).normalized(); ln = R.uniform(.016, .034); h.tube([p, p+d*ln*.6+o*.004, p+d*ln], [.0052, .0040, .0006], 4, 'Feather')
    body = merge('Getaway_Driver', soft(cut(m.mesh('j', recalc=True), y=[-.10, 0, .10]), L, 'Skin'), h.mesh('h'))

    # forearm and hand, hanging from the sill. Pivot at the elbow
    E = V((-.888, -.125, 1.020)); w = V((-.014, -.010, -.262)); f = M()
    f.tube([(.004, 0, .030), (-.004, 0, .006), (-.010, -.002, -.060), (-.013, -.006, -.150), (-.014, -.009, -.225), (-.014, -.010, -.240)], [.046, .055, .052, .047, .043, .036], 12, L); f.tube([(-.014, -.0085, -.206), (-.014, -.009, -.216)], [.0465, .0465], 12, L); f.tube([(-.006, -.001, -.030), (-.010, -.002, -.040)], [.0565, .0550], 12, L)
    tubes = [([w+V((.002, .002, .050)), w+V((0, 0, .010)), w+V((0, -.002, -.020))], [.027, .0245, .023])]; nails = []
    for i, (y, ln, r, curl) in enumerate(((-.031, .072, .0092, 20), (-.011, .080, .0096, 26), (.010, .075, .0092, 33), (.029, .060, .0082, 41))):       # index finger first, in front
        k = w+V((-.002, y, -.088)); tubes.append(([w+V((0, y*.45, -.012)), w+V((-.004, y*.8, -.050)), k], [.0165, .0150, r*1.18])); p, a = k, radians(6); P = [k]
        for part in (.42, .32, .26): a += radians(curl); d = V((sin(a)*.95, y*.6, -cos(a))).normalized(); p = p+d*ln*part; P.append(p)
        tubes.append((P, [r*1.12, r*1.02, r*.95, r*.72])); nails.append((P[-1], (P[-1]-P[-2]).normalized(), r*.62))
    th = [w+V((.002, -.018, -.010)), w+V((.012, -.042, -.036)), w+V((.020, -.054, -.066)), w+V((.024, -.056, -.090))]; tubes.append((th, [.0175, .0135, .0115, .0080]))
    hand = melt(tubes, 'Skin', .0024, 1500); q = M()
    for p, d, r in nails: o = V((-1, 0, 0)); o = (o-d*o.dot(d)).normalized(); s = d.cross(o); q.rings([[p+o*r*u-d*r*.4+s*r*c*cos(2*pi*i/8)+d*r*1.2*c*sin(2*pi*i/8) for i in range(8)] for c, u in ((1, .7), (1, 1.05), (.6, 1.2))], 'Bone')
    arm = merge('Getaway_Driver_Forearm', soft(f.mesh('s'), L), soft(hand, 'Skin'), q.mesh('n')); export('Getaway_Driver', [obj(body), obj(arm, loc=E)])

def new_grave():                                # along Y, the stone at the +Y end facing -Y. Pivot on the ground in the middle of the grave
    R = random.Random(41); m = M()              # the stone: newly cut, plain, with a chiselled edge and nothing on it. The date is written in Unity
    w, h, d = .30, .92, .062; arc = [(w*cos(a)*(1 if abs(cos(a)) > .02 else 0), h-.10+.10*sin(a)) for a in [pi*i/12 for i in range(13)]]; prof = [(-w, -.30), (w, -.30)]+arc; k = .94; mid = lambda q: (q[0]*k, .33+(q[1]-.33)*(k+.012))
    m.rings([[(x, 1.30-d, z) for x, z in [mid(q) for q in prof]], [(x, 1.30-d+.016, z) for x, z in prof], [(x, 1.30+d-.012, z) for x, z in prof], [(x, 1.30+d, z) for x, z in [mid(q) for q in prof]]], 'StoneNew'); stone = cut(m.mesh('Grave_New_Stone', .004), z=[.12, .30, .48, .66, .80], x=[-.2, -.1, 0, .1, .2])
    bend(stone, lambda p: V((p.x+.0022*sin(p.z*61+p.y*40), p.y+.0030*sin(p.x*37+p.z*29)*(abs(p.y-1.30) > .05), p.z+.0024*sin(p.x*53+p.y*17)*(p.z > .75))))
    def rough(x, y):                            # height of the heap: a long back, slumped at the sides, all clods
        u, v = x/.50, (y-.02)/1.12; r = (abs(u)**2.6+abs(v)**3.4)**(1/3.0); base = .36*max(0, 1-r**2.1)**.75
        n = .030*sin(x*21+3*sin(y*9))*cos(y*17+2*sin(x*13))+.018*sin(x*47+y*31)*cos(y*53-x*19)+.010*sin(x*97+y*71)*sin(y*113-x*37); return base+n*min(1, base*7)-.02*(r > .97)
    nx, ny = 46, 92; vs = [(-.62+1.24*i/nx+R.uniform(-.006, .006), -1.24+2.44*j/ny+R.uniform(-.006, .006)) for j in range(ny+1) for i in range(nx+1)]; q = M(); at = lambda i, j: j*(nx+1)+i; keep = lambda x, y: ((abs(x/.50))**2.6+(abs((y-.02)/1.12))**3.4)**(1/3.0) < 1.05+.05*sin(x*31+y*23)
    q.add([(x, y, rough(x, y)) for x, y in vs], [t_ for j in range(ny) for i in range(nx) if keep(*vs[at(i, j)]) and keep(*vs[at(i+1, j+1)]) for t_ in ([at(i, j), at(i+1, j), at(i+1, j+1)], [at(i, j), at(i+1, j+1), at(i, j+1)])], 'Dirt')
    for i in range(230):                         # clods and stones, more of them round the foot of the heap
        a = R.uniform(0, 2*pi); r = R.uniform(.25, 1)**.6*(1.12 if i % 3 == 0 else .97); x, y = .50*r*cos(a), .02+1.12*r*sin(a); s = R.uniform(.007, .026)*(1.35 if i % 17 == 0 else 1); z = max(0, rough(x, y)); q.xf = Matrix.Translation((x, y, z+s*.25))@Euler((R.uniform(0, 3), R.uniform(0, 3), R.uniform(0, 3))).to_matrix().to_4x4(); q.lathe([(.001, -s*.8), (s*.8, -s*.45), (s, s*.1), (s*.6, s*.62), (.001, s*.78)], R.choice((5, 6, 7)), 'Stone' if i % 6 == 0 else 'Dirt', (0, 0), R.random())
    q.xf = Matrix(); heap = q.mesh('Grave_New_Heap', recalc=True)
    for f in heap.polygons:
        f.use_smooth = False
        if len(f.vertices) == 3 and max(f.vertices) < len(vs) and f.normal.z < 0: f.flip()         # the open sheet has no inside, so recalc may turn it over
    export('Grave_New', [obj(stone), obj(heap)])
