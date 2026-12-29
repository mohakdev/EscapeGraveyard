# The car the player escapes in, and the same car after the crash.
# Not run by itself: make_models.py loads it and shares its helpers (M, obj, export, text ...).
# Build only these with ONLY=getaway_car,getaway_wreck

for n in ('Dials', 'MirrorGlass', 'LensAmber', 'LensRed', 'LensClear', 'GlassBroken', 'StrangerFace'):      # pictures and glass set in Unity, not tiling surfaces
    MATS[n] = bpy.data.materials.new(n); TILE[n] = 1

from math import exp
from mathutils import Euler

# ---------------------------------------------------------------- helpers
def cut(me, y=(), x=(), z=()):                  # slices every face along these planes, so that it can be bent afterwards
    bm = bmesh.new(); bm.from_mesh(me)
    for n, vs in ((V((0, 1, 0)), y), (V((1, 0, 0)), x), (V((0, 0, 1)), z)):
        for v in vs: bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=n*v, plane_no=n, dist=1e-5)
    bm.to_mesh(me); bm.free(); return me
def bend(me, fn):                               # moves every vertex
    for v in me.vertices: v.co = fn(v.co.copy())
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update(); bm.to_mesh(me); bm.free(); me.update(); return me
def soft(me, *mats):                            # smooth shading for cloth, skin and padding; everything else stays faceted
    for p in me.polygons:
        if me.materials[p.material_index].name in mats: p.use_smooth = True
    return me
def sheet(name, vs, fs, uvs, mat):              # a surface with a picture of its own: one uv for every vertex
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(MATS[mat]); l = me.uv_layers.new(name='UVMap').data
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): l[li].uv = uvs[vi]
    me.update(); return me
def merge(name, *meshes):                       # several meshes into one, keeping their materials
    os_ = [bpy.data.objects.new(name, m) for m in meshes if len(m.vertices)]
    for o in os_: bpy.context.scene.collection.objects.link(o)
    o = join(os_) if len(os_) > 1 else os_[0]; me = o.data; me.name = name; bpy.data.objects.remove(o); return me
def disc(c, r, uv, ur, mat, n=28, u=V((-1, 0, 0)), w=V((0, 0, 1))):      # a round picture; u, w: its right and up in space, as the viewer sees it
    c = V(c); vs = [c]+[c+u*r*cos(2*pi*i/n)+w*r*sin(2*pi*i/n) for i in range(n)]; uvs = [uv]+[(uv[0]+ur*cos(2*pi*i/n), uv[1]+ur*sin(2*pi*i/n)) for i in range(n)]
    return sheet('d', vs, [[0, 1+i, 1+(i+1) % n] for i in range(n)], uvs, mat)
def plate(c, w, h, uv, mat, u=V((-1, 0, 0)), up=V((0, 0, 1))):           # a flat picture; uv: (u0, v0, u1, v1)
    c = V(c); q = [(-1, -1, uv[0], uv[1]), (1, -1, uv[2], uv[1]), (1, 1, uv[2], uv[3]), (-1, 1, uv[0], uv[3])]
    return sheet('p', [c+u*a*w/2+up*b*h/2 for a, b, _, _ in q], [[0, 1, 2, 3]], [(s, t) for _, _, s, t in q], mat)
def pad(m, prof, xs, mat, seam=.010, puff=0, edge=None):                 # upholstery: a side profile (y, z) carried across x, pinched at every seam. xs: where the seams are
    cy = sum(p[0] for p in prof)/len(prof); cz = sum(p[1] for p in prof)/len(prof); rs = []
    def ring(x, k): rs.append([(x, p[0]+(cy-p[0])/max(1e-3, math.hypot(p[0]-cy, p[1]-cz))*k, p[1]+(cz-p[1])/max(1e-3, math.hypot(p[0]-cy, p[1]-cz))*k) for p in prof])
    ring(xs[0], .030); ring(xs[0]+.010, .008)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        g = -puff if i in (0, len(xs)-2) else 0; w = b-a
        for t, k in ((.20, .002), (.5, 0), (.80, .002)): ring(a+w*t, k+g)
        if i < len(xs)-2: ring(b, seam)
    ring(xs[-1]-.010, .008); ring(xs[-1], .030); m.rings(rs, mat)

# ---------------------------------------------------------------- the car. Real metres, front faces -Y, pivot on the ground in the middle. Right-hand drive: the driver sits at x -0.36
W_, BELT, GLASS_T = .88, .975, 1.452            # half width, bottom of the windows, top of the windows
FRONT_AX, REAR_AX, R_T = -1.40, 1.36, .325      # axles and tyre radius
EYE = V((-.36, .17, 1.17)); HUB = V((-.36, -.33, .80)); TILT = radians(28)                      # the driver's eyes, the middle of the wheel, how far the wheel leans
MIRROR = V((-.015, -.235, 1.345)); SEAT_BACK = V((0, 1.08, 1.255))                                 # the mirror, and the middle of the face it has to show
def side_x(z): return .835-(z-BELT)/(GLASS_T-BELT)*(.835-.665)                                   # how far out the window glass is at that height
def arch_cut(c, r, z0=.27, n=10): return [(c+r*cos(a), max(z0, R_T+r*sin(a))) for a in [pi*(1-i/n) for i in range(n+1)]]
def curves(p):                                  # the body isn't a box: the sides lean in above and below the waist, and both ends narrow
    if abs(p.x) > .5 and p.z < BELT+.03: p.x *= 1-.042*((p.z-.64)/.33)**2
    if abs(p.y) > 1.35: k = (abs(p.y)-1.35)/.90; p.x *= 1-.055*k*k
    return p
CUTS = dict(y=[-2.0, -1.7, -1.4, -1.1, 1.36, 1.7, 2.0], z=[.40, .52, .64, .76, .88])
def bar(m, a, b, w, d, mat, out=V((1, 0, 0))):  # a square-edged strip from a to b: w wide, d deep, `out` points out of the car
    a, b = V(a), V(b); t = (b-a).normalized(); s = t.cross(out).normalized(); o = s.cross(t); q = [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]; m.rings([[p+s*i+o*j for i, j in q] for p in (a, b)], mat)

def glass_sheet(b0, b1, t0, t1, bow, nx=8, nz=4, name='g', mat='CarWindow', hole=None):          # b0, b1: bottom corners, t0, t1: top corners; bow: how far the middle stands out
    b0, b1, t0, t1, bow = V(b0), V(b1), V(t0), V(t1), V(bow); vs, uvs, fs = [], [], []
    for j in range(nz+1):
        for i in range(nx+1):
            u, v = i/nx, j/nz; vs.append(b0.lerp(b1, u).lerp(t0.lerp(t1, u), v)+bow*(1-(2*u-1)**2)*(1-.35*v)); uvs.append((u, v) if mat == 'GlassBroken' else (u*1.3, v*.55))
    for j in range(nz):
        for i in range(nx):
            q = [j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i]
            for f in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]):
                if hole is None or not hole(sum(uvs[k][0] for k in f)/3, sum(uvs[k][1] for k in f)/3): fs.append(f)
    return sheet(name, vs, fs, uvs, mat)

