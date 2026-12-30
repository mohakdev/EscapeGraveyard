# Scene 0: the player's house, everything in it, and the man at the door.
# Not run by itself: make_models.py loads it and shares its helpers (M, obj, export, shell, cdoor, coat ...).
# Build only these with ONLY=house,house_things,house_remote,intruder
#
# The plan, in Blender's space (Unity: x and y change sign, see docs/asset-pipeline.md). Real metres, floor at z 0.
#   living room x -1.7..3.6, y 0..3.95, television and window on the wall y 0, sofa looking at them
#   kitchen     x -1.7..3.6, y 3.95..5.8, open to the living room
#   hall        x -4.9..-1.7, y 1.45..2.85, the front door in the wall x -4.9, the street beyond it

for n, t in dict(WallpaperHome=2.4, SofaCloth=.6, RugRed=1.6, CurtainCloth=1, Denim=.35, Knit=.12, PlasterRoom=4, Enamel=1.1).items():
    TILE[n] = t
    if n not in MATS or not MATS[n].use_nodes or len(MATS[n].node_tree.nodes) < 4:
        k_ = MATS[n] = bpy.data.materials.get(n) or bpy.data.materials.new(n); k_.use_nodes = True; c_ = k_.node_tree.nodes.new('ShaderNodeTexImage'); c_.image = bpy.data.images.load(f'{TEX}/{n}_BaseColor.png')
        b_ = k_.node_tree.nodes['Principled BSDF']; b_.inputs['Roughness'].default_value = .9; k_.node_tree.links.new(c_.outputs[0], b_.inputs['Base Color'])
for n in ('TVScreen', 'Curtain', 'DoorGlass', 'LampShade', 'ClockFace'):          # pictures and glowing things that are set up in Unity
    MATS[n] = bpy.data.materials.new(n); TILE[n] = 1

H0 = 2.5; SEAT = (.35, 2.86)                      # height of the rooms; where the man sits
RZ = lambda a: Matrix.Rotation(a, 4, 'Z')

# ---------------------------------------------------------------- helpers
def loop0(x0, x1, y0, y1, z, r, n=4):            # a rectangle with round corners
    r = min(r, (x1-x0)/2-.001, (y1-y0)/2-.001); return [(cx+r*cos(a), cy+r*sin(a), z) for cx, cy, s in ((x1-r, y1-r, 0), (x0+r, y1-r, 1), (x0+r, y0+r, 2), (x1-r, y0+r, 3)) for a in [pi/2*(s+i/n) for i in range(n+1)]]
def cushion(m, x0, x1, y0, y1, z0, z1, mat, r=.05, seed=0, sag=0):     # an upholstered block: round edges, a little uneven
    h = z1-z0; R = random.Random(seed); rs = []; cx, cy = (x0+x1)/2, (y0+y1)/2; hx, hy = (x1-x0)/2, (y1-y0)/2
    for z, g in ((0, .7), (.12, .22), (.35, 0), (.65, 0), (.86, .20), (.96, .55), (1, 1.1), (1.0, 2.2)):
        g *= r; ring = loop0(x0+g, x1-g, y0+g, y1-g, z0+h*z, r)
        rs.append([(x+.004*sin(y*31+seed), y+.004*sin(x*27+seed*2), q-sag*max(0, 1-((x-cx)/hx)**2)*max(0, 1-((y-cy)/hy)**2)*(z > .9)+(.003*sin(x*19+y*23+seed) if z > .8 else 0)) for x, y, q in ring])
    mid = [(cx+(x-cx)*.45, cy+(y-cy)*.45, z1-sag*.8) for x, y, _ in rs[-1]]; m.rings(rs+[mid], mat)
def legs4(m, x0, x1, y0, y1, z, s, mat='Wood'):
    for x in (x0, x1-s):
        for y in (y0, y1-s): m.box(x, x+s, y, y+s, 0, z, mat)
def chair0(m, xf):                               # as in the guard room: seat, four legs, two rails
    o = m.xf; m.xf = xf; m.box(-.21, .21, -.21, .21, .43, .465, 'Wood', True)
    for x in (-.21, .17): m.box(x, x+.04, -.21, -.17, 0, .43, 'Wood'); m.box(x, x+.04, .17, .21, 0, .95, 'Wood')
    m.box(-.17, .17, .178, .202, .80, .93, 'Wood', True); m.box(-.17, .17, .178, .202, .60, .68, 'Wood', True)
    for x in (-.20, .18): m.box(x, x+.02, -.17, .17, .20, .23, 'Wood')
    m.xf = o
def frame0(m, xf, w, h, sky='Paper', land='Dirt', line=.45, wood='Wood'):          # a picture on a wall. Its back is y 0, it faces -Y, pivot in the middle
    o = m.xf; m.xf = xf; b = .035
    for a in ((-w/2, w/2, h/2-b, h/2), (-w/2, w/2, -h/2, -h/2+b)): m.box(a[0], a[1], -.028, 0, a[2], a[3], wood, True)
    for x in (-w/2, w/2-b): m.box(x, x+b, -.028, 0, -h/2+b, h/2-b, wood)
    z = -h/2+b+(h-2*b)*line; m.box(-w/2+b, w/2-b, -.012, -.002, z, h/2-b, sky); m.box(-w/2+b, w/2-b, -.012, -.002, -h/2+b, z, land); m.xf = o
def door0(m, xf, w=.80, h=2.02):                 # a shut inside door in its frame, seen from the hall only
    o = m.xf; m.xf = xf; F = .07
    for x in (-w/2-F, w/2): m.box(x, x+F, -.03, .04, 0, h+F, 'Wood')
    m.box(-w/2, w/2, -.03, .04, h, h+F, 'Wood', True); m.box(-w/2, w/2, .005, .04, .008, h, 'Wood')
    for z0, z1 in ((.12, .86), (1.02, h-.12)):
        for x0, x1 in ((-w/2+.09, -.035), (.035, w/2-.09)): m.box(x0, x1, -.004, .01, z0, z1, 'Wood'); m.box(x0+.03, x1-.03, -.012, .0, z0+.03, z1-.03, 'Wood')
    k = m.xf; m.xf = k@Matrix.Translation((-w/2+.06, 0, .98))@Matrix.Rotation(pi/2, 4, 'X'); m.lathe([(.026, -.006), (.026, .004), (.011, .008), (.011, .034), (.025, .044), (.027, .056), (.017, .066), (.001, .068)], 10, 'Iron'); m.xf = o

