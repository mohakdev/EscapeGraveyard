"""The missing posters in the mortuary's reception. Run: Blender -b -P make_posters.py -- OUTDIR
The faces are sculpted, photographed with a flash, then printed badly. Poster_Unknown has no face and no date: Unity writes today's on it."""
import bpy, sys, os, random, tempfile
import numpy as np
from math import sin, cos, pi, exp, radians
from mathutils import Vector as V, Matrix
OUT = sys.argv[sys.argv.index('--')+1]; HERE = os.path.dirname(os.path.abspath(__file__)); TMP = tempfile.mkdtemp()
FONT = os.path.join(HERE, '..', '..', 'Assets', 'Fonts', 'IMFeENrm28P.ttf')
W, H = 768, 1024                                # pixels; 0.27 x 0.36 m on the wall
PHOTO = (174, 250, 594, 700)                    # left, top, right, bottom
# name, date, then the face: width, jaw, nose, age, hair (grey level, style), extras
PEOPLE = [('Poster_1', 'Arthur Pike', '2 November 1998', 1.04, 1.10, 1.15, .9, .30, 'short', ('moustache', 'glasses')),
          ('Poster_2', 'Edith Marsh', '17 March 2007', .95, .90, .95, .5, .10, 'bun', ()),
          ('Poster_3', 'Caleb Thorne', '9 June 2016', 1.0, 1.05, 1.05, .25, .05, 'short', ('beard',)),
          ('Poster_4', 'Clara Vane', '21 October 2024', .93, .88, .90, 0, .20, 'long', ())]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 32; sc.view_settings.view_transform = 'Standard'