def car_door(sx, y0, y1, rear):                 # built in the car's own space; the caller moves it to its hinge. Returns (solid parts, glass)
    m = M(); g = .005; zt = GLASS_T-.022; X = lambda z, d=0: sx*(side_x(z)-d)
    low = [(y0+g, .335), (y1-g, .335), (y1-g, BELT-.012), (y0+g, BELT-.012)]
    if rear: a = [p for p in arch_cut(REAR_AX, R_T+.085, .335) if p[0] < y1-g and p[1] > .335]; low = [(y0+g, .335), (REAR_AX-R_T-.085, .335)]+a+[(y1-g, a[-1][1]), (y1-g, BELT-.012), (y0+g, BELT-.012)]
    m.prism(low, *sorted((sx*.815, sx*W_)), 'X', 'CarPaintBlue'); body = cut(m.mesh('a', .012), z=CUTS['z'], y=[y0+.3, y0+.6]); bend(body, curves); m = M()
    # window frame, following the slope of the screen in front or of the pillar behind
    F = [(y0+.035, BELT-.02), (-.215, zt), (y1-.035, zt), (y1-.035, BELT-.02)] if not rear else [(y0+.035, BELT-.02), (y0+.035, zt), (.965, zt), (y1-.030, BELT-.02)]
    P = [V((X(z), y, z)) for y, z in F]
    for a, b in zip(P, P[1:]): bar(m, a, b, .034, .030, 'CarPaintBlue', V((sx, 0, .33)).normalized()); bar(m, a.lerp(b, .02)-V((sx*.012, 0, 0)), a.lerp(b, .98)-V((sx*.012, 0, 0)), .020, .026, 'Rubber', V((sx, 0, .33)).normalized())
    bar(m, P[0], P[3], .020, .050, 'Chrome')                                                     # bright strip along the bottom of the window
    glass = glass_sheet(P[0], P[3], P[1], P[2], (sx*.008, 0, 0), 3, 3)
    if rear: q = .995; bar(m, (X(BELT), q-.03, BELT), (X(zt), q-.10, zt), .016, .020, 'Rubber')   # quarter light
    # outside: handle in its dish, lock, trim strips
    h0 = y1-.20; m.box(*sorted((sx*(W_-.006), sx*(W_+.004))), h0-.085, h0+.085, .820, .868, 'Rubber'); m.tube([(sx*(W_-.002), h0-.075, .846), (sx*(W_+.022), h0-.060, .848), (sx*(W_+.024), h0+.045, .848), (sx*(W_-.002), h0+.070, .846)], [.008, .0095, .0095, .008], 6, 'Chrome')
    if not rear: m.rings([[(sx*(W_+d), h0+.105+r*cos(2*pi*i/10), .835+r*sin(2*pi*i/10)) for i in range(10)] for d, r in ((-.01, .012), (.005, .012), (.006, .008), (.002, .007))], 'Chrome')
    z = .640; m.box(*sorted((sx*(W_-.004), sx*(W_+.007))), y0+.012, (y1-.012 if not rear else REAR_AX-R_T-.10), z, z+.020, 'Chrome'); m.box(*sorted((sx*(W_-.004), sx*(W_+.012))), y0+.012, (y1-.012 if not rear else REAR_AX-R_T-.075), z-.030, z-.004, 'Rubber')
    # inside: card with a padded roll along the top, armrest, winder, catch, pocket
    c = lambda a, b: sorted((sx*a, sx*b)); yb = y1-.03 if not rear else 1.05
    m.box(*c(.772, .818), y0+.02, y1-.02, .39 if not rear else .56, BELT-.02, 'SeatVinyl'); m.tube([(sx*.782, y0+.03, BELT-.012), (sx*.776, (y0+y1)/2, BELT-.006), (sx*.782, y1-.03, BELT-.012)], [.026, .030, .026], 8, 'DashPlastic')
    m.box(*c(.764, .775), y0+.05, yb, .735, .747, 'Chrome'); m.box(*c(.764, .775), y0+.05, yb, .872, .880, 'Chrome')
    for i in range(int((yb-y0-.10)/.075)): a = y0+.07+i*.075; m.box(*c(.762, .776), a, a+.062, .753, .866, 'SeatVinyl')          # quilted panel
    m.rings([[(sx*x, y, zz) for x, zz in ((.775, .690), (.708, .688), (.700, .712), (.712, .730), (.775, .732))] for y in (y0+.32, y0+.36, yb-.12, yb-.08)], 'DashPlastic')
    wy, wz = y0+.24, .665; m.rings([[(sx*(.772-d), wy+r*cos(2*pi*i/12), wz+r*sin(2*pi*i/12)) for i in range(12)] for d, r in ((0, .026), (.014, .024), (.018, .012))], 'Chrome'); m.tube([(sx*.755, wy, wz), (sx*.742, wy+.045, wz-.055), (sx*.738, wy+.065, wz-.080)], [.008, .007, .007], 6, 'Chrome'); m.tube([(sx*.738, wy+.065, wz-.080), (sx*.705, wy+.066, wz-.081)], [.013, .011], 8, 'DashPlastic')
    m.box(*c(.764, .775), y0+.12, y0+.21, .800, .835, 'Chrome'); m.tube([(sx*.762, y0+.135, .818), (sx*.742, y0+.17, .820), (sx*.738, y0+.215, .820)], [.007, .007, .006], 6, 'Chrome')
    if not rear:
        m.box(*c(.735, .775), y0+.06, y1-.10, .415, .425, 'DashPlastic'); m.box(*c(.728, .740), y0+.06, y1-.10, .415, .545, 'DashPlastic'); m.box(*c(.744, .752), y0+.20, y0+.44, .43, .600, 'Paper'); m.box(*c(.753, .757), y0+.24, y0+.42, .43, .625, 'BookRed')      # a road map in the pocket
        for k in range(7): m.box(*c(.764, .776), y0+.64+k*.022, y0+.652+k*.022, .47, .62, 'Rubber')                       # loudspeaker
        z = 1.03; m.tube([(sx*.835, y0+.18, .985), (sx*.885, y0+.165, 1.01), (sx*.935, y0+.155, z)], [.012, .010, .012], 6, 'Chrome')     # wing mirror
        m.rings([[(sx*(.965+a*w), y0+.155+d, z+.012+b*h) for a, b in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))] for d, w, h in ((-.055, .020, .018), (-.030, .056, .038), (.012, .066, .046), (.016, .062, .042))], 'Chrome'); m.rings([[(sx*(.965+a*w), y0+.155+d, z+.012+b*h) for a, b in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))] for d, w, h in ((.0165, .058, .038), (.0175, .056, .036))], 'CarGlassClean')
    m.box(*sorted((sx*.80, sx*.86)), y1-.045, y1-.006, .60, .70, 'Iron')                                                   # the catch in the door's edge
    return merge('door', body, soft(m.mesh('b', .003), 'SeatVinyl')), glass

def tyre(cap=True):                             # turned on the X axis, pivot in the middle, outside at -x
    m = M(); n = 28; w = .185; ring = lambda x, r, k=0: [(x, r*cos(2*pi*i/n), r*sin(2*pi*i/n)) for i in range(n)]
    m.rings([ring(-w/2+.015, .215), ring(-w/2, .235), ring(-w/2-.004, .270), ring(-w/2+.006, .305), ring(-w/2+.026, R_T), ring(-.030, R_T+.003), ring(-.026, R_T-.007), ring(-.014, R_T-.007), ring(-.010, R_T+.003), ring(.010, R_T+.003), ring(.014, R_T-.007), ring(.026, R_T-.007), ring(.030, R_T+.003), ring(w/2-.026, R_T), ring(w/2, .270), ring(w/2-.015, .215)], 'Rubber')
    for i in range(n): a = 2*pi*i/n; m.xf = Matrix.Rotation(a, 4, 'X'); m.box(-w/2+.030, -.034, -.009, .009, R_T-.004, R_T+.0045, 'Rubber'); m.box(.034, w/2-.030, -.009, .009, R_T-.004, R_T+.0045, 'Rubber')
    m.xf = Matrix(); m.rings([ring(-w/2+.010, .222), ring(-w/2-.002, .220), ring(-w/2+.010, .200), ring(-w/2+.045, .188), ring(-w/2+.030, .120), ring(-w/2+.034, .075)], 'Iron')
    for i in range(8): a = 2*pi*i/8; m.rings([[(x, .155*cos(a)+r*cos(2*pi*j/8), .155*sin(a)+r*sin(2*pi*j/8)) for j in range(8)] for x, r in ((-w/2+.0335, .020), (-w/2+.0325, .018))], 'Rubber')       # holes in the wheel
    if cap: m.rings([ring(-w/2+.036, .102), ring(-w/2+.018, .100), ring(-w/2+.006, .080), ring(-w/2-.002, .045), ring(-w/2-.004, .012)], 'Chrome')
    else:
        m.rings([ring(-w/2+.038, .060), ring(-w/2+.020, .055), ring(-w/2+.016, .030)], 'Iron')
        for i in range(4): a = 2*pi*(i+.5)/4; m.rings([[(x, .048*cos(a)+.009*cos(2*pi*j/6), .048*sin(a)+.009*sin(2*pi*j/6)) for j in range(6)] for x in (-w/2+.036, -w/2+.008)], 'Iron')
    return soft(m.mesh('tyre'), 'Chrome')