# ---------------------------------------------------------------- the building
WIN = (1.52, 3.02, .92, 2.06)                     # the street window beside the television: x0, x1, z0, z1
KWIN = (1.45, 2.35, 1.18, 1.98)                   # over the kitchen sink
DOOR = (1.69, 2.61, 2.06)                         # the front door: y0, y1, height
def house():
    m = M(); W = 'WallpaperHome'; P = 'PlasterRoom'; hole = lambda w: [(w[0], w[2]), (w[1], w[2]), (w[1], w[3]), (w[0], w[3])]
    m.box(-1.76, 3.6, 0, 3.95, -.08, 0, 'FloorBoards'); m.box(-1.76, 3.6, 3.95, 5.8, -.08, 0, 'FloorTiles'); m.box(-4.98, -1.76, 1.45, 2.85, -.08, 0, 'FloorBoards'); m.box(-1.70, 3.6, 3.925, 3.975, -.01, .008, 'Wood')
    m.box(-1.76, 3.6, 0, 5.8, H0, H0+.08, P); m.box(-4.98, -1.76, 1.45, 2.85, H0, H0+.08, P)
    for y in (1.3, 2.72, 4.1): m.box(-1.70, 3.6, y-.07, y+.07, H0-.13, H0, 'Wood')           # beams, as in the guard room
    for x in (-3.95, -2.75): m.box(x-.05, x+.05, 1.45, 2.85, H0-.09, H0, 'Wood')
    # walls: an inner skin in the paper of the room and an outer one of brick
    m.prism([(-1.7, 0), (3.6, 0), (3.6, H0), (-1.7, H0)], -.07, 0, 'Y', W, [hole(WIN)]); m.prism([(-5.1, -.1), (3.8, -.1), (3.8, 2.75), (-5.1, 2.75)], -.22, -.07, 'Y', 'BrickRed', [hole(WIN)])
    m.box(3.6, 3.67, 0, 3.95, 0, H0, W); m.box(3.6, 3.67, 3.95, 5.8, 0, H0, P); m.box(3.67, 3.8, -.07, 6.02, -.1, 2.75, 'BrickRed')
    m.prism([(-1.7, 0), (3.6, 0), (3.6, H0), (-1.7, H0)], 5.8, 5.87, 'Y', P, [hole(KWIN)]); m.prism([(-5.1, -.1), (3.8, -.1), (3.8, 2.75), (-5.1, 2.75)], 5.87, 6.02, 'Y', 'BrickRed', [hole(KWIN)])
    a, b, h = 1.53, 2.77, 2.10                    # the way into the hall
    m.prism([(0, 0), (a, 0), (a, h), (b, h), (b, 0), (3.95, 0), (3.95, H0), (0, H0)], -1.76, -1.70, 'X', W); m.prism([(1.45, 0), (a, 0), (a, h), (b, h), (b, 0), (2.85, 0), (2.85, H0), (1.45, H0)], -1.82, -1.76, 'X', P); m.box(-1.76, -1.70, 3.95, 5.8, 0, H0, P)
    for y in (a-.09, b): m.box(-1.85, -1.665, y, y+.09, 0, h+.09, 'Wood')
    m.box(-1.85, -1.665, a, b, h, h+.09, 'Wood', True)
    m.box(-4.9, -1.76, 1.38, 1.45, 0, H0, P); m.box(-4.9, -1.76, 2.85, 2.92, 0, H0, P)
    y0, y1, dh = DOOR; m.prism([(1.38, 0), (y0, 0), (y0, dh), (y1, dh), (y1, 0), (2.92, 0), (2.92, H0), (1.38, H0)], -4.98, -4.9, 'X', P)
    m.prism([(-.22, -.1), (y0, -.1), (y0, dh), (y1, dh), (y1, -.1), (6.02, -.1), (6.02, 2.75), (-.22, 2.75)], -5.1, -4.98, 'X', 'BrickRed')
    # panelling to waist height, and skirting
    def dado(ax, at, s, x0, x1, top=.92):
        B = lambda u0, u1, d, z0, z1, sw=False: m.box(*((u0, u1)+tuple(sorted((at, at+s*d))) if ax == 'Y' else tuple(sorted((at, at+s*d)))+(u0, u1)), z0, z1, 'Wood', sw)
        B(x0, x1, .014, 0, top); B(x0, x1, .034, top, top+.045, True); B(x0, x1, .028, 0, .13, True); n = max(1, round((x1-x0)/.42))
        for i in range(n+1): u = x0+(x1-x0)*i/n; B(max(x0, u-.028), min(x1, u+.028), .026, .13, top)
    dado('Y', 0, 1, -1.7, WIN[0]-.09); dado('Y', 0, 1, WIN[0]-.09, WIN[1]+.09, .80); dado('Y', 0, 1, WIN[1]+.09, 3.6); dado('X', 3.6, -1, .0, 3.95); dado('X', -1.7, 1, 0, a-.09); dado('X', -1.7, 1, b+.09, 3.95)
    dado('Y', 1.45, 1, -4.9, -1.85); dado('Y', 2.85, -1, -4.9, -4.44); dado('Y', 2.85, -1, -3.46, -3.04); dado('Y', 2.85, -1, -2.06, -1.85); dado('X', -4.9, 1, 1.45, y0-.09); dado('X', -4.9, 1, y1+.09, 2.85)
    for x in (-3.95, -2.55): door0(m, Matrix.Translation((x, 2.85, 0)))
    m.box(3.57, 3.6, 3.95, 5.2, 0, .10, 'Wood', True); m.box(-1.7, -1.67, 3.95, 5.8, 0, .10, 'Wood', True); m.box(-1.7, -.35, 5.77, 5.8, 0, .10, 'Wood', True)
    # window frames
    for (x0, x1, z0, z1), y_in, s in ((WIN, 0, 1), (KWIN, 5.8, -1)):
        lo, hi = sorted((y_in-s*.14, y_in-s*.09))
        for x in (x0, (x0+x1)/2-.02, x1-.04): m.box(x, x+.04, lo, hi, z0, z1, 'Wood')
        for z in (z0, z0+(z1-z0)*.62, z1-.04): m.box(x0, x1, lo, hi, z, z+.04, 'Wood', True)
        lo, hi = sorted((y_in-s*.02, y_in+s*.030))
        for x in (x0-.07, x1): m.box(x, x+.07, lo, hi, z0-.05, z1+.07, 'Wood')
        m.box(x0, x1, lo, hi, z1, z1+.07, 'Wood', True); lo, hi = sorted((y_in-s*.14, y_in+s*.085)); m.box(x0-.09, x1+.09, lo, hi, z0-.05, z0, 'Wood', True)
    # front door frame, step, porch
    for y in (y0-.08, y1): m.box(-5.12, -4.865, y, y+.08, 0, dh+.08, 'Wood')
    m.box(-5.12, -4.865, y0, y1, dh, dh+.08, 'Wood', True); m.box(-5.14, -4.88, y0, y1, -.05, .012, 'Stone')
    body = m.mesh('House_Body')
    g = M(); g.box(WIN[0], WIN[1], -.118, -.112, WIN[2], WIN[3], 'CarGlassClean'); g.box(KWIN[0], KWIN[1], 5.912, 5.918, KWIN[2], KWIN[3], 'CarGlassClean')
    # outside: what can be seen from the doorway, and in the picture on the news
    q = M(); q.box(-6.5, -5.1, 1.05, 3.25, -.30, -.05, 'Pavement'); q.box(-6.85, -6.5, 1.35, 2.95, -.30, -.17, 'Pavement'); q.box(-9.2, -6.85, 1.55, 2.75, -.36, -.29, 'Pavement')
    for y in (1.16, 3.06): q.box(-6.42, -6.32, y, y+.09, -.05, 2.36, 'Wood')
    q.prism([(.95, 2.36), (3.35, 2.36), (3.35, 2.43), (2.15, 2.92), (.95, 2.43)], -6.55, -5.1, 'X', 'RoofSlate'); q.box(-6.5, -5.1, 1.16, 1.24, 2.26, 2.36, 'Wood'); q.box(-6.5, -5.1, 3.07, 3.15, 2.26, 2.36, 'Wood')
    q.prism([(-.55, 2.62), (6.35, 2.62), (6.35, 2.74), (2.9, 4.6), (-.55, 2.74)], -5.45, 4.15, 'X', 'RoofSlate'); q.prism([(-.22, 2.72), (6.02, 2.72), (2.9, 4.45)], -5.12, -5.0, 'X', 'BrickRed'); q.box(-.2, .5, 4.6, 5.3, 3.2, 5.1, 'BrickRed')
    for z in (.95, 1.98): q.box(-5.16, -5.06, 4.0, 5.2, z-.03, z+.03, 'Wood', True)      # the bedroom window, dark
    for y in (4.0, 4.58, 5.16): q.box(-5.16, -5.06, y-.02, y+.04, .95, 1.98, 'Wood')
    q.box(-5.115, -5.105, 4.0, 5.2, .95, 1.98, 'CarGlassClean')
    q.tube([(-5.16, 3.42, -.2), (-5.16, 3.42, 2.7)], [.035, .035], 8, 'Iron')       # drainpipe
    # porch lamp
    p = M(); p.box(-5.13, -5.10, 2.80, 2.90, 1.86, 2.02, 'Iron'); p.box(-5.21, -5.12, 2.835, 2.865, 1.98, 2.0, 'Iron'); p.lathe([(.055, 1.75), (.075, 1.93), (.03, 1.99), (.002, 2.0)], 8, 'Iron', (-5.20, 2.85)); p2 = M(); p2.lathe([(.020, 1.735), (.045, 1.75), (.055, 1.85), (.030, 1.90)], 8, 'LampGlass', (-5.20, 2.85))
    # the front door. Own space: hinge at x 0, reaches to x .92, the hall is on its +Y side
    d = M(); w, h, t = .905, 2.045, .022; gx0, gx1, gz0, gz1 = .20, .705, 1.05, 1.83
    d.prism([(.004, .008), (w, .008), (w, h), (.004, h)], -t, t, 'Y', 'Wood', [[(gx0, gz0), (gx1, gz0), (gx1, gz1), (gx0, gz1)]])
    for s in (-1, 1):
        f = lambda e0, e1: sorted((s*e0, s*e1))
        for x0, x1, z0, z1 in ((gx0-.035, gx0+.006, gz0-.035, gz1+.035), (gx1-.006, gx1+.035, gz0-.035, gz1+.035)): d.box(x0, x1, *f(t-.002, t+.012), z0, z1, 'Wood')
        for z0, z1 in ((gz0-.035, gz0+.006), (gz1-.006, gz1+.035)): d.box(gx0, gx1, *f(t-.002, t+.012), z0, z1, 'Wood', True)
        d.box((gx0+gx1)/2-.012, (gx0+gx1)/2+.012, *f(.004, t+.006), gz0, gz1, 'Wood'); d.box(gx0, gx1, *f(.004, t+.006), gz0+.47, gz0+.494, 'Wood', True)
        for x0, x1 in ((.12, .42), (.485, .785)): d.box(x0, x1, *f(t-.002, t+.010), .14, .72, 'Wood'); d.box(x0+.04, x1-.04, *f(t+.006, t+.018), .18, .68, 'Wood')
        d.box(.33, .575, *f(t-.002, t+.008), .845, .915, 'Iron'); d.box(.35, .555, *f(t+.006, t+.012), .860, .900, 'Iron', True)       # letterbox
    d.box(.815, .865, t-.002, t+.010, .90, 1.12, 'Iron'); d.tube([(.842, t+.004, 1.01), (.842, t+.050, 1.01), (.835, t+.056, 1.01), (.735, t+.056, 1.005)], [.011, .011, .011, .009], 8, 'Iron')       # lever inside
    d.box(.805, .895, t-.002, t+.034, 1.30, 1.38, 'Iron'); d.lathe([(.016, 1.325), (.016, 1.355)], 8, 'Iron', (.80, t+.018)); d.box(w-.006, w+.004, -.012, .012, .95, 1.42, 'Iron')
    d.tube([(.842, -t-.004, 1.01), (.842, -t-.045, 1.01), (.835, -t-.050, 1.01), (.745, -t-.050, 1.005)], [.011, .011, .011, .009], 8, 'Iron')
    for z in (.22, 1.0, 1.80): d.lathe([(.011, z), (.011, z+.09)], 8, 'Iron', (.0, t+.006)); d.box(.0, .05, t-.002, t+.005, z, z+.09, 'Iron')
    glass = plate(((gx0+gx1)/2, 0, (gz0+gz1)/2), (gx1-gx0), (gz1-gz0), (0, 0, 1, 1), 'DoorGlass')
    c = M()                                      # the chain, hanging off its hook
    for i in range(9): z = 1.50-i*.021; o_ = Matrix.Translation((-4.862, y0-.035+.004*sin(i), z))@RZ(pi/2*(i % 2)); c.xf = o_; ring = [(.0065*cos(2*pi*k/8), 0, .0125*sin(2*pi*k/8)) for k in range(9)]; c.tube(ring, [.0022]*9, 5, 'Iron')
    c.xf = Matrix(); c.box(-4.868, -4.855, y0-.055, y0-.015, 1.49, 1.54, 'Iron')
    leafs = [obj(d.mesh('House_Door', .003), loc=(-4.93, y1-.006, 0), rz=-pi/2), obj(glass, 'House_Door_Glass')]; leafs[1].parent = leafs[0]        # the pane swings with the door
    export('House', [obj(body), obj(g.mesh('House_Window_Glass')), obj(q.mesh('House_Outside')), obj(p.mesh('House_Porch_Lamp')), obj(p2.mesh('House_Porch_Bulb')),
                     *leafs, obj(c.mesh('House_Chain'))])