world = sc.world = bpy.data.worlds.new('w'); world.use_nodes = True; BG = world.node_tree.nodes['Background'].inputs
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .01
def material(name, v, rough=.8, glow=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (v, v, v, 1); b.inputs['Roughness'].default_value = rough
    if glow: b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (v, v, v, 1); b.inputs['Emission Strength'].default_value = 1
    return m
def add(vs, fs, mat, smooth=True):
    me = bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(mat); me.update(); o = bpy.data.objects.new('m', me); sc.collection.objects.link(o); me.shade_smooth() if smooth else None; return o
def rings(rs, mat):
    k = len(rs[0]); n = len(rs); return add([p for r in rs for p in r], [[j*k+i, j*k+(i+1) % k, (j+1)*k+(i+1) % k, (j+1)*k+i] for j in range(n-1) for i in range(k)]+[list(range(k))[::-1], [(n-1)*k+i for i in range(k)]], mat)
def tube(pts, r, mat, n=6):
    pts = [V(p) for p in pts]; rs = []
    for j, p in enumerate(pts): d = (pts[min(j+1, len(pts)-1)]-pts[max(j-1, 0)]).normalized(); u = d.cross(V((.31, .2, .95))).normalized(); w = d.cross(u); q = r[j] if isinstance(r, (list, tuple)) else r; rs.append([p+q*(cos(2*pi*i/n)*u+sin(2*pi*i/n)*w) for i in range(n)])
    return rings(rs, mat)
def ball(c, r, mat, n=20): return rings([[(c[0]+r*sin(pi*j/n)*cos(2*pi*i/n), c[1]+r*sin(pi*j/n)*sin(2*pi*i/n), c[2]-r*cos(pi*j/n)) for i in range(n)] for j in range(1, n)], mat)
def shoot(path, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path); a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]; bpy.data.images.remove(im); return a[..., :3].mean(-1)
def clear(): [bpy.data.objects.remove(o) for o in list(sc.collection.objects) if o != cam]
def portrait(seed, wide, jaw, nose, age, grey, style, extras):      # x sideways, z up, the face looks along -y
    clear(); R = random.Random(seed); g = lambda q, c, w: exp(-((q-c)/w)**2); SKIN, HAIR, DARK, WHITE, COAT, SHIRT = (material(n, v, r) for n, v, r in (('skin', .56, .6), ('hair', .012+.45*grey, .55), ('dark', .006, .2), ('white', .60, .3), ('coat', .035, .9), ('shirt', .55, .8)))
    def shape(t, p):
        dx, du, df = sin(t)*sin(p), -cos(t), sin(t)*cos(p); x, u, f = .073*wide*dx, .112*du+.012, .094*df
        if u < 0: x *= 1-(.30/jaw)*min(1, -u/.10)**1.3; f *= 1+(.06 if df > 0 else -.35)*min(1, -u/.09)
        x *= 1-.10*g(u, .030, .02)*(df > .1)
        if df > .15:
            s_ = min(1, (df-.15)*3); q = abs(x)
            f += 1.25*s_*(nose*(.010*g(q, 0, .008)*g(u, .010, .022)+.024*g(q, 0, .011)*g(u, -.012, .012)+.009*g(q, .012, .007)*g(u, -.016, .008))+.008*g(q, .027, .022)*g(u, .036, .008)-.015*g(q, .030, .013)*g(u, .015, .010)
                 +.007*g(q, .044, .013)*g(u, -.006, .012)-(.006+.009*age)*g(q, .042, .014)*g(u, -.036, .018)+.0062*g(q, 0, .018)*g(u, -.0415, .0045)+.0068*g(q, 0, .015)*g(u, -.0540, .0055)-.0065*g(q, 0, .021)*g(u, -.047, .0022)+.010*g(q, 0, .016)*g(u, -.080, .012)
                 -.004*age*g(q-.5*(-u-.02), .017, .0035)*g(u, -.036, .016)-.0032*age*g(q, .030, .014)*g(u, -.004, .003))
        return V((x, -f, u))
    N_, L_ = 120, 90; rings([[shape(pi*a/L_, 2*pi*b/N_) for b in range(N_)] for a in range(1, L_)], SKIN)
    front = lambda x, u: next((shape(t, p) for t, p in [min(((pi*a/60, pi*b/60) for a in range(8, 53) for b in range(-22, 23)), key=lambda q: (lambda v: (v.x-x)**2+(v.z-u)**2)(shape(*q)))]))
    for sx in (-1, 1):
        c = front(sx*.030*wide, .015); e = V((c.x, c.y+.0085, c.z)); ball(e, .0122, WHITE); ball((e.x+sx*.0002, e.y-.0072, e.z+.0004), .0060, DARK)
        lid = lambda up, r: [(e.x+.0142*cos(a), e.y-.0125*max(.12, sin(a))**.6-.0005, e.z+up*r*sin(a)) for a in [pi*k/14 for k in range(15)]]
        tube(lid(1, .0062), [.0012]+[.0030]*13+[.0012], SKIN, 8); tube(lid(-1, .0052), [.001]+[.0024]*13+[.001], SKIN, 8); tube([(x, y-.0022, z-.0016) for x, y, z in lid(1, .0060)], [.0003]+[.0009]*13+[.0003], DARK, 5)
        P = [front(sx*wide*(.012+.034*k/6), .036+.005*sin(pi*k/6*.8)) for k in range(7)]; tube([(p.x, p.y-.0004, p.z) for p in P], [.0020, .0030, .0032, .0030, .0026, .0020, .0008], HAIR, 6)
        tube([front(sx*.0058, -.0215)+V((0, -.0002, 0)), front(sx*.0085, -.0205)], .0021, DARK, 6)
        rings([[(sx*(.069*wide+h), .006+r*.020*sin(2*pi*i/12), -.004+r*.030*cos(2*pi*i/12)) for i in range(12)] for h, r in ((-.008, .9), (.006, 1), (.011, .85), (.008, .6), (.005, .4))], SKIN)
    tube([front(.024*(k/5-1), -.0472-.0016*abs(k/5-1)**2)+V((0, -.0002, 0)) for k in range(11)], [.0003]+[.0011]*9+[.0003], DARK, 5)
    def hair(lift, low, line, over=0):          # a shell over the skull; line: where it starts on the forehead
        rows = []
        for a in range(1, 70):
            ring = []
            for b in range(110):
                t, p = pi*a/70, 2*pi*b/110; v = shape(t, p); df = sin(t)*cos(p); edge = line+.010*sin(p*3+seed)+(.018 if over and v.x > 0 else 0) if df > .20 else low
                k = max(0, min(1, (v.z-edge)/.016)); strand = .010*sin(p*46+a*.25)+.008*sin(p*23+seed); ring.append(v*(.94+(lift-.94)*k+strand*k)+V((0, .004*k, 0)))
            rows.append(ring)
        rings(rows, HAIR)
    if style == 'short': hair(1.075, -.030, .068-.006*(1-age), 1)
    if style == 'bun': hair(1.07, -.045, .066); [ball((R.uniform(-.004, .004), .030, .150+R.uniform(-.004, .004)), .032, HAIR)]
    if style == 'long':
        hair(1.09, -.05, .064, 1)
        for i in range(80): sx = 1 if i % 2 else -1; q = R.uniform(0, 1); x = sx*(.066+.022*q)*wide; y = R.uniform(-.022, .055); tube([(x*.80, y*.6, .075), (x*1.05, y, .03), (x*1.10+R.uniform(-.004, .004), y-.004, -.05), (x*1.02+R.uniform(-.010, .010), y-.012, -.125-R.uniform(0, .05))], [.006, .0085, .0075, .0015], HAIR, 6)
    if 'beard' in extras or 'moustache' in extras:
        for i in range(2600 if 'beard' in extras else 420):
            if 'beard' in extras and R.random() > .16: x = R.uniform(-.058, .058)*wide; u = R.uniform(-.098, -.028) if abs(x) > .030 else R.uniform(-.100, -.060)
            else: x = R.uniform(-.030, .030); u = -.0345-.0055*abs(x)/.03*1.6+R.uniform(-.004, .004)
            t = np.arccos(max(-1, min(1, -(u-.012)/.112))); s = max(.05, sin(t)); p = np.arcsin(max(-.98, min(.98, x/(.073*wide*(1-(.30/jaw)*min(1, max(0, -u)/.10)**1.3)*s)))); v = shape(t, p); d = V((x*.5+R.uniform(-.006, .006), -.006, -.012)).normalized(); tube([v, v+d*.006, v+d*R.uniform(.009, .015)+V((0, .002, -.002))], [.0010, .0008, .0002], HAIR, 3)
    if 'glasses' in extras:
        for sx in (-1, 1): y = front(sx*.03, .017).y-.013; tube([(sx*.0315+.0205*cos(2*pi*k/24), y, .013+.0175*sin(2*pi*k/24)) for k in range(25)], .0014, DARK, 6); tube([(sx*.052, y, .017), (sx*.073*wide, y+.030, .015), (sx*.076*wide, .004, .012)], .0012, DARK, 5)
        y = front(0, .017).y-.010; tube([(-.011, y+.004, .017), (0, y, .020), (.011, y+.004, .017)], .0013, DARK, 5)
    e = lambda w, d, y, z: [(w*cos(2*pi*i/40), y+d*sin(2*pi*i/40), z) for i in range(40)]
    rings([e(.046, .048, .018, -.20), e(.044, .046, .014, -.12), e(.046, .050, .006, -.075), e(.02, .02, .0, -.05)], SKIN); rings([e(.25, .11, .03, -.40), e(.235, .105, .03, -.27), e(.20, .092, .03, -.215), e(.10, .072, .024, -.170), e(.056, .058, .02, -.142), e(.050, .052, .02, -.138)], COAT)
    for sx in (-1, 1): add([(sx*.006, -.044, -.150), (sx*.050, -.022, -.128), (sx*.056, -.026, -.158), (sx*.022, -.058, -.200)], [[0, 1, 2, 3]], SHIRT, False)
    add([(-1, .6, -1), (1, .6, -1), (1, .6, 1), (-1, .6, 1)], [[0, 1, 2, 3]], material('wall', .30), False)
    for loc, size, power in (((.10, -.75, .22), .12, 9.5), ((-.6, -.5, .1), .5, 2.2)): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); l.data.size = size; l.data.energy = power; l.location = loc; l.rotation_euler = (-V(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
    BG[0].default_value = (1, 1, 1, 1); BG[1].default_value = .10; cam.data.type = 'PERSP'; cam.data.lens = 85; cam.location = (.02, -1.05, .0); cam.rotation_euler = (V((0, 0, -.030))-cam.location).to_track_quat('-Z', 'Y').to_euler(); return shoot(f'{TMP}/face{seed}.png', PHOTO[2]-PHOTO[0], PHOTO[3]-PHOTO[1])
def print_type(lines, rules):                   # black type on white; lines: (text, height in px, centre y, letter spacing), rules: (x0, x1, y)
    clear(); f = bpy.data.fonts.load(FONT, check_existing=True); ink = material('ink', 0, 1, True)
    for s, size, y, gap in lines:
        c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.font = f; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = gap; o = bpy.data.objects.new('t', c); o.location = (W/2, H-y, 0); c.materials.append(ink); sc.collection.objects.link(o)
    for a, b, y in rules: add([(a, H-y, 0), (b, H-y, 0), (b, H-y-3, 0), (a, H-y-3, 0)], [[0, 1, 2, 3]], ink, False)
    BG[0].default_value = (1, 1, 1, 1); BG[1].default_value = 1; cam.data.type = 'ORTHO'; cam.data.ortho_scale = H; cam.location = (W/2, H/2, 500); cam.rotation_euler = (0, 0, 0); cam.data.clip_end = 1000; return 1-shoot(f'{TMP}/type.png', W, H)
def fbm(n, seed, h=H, w=W, o=5):
    t = 0; r = np.random.default_rng(seed); a = 1; s = 0
    for k in range(o):
        m = n*2**k; g = r.random((m+2, m+2)); y, x = np.meshgrid(np.linspace(0, m, h, endpoint=False), np.linspace(0, m, w, endpoint=False), indexing='ij'); i, j = y.astype(int), x.astype(int); v, u = y-i, x-j; v, u = v*v*(3-2*v), u*u*(3-2*u)
        t = t+a*((g[i, j]*(1-u)+g[i, j+1]*u)*(1-v)+(g[i+1, j]*(1-u)+g[i+1, j+1]*u)*v); s += a; a *= .55
    return np.clip((t/s-.5)*1.8+.5, 0, 1)
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def sheet(name, ink, seed, age):                # age 1: brown, foxed and faded; 0: put up today
    y, x = np.meshgrid(np.arange(H), np.arange(W), indexing='ij'); mix = lambda a, b, t: np.asarray(a)*(1-t[..., None])+np.asarray(b)*t[..., None]; full = lambda v: np.full((H, W), v)
    c = mix((.80, .775, .70), (.60, .50, .335), full(age)); c = c*(.90+.16*fbm(5, seed))[..., None]; c = mix(c, (.40, .29, .17), ss(.60, .85, fbm(4, seed+1, o=6))*.55*age); c = mix(c, (.36, .25, .14), ss(.84, .90, fbm(40, seed+2, o=2))*.32*age)
    edge = np.minimum(np.minimum(x, W-1-x), np.minimum(y, H-1-y))+50*(fbm(8, seed+3)-.5); c = mix(c, (.33, .24, .15), (1-ss(-5, 70, edge))*(.15+.6*age))
    worn = 1-(.18+.42*age)*ss(.50, .75, fbm(7, seed+4, o=6)); worn = worn*(1-.5*(fbm(200, seed+5, o=1) > .86)); c = mix(c, (.055, .047, .042), np.clip(ink*worn*(.94-.16*age), 0, 1))
    for k, d in ((H*.5, y+3*np.sin(x*.01+seed)), (W*.5, x+2*np.sin(y*.012+seed))): q = d-k; c = c*(1+.10*np.exp(-((q+2.5)/2)**2)-(.14+.12*age)*np.exp(-((q-1.5)/2.2)**2))[..., None]        # it was folded in four
    a = np.dstack([np.clip(c, 0, 1), np.ones((H, W))])[::-1].astype(np.float32); im = bpy.data.images.new(name, W, H); im.pixels.foreach_set(a.ravel()); im.filepath_raw = f'{OUT}/{name}.png'; im.file_format = 'PNG'; im.save(); print('poster', name)
def photo(grey, seed):                          # copied too many times: hard contrast, coarse dots
    h, w = grey.shape; yy, xx = np.meshgrid(np.arange(h), np.arange(w), indexing='ij'); g = np.clip((grey-.16)/.62, 0, 1)**.85; dots = .25*(np.sin((xx+yy)*pi/3.2)*np.sin((xx-yy)*pi/3.2)); grain = np.random.default_rng(seed).normal(0, .05, (h, w)); return 1-np.clip(g+dots*(.55-.5*np.abs(g-.5))+grain, .03, .97)
FRAME = [(PHOTO[0]-8, PHOTO[2]+8, PHOTO[1]-10), (PHOTO[0]-8, PHOTO[2]+8, PHOTO[3]+7)]; HEAD = ('MISSING', 176, 128, 1.02); SMALL = ('Any word of them to the parish office, please', 33, 962, 1.0)
ONLY = set(filter(None, os.environ.get('ONLY', '').split(',')))
for k, (name, who, date, *look) in enumerate(PEOPLE):
    if ONLY and name not in ONLY: continue
    face = portrait(k+1, *look); ink = print_type([HEAD, (who, 78, 762, 1), ('last seen', 40, 832, 1), (date, 62, 890, 1), SMALL], FRAME); x0, y0, x1, y1 = PHOTO; ink[y0:y1, x0:x1] = photo(face, k); sheet(name, ink, 40+k*10, (.95, .7, .45, .22)[k])
if not ONLY or 'Poster_Unknown' in ONLY:        # nobody yet: a blank for the name, and room for the date
    ink = print_type([HEAD, ('?', 430, 478, 1), ('last seen', 40, 832, 1), SMALL], FRAME+[(214, 554, 786)]); x0, y0, x1, y1 = PHOTO; a = ink[y0:y1, x0:x1]; ink[y0:y1, x0:x1] = np.maximum(a, photo(np.full(a.shape, .60), 9)*.8); sheet('Poster_Unknown', ink, 90, 0)