def car_shell():                                # everything painted and bolted down outside. Returns the car behind the screen, and the nose with what is on it, which the wreck crushes
    p = M(); B = 'CarPaintBlue'
    nose = M(); fa = arch_cut(FRONT_AX, R_T+.085)
    nose.prism([(-2.20, .30)]+fa+[(-.915, .27), (-.915, .985), (-2.12, .868), (-2.235, .775), (-2.24, .50)], -W_, W_, 'X', B)
    for sx in (-1, 1):
        ra = arch_cut(REAR_AX, R_T+.085); q = [(1.185, .335)]+[a for a in ra if a[0] > 1.185]+[(2.20, .32), (2.24, .55), (2.25, .78), (2.16, .945), (1.66, .985), (1.185, .985)]
        p.prism(q, *sorted((sx*.700, sx*W_)), 'X', B)                                            # rear wings
        p.prism([(-.915, .262), (1.0, .262), (1.0, .328), (-.915, .328)], *sorted((sx*.70, sx*(W_-.012))), 'X', B)      # sills
        p.prism([(-.915, .30), (-.862, .30), (-.862, .985), (-.915, .985)], *sorted((sx*.70, sx*W_)), 'X', B)            # behind the front wheels
    p.prism([(1.50, .30), (2.20, .32), (2.24, .55), (2.25, .78), (2.16, .945), (1.66, .985), (1.50, .985)], -.700, .700, 'X', B)   # boot
    shell = bend(cut(p.mesh('s', .014), **CUTS), curves); nose = bend(cut(nose.mesh('n', .014), y=CUTS['y'][:4], z=CUTS['z'], x=[-.70, .70]), curves)
    m = M(); f = M(); C = 'Chrome'               # m: behind the screen, f: in front of it
    # roof: a shallow dome over a gutter, on slim pillars
    rr = lambda w, y0, y1, z, r: [(sx_*(w-r)+r*cos(a), (y1-r if sy > 0 else y0+r)+r*sin(a), z) for sx_, sy, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in [pi/2*(a0+k/4) for k in range(5)]]
    m.rings([rr(.682, -.290, 1.060, 1.446, .05), rr(.700, -.305, 1.075, 1.458, .06), rr(.690, -.298, 1.068, 1.470, .06), rr(.650, -.262, 1.030, 1.492, .08), rr(.560, -.165, .930, 1.512, .12), rr(.36, .02, .74, 1.520, .14)], B)
    for sx in (-1, 1):
        o = V((sx, 0, .33)).normalized(); bar(m, (sx*.832, -.908, .972), (sx*.668, -.262, 1.458), .058, .046, B, o); bar(m, (sx*.832, .310, .965), (sx*.668, .310, 1.458), .050, .050, B, o)
        m.rings([[(sx*x, y, z) for x, y in ((a, y0), (b, y0), (b, y1), (a, y1))] for z, a, b, y0, y1 in ((.970, .775, .848, 1.180, 1.640), (1.20, .705, .765, 1.075, 1.350), (1.456, .625, .684, .940, 1.066))], B)     # the wide pillar at the back
        m.box(*sorted((sx*(W_-.012), sx*(W_+.003))), 1.80, 1.90, .800, .880, B); m.rings([[(sx*(W_+d-.012), 1.85+r*cos(2*pi*i/14), .84+r*sin(2*pi*i/14)) for i in range(14)] for d, r in ((0, .036), (.012, .036), (.015, .030))], 'Iron')     # filler cap
        m.tube([(sx*.668, -.262, 1.462), (sx*.706, -.20, 1.462), (sx*.706, 1.00, 1.462), (sx*.676, 1.06, 1.460)], [.006]*4, 5, C)      # gutter
        m.box(*sorted((sx*.845, sx*(W_+.006))), 1.200, 1.215, .640, .660, C)
        m.box(*sorted((sx*(W_-.030), sx*(W_-.018))), 1.80, 2.18, .640, .660, C)
        f.box(*sorted((sx*(W_-.045), sx*(W_-.028))), -2.12, -1.83, .640, .660, C); f.box(*sorted((sx*(W_-.012), sx*(W_+.005))), -.975, -.92, .640, .660, C)
    # cowl with the air slots, wipers lying on the screen
    m.box(-.74, .74, -.955, -.905, .975, .990, B); [m.box(x-.030, x+.030, -.948, -.918, .988, .993, 'Rubber') for x in [-.6+.1*i for i in range(13)]]
    for x0, x1 in ((-.62, -.06), (.02, .56)): a = V((x0, -.925, .998)); b = V((x1, -.868, 1.052)); m.tube([a, a.lerp(b, .15)+V((0, -.022, .018)), a.lerp(b, .62)+V((0, -.026, .016))], [.009, .0055, .004], 5, 'Iron'); m.tube([a.lerp(b, .22)+V((0, -.020, .002)), b+V((0, -.020, .006))], [.0055, .0055], 4, 'Rubber'); m.lathe([(.016, .985), (.016, 1.004), (.008, 1.010)], 8, 'Iron', (x0, -.925))
    # back: lamps' housings, plate, boot handle, bumper, exhaust, badge
    m.box(-.24, .24, 2.242, 2.262, .600, .725, 'LinePaint'); m.box(-.25, .25, 2.236, 2.252, .590, .735, 'Iron'); m.tube([(-.05, 2.245, .815), (-.04, 2.268, .812), (.04, 2.268, .812), (.05, 2.245, .815)], [.008]*4, 6, C)
    for y, s, z in ((2.300, 1, .470), (-2.290, -1, .465)):
        k_ = f if s < 0 else m
        k_.rings([[(x, y+s*(d+b), z+a) for a, b in ((-.055, -.012), (-.040, .006), (0, .014), (.040, .006), (.055, -.012), (.045, -.022), (-.045, -.022))] for x, d in ((-.900, -.200), (-.905, -.105), (-.845, -.025), (-.55, 0), (0, .010), (.55, 0), (.845, -.025), (.905, -.105), (.900, -.200))], C)
        for x in (-.42, .42): k_.rings([[(x+a, y+s*b, z+c) for a, b in ((-.028, -.01), (.028, -.01), (.024, k), (-.024, k))] for c, k in ((-.085, .024), (-.06, .040), (.06, .040), (.090, .024))], 'Rubber')
    m.tube([(.52, 1.9, .26), (.52, 2.20, .245), (.52, 2.30, .240)], [.022, .022, .022], 10, 'Iron'); m.tube([(.52, 2.301, .240), (.52, 2.295, .240)], [.017, .017], 10, 'Rubber')
    m.box(-.60, .60, -1.0, 2.02, .215, .300, 'Rubber'); f.box(-.60, .60, -2.05, -1.0, .215, .300, 'Rubber')       # underneath
    for y in (FRONT_AX, REAR_AX):
        for sx in (-1, 1): (f if y < 0 else m).box(*sorted((sx*.58, sx*.70)), y-.36, y+.36, .30, .74, 'Rubber')
    parts = [shell, m.mesh('m', .003)]
    t = M(); text(t, 'PYR 874S', .098, 0, 2.264, .632, .004, 'Iron'); back = t.mesh('t')          # written for the front, so turn it round
    for v in back.vertices: v.co = V((-v.co.x, 2*2.264-v.co.y, v.co.z))
    parts.append(back)
    f.box(-.60, .60, -2.262, -2.225, .545, .735, 'Rubber')
    for i in range(6): f.box(-.60, .60, -2.276, -2.250, .560+i*.031, .570+i*.031, C)
    for x in (-.60, 0, .60): f.box(x-.010, x+.010, -2.282, -2.250, .545, .735, C)
    f.box(-.63, .63, -2.272, -2.246, .735, .752, C); f.box(-.63, .63, -2.272, -2.246, .528, .545, C)
    for sx in (-1, 1): f.rings([[(sx*.725+r*cos(2*pi*i/20), y, .645+r*sin(2*pi*i/20)) for i in range(20)] for y, r in ((-2.20, .108), (-2.262, .108), (-2.272, .100), (-2.262, .090), (-2.225, .086))], C)
    f.box(-.24, .24, -2.338, -2.322, .415, .520, 'LinePaint'); text(f, 'PYR 874S', .088, 0, -2.339, .437, .003, 'Iron')
    return merge('shell', *parts), merge('nose', nose, f.mesh('f', .003))