# ---------------------------------------------------------------- what stands in it. Every object sits in the house's own space
def sofa0(name, w, cushions, xf, seed):         # front faces -Y, pivot on the floor in the middle
    m = M(); S = 'SofaCloth'; a = w/2; legs4(m, -a+.05, a-.05, -.38, .40, .10, .06)
    cushion(m, -a+.16, a-.16, -.40, .30, .09, .30, S, .03, seed); cushion(m, -a, -a+.21, -.44, .42, .09, .60, S, .07, seed+1); cushion(m, a-.21, a, -.44, .42, .09, .60, S, .07, seed+2); cushion(m, -a+.10, a-.10, .20, .45, .09, .84, S, .07, seed+3)
    q = (w-.42)/cushions
    for i in range(cushions):
        x0 = -a+.21+q*i; cushion(m, x0+.004, x0+q-.004, -.43, .20, .29, .455, S, .045, seed+5+i, .035); o = m.xf
        m.xf = Matrix.Translation((x0+q/2, .235, .44))@Matrix.Rotation(radians(-11), 4, 'X'); cushion(m, -q/2+.006, q/2-.006, -.10, .06, 0, .46, S, .055, seed+9+i); m.xf = o
    return obj(soft(m.mesh(name), S), loc=xf[:3], rz=xf[3])