def dashboard():                                # returns the mesh, then the pictures that light up: dials, warning lamps, the radio's window
    m = M(); D = 'DashPlastic'; C = 'Chrome'; X0, X1 = -.795, .795
    for a, b in ((X0, -.602), (-.108, X1)):                                                       # padded top, on both sides of the dials
        m.prism([(-.905, .935), (-.66, .990), (-.555, .984), (-.522, .962), (-.518, .930), (-.545, .908), (-.60, .902), (-.905, .895)], a, b, 'X', D); m.box(a+.004, b-.004, -.588, -.5755, .884, .892, C)
    m.prism([(-.905, .935), (-.688, .985), (-.684, .860), (-.905, .860)], -.604, -.106, 'X', D)
    for a, b, h in ((X0, -.602, .905), (-.604, -.106, .874), (-.108, X1, .905)): m.prism([(-.905, h), (-.592, h), (-.578, .720), (-.600, .668), (-.70, .640), (-.905, .640)], a, b, 'X', D)      # what it sits on
    m.box(X0+.01, X1-.01, -.582, -.569, .722, .729, C)
    # binnacle: a cowl round the dials
    def cowl(w0, w1, z0, z1, r): return [(cx+r*cos(a), cz+r*sin(a)) for cx, cz, a0 in ((w1-r, z1-r, 0), (w0+r, z1-r, 1), (w0+r, z0+r*.4, 2), (w1-r, z0+r*.4, 3)) for a in [pi/2*(a0+k/5) for k in range(6)]]
    o, i_ = cowl(-.605, -.105, .872, 1.040, .055), cowl(-.588, -.122, .888, 1.024, .042); m.prism(o, -.690, -.505, 'Y', D, holes=[i_]); m.prism(cowl(-.590, -.120, .886, 1.026, .042), -.690, -.612, 'Y', 'Rubber')
    big = [(-.283, (.25, .75)), (-.437, (.75, .75))]; small = [(-.183, (.125, .375)), (-.537, (.375, .375))]; pics = []; F = -.606
    for x, uv in big: m.rings([[(x+r*cos(2*pi*k/28), y, .956+r*sin(2*pi*k/28)) for k in range(28)] for y, r in ((F-.004, .0665), (F+.012, .0665), (F+.014, .0630), (F+.003, .0605))], C); pics.append(disc((x, F+.0035, .956), .0605, uv, .23, 'Dials'))
    for x, uv in small: m.rings([[(x+r*cos(2*pi*k/20), y, .956+r*sin(2*pi*k/20)) for k in range(20)] for y, r in ((F-.004, .0375), (F+.010, .0375), (F+.012, .0345), (F+.003, .0325))], C); pics.append(disc((x, F+.0035, .956), .0325, uv, .11, 'Dials', 20))
    warn = plate((-.360, F+.002, .9055), .120, .0265, (.52, .18, .98, .28), 'Dials')
    # middle: air slots, radio, heater, ashtray
    for x0, x1 in ((-.075, .015), (.035, .125)):
        m.box(x0, x1, -.590, -.5700, .845, .880, 'Rubber'); [m.box(x0+.003, x1-.003, -.584, -.5665, .850+k*.0095, .8535+k*.0095, D) for k in range(3)]; m.box(x0-.004, x1+.004, -.586, -.5735, .8415, .8455, C); m.box(x0-.004, x1+.004, -.586, -.5735, .8795, .8835, C)
    m.box(-.088, .138, -.60, -.5715, .764, .836, C); m.box(-.084, .134, -.60, -.5700, .768, .832, 'Rubber'); radio = plate((.025, -.5690, .8125), .128, .034, (.52, .33, .98, .47), 'Dials')
    for k in range(5): m.box(-.036+k*.0255, -.0150+k*.0255, -.575, -.5610, .772, .786, 'Bone')
    m.rings([[(.113+r*cos(2*pi*k/14), y, .800+r*sin(2*pi*k/14)) for k in range(14)] for y, r in ((-.572, .017), (-.553, .0165), (-.550, .012))], C); m.rings([[(-.063+r*cos(2*pi*k/14), y, .800+r*sin(2*pi*k/14)) for k in range(14)] for y, r in ((-.572, .021), (-.5695, .021))], C)
    m.box(-.075, .125, -.590, -.5745, .735, .757, 'Rubber'); [(m.box(-.065, .115, -.578, -.5725, z, z+.0025, C), m.box(x, x+.012, -.578, -.560, z-.003, z+.0055, C)) for x, z in ((.02, .751), (-.045, .744), (.085, .738))]
    m.box(-.045, .095, -.600, -.571, .684, .716, D); m.box(-.012, .062, -.575, -.566, .710, .716, C)
    # passenger's side: glove box with the maker's name, a handle to hold on to
    m.box(.230, .700, -.590, -.5700, .736, .876, D); m.box(.226, .704, -.588, -.5735, .732, .880, 'Rubber'); m.lathe([(.010, 0), (.010, .004), (.006, .006)], 10, C, (0, 0)); badge = plate((.465, -.5690, .806), .190, .082, (.02, .02, .48, .22), 'Dials')
    m.tube([(.30, -.560, .905), (.31, -.520, .900), (.62, -.520, .900), (.63, -.560, .905)], [.011]*4, 7, 'Rubber')
    # switches beside the column, choke, a vent at each end
    for x, z in ((-.140, .820), (-.140, .780), (-.580, .820), (-.580, .780)): m.rings([[(x+r*cos(2*pi*k/10), y, z+r*sin(2*pi*k/10)) for k in range(10)] for y, r in ((-.580, .011), (-.572, .011), (-.571, .006), (-.553, .005), (-.550, .009), (-.545, .008))], C)
    for x in (-.715, .755): m.box(x-.040, x+.030, -.592, -.5715, .790, .872, 'Rubber'); [m.box(x-.037, x+.027, -.586, -.568, .797+k*.0125, .8015+k*.0125, D) for k in range(6)]
    # steering column and its stalks; the lower half of the cover comes off
    ax = V((0, -cos(TILT), -sin(TILT))); up = V((0, -sin(TILT), cos(TILT)))
    at = lambda d, x, h: HUB+ax*d+V((x, 0, 0))+up*h
    m.tube([at(.02, 0, 0), at(.42, 0, 0)], [.017, .017], 10, 'Iron'); m.rings([[at(d, x*w, h*k) for x, h in ((-1, 0), (-.92, .6), (-.5, 1), (.5, 1), (.92, .6), (1, 0))] for d, w, k in ((.050, .034, .036), (.060, .042, .042), (.300, .046, .046), (.310, .040, .040))], D)
    m.tube([at(.085, .035, .012), at(.080, .12, .022), at(.070, .185, .034)], [.0055, .0050, .0045], 6, C); m.tube([at(.070, .185, .034), at(.066, .212, .038)], [.0085, .0075], 8, 'Rubber'); m.tube([at(.10, -.035, .012), at(.095, -.12, .018), at(.09, -.16, .024)], [.0055, .0050, .0045], 6, C); m.tube([at(.09, -.16, .024), at(.088, -.182, .027)], [.0085, .0075], 8, 'Rubber')
    m.tube([at(.17, -.036, .006), at(.17, -.062, .004)], [.016, .015], 12, C); m.tube([at(.17, -.0625, .004), at(.17, -.0600, .004)], [.006, .006], 8, 'Rubber')
    # behind the cover: the lock's block, and the wires that feed it
    m.rings([[at(d, x, h) for x, h in ((-.028, -.004), (.028, -.004), (.024, -.030), (-.024, -.030))] for d in (.13, .23)], 'Iron'); R = random.Random(4)
    for k, w in enumerate(('ToyRed', 'ToyYellow', 'Rubber', 'ToyBlue', 'Leaf', 'ToyRed', 'Rubber')): x = -.022+k*.0073; m.tube([at(.135, x, -.026), at(.12, x*1.6, -.050-R.uniform(0, .02)), at(.17, x*1.9+R.uniform(-.01, .01), -.075-R.uniform(0, .025)), at(.27, x*1.2, -.060), at(.34, x, -.030)], [.0021]*5, 5, w)
    return merge('dash', m.mesh('d', .0025), badge), merge('Dials', *pics), warn, radio