def house_things():
    O = []; R = random.Random(1987); add = lambda m, name, x=0, y=0, z=0, a=0, bevel=0: O.append(obj(m.mesh(name, bevel), loc=(x, y, z), rz=a))
    O.append(sofa0('House_Sofa', 1.95, 2, (.80, 2.98, 0, 0), 3)); O.append(sofa0('House_Armchair', 1.02, 1, (3.02, 1.75, 0, -radians(62)), 21))
    m = M(); m.xf = Matrix.Rotation(radians(14), 4, 'Y')@Matrix.Rotation(radians(-24), 4, 'X'); cushion(m, -.20, .20, -.07, .07, 0, .38, 'RugRed', .06, 5); O.append(obj(soft(m.mesh('House_Cushion'), 'RugRed'), loc=(1.44, 3.02, .47)))
    # a blanket thrown over the arm of the sofa
    m = M(); arc = [(-.30, .20), (-.292, .34), (-.285, .48), (-.262, .585), (-.20, .622), (-.12, .625), (-.03, .622), (.035, .590), (.052, .50), (.058, .36), (.060, .24)]
    room_skin(m, lambda u, v: (lambda p: (p[0]+.006*sin(v*17+u*9), -.30+.52*v+.018*sin(u*7)*(1-2*v), p[1]+.007*sin(v*23+u*5)+(.02*sin(v*9) if u in (0, 1) else 0)))((lambda f: [curve([(i/10, q[k]) for i, q in enumerate(arc)], f) for k in (0, 1)])(u)), 26, 12, .009, 'Plush'); O.append(obj(soft(m.mesh('House_Blanket'), 'Plush'), loc=(1.70, 2.94, 0)))
    m = M(); m.box(-1.15, 1.15, -.78, .78, 0, .012, 'RugRed')
    for s in (-1, 1):
        for i in range(58): y = -.77+1.54*i/57; m.box(*sorted((s*1.15, s*(1.19+R.uniform(0, .02)))), y-.004, y+.004, 0, .005, 'Paper')
    add(m, 'House_Rug', .72, 1.55, 0, radians(2))
    # low table, and what he has left on it
    m = M(); m.box(-.50, .50, -.24, .24, .37, .405, 'Wood', True); legs4(m, -.46, .46, -.20, .20, .37, .05); m.box(-.44, .44, -.18, .18, .13, .15, 'Wood', True); add(m, 'House_Table', .86, 1.52)
    m = M(); T = .405
    def mug(x, y, z, mat, a): m.lathe([(.036, z), (.040, z+.004), (.041, z+.090), (.036, z+.092), (.035, z+.060), (.001, z+.058)], 12, mat, (x, y)); m.tube([(x+.038*cos(a), y+.038*sin(a), z+.072), (x+.062*cos(a), y+.062*sin(a), z+.066), (x+.064*cos(a), y+.064*sin(a), z+.034), (x+.038*cos(a), y+.038*sin(a), z+.024)], [.0055]*4, 6, mat)
    def dish(x, y, z, r, mat='Porcelain'): m.lathe([(r*.55, z), (r*.60, z+.004), (r, z+.016), (r*.97, z+.019), (r*.6, z+.009), (.001, z+.008)], 16, mat, (x, y))
    mug(1.22, 1.62, T, 'Porcelain', .6); dish(.62, 1.46, T, .115); m.tube([(.55, 1.40, T+.020), (.70, 1.52, T+.022)], [.004, .004], 5, 'Chrome'); m.tube([(.58, 1.50, T+.019), (.71, 1.42, T+.021)], [.004, .006], 5, 'Chrome'); m.lathe([(.03, T+.010), (.035, T+.020), (.01, T+.032)], 7, 'Bark', (.655, 1.50))
    for i, (x, y, a) in enumerate(((1.00, 1.44, .3), (1.015, 1.45, -.12), (.985, 1.46, .55))): m.xf = Matrix.Translation((x, y, T+.0025*i))@RZ(a); m.box(-.105, .105, -.145, .145, 0, .0024, ('Paper', 'PageText', 'BookBlue')[i])
    m.xf = Matrix(); m.lathe([(.032, T), (.033, T+.15), (.013, T+.19), (.012, T+.235), (.014, T+.24), (.001, T+.241)], 10, 'BottleGlass', (1.27, 1.40)); add(m, 'House_Table_Things')
    # the television on its cabinet; the screen is a part of its own
    X, Y = .48, .36; m = M(); xf = Matrix.Translation((X, Y, 0))@RZ(pi); shell(m, xf, -.62, .62, -.25, .27, .07, .44, 'Wood', (0,), (.26,)); m.xf = xf; m.box(-.65, .65, -.28, .29, .44, .47, 'Wood', True); legs4(m, -.58, .58, -.22, .24, .07, .05)
    m.box(-.50, -.08, -.22, .14, .272, .355, 'DashPlastic'); m.box(-.46, -.22, -.228, -.21, .315, .335, 'Rubber'); m.box(-.17, -.11, -.226, -.21, .30, .325, 'Chrome')              # video recorder
    for i in range(7): x = .06+i*.032; m.box(x, x+.027, -.17, .02, .272, .272+R.choice((.105, .105, .108)), R.choice(('DashPlastic', 'BookRed', 'BookBlue', 'Paper')))
    for i in range(4): m.box(.10+R.uniform(0, .02), .30, -.18, -.06+R.uniform(0, .02), .092+i*.027, .092+i*.027+.025, R.choice(('DashPlastic', 'BookRed', 'BookGreen')))
    z0, w, h = .485, .50, .66; m.prism([(-w, z0), (w, z0), (w, z0+h), (-w, z0+h)], -.20, -.17, 'Y', 'Wood', [[(-.455, z0+.075), (.275, z0+.075), (.275, z0+.61), (-.455, z0+.61)]]); m.box(-w, w, -.17, .10, z0, z0+.03, 'Wood', True); m.box(-w, w, -.17, .10, z0+h-.03, z0+h, 'Wood', True)
    for x in (-w, w-.03): m.box(x, x+.03, -.17, .10, z0, z0+h, 'Wood')
    m.rings([[(-w+.02, .10, z0+.02), (w-.02, .10, z0+.02), (w-.02, .10, z0+h-.02), (-w+.02, .10, z0+h-.02)], [(-.30, .30, z0+.10), (.30, .30, z0+.10), (.30, .30, z0+.52), (-.30, .30, z0+.52)]], 'DashPlastic')
    for a in ((-.455, .275, z0+.075, z0+.095), (-.455, .275, z0+.590, z0+.61)): m.box(a[0], a[1], -.205, -.150, a[2], a[3], 'DashPlastic')
    for a in ((-.455, -.435), (.255, .275)): m.box(a[0], a[1], -.205, -.150, z0+.075, z0+.61, 'DashPlastic')
    m.box(-.44, .26, -.150, -.140, z0+.09, z0+.60, 'Rubber'); m.box(.305, .475, -.206, -.19, z0+.075, z0+.61, 'DashPlastic')
    for z in (.50, .40): o = m.xf; m.xf = xf@Matrix.Translation((.39, -.206, z0+z))@Matrix.Rotation(pi/2, 4, 'X'); m.lathe([(.040, 0), (.040, .008), (.028, .012), (.026, .030), (.001, .031)], 14, 'Chrome'); m.box(-.004, .004, -.026, .026, .028, .036, 'Rubber'); m.xf = o
    for i in range(9): m.box(.325, .455, -.211, -.204, z0+.10+i*.024, z0+.112+i*.024, 'Rubber', True)
    m.box(-w+.05, -w+.20, -.207, -.199, z0+.028, z0+.048, 'Chrome'); m.lathe([(.055, z0+h), (.052, z0+h+.022), (.02, z0+h+.034), (.001, z0+h+.034)], 12, 'DashPlastic', (.02, -.02))
    for s, l, a in ((-1, .52, .62), (1, .44, .85)): m.tube([(.02+s*.02, -.02, z0+h+.030), (.02+s*l*sin(a), -.02+.05*s, z0+h+.030+l*cos(a))], [.0035, .0022], 5, 'Chrome')
    add(m, 'House_TV')
    n0, n1 = 18, 14; vs = []; uv = []
    for j in range(n1+1):
        for i in range(n0+1): u, v = i/n0, j/n1; a, b = 2*u-1, 2*v-1; vs.append((X+.09-a*.345, Y+.158+.030*(1-a*a)*(1-b*b)+.012*(1-(a*a+b*b)/2), z0+.3425+b*.2475)); uv.append((u, v))
    fs = [[j*(n0+1)+i, (j+1)*(n0+1)+i, (j+1)*(n0+1)+i+1, j*(n0+1)+i+1] for j in range(n1) for i in range(n0)]; me = sheet('House_TV_Screen', vs, fs, uv, 'TVScreen'); me.update()
    if sum(p.normal.y for p in me.polygons) < 0: me.flip_normals()
    for p in me.polygons: p.use_smooth = True
    O.append(obj(me))
    # side table with the lamp
    m = M(); m.box(-.22, .22, -.22, .22, .50, .53, 'Wood', True); legs4(m, -.19, .19, -.19, .19, .50, .04); m.box(-.17, .17, -.17, .17, .18, .20, 'Wood', True); lay(m, -.02, 0, .20, .4, .035, .24, 'BookRed', R); lay(m, .0, .01, .236, -.2, .028, .22, 'Leather', R); add(m, 'House_Side_Table', 2.10, 3.0)
    m = M(); m.lathe([(.075, .53), (.078, .545), (.045, .56), (.070, .62), (.085, .69), (.060, .76), (.022, .80), (.018, .86), (.001, .86)], 14, 'Porcelain', (2.12, 3.02)); add(m, 'House_Lamp')
    m = M(); n = 16; pt = lambda r, z: [(2.12+r*(1+.012*(i % 2))*cos(2*pi*i/n), 3.02+r*(1+.012*(i % 2))*sin(2*pi*i/n), z) for i in range(n)]; m.rings([pt(.175, .83), pt(.180, .835), pt(.115, 1.08), pt(.110, 1.08), pt(.170, .84)], 'LampShade'); add(m, 'House_Lamp_Shade')
    # curtains, a hand's breadth apart. uv: one picture across both, so that a shadow can cross them
    x0, x1, z0, z1 = WIN[0]-.16, WIN[1]+.16, .70, 2.20
    for name, a, b in (('House_Curtain_L', x0, (x0+x1)/2-.035), ('House_Curtain_R', (x0+x1)/2+.02, x1)):
        n, k = 90, 10; vs = []; uv = []
        for j in range(k+1):
            v = j/k; z = z1+(z0-z1)*v
            for i in range(n+1): u = i/n; g = .55+.45*v; x = a+(b-a)*(u+.012*sin(v*3+u*5)*v); vs.append((x, .115+.030*g*sin(u*2*pi*9.5+.5*sin(u*13)+v*.5)+.010*sin(u*41+v*2), z+.006*sin(u*60)*(j == k))); uv.append(((x1-x)/(x1-x0), 1-v))
        me = sheet(name, vs, [[j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i] for j in range(k) for i in range(n)], uv, 'Curtain')
        if sum(p.normal.y for p in me.polygons) < 0: me.flip_normals()
        for p in me.polygons: p.use_smooth = True
        O.append(obj(me))
    m = M(); m.tube([(x0-.10, .125, 2.215), (x1+.10, .125, 2.215)], [.013, .013], 8, 'Iron')
    for x in (x0-.10, x1+.10): m.lathe([(.001, 2.19), (.024, 2.205), (.026, 2.22), (.001, 2.242)], 8, 'Iron', (x, .125))
    for x in (x0-.03, x1+.03): m.box(x-.008, x+.008, 0, .125, 2.205, 2.222, 'Iron')
    for i in range(20): x = x0+(x1-x0)*(i+.5)/20; m.tube([(x, .125+.019*cos(a), 2.215+.019*sin(a)) for a in [2*pi*k/8 for k in range(9)]], [.003]*9, 4, 'Iron')
    for i in range(12): x = WIN[0]+.09+i*.115; cushion(m, x, x+.085, .035, .095, .14, .70, 'Enamel', .02, i)       # radiator
    m.tube([(WIN[0]+.04, .065, .16), (WIN[1]-.02, .065, .16)], [.012, .012], 6, 'Iron'); add(m, 'House_Window_Things')
    # bookshelf on the wall towards the hall
    m = M(); xf = Matrix.Translation((-1.70+.27, 3.38, 0))@RZ(pi/2); shell(m, xf, -.46, .46, 0, .27, .06, 1.72, 'Wood', (), (.44, .84, 1.24)); m.xf = xf; m.box(-.49, .49, -.02, .27, 1.72, 1.75, 'Wood', True); m.box(-.46, .46, .0, .26, 0, .07, 'Wood', True)
    for z in (.082, .452, .852, 1.252): m.xf = xf; shelf_of_books(m, -.43, .43 if z < 1 else .12, .03, z, .33, R)
    m.xf = xf; m.lathe([(.05, 1.252), (.075, 1.30), (.06, 1.40), (.028, 1.45), (.034, 1.48)], 10, 'Porcelain', (.29, .13)); add(m, 'House_Bookshelf')
    # wall clock over the television. It stands at thirteen minutes to twelve; the second hand is a part of its own
    m = M(); m.xf = Matrix.Translation((.48, 0, 1.86))@Matrix.Rotation(-pi/2, 4, 'X')@RZ(pi); m.lathe([(.165, 0), (.170, .012), (.160, .034), (.146, .038), (.142, .024), (.001, .024)], 24, 'Wood'); m.lathe([(.143, .022), (.143, .026), (.001, .026)], 24, 'PetalPale')
    for i in range(12): a = 2*pi*i/12; o = m.xf; m.xf = o@RZ(a); m.box(-.004, .004, .112 if i % 3 else .102, .132, .026, .0285, 'Feather'); m.xf = o
    for a, l, w in ((radians(353.5), .070, .0055), (radians(282), .104, .004)): o = m.xf; m.xf = o@RZ(-a); m.box(-w, w, -.016, l, .029, .0315, 'Feather'); m.xf = o
    add(m, 'House_Clock'); m = M(); m.xf = Matrix.Rotation(-pi/2, 4, 'X')@RZ(pi); m.box(-.0016, .0016, -.028, .112, 0, .0015, 'ToyRed'); m.lathe([(.007, -.001), (.007, .004), (.001, .004)], 8, 'Feather'); m.xf = Matrix(); add(m, 'House_Clock_Second', .48, .0335, 1.86)
    # pictures
    m = M(); frame0(m, Matrix.Translation((-1.05, 0, 1.62))@RZ(pi)@Matrix.Rotation(radians(2.5), 4, 'Y'), .42, .52, 'Stone', 'Grass', .38); frame0(m, Matrix.Translation((-.52, 0, 1.74))@RZ(pi), .26, .32, 'PetalPale', 'Leather', .5); frame0(m, Matrix.Translation((3.6, 2.35, 1.66))@RZ(-pi/2), .62, .46, 'Fieldstone', 'Dirt', .42); frame0(m, Matrix.Translation((3.6, 1.62, 1.58))@RZ(-pi/2)@Matrix.Rotation(radians(-3), 4, 'Y'), .28, .36, 'PetalPale', 'CoatWool', .55)
    frame0(m, Matrix.Translation((-3.25, 2.85, 1.62)), .34, .40, 'Paper', 'Paper', .5); m.xf = Matrix.Translation((-3.25, 2.838, 1.62))
    for s, z in (('BLESS', .075), ('THIS', .005), ('HOUSE', -.065)): text(m, s, .062, 0, 0, z, .0012, 'BookRed')
    m.xf = Matrix(); add(m, 'House_Pictures')
    # kitchen: units along the back wall
    m = M(); xf = Matrix.Translation((0, 5.20, 0)); K = 'Wood'
    shell(m, xf, 1.32, 3.6, 0, .6, .10, .87, K, (2.36, 2.98)); m.xf = xf; m.box(1.32, 3.6, .05, .6, 0, .10, 'Wood', True); basin(m, 1.55, 2.25, .10, .50, .905, .17)
    for a in ((1.30, 1.532, -.03, .6), (2.268, 3.6, -.03, .6), (1.532, 2.268, -.03, .082), (1.532, 2.268, .518, .6)): m.box(*a, .87, .905, 'Pavement', True)
    m.tube([(1.90, .555, .905), (1.90, .555, 1.12), (1.90, .52, 1.17), (1.90, .42, 1.17), (1.90, .39, 1.13)], [.013, .012, .012, .011, .010], 8, 'Chrome')
    for x in (1.80, 2.0): m.lathe([(.014, .905), (.014, .95), (.026, .955), (.026, .975), (.001, .98)], 8, 'Chrome', (x, .555))
    for a, b, l in ((1.34, 1.84, True), (1.86, 2.34, False), (2.38, 2.96, True), (3.0, 3.58, False)):
        for z0, z1 in ((.12, .68), (.70, .85)):
            m.box(a, b, -.024, 0, z0, z1, K); m.box(a+.05, b-.05, -.034, -.02, z0+.04, z1-.04, K); x = (b-.05 if l else a+.05) if z0 < .5 else (a+b)/2; grip(m, x, -.030, (z0+z1)/2, .045, 'Iron', z0 < .5)
    shell(m, Matrix.Translation((0, 5.48, 0)), 2.42, 3.6, 0, .32, 1.46, 2.12, K, (3.0,), (1.78,)); m.xf = Matrix.Translation((0, 5.48, 0))
    for a, b in ((2.44, 2.98), (3.02, 3.58)): m.box(a, b, -.022, 0, 1.48, 2.10, K); m.box(a+.06, b-.06, -.032, -.02, 1.54, 2.04, K); grip(m, b-.05 if a < 3 else a+.05, -.028, 1.62, .04, 'Iron', True)
    m.xf = Matrix(); m.prism([(.70, .905), (3.6, .905), (3.6, 1.46), (KWIN[1]+.07, 1.46), (KWIN[1]+.07, 1.13), (KWIN[0]-.07, 1.13), (KWIN[0]-.07, 1.46), (.70, 1.46)], 5.785, 5.80, 'Y', 'WallTiles')
    # cooker
    m.box(.72, 1.30, 5.22, 5.80, .03, .88, 'Enamel'); m.box(.72, 1.30, 5.20, 5.80, .88, .90, 'Iron', True); m.box(.72, 1.30, 5.76, 5.80, .90, 1.02, 'Enamel'); m.box(.78, 1.24, 5.195, 5.225, .16, .66, 'Iron'); m.box(.84, 1.18, 5.188, 5.20, .26, .54, 'DashPlastic'); m.tube([(.80, 5.17, .69), (1.22, 5.17, .69)], [.010, .010], 6, 'Chrome')
    for x in (.82, 1.20): m.box(x-.008, x+.008, 5.17, 5.20, .682, .698, 'Chrome')
    for i in range(5): m.xf = Matrix.Translation((.80+i*.105, 5.215, .785))@Matrix.Rotation(pi/2, 4, 'X'); m.lathe([(.020, 0), (.019, .022), (.001, .023)], 10, 'DashPlastic')
    m.xf = Matrix()
    for x in (.87, 1.15):
        for y in (5.36, 5.62): m.lathe([(.085, .90), (.085, .906), (.060, .908), (.058, .904), (.001, .904)], 14, 'Iron', (x, y)); [m.tube([(x+.09*cos(a), y+.09*sin(a), .918), (x-.09*cos(a), y-.09*sin(a), .918)], [.005, .005], 5, 'Iron') for a in (.785, 2.356)]
    m.lathe([(.085, .922), (.095, .94), (.088, 1.02), (.050, 1.065), (.012, 1.075), (.014, 1.095), (.001, 1.10)], 14, 'Chrome', (1.15, 5.62)); m.tube([(1.10, 5.55, .99), (1.05, 5.49, 1.04), (1.035, 5.475, 1.06)], [.018, .013, .010], 7, 'Chrome'); m.tube([(1.20, 5.56, 1.05), (1.19, 5.57, 1.15), (1.11, 5.67, 1.15), (1.10, 5.68, 1.05)], [.007, .009, .009, .007], 6, 'Rubber')
    m.box(.70, 1.32, 5.46, 5.80, 1.60, 1.70, 'Enamel'); m.prism([(5.52, 1.70), (5.80, 1.70), (5.80, 2.5), (5.62, 2.5)], .82, 1.20, 'X', 'Enamel'); m.box(.84, 1.02, 5.50, 5.58, 1.594, 1.602, 'LampGlass')
    # on the worktop
    dish(2.55, 5.45, .905, .12); dish(2.555, 5.452, .915, .12); dish(2.55, 5.448, .925, .115); mug(2.80, 5.50, .905, 'BookBlue', 2.4); mug(2.92, 5.42, .905, 'Porcelain', 4.0)
    m.box(3.15, 3.48, 5.50, 5.70, .905, 1.09, 'Chrome'); m.box(3.18, 3.45, 5.55, 5.58, 1.088, 1.094, 'Rubber'); m.box(3.18, 3.45, 5.62, 5.65, 1.088, 1.094, 'Rubber'); m.lathe([(.05, .905), (.052, 1.07), (.030, 1.09), (.031, 1.11), (.001, 1.112)], 12, 'BottleGlass', (1.42, 5.70))
    add(m, 'House_Kitchen')
    m = M()                                       # fridge
    cushion(m, .06, .66, 5.22, 5.78, .04, 1.56, 'Enamel', .05, 1); m.box(.055, .665, 5.205, 5.24, 1.10, 1.108, 'Rubber', True); m.box(.10, .62, 5.195, 5.225, 1.13, 1.50, 'Enamel'); m.box(.10, .62, 5.195, 5.225, .10, 1.08, 'Enamel')
    for z in (1.16, .80): m.tube([(.145, 5.20, z), (.145, 5.165, z+.015), (.145, 5.165, z+.19), (.145, 5.20, z+.205)], [.009]*4, 6, 'Chrome')
    for x, z, w, h, k, a in ((.40, .92, .10, .14, 'Paper', .06), (.50, .74, .08, .08, 'PetalPale', -.1), (.30, .78, .07, .10, 'PageText', .1)): m.xf = Matrix.Translation((x, 5.194, z))@Matrix.Rotation(a, 4, 'Y'); m.box(-w/2, w/2, -.0015, .001, -h/2, h/2, k); m.box(-.01, .01, -.006, 0, h/2-.02, h/2, 'ToyRed')
    m.xf = Matrix(); add(m, 'House_Fridge')
    m = M(); m.box(-.42, .42, -.34, .34, .71, .745, 'Wood', True); legs4(m, -.38, .38, -.30, .30, .71, .055); m.box(-.36, .36, -.28, .28, .62, .71, 'Wood', True); o = m.xf; dish(-.12, -.08, .745, .12); mug(.12, .05, .745, 'BookGreen', 1); m.lathe([(.03, .745), (.032, .80), (.018, .835), (.020, .845), (.001, .846)], 8, 'Porcelain', (.02, .20)); add(m, 'House_Dining_Table', -.95, 4.85)
    for i, (x, y, a) in enumerate(((-.98, 4.36, pi+.12), (-.30, 5.02, -pi/2-.5))): m = M(); chair0(m, Matrix()); add(m, f'House_Chair_{i+1}', x, y, 0, a)
    # hall: coats, telephone, mat
    m = M(); m.box(-.55, .55, 0, .025, 1.70, 1.80, 'Wood', True)
    for x in (-.42, -.14, .14, .42): m.tube([(x, .02, 1.745), (x, .075, 1.735), (x, .095, 1.765)], [.009, .008, .008], 6, 'Iron')
    add(m, 'House_Coat_Rack', -3.05, 1.45); O.append(place(coat('House_Coat_1', 14, 1.05), -3.05+.14, 1.45+.075, 1.76, pi)); O.append(place(coat('House_Coat_2', 27, .86, .86), -3.05-.42, 1.45+.075, 1.76, pi+.05))
    m = M(); m.box(-.24, .24, -.30, 0, .70, .73, 'Wood', True); legs4(m, -.21, .21, -.28, -.02, .70, .035); m.box(-.21, .21, -.28, -.02, .60, .70, 'Wood', True); m.box(-.10, .10, -.25, -.07, .73, .775, 'Rubber'); m.prism([(-.25, .775), (-.07, .775), (-.10, .82), (-.17, .82)], -.09, .09, 'X', 'Rubber')
    m.tube([(-.115, -.13, .845), (-.10, -.13, .862), (0, -.13, .868), (.10, -.13, .862), (.115, -.13, .845)], [.026, .016, .013, .016, .026], 9, 'Rubber'); o = m.xf; m.xf = Matrix.Translation((0, -.205, .795))@Matrix.Rotation(radians(42), 4, 'X'); m.lathe([(.048, 0), (.046, .006), (.016, .007), (.016, .012), (.001, .012)], 14, 'Chrome'); m.xf = o
    m.tube([(.10, -.09, .75), (.17, -.05, .738), (.20, -.02, .70), (.20, -.012, .30), (.17, -.01, .05)], [.004]*5, 5, 'Rubber'); m.box(-.21, -.12, -.24, -.10, .73, .738, 'Paper'); add(m, 'House_Telephone', -3.25, 2.85)
    m = M(); m.box(-.24, .24, -.40, .40, 0, .016, 'Carpet'); add(m, 'House_Doormat', -4.45, 2.15, 0, radians(-2))
    # his own legs on the sofa, seen when he looks down. Pivot on the floor under his eyes; he looks along -Y
    m = M(); D = 'Denim'
    m.rings([[(w*cos(2*pi*i/16), y+d*sin(2*pi*i/16), z) for i in range(16)] for z, w, d, y in ((.40, .17, .13, .05), (.50, .18, .14, .05), (.64, .175, .125, .07), (.80, .185, .12, .10), (.93, .20, .11, .13))], 'Leather')
    for s in (-1, 1): m.tube([(s*.085, .02, .525), (s*.105, -.16, .54), (s*.135, -.34, .55), (s*.150, -.45, .535), (s*.152, -.49, .47), (s*.150, -.47, .34), (s*.150, -.45, .18), (s*.152, -.445, .085)], [.085, .083, .075, .068, .064, .058, .054, .058], 12, D); m.rings([[(s*.155+x*k, y, z) for x, y, z in loop0(-.045, .045, -.63, -.37, z, .04)] for z, k in ((.0, 1), (.03, 1.05), (.06, .95), (.085, .55))], 'Plush')
    O.append(obj(soft(m.mesh('House_Legs'), D, 'Leather', 'Plush'), loc=(SEAT[0], SEAT[1], 0)))
    export('House_Things', O)