def seats():
    m = M(); S = 'SeatVinyl'
    base = [(-.105, .345), (-.125, .440), (-.105, .505), (-.050, .528), (.10, .515), (.34, .478), (.43, .470), (.44, .345)]; back = [(.350, .455), (.435, .430), (.560, .455), (.665, .86), (.700, 1.02), (.690, 1.085), (.640, 1.110), (.575, 1.085), (.525, .98), (.440, .70)]
    for x in (-.36, .36):
        xs = [x+q for q in (-.255, -.175, -.105, -.035, .035, .105, .175, .255)]; pad(m, base, xs, S, .012, .012); pad(m, back, [x+q for q in (-.235, -.165, -.100, -.033, .033, .100, .165, .235)], S, .012, .014)
        for q in (-.055, .055): m.tube([(x+q, .655, 1.07), (x+q, .668, 1.185)], [.0055, .0055], 6, 'Chrome')
        pad(m, [(.612, 1.155), (.655, 1.142), (.712, 1.160), (.728, 1.225), (.712, 1.288), (.668, 1.302), (.630, 1.285), (.612, 1.225)], [x-.135, x-.045, x+.045, x+.135], S, .009, .004)
        for q in (-.21, .21): m.box(x+q-.012, x+q+.012, -.06, .46, .285, .345, 'Iron')
    bx = [-.690+i*1.38/16 for i in range(17)]
    pad(m, [(.800, .330), (.782, .430), (.800, .492), (.850, .512), (1.02, .500), (1.24, .462), (1.31, .455), (1.31, .330)], bx, S, .013, .004); pad(m, [(1.215, .435), (1.300, .425), (1.420, .640), (1.505, .935), (1.490, .985), (1.440, .992), (1.392, .955), (1.300, .690)], bx, S, .013, .004)
    # belts: one hanging by the driver, one across the back seat
    m.tube([(-.735, .335, 1.33), (-.742, .345, 1.0), (-.735, .37, .60), (-.70, .40, .40)], [.004]*4, 4, 'Rubber'); m.box(-.742, -.728, .320, .372, .995, 1.30, 'Rubber')
    m.box(.30, .345, .93, 1.29, .508, .515, 'Rubber'); m.box(.285, .36, .905, .935, .508, .520, 'Chrome')
    return soft(m.mesh('seats'), S)