def house_remote():                              # pivot in the middle; the end that points at the television is -Y
    m = M(); m.rings([loop0(-.023, .023, -.082, .082, -.011, .008), loop0(-.024, .024, -.083, .083, 0, .009), loop0(-.021, .021, -.080, .080, .011, .008)], 'DashPlastic'); m.box(-.012, .012, -.084, -.080, -.006, .004, 'Rubber')
    m.lathe([(.006, .010), (.006, .0145), (.001, .015)], 8, 'ToyRed', (-.011, -.062))
    for j in range(5):
        for i in range(3): m.box(-.016+i*.0115, -.007+i*.0115, -.044+j*.020, -.032+j*.020, .010, .0135, 'Paper' if j < 3 else 'Chrome')
    export('Remote', [obj(m.mesh('Remote'))])

# ---------------------------------------------------------------- the man at the door
# Seen for half a second, against the light. A big man, hunched, hood up, in a black mask that shows only his eyes. He has no mouth, and his eyes are narrow and half
# under the lids: round eyes, bare lips or an open palm held up make him funny. Unlike the devil's, his hood is never empty.
# Feet at z 0, faces -Y, his right is -X. Intruder_Arm_R (pivot at the shoulder) holds the crowbar over his head, Intruder_Arm_L goes for the player's collar.
def cloth_tube(m, pts, rad, seed, mat, n=20, k=5, amp=.07):      # a sleeve or a trouser leg: a smooth line through the points, with creases that gather where it bends
    pts = [V(p) for p in pts]; Q = [pts[0]*2-pts[1]]+pts+[pts[-1]*2-pts[-2]]; rr = [rad[0]]+list(rad)+[rad[-1]]; P, r = [], []
    cr = lambda a, b, c, d, t: ((b*2)+(c-a)*t+(a*2-b*5+c*4-d)*t*t+(b*3-a-c*3+d)*t**3)*.5
    for i in range(1, len(Q)-2):
        for t in [j/k for j in range(k)]+([1] if i == len(Q)-3 else []): P.append(cr(*Q[i-1:i+3], t)); r.append(cr(*rr[i-1:i+3], t))
    out = []
    for j, p in enumerate(P):
        d = (P[min(j+1, len(P)-1)]-P[max(j-1, 0)]).normalized(); u = d.cross(V((.31, .95, .05))).normalized(); w = d.cross(u); a_, b_ = P[max(j-2, 0)], P[min(j+2, len(P)-1)]
        bent = min(1, (p-(a_+b_)/2).length/.012) if 1 < j < len(P)-2 else 0; ring = []
        for i in range(n):
            a = 2*pi*i/n; f = amp*(.9*noise.noise(V((cos(a)*1.3+seed, sin(a)*1.3, j*.55)))+(.25+.75*bent)*.55*sin(j*2.1+1.4*sin(a+seed)+seed)); ring.append(p+(cos(a)*u+sin(a)*w)*r[j]*(1+f))
        out.append(ring)
    m.rings(out, mat)