def cabin():                                    # floor, trim, lining, pedals, levers
    m = M(); K = 'Carpet'; D = 'DashPlastic'
    m.box(-.80, .80, -.90, 1.24, .262, .290, K); m.prism([(-.145, .285), (.145, .285), (.115, .385), (.075, .415), (-.075, .415), (-.115, .385)], -.90, 1.24, 'Y', K); m.box(-.80, .80, -.912, -.880, .28, .97, K); m.prism([(-.885, .285), (-.60, .285), (-.885, .50)], -.79, .79, 'X', K)
    for sx in (-1, 1):
        c = lambda a, b: sorted((sx*a, sx*b)); m.box(*c(.745, .812), -.90, -.862, .28, .97, D); m.box(*c(.700, .760), 1.19, 1.52, .30, .985, 'SeatVinyl'); m.box(*c(.72, .80), -.86, 1.16, .285, .335, D)
        m.rings([[(sx*x, y, z) for x, y in ((a, y0), (b, y0), (b, y1), (a, y1))] for z, a, b, y0, y1 in ((.985, .755, .775, 1.185, 1.58), (1.20, .690, .706, 1.080, 1.30), (1.440, .612, .628, .945, 1.045))], 'Headliner')          # inside of the back pillar
        o = V((sx, 0, .33)).normalized(); bar(m, (sx*.796, -.884, .985), (sx*.634, -.252, 1.436), .050, .012, D, o); bar(m, (sx*.796, .310, .960), (sx*.636, .310, 1.440), .052, .014, D, o)
        m.tube([(sx*.640, -.04, 1.424), (sx*.618, -.02, 1.402), (sx*.618, .12, 1.402), (sx*.640, .14, 1.424)], [.0085]*4, 6, D); m.tube([(sx*.640, .55, 1.424), (sx*.618, .57, 1.402), (sx*.618, .71, 1.402), (sx*.640, .73, 1.424)], [.0085]*4, 6, D)
    # lining: sagging a little between its bows
    ys = [-.262+i*.0875 for i in range(16)]; g = []
    for i, y in enumerate(ys): g.append([(x*.645, y, 1.442-.010*(1-abs(x)**2.5)*(1 if i % 3 else .1)-(.012 if abs(x) > .95 else 0)) for x in [-1+j/6 for j in range(13)]])
    n = 13; vs = [p for r in g for p in r]; m.add(vs+[(x, y, z+.012) for x, y, z in vs], [[j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i] for j in range(15) for i in range(12)]+[[j*n+i+16*n, (j+1)*n+i+16*n, (j+1)*n+i+1+16*n, j*n+i+1+16*n] for j in range(15) for i in range(12)], 'Headliner')
    m.rings([[(sx_*w, .36+sy*d, z) for sx_, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, w, d in ((1.436, .060, .038), (1.424, .060, .038), (1.420, .052, .031))], 'Chrome'); m.box(-.046, .046, .335, .385, 1.413, 1.422, 'Bone')
    for x in (-.36, .36): m.rings([[(x+sx_*w, y+sy*.004+k, z+sy*.0065) for sx_, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, y, z, k in ((.150, -.236, 1.424, 0), (.160, -.225, 1.421, 0), (.160, -.110, 1.413, 0), (.150, -.098, 1.412, 0))], 'Headliner'); m.tube([(x-.16, -.240, 1.428), (x+.16, -.240, 1.428)], [.005, .005], 5, 'Chrome')
    m.box(-.76, .76, 1.44, 1.655, .968, .984, K)                                                    # shelf under the back window, with its loudspeakers
    for x in (-.45, .45): m.lathe([(.075, .984), (.075, .992), (.060, .996), (.055, .990)], 16, 'Rubber', (x, 1.545))
    m.box(.05, .23, 1.50, 1.58, .984, 1.010, 'BookBlue')
    m.box(-.70, .70, 1.50, 1.515, .30, .97, K)
    for x, w, y in ((-.265, .030, -.690), (-.365, .036, -.700), (-.465, .024, -.700)): m.tube([(x, -.80, .62), (x, y-.03, .46), (x, y, .405)], [.007]*3, 5, 'Iron'); m.box(x-w, x+w, y-.012, y+.004, .365, .430, 'Rubber')
    m.lathe([(.062, .405), (.050, .420), (.052, .435), (.036, .450), (.038, .465), (.022, .480), (.010, .500)], 12, 'Rubber', (0, -.17)); m.tube([(0, -.17, .46), (0, -.145, .58), (0, -.105, .668)], [.0075, .0068, .006], 8, 'Chrome'); m.xf = Matrix.Translation((0, -.098, .686)); m.lathe([(.006, -.022), (.018, -.016), (.0235, 0), (.018, .016), (.006, .022)], 12, D); m.xf = Matrix()
    m.tube([(.02, .42, .425), (.02, .24, .475), (.02, .13, .500)], [.010, .009, .009], 8, 'Chrome'); m.tube([(.02, .20, .4845), (.02, .10, .509)], [.0145, .0140], 8, 'Rubber')
    return soft(m.mesh('cabin', .002), 'Headliner')

def lamps(name):                                # the glasses that light up: a headlamp and an indicator on each side, and the red ones at the back
    P = []
    for sx, s in ((1, 'L'), (-1, 'R')):
        m = M(); m.rings([[(sx*.725+r*cos(2*pi*i/20), y, .645+r*sin(2*pi*i/20)) for i in range(20)] for y, r in ((-2.228, .088), (-2.248, .086), (-2.262, .062), (-2.268, .022))], 'LensClear'); P.append(m.mesh(name+'_Lamp_'+s))
        m = M(); m.box(sx*.725-.062, sx*.725+.062, -2.262, -2.226, .500, .532, 'LensAmber'); m.box(*sorted((sx*.735, sx*.835)), 2.236, 2.266, .765, .815, 'LensAmber'); P.append(m.mesh(name+'_Blinker_'+s, .003))
    m = M()
    for sx in (-1, 1): m.box(*sorted((sx*.545, sx*.835)), 2.234, 2.268, .655, .760, 'LensRed'); m.box(*sorted((sx*.560, sx*.725)), 2.236, 2.266, .765, .815, 'LensRed')
    P.append(m.mesh(name+'_Tails', .003)); return P

def loose_parts():                              # everything that moves or lights up, each with its own pivot
    P = []; C = 'Chrome'
    # steering wheel, facing +Y in its own space: a thin rim with finger grips, two slotted spokes, a horn ring
    m = M(); n = 48; q = 8; R = .185
    rim = [[(( R+(.0140+.0016*(k % 4 == 0)*(sin(2*pi*k/n) < .2))*cos(2*pi*j/q))*cos(2*pi*k/n), .0135*sin(2*pi*j/q), (R+(.0140+.0016*(k % 4 == 0)*(sin(2*pi*k/n) < .2))*cos(2*pi*j/q))*sin(2*pi*k/n)) for j in range(q)] for k in range(n)]
    m.add([p for r in rim for p in r], [[k*q+j, k*q+(j+1) % q, ((k+1) % n)*q+(j+1) % q, ((k+1) % n)*q+j] for k in range(n) for j in range(q)], 'Rubber')
    for sx in (-1, 1):
        a = [(sx*.040, -.030), (sx*.180, -.004), (sx*.180, .016), (sx*.040, .022)]; h = [[(sx*(.066+k*.036), -.010+.002*k), (sx*(.090+k*.036), -.006+.002*k), (sx*(.090+k*.036), .006), (sx*(.066+k*.036), .008)] for k in range(3)]; m.prism(a, -.030, -.022, 'Y', C, holes=h)
    m.prism([(-.022, -.040), (.022, -.040), (.012, -.180), (-.012, -.180)], -.030, -.022, 'Y', C)
    m.rings([[(w*cos(a_)*1.25, y, w*sin(a_)) for a_ in [2*pi*k/20 for k in range(20)]] for y, w in ((-.055, .034), (-.040, .046), (-.014, .050), (-.004, .044), (.002, .030))], 'DashPlastic'); m.rings([[(w*cos(a_), y, w*sin(a_)) for a_ in [2*pi*k/16 for k in range(16)]] for y, w in ((-.002, .022), (.0045, .021), (.0055, .017))], C)
    arc = [(.108*cos(a_), -.020, .108*sin(a_)) for a_ in [radians(-158+k*136/14) for k in range(15)]]; m.tube(arc, [.0045]*15, 6, C)
    P.append(obj(soft(m.mesh('Getaway_Wheel'), 'Rubber', 'DashPlastic'), loc=HUB, rot=(TILT, 0, 0)))
    # needles, pointing up in their own space. Unity turns them about the axis that faces the driver
    for name, x in (('Getaway_Needle_Speed', -.283), ('Getaway_Needle_Rev', -.437)): m = M(); m.prism([(-.0016, -.012), (.0016, -.012), (.0008, .049), (-.0008, .049)], .0005, .0020, 'Y', 'LensRed'); m.rings([[(r*cos(2*pi*k/12), y, r*sin(2*pi*k/12)) for k in range(12)] for y, r in ((.0005, .0075), (.0050, .0070), (.0060, .0045))], 'Rubber'); P.append(obj(m.mesh(name), loc=(x, -.6015, .956)))
    m = M(); m.rings([[(r*cos(2*pi*k/18)*(1+.05*(k % 2)), y, r*sin(2*pi*k/18)*(1+.05*(k % 2))) for k in range(18)] for y, r in ((0, .0165), (.018, .0160), (.021, .0120))], C); m.box(-.0014, .0014, .0205, .0222, .002, .0125, 'Rubber'); P.append(obj(m.mesh('Getaway_Knob'), loc=(-.063, -.5695, .800)))
    # mirror: turned so that the driver looks at the middle of the back seat
    n_ = ((EYE-MIRROR).normalized()+(SEAT_BACK-MIRROR).normalized()).normalized(); rot = n_.to_track_quat('-Y', 'Z').to_euler(); w, h = .120, .034
    out = lambda k, d: [(a*(w+k), d, b*(h+k)) for a, b in ((-1, -.5), (-.96, -.85), (-.88, -1), (.88, -1), (.96, -.85), (1, -.5), (1, .5), (.96, .85), (.88, 1), (-.88, 1), (-.96, .85), (-1, .5))]
    m = M(); m.rings([out(.006, .002), out(.006, .010), out(.001, .024), out(-.012, .034)], 'DashPlastic'); m.rings([out(.006, .002), out(.006, -.0035), out(.000, -.0035), out(.000, .001)], C); mr = m.mesh('Getaway_Mirror')
    stalk = M(); inv = Matrix.Translation(MIRROR)@rot.to_matrix().to_4x4(); stalk.tube([inv.inverted()@V((MIRROR.x, MIRROR.y-.030, MIRROR.z+.012)), inv.inverted()@V((MIRROR.x, MIRROR.y-.052, MIRROR.z+.050)), inv.inverted()@V((MIRROR.x, MIRROR.y-.048, 1.440))], [.008, .0065, .010], 8, C)
    P.append(obj(merge('Getaway_Mirror', mr, stalk.mesh('s')), loc=MIRROR, rot=rot)); g = out(0, 0); P.append(obj(sheet('Getaway_MirrorGlass', [(x, -.0012, z) for x, _, z in g], [list(range(12))], [(.5-x/(2*w), .5+z/(2*h)) for x, _, z in g], 'MirrorGlass'), loc=MIRROR, rot=rot))
    # a wooden cross on a cord
    m = M(); m.tube([(0, 0, 0), (.0004, 0, -.045), (0, 0, -.088)], [.0011]*3, 4, 'Leather'); m.box(-.0045, .0045, -.0028, .0028, -.148, -.084, 'Wood'); m.box(-.0190, .0190, -.0026, .0026, -.112, -.1035, 'Wood'); m.tube([(0, 0, -.084), (0, 0, -.089)], [.0030, .0030], 6, C); P.append(obj(m.mesh('Getaway_Cross', .0006), loc=(MIRROR.x, MIRROR.y-.034, MIRROR.z-.026)))
    # the part of the column that comes away, and the two wires
    ax = V((0, -cos(TILT), -sin(TILT))); up = V((0, -sin(TILT), cos(TILT))); at = lambda d, x, k: ax*(d-.18)+V((x, 0, 0))+up*k
    m = M(); shell_ = [(-1, 0), (-.95, -.6), (-.6, -1), (.6, -1), (.95, -.6), (1, 0)]; inner = [(.9*x, .9*z) for x, z in shell_[::-1]]
    m.rings([[at(d, x*w, z*k) for x, z in shell_+inner] for d, w, k in ((.055, .040, .040), (.066, .044, .050), (.300, .048, .052), (.312, .044, .044))], 'DashPlastic'); P.append(obj(m.mesh('Getaway_Cover'), loc=HUB+ax*.18))
    for name, mat, x in (('Getaway_Wire_L', 'ToyRed', .018), ('Getaway_Wire_R', 'ToyYellow', -.018)):      # pivot at the bare end; the wire runs back up to the column from there
        m = M(); m.tube([(0, 0, 0), (0, -.012, .004)], [.0011, .0013], 5, 'Gold'); m.tube([(0, .001, .001), (.0012, .010, .002)], [.0007, .0009], 4, 'Gold'); m.tube([(0, -.011, .004), (0, -.045, .022), (-x*.6, -.090, .058), (-x, -.120, .098)], [.0026]*4, 6, mat); P.append(obj(m.mesh(name), loc=(-.36+x*2.2, -.360, .660)))
    P += [obj(me) for me in lamps('Getaway')]
    for s, x, y, c in (('FL', .775, FRONT_AX, 1), ('FR', -.775, FRONT_AX, 1), ('RL', .775, REAR_AX, 0), ('RR', -.775, REAR_AX, 1)):
        t = tyre(bool(c))
        if x > 0:
            for v in t.vertices: v.co = V((-v.co.x, -v.co.y, v.co.z))
        t.name = 'Getaway_Tyre_'+s; P.append(obj(t, loc=(x, y, R_T)))
    return P

def bonnet(name):                               # the lid over the engine: a shallow ridge down the middle, and a gap all round
    m = M(); top = lambda y: .868+(y+2.12)/(2.12-.965)*(.985-.868); rs = []
    for y in (-2.105, -2.06, -1.80, -1.50, -1.20, -.975): k = 1-.02*(y < -2.08); z = top(y); rs.append([(-.690*k, y, z-.006), (-.690*k, y, z+.012), (-.40, y, z+.020), (-.13, y, z+.026), (-.10, y, z+.036), (.10, y, z+.036), (.13, y, z+.026), (.40, y, z+.020), (.690*k, y, z+.012), (.690*k, y, z-.006)])
    m.rings(rs, 'CarPaintBlue'); m.box(-.012, .012, -2.13, -2.07, .895, .915, 'Chrome'); return m.mesh(name, .006)

def glazing():                                  # the two screens and their rubber
    A = [(-.795, -.905, .992), (.795, -.905, .992), (-.632, -.268, 1.444), (.632, -.268, 1.444)]; B = [(.770, 1.632, .992), (-.770, 1.632, .992), (.612, 1.062, 1.444), (-.612, 1.062, 1.444)]; r = M()
    for q, b in ((A, (0, -.045, .010)), (B, (0, .035, .010))):
        e = lambda i, j: [V(q[i]).lerp(V(q[j]), k/6)+V(b)*(1-(2*k/6-1)**2)*(1 if i < 2 and j < 2 else .65 if i > 1 and j > 1 else 0) for k in range(7)]
        for i, j in ((0, 1), (2, 3), (0, 2), (1, 3)): r.tube(e(i, j), [.011]*7, 5, 'Rubber')
    return A, B, r.mesh('rubber')

def standing_parts(name):                       # what never moves, and the doors and panes on the left. Returns the pieces, the nose, the panes, and the objects that stay separate: right-hand doors and lit dials
    _, B, rubber = glazing(); dash, *lit = dashboard(); shell, nose = car_shell(); still = [shell, dash, seats(), cabin(), rubber]; panes = [glass_sheet(B[0], B[1], B[2], B[3], (0, .035, .010))]; doors = []
    for sx, y0, y1, rear, s in ((1, -.862, .302, False, None), (1, .318, 1.182, True, None), (-1, -.862, .302, False, 'FR'), (-1, .318, 1.182, True, 'RR')):
        d, g = car_door(sx, y0, y1, rear)
        if s is None: still.append(d); panes.append(g); continue
        pivot = V((sx*.855, y0+.01, 0))                                                            # the hinge
        for me in (d, g): bend(me, lambda p: p-pivot)
        d.name = name+'_Door_'+s; g.name = name+'_Glass_'+s; doors += [obj(d, loc=pivot), obj(g, loc=pivot)]
    for me, n in zip(lit, ('_Dials', '_Warnings', '_RadioGlass')): me.name = name+n; doors.append(obj(me))
    return still, nose, panes, doors

def getaway_car():
    still, nose, panes, doors = standing_parts('Getaway')
    export('Car_Getaway', [obj(merge('Getaway_Body', *still, nose)), obj(bonnet('Getaway_Hood')), obj(glass_sheet(*glazing()[0], (0, -.045, .010), 12, 5, 'Getaway_Glass_Front')), obj(merge('Getaway_Glass_Rest', *panes))]+doors+loose_parts())

# ---------------------------------------------------------------- the wreck: the same car, wrapped round a trunk
TREE, TREE_R = V((.20, -2.02, 0)), .40          # where the trunk ends up in the car's own space, and how thick it is at that height
def blow(x): return .62*exp(-(max(0, abs(x-TREE.x)-.20)/.44)**2)+.07                               # how far the nose was driven in at this point across the car
def crush(p):
    t = max(0, min(1, (-1.02-p.y)/1.22))
    if t <= 0: return p
    q = V(p); k = 4*t*(1-t); q.y += blow(p.x)*t**1.2
    q.x += (.085*k+.02*t)*(1 if p.x > 0 else -1)*min(1, abs(p.x)/.7)**3-(p.x-TREE.x)*.10*t*(abs(p.x) < .95)       # the wings bulge, and the corners are dragged towards the trunk
    q.x += .022*k*sin(p.z*26+p.y*19); q.z += .034*(k+.5*t)*sin(p.x*15+p.y*21)+.020*t*sin(p.x*37+p.z*11)-.05*t*(p.z < .5); q.y += .024*t*sin(p.x*23+p.z*29)
    dx = q.x-TREE.x
    if abs(dx) < TREE_R: q.y = max(q.y, TREE.y+(TREE_R**2-dx*dx)**.5+.006*sin(p.z*60+p.x*40))
    return q
def buckle(p):                                  # the bonnet folds up in the middle like a tent
    t = max(0, min(1, (-.975-p.y)/1.13)); base = 1.13-blow(p.x); h = max(0, (1.13/2)**2-(base/2)**2)**.5*.62; up = t/.46 if t < .46 else (1-t)/.54
    q = V((p.x*(1-.06*t)+.03*t, -.975-base*t**.94, p.z+h*up**.85+.018*sin(p.x*16+t*9)*(.3+t)+.012*sin(p.x*41+t*23)*t)); dx = q.x-TREE.x
    if abs(dx) < TREE_R: q.y = max(q.y, TREE.y+(TREE_R**2-dx*dx)**.5)
    q.z += .06*(p.x+.2)*t; return q
def getaway_wreck():
    R = random.Random(8); grid = lambda a, b, s: [a+i*s for i in range(int((b-a)/s)+1)]
    still, nose, panes, own = standing_parts('Wreck'); still += [o.data for o in own if o.name.split('.')[0].endswith(('Dials', 'Warnings', 'RadioGlass'))]
    if 'Rubber' not in [m.name for m in nose.materials]: nose.materials.append(MATS['Rubber'])
    dark = [m.name for m in nose.materials].index('Rubber')
    cut(nose, y=grid(-2.20, -1.02, .075), x=grid(-.80, .80, .10), z=grid(.36, .92, .07))
    for f in nose.polygons:
        if nose.materials[f.material_index].name == 'CarPaintBlue' and f.normal.z > .8 and abs(f.center.x) < .69: f.material_index = dark                # under the bonnet it is dark
    bend(nose, crush); m = M()                   # what can be seen under the bonnet
    m.box(-.20, .22, -1.52, -1.02, .70, .905, 'Iron'); m.lathe([(.10, .905), (.115, .915), (.115, .955), (.09, .968), (.02, .970)], 14, 'Rubber', (-.02, -1.25)); m.box(-.62, -.42, -1.30, -1.10, .80, .955, 'DashPlastic'); m.tube([(-.02, -1.36, .94), (-.20, -1.50, .93), (-.34, -1.46, .86)], [.026]*3, 8, 'Rubber'); m.tube([(.10, -1.50, .90), (.30, -1.38, .97), (.52, -1.22, .86)], [.020]*3, 8, 'Rubber')
    A = [V(q) for q in glazing()[0]]; hit = (.27, .52); rr = random.Random(5); sx_, sy_ = 1.59, .78        # the screen: shards standing round the hole his head made
    corner = [math.atan2((v-hit[1])*sy_, (u-hit[0])*sx_) for u in (0, 1) for v in (0, 1)]; ang = sorted([2*pi*(k+rr.uniform(-.46, .46))/38-pi for k in range(38)]+corner); vs, uvs = [], []
    for k, a in enumerate(ang):
        cx, cy = cos(a), sin(a); far = min([((1-hit[0]) if cx > 0 else -hit[0])*sx_/cx if abs(cx) > 1e-6 else 9, ((1-hit[1]) if cy > 0 else -hit[1])*sy_/cy if abs(cy) > 1e-6 else 9]); near = min(far*.93, .235*rr.choice((.66, .80, .95, 1.10, 1.32, 1.62))*rr.uniform(.92, 1.08))
        for f in (0, .12, .35, .65, 1):
            r = near+(far-near)*f; u, v = hit[0]+cx*r/sx_, hit[1]+cy*r/sy_; q = A[0].lerp(A[1], u).lerp(A[2].lerp(A[3], u), v)+V((0, -.045, .010))*(1-(2*u-1)**2)*(1-.35*v); q.y -= .040*exp(-(r/.30)**2)+rr.uniform(0, .022)*(1-f)**2; vs.append(q); uvs.append((u, v))
    K = len(ang); glass = sheet('Wreck_Glass_Front', vs, [t_ for k in range(K) for j in range(4) for i0, i1 in [(k*5+j, (k+1) % K*5+j)] for t_ in ([i0, i0+1, i1+1], [i0, i1+1, i1])], uvs, 'GlassBroken')
    d = M()                                      # on the ground and on the bodywork: crumbs of glass, trim, a hub cap, the number plate
    for i in range(420):
        a = R.uniform(0, 2*pi); r = abs(R.gauss(0, .75)); x, y, s = TREE.x-.30+r*cos(a)*1.25, -1.75+r*sin(a), R.uniform(.004, .011)
        if (x-TREE.x)**2+(y-TREE.y)**2 < .48**2: continue
        d.xf = Matrix.Translation((x, y, s*.5))@Euler((R.uniform(0, 3), R.uniform(0, 3), R.uniform(0, 3))).to_matrix().to_4x4(); d.box(-s, s, -s*.7, s*.7, -s*.4, s*.4, 'LensClear' if i % 9 else 'LensAmber')
    d.xf = Matrix.Translation((-1.25, -1.62, .030))@Euler((.10, -.16, .7)).to_matrix().to_4x4(); d.box(-.24, .24, -.052, .052, -.004, .004, 'LinePaint')
    d.xf = Matrix.Translation((-1.42, -.62, .045))@Euler((.35, .10, 0)).to_matrix().to_4x4(); d.lathe([(.102, -.012), (.100, .004), (.080, .016), (.045, .022), (.012, .024)], 22, 'Chrome')
    d.xf = Matrix.Translation((-.98, -2.45, .035))@Euler((0, .06, 1.1)).to_matrix().to_4x4(); d.tube([(-.34, 0, 0), (-.05, .02, .02), (.12, -.03, .01), (.36, .06, 0)], [.011, .012, .011, .009], 6, 'Chrome')
    d.xf = Matrix.Translation((-.72, -2.62, .02))@Euler((.2, 0, .4)).to_matrix().to_4x4(); d.box(-.09, .09, -.05, .05, -.006, .006, 'CarPaintBlue'); d.xf = Matrix()
    e = M(); n = 34; ring = []                  # earth ploughed up in front of the wheels
    for r, h in ((0, .16), (.35, .20), (.62, .13), (.85, .05), (1.05, -.05)): ring.append([(TREE.x-.08+r*1.05*cos(2*pi*i/n)*(1+.10*sin(i*2.7)), -1.86+r*.78*sin(2*pi*i/n)*(1+.10*sin(i*1.9)), h*(1+.35*sin(i*3.1+r*9))) for i in range(n)])
    e.rings(ring, 'Grass')
    front = [bend(cut(me, x=grid(-.8, .8, .06), z=grid(.5, .75, .05)), crush) for me in lamps('Wreck')]
    export('Car_Getaway_Wreck', [obj(merge('Wreck_Body', *still, nose, m.mesh('e', .008))), obj(bend(cut(bonnet('Wreck_Hood'), x=grid(-.62, .62, .115), y=grid(-2.0, -1.0, .085)), buckle)), obj(glass), obj(merge('Wreck_Glass_Rest', *panes)), obj(d.mesh('Wreck_Debris')), obj(e.mesh('Wreck_Earth'))]+[obj(me) for me in front])