def slab(m, g, th, mat):                         # a sheet of cloth or skin with a thickness. g: rows of points on its front; th: which way and how far its back lies
    q, v = len(g[0]), len(g); top = [V(p) for r in g for p in r]; n = len(top); F = [[j*q+i, j*q+i+1, (j+1)*q+i+1, (j+1)*q+i] for j in range(v-1) for i in range(q-1)]; F += [[i+n for i in f[::-1]] for f in F]
    B = list(range(q))+[j*q+q-1 for j in range(1, v)]+[(v-1)*q+i for i in range(q-2, -1, -1)]+[j*q for j in range(v-2, 0, -1)]; m.add(top+[p+V(th) for p in top], F+[[B[(i+1) % len(B)], B[i], B[i]+n, B[(i+1) % len(B)]+n] for i in range(len(B))], mat)

def intruder():
    C = 'CoatWool'; HEAD, ARM_R, ARM_L = V((0, -.215, 1.735)), V((-.245, -.085, 1.445)), V((.245, -.085, 1.445)); pw = lambda c, k: abs(c)**k*(1 if c > 0 else -1)
    # the coat: long, heavy, bent forward from the hips. (height, half width, half depth, how far back the spine is)
    SHAPE = [(.70, .238, .182, .085), (.80, .232, .172, .075), (.96, .220, .160, .050), (1.10, .232, .168, .015), (1.24, .256, .180, -.020), (1.35, .272, .182, -.050), (1.44, .262, .170, -.080), (1.51, .215, .150, -.105), (1.57, .150, .128, -.130), (1.63, .105, .105, -.155)]
    def S(a, z, off=0):                           # its surface: a goes round, -pi/2 is the front
        w, d, y = (curve([(s[0], s[k]) for s in SHAPE], z) for k in (1, 2, 3)); x, yy = w*pw(cos(a), .82), d*pw(sin(a), .82); low = max(0, min(1, (1.30-z)/.5)); belt = math.exp(-((z-.98)/.09)**2)
        f = (.004+.010*low)*(sin(5*a+1.1+z*3)+.6*sin(9*a-z*5))*(.35+low)+.020*noise.noise(V((x*7, yy*7+4, z*13)))+.007*belt*sin(z*105+3*sin(a*2))+.006*sin(z*42+abs(x)*30)*math.exp(-((z-1.33)/.10)**2)
        if sin(a) < 0 and z < 1.60: f += .008*max(0, min(1, (.034-x)/.006))*max(0, min(1, (x+.040)/.012))                # the flap over the zip
        return V((x+(f+off)*cos(a), y+yy+(f+off)*sin(a), z))
    n, k = 72, 46; m = M(); rs = [[S(-pi/2+2*pi*i/n, .70+.93*j/k) for i in range(n)] for j in range(k+1)]; c = V((0, .085, .73)); m.rings([[c+(p-c)*.90+V((0, 0, .05)) for p in rs[0]]]+rs, C)
    for s in (-1, 1): slab(m, [[S(-pi/2+s*(.42+.62*u/8), .985-.075*v/3-.012*(u/8), .010+.004*(v == 3)) for u in range(9)] for v in range(4)], (0, .012, 0), C)                                      # pocket flaps
    q_ = [2*pi*i/56 for i in range(56)]; m.rings([[(sin(q)*w*(1+.05*noise.noise(V((sin(q)*2, cos(q)*2, j*.6)))), -.135-cos(q)*d+.004*sin(5*q+j), z-.030*cos(q)+.012*sin(q+.6)+.016*noise.noise(V((sin(q)*3, cos(q)*3+5, j*.8)))) for q in q_] for j, (w, d, z) in enumerate(((.095, .090, 1.500), (.150, .112, 1.505), (.158, .120, 1.530), (.152, .122, 1.552), (.140, .121, 1.572), (.137, .119, 1.584), (.128, .115, 1.604), (.110, .106, 1.618), (.092, .095, 1.600)))], C)      # the foot of the hood, lying in folds round his neck: he has none to see
    o = obj(m.mesh('coat')); wrap(o, (C,), 0, -.03, .24); coat_ = o.data; bpy.data.objects.remove(o)
    m = M()
    for s, y0, y1 in ((-1, -.26, -.30), (1, .16, .30)):        # a long step forward
        cloth_tube(m, [(s*.100, .060, .90), (s*.125, (y0+.04)*.45, .68), (s*.138, y0, .49), (s*.142, (y0+y1)/2+.03, .30), (s*.144, y1+.02, .10)], [.118, .110, .092, .086, .082], 3+s, 'Denim')
        m.rings([loop0(s*.144-.056, s*.144+.056, y1-.20+q, y1+.105-q*.1, z, .045) for z, q in ((0, 0), (.035, 0), (.075, .05), (.12, .11), (.16, .12))], 'Leather')
    body = merge('Intruder_Body', coat_, soft(m.mesh('legs'), 'Denim', 'Leather'))

    # head: black wool drawn tight over a heavy brow and jaw, and two slits
    h = M(); UP = .575; EYE = .0315
    def skin0(a, t):
        z = -.125+.265*t; w = curve([(0, .050), (.10, .062), (.3, .074), (.55, .079), (.75, .077), (.9, .056), (1, .010)], t); d = curve([(0, .062), (.12, .084), (.3, .091), (.55, .098), (.75, .096), (.9, .067), (1, .012)], t); x, y = w*pw(cos(a), .92), d*sin(a); f = max(0, -sin(a)); g = lambda v, c, b: math.exp(-((v-c)/b)**2)
        y -= .012*f**6*g(t, .46, .110)+.0135*f**2*g(t, .628+.75*max(0, abs(x)-.012), .036)*(1-.45*g(x, 0, .007))*(1-max(0, min(1, (abs(x)-.040)/.030)))+.005*f**5*g(t, .13, .07); y += .012*g(abs(x), EYE-.002, .021)*g(t, UP-.004, .046)*f**2+.004*g(abs(x), .046, .016)*g(t, .32, .09)*f
        return V((x, y, z))
    N1, N2 = 72, 60; h.rings([[skin0(2*pi*i/N1, j/N2) for i in range(N1)] for j in range(N2+1)], 'Knit'); h.rings([[(w*cos(2*pi*i/20), y+w*1.03*sin(2*pi*i/20), z) for i in range(20)] for z, w, y in ((-.23, .070, .045), (-.15, .062, .022), (-.10, .056, .008))], 'Knit')
    front = lambda x, t: skin0(-math.acos(max(-1, min(1, pw(x/.079, 1/.92)))), t)
    for s in (-1, 1):
        c = front(s*EYE, UP)+V((0, -.0042, 0)); L = 12; tilt = lambda u: .0036*u; at = lambda u, z, y: c+V((s*.0195*u, -y+.0045*max(0, u)**2, z+tilt(u)))      # u: -1 at the nose, 1 at the temple, where the slit is higher
        us = [-1+2*i/L for i in range(L+1)]; arc = lambda u, p=2.4: max(0, 1-abs(u)**p); bulge = lambda u: .0035+.0030*arc(u, 2)
        slab(h, [[at(u, .0013*arc(u, 4)+(.0068*arc(u)+.0010)*(1-v), bulge(u)-.0010*(1-v)) for u in us] for v in (0, .5, 1)], (0, .005, 0), 'Skin')          # upper lid, heavy
        slab(h, [[at(u, -.0039*arc(u)-(.0052*arc(u)+.0010)*v, bulge(u)-.0012-.0010*v) for u in us] for v in (0, .5, 1)], (0, .005, 0), 'Skin')                  # lower lid
        e = at(0, -.0014, -.0085); b = .0140; ball = lambda q, r: e+V((b*sin(r)*cos(q), -b*cos(r), b*sin(r)*sin(q))); h.rings([[ball(2*pi*i/18, pi*j/12) for i in range(18)] for j in range(1, 12)], 'Bone')
        h.rings([[e+V((r*cos(2*pi*i/16), -b-y, r*sin(2*pi*i/16)+.0004)) for i in range(16)] for r, y in ((.0052, -.0022), (.0049, .0002), (.0028, .0008))], 'Feather')
        rim = [at(1.10*cos(q), (.0074 if sin(q) > 0 else .0094)*sin(q), .0030) for q in [2*pi*i/22 for i in range(23)]]; h.tube(rim, [.0040]*23, 7, 'Knit')
    o = obj(soft(h.mesh('mask'), 'Skin', 'Bone')); wrap(o, ('Knit',), 0, 0, .085); mask = o.data; bpy.data.objects.remove(o)      # wrapped once round: facets of wool under the nose look like lips
    # the hood: rings from inside, round the edge, to the back of his head. (how far back, half width, up, down)
    H = [(.030, .078, .112, .150), (-.045, .088, .124, .172), (-.092, .092, .124, .182), (-.103, .098, .131, .189), (-.094, .107, .143, .197), (-.055, .117, .158, .207), (-.005, .123, .168, .217), (.045, .122, .168, .222), (.090, .110, .152, .212), (.125, .082, .118, .172), (.147, .032, .050, .080)]
    def edge(r, q):
        y, w, up, dn = r; deep = H.index(r)/len(H); x, z = w*pw(sin(q), .9), (up if cos(q) > 0 else dn)*cos(q); f = .012*noise.noise(V((x*16, y*16+7, z*16)))+.005*sin(q*6+y*70)*deep; k_ = 1+f/.12
        return V((x*k_, y-.040*cos(q)+.012*(1-cos(2*q))*(deep < .5), z*k_))
    m = M(); m.rings([[edge(r, 2*pi*i/44) for i in range(44)] for r in H], C); o = obj(m.mesh('hood')); wrap(o, (C,), 0, .02, .12); hood_ = o.data; bpy.data.objects.remove(o); head = merge('Intruder_Head', mask, hood_)

    def glove(w, d, u, s, open_):                 # a leather hand at the wrist w, pointing along d, its back towards u
        d, u = V(d).normalized(), V(u); u = (u-d*u.dot(d)).normalized(); r = d.cross(u); at = lambda a, b, c: V(w)+r*a+d*b+u*c; T = [([at(0, -.04, 0), at(0, .02, 0), at(0, .065, 0)], [.034, .038, .042])]
        for i, q in enumerate((-.030, -.010, .010, .030)):
            l = (.070, .082, .078, .062)[i]
            if open_: T.append(([at(q*1.0, .05, .002), at(q*1.55, .098, .012+.004*(i % 2)), at(q*2.0, .100+l*(.50+.10*(i % 2)), .002), at(q*2.05, .096+l*.74, -.036)], [.0175, .0145, .0128, .0098]))      # about to close: a claw, not a wave
            else: T.append(([at(q*.9, .05, .004), at(q, .098, .004), at(q, .118, -.022), at(q, .100, -.052), at(q, .068, -.050)], [.0195, .0170, .0160, .0150, .012]))
        T.append(([at(-s*.028, .012, -.008), at(-s*.056, .050, -.026), at(-s*.050, .086, -.054)] if open_ else [at(-s*.026, .020, -.010), at(-s*.046, .060, -.030), at(-s*.018, .096, -.060)], [.021, .0170, .0130])); return melt(T, 'Leather', .004, 1100)
    def arm(name, E, W, g, seed, *more):          # shoulder at the origin
        side = -1 if E.x < 0 else 1; f = (W-E).normalized(); u = E.normalized(); a = M(); cloth_tube(a, [V((-side*.075, .02, -.020)), V((-side*.01, 0, .004)), E*.45+V((0, 0, .004)), E-u*.045, E+(f-u).normalized()*-.012, E+f*.050, E.lerp(W, .6), W-f*.012], [.096, .102, .090, .078, .076, .073, .064, .058], seed, C, amp=.09)
        a.tube([W-f*.034, W-f*.020, W-f*.002], [.060, .064, .061], 16, C); return merge(name, soft(a.mesh('a'), C), soft(g, 'Leather'), *more)
    E, W = V((-.200, -.080, .180)), V((-.095, -.040, .425)); f = (W-E).normalized(); g = glove(W, f, (-.3, -1, .1), -1, False)
    at_ = W+f*.085+V((0, .040, .004)); ax = V((.30, .80, .42)).normalized(); b = M(); P = [at_-ax*.10, at_, at_+ax*.30, at_+ax*.50]; b.tube(P+[P[-1]+ax*.045+V((0, .03, -.02)), P[-1]+ax*.055+V((0, .075, -.055)), P[-1]+ax*.02+V((0, .105, -.095))], [.0135, .0135, .0135, .0135, .0135, .012, .006], 6, 'Iron'); b.tube([P[0], P[0]-ax*.03, P[0]-ax*.05+V((0, 0, .02))], [.0135, .013, .006], 6, 'Iron')
    armr = arm('Intruder_Arm_R', E, W, g, 1.7, b.mesh('b'))
    E, W = V((.060, -.120, -.235)), V((-.050, -.350, -.105)); arml = arm('Intruder_Arm_L', E, W, glove(W, (-.10, -1, .42), (.55, .3, 1), 1, True), 4.2)
    export('Intruder', [obj(body), obj(head, loc=HEAD), obj(armr, loc=ARM_R), obj(arml, loc=ARM_L)])
